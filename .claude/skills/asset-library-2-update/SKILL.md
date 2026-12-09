---
name: asset-library-2-update
description: Update the MaintainX Webflow /asset-library-2 page from a new "Asset Library 2 (Current)" CSV. Regenerates assets_V2.html with build_assets.py --target v2, shows what changed, and opens a pull request for review. Use when someone says "update asset library 2", "update asset-library-2", "new V2 CSV", or hands over a CSV for the second asset library page. For the main /asset-library page use asset-library-update instead.
---

# Asset library 2 update

`assets_V2.html` in this repo is what https://www.getmaintainx.com/asset-library-2 loads (Webflow fetches it from `main` on GitHub raw). **Anything merged to `main` goes live**, so every update goes through a pull request. Never push to `main`.

This is the second page, separate from `/asset-library` (`assets.html`, built by the `asset-library-update` skill). Do not touch `assets.html` here.

## Input
The **"Asset Library 2 (Current)"** tab of the Asset Hub - All URLs sheet (https://docs.google.com/spreadsheets/d/1dKaPRlgJLcyn2x8cqih2yAlLdKn3sD1d_B5szSpfJYo), exported as CSV (File > Download > Comma-separated values, with that tab open). The tab holds the **full** list for this page, not only new rows. Columns: URL, Title, Asset Package, OEM. If the user gives a sheet link instead of a CSV, ask them to export that tab; do not guess a tab. If the tab does not exist yet, stop and tell the user to create it.

## Steps
1. `git checkout main && git pull`. Confirm a clean working tree.
2. Dry run: `python3 -I build_assets.py <csv> --target v2 --check`. Report links before/after, OEMs before/after, new and gone OEMs, and any skipped non-/assets/ rows.
3. If the script warns of a >10% drop, stop and ask whether the CSV is the full tab. Use `--force` only if they confirm the drop is intended.
4. Write it: `python3 -I build_assets.py <csv> --target v2`. Confirm `git diff --stat` touches only `assets_V2.html`.
5. Branch `asset-library-2-update-YYYY-MM-DD`, commit with `Update assets_V2.html with current Asset Library 2 export.` plus a body with the link and OEM counts from step 2.
6. Push the branch and open a PR to `main` with `gh pr create`, summary in the body. Do not merge. Tell the user to ask Andres Cisneros to review and merge, and share the link.
7. After the merge, hard-refresh https://www.getmaintainx.com/asset-library-2 and spot-check a few new OEMs.

## Rules
- Never edit `assets_V2.html` by hand; always regenerate it from the CSV (sorted by OEM, escaped URLs, same markup, CRLF line endings).
- If `gh` or git push is not permitted for the user, give them the branch and the summary and stop.
- Never change the repo's visibility or the Webflow embed. A 404 or empty page usually means a private or renamed repo; point to #help-security.
