#!/usr/bin/env python3
"""Download one tab of the Asset Hub sheet as a CSV for build_assets.py.

Usage: python3 sync_sheet.py <tab name> <out.csv>

Reads the service account key from $GOOGLE_SERVICE_ACCOUNT_JSON (the sheet must be shared with that account).
Exits non-zero, without writing, if the read fails or the tab looks empty or malformed, so the caller keeps the
last good file.
"""
import csv, json, os, sys

SHEET_ID = "1dKaPRlgJLcyn2x8cqih2yAlLdKn3sD1d_B5szSpfJYo"  # Asset Hub - All URLs
HEADERS = ["url", "title", "asset package", "oem"]


def fetch(tab):
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession

    creds = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"],
    )
    r = AuthorizedSession(creds).get(
        f"https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/{tab}",
        params={"majorDimension": "ROWS"},
        timeout=60,
    )
    r.raise_for_status()
    return r.json().get("values", [])


def check(rows):
    """Return an error string if the rows can't be a real export, else None."""
    if not rows:
        return "tab has no data rows"
    head = [h.strip().lower() for h in rows[0]]
    missing = [h for h in HEADERS if h not in head]
    if missing:
        return f"header row is missing {missing}; got {rows[0]}"
    iu = head.index("url")
    if not any(len(r) > iu and r[iu].strip() for r in rows[1:]):  # notes in other columns don't count as data
        return "tab has no data rows"
    return None


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tab, out = sys.argv[1:]
    try:
        rows = fetch(tab)
    except Exception as e:
        sys.exit(f"sheet read failed for {tab!r}: {e}")
    err = check(rows)
    if err:
        sys.exit(f"{tab!r}: {err}")
    with open(out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    print(f"{tab!r}: {len(rows) - 1:,} rows -> {out}")


if __name__ == "__main__":
    main()
