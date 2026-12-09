#!/usr/bin/env python3
"""Build the Webflow asset library pages from a CSV exported from the Asset Hub sheet.

Usage: python3 build_assets.py <csv> [--target main|v2] [--out FILE] [--check] [--force]

  --target main  (default) -> assets.html     for /asset-library    ("Asset Hub URLs (Current)" tab)
  --target v2              -> assets_V2.html  for /asset-library-2  ("Asset Library 2 (Current)" tab)

CSV columns (header row required): URL, Title, Asset Package, OEM.
Output: one accordion per OEM (sorted by OEM name), one link per /assets/ row in sheet order.
Rows whose URL is not https://www.getmaintainx.com/assets/... are skipped and reported.
"""
import argparse, csv, html, re, sys

PREFIX = "https://www.getmaintainx.com/assets/"
TARGETS = {"main": "assets.html", "v2": "assets_V2.html"}
NEWLINE = {"main": "\n", "v2": "\r\n"}  # assets_V2.html has always been CRLF; keep it so diffs stay small
ARROW = ('<path d="M7.08691 9.02344C7.18774 9.02344 7.26471 9.05385 7.34277 9.13184L11.6455 13.459L11.999 13.8145L16.6816 9.13184C16.7593 9.05424 16.8257 9.03227 16.9062 9.03516C17.0005 9.0386 17.0819 9.07117 17.168 9.15723C17.246 9.23531 17.2764 9.31223 17.2764 9.41309C17.2763 9.51371 17.2458 9.59001 17.168 9.66797L12.249 14.5869C12.1949 14.6411 12.1522 14.667 12.124 14.6787C12.0885 14.6935 12.0486 14.7021 12 14.7021C11.9755 14.7021 11.9532 14.6993 11.9326 14.6953L11.875 14.6787L11.8223 14.6484C11.8015 14.634 11.7779 14.6138 11.751 14.5869L6.80664 9.64355C6.7328 9.56972 6.70662 9.50009 6.70996 9.40527C6.71375 9.29797 6.74977 9.2141 6.83203 9.13184C6.90996 9.05403 6.98632 9.02351 7.08691 9.02344Z" fill="currentColor" stroke="currentColor"></path>')

HEAD = '''<div class="faq1_accordion">
<div data-w-id="{wid}" class="asset-map_header">
<h2 class="heading-style-h4">{name}</h2>
<div class="faq1_icon-wrapper" style="transform: translate3d(0px, 0px, 0px) scale3d(1, 1, 1) rotateX(0deg) rotateY(0deg) rotateZ(180deg) skew(0deg, 0deg); transform-style: preserve-3d;">
<div class="icon-embed-small w-embed">
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="0 0 24 24" fill="none" preserveAspectRatio="xMidYMid meet" aria-hidden="true" role="img">
{arrow}
</svg></div></div></div>
<div style="width: 100%;" class="asset-map_links">
<div class="margin-bottom margin-small-2-2">
<div class="asset-link_grid w-richtext">
'''
TAIL = "</div></div></div>\n</div>\n"


def slug(name):
    return re.sub(r"[^a-z0-9]", "-", name.lower())


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    head = [h.strip().lower() for h in rows[0]]
    need = ["url", "asset package", "oem"]
    if any(n not in head for n in need):
        sys.exit(f"CSV header must include URL, Asset Package, OEM; got {rows[0]}")
    iu, ip, io = (head.index(n) for n in need)
    groups, skipped = {}, []
    for r in rows[1:]:
        if not r or not "".join(r).strip():
            continue
        url, pkg, oem = r[iu].strip(), r[ip].strip(), r[io].strip()
        if not url.startswith(PREFIX) or not oem:
            skipped.append((url, oem))
            continue
        groups.setdefault(oem, []).append((url, pkg))
    return groups, skipped


def render(groups):
    blocks = []
    for oem in sorted(groups):
        links = "".join(f'<p><a href="{html.escape(url)}">{html.escape(pkg)}</a></p>\n' for url, pkg in groups[oem])
        blocks.append(HEAD.format(wid=slug(oem), name=html.escape(oem), arrow=ARROW) + links + TAIL)
    return "\n".join(blocks)


def existing(path):
    """{oem: set(urls)} parsed back out of the current assets.html."""
    try:
        text = open(path, encoding="utf-8").read()
    except FileNotFoundError:
        return {}
    cur = {}
    for block in text.split('<div class="faq1_accordion">\n')[1:]:
        oem = html.unescape(re.search(r'<h2 class="heading-style-h4">(.*?)</h2>', block).group(1))
        cur[oem] = {html.unescape(u) for u in re.findall(r'<a href="(.*?)">', block)}
    return cur


def summarize(old, groups):
    """Print what changed and return True if the change looks safe (no big drop)."""
    new = {o: {u for u, _ in v} for o, v in groups.items()}
    old_n, new_n = sum(map(len, old.values())), sum(map(len, new.values()))
    added = sum(len(new[o] - old.get(o, set())) for o in new)
    removed = sum(len(old[o] - new.get(o, set())) for o in old)
    print(f"links: {old_n:,} -> {new_n:,} (+{added:,} / -{removed:,})")
    print(f"OEMs:  {len(old):,} -> {len(new):,} (+{len(set(new) - set(old))} new, -{len(set(old) - set(new))} gone)")
    for o in sorted(set(new) - set(old))[:15]:
        print(f"  new OEM: {o} ({len(new[o])})")
    for o in sorted(set(old) - set(new))[:15]:
        print(f"  gone OEM: {o} ({len(old[o])})")
    ok = new_n >= old_n * 0.9 and len(new) >= len(old) * 0.9
    if not ok:
        print("WARNING: links or OEMs dropped by more than 10%. Check the CSV is the full 'Current' tab before using --force.")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--target", choices=sorted(TARGETS), default="main")
    ap.add_argument("--out", help="override the output file (default depends on --target)")
    ap.add_argument("--check", action="store_true", help="print the summary but do not write")
    ap.add_argument("--force", action="store_true", help="write even if links or OEMs dropped more than 10%%")
    a = ap.parse_args()
    a.out = a.out or TARGETS[a.target]
    groups, skipped = load(a.csv)
    text = render(groups)
    n = sum(len(v) for v in groups.values())
    print(f"{n} links, {len(groups)} OEMs, {len(text.encode()):,} bytes; skipped {len(skipped)} non-/assets/ rows")
    for u, o in skipped:
        print(f"  skipped: oem={o!r} url={u!r}")
    ok = summarize(existing(a.out), groups)
    if a.check:
        return
    if not ok and not a.force:
        sys.exit("Not written. Re-run with --force only if the drop is intended.")
    with open(a.out, "w", encoding="utf-8", newline=NEWLINE[a.target]) as f:
        f.write(text)


if __name__ == "__main__":
    main()
