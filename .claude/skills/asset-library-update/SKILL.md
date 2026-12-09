---
name: asset-library-update
description: Update the MaintainX Webflow /asset-library page from a new "Asset Hub URLs (Current)" CSV or Google Sheet. Regenerates assets.html with build_assets.py, shows what changed, and opens a pull request for review. Use when Alejandro (or anyone) says "update the asset library", "new asset hub sheet", "publish the new CSV", or hands over a new Asset Hub URLs sheet or CSV.
---

# Asset library update

`assets.html` in this repo is what https://www.getmaintainx.com/asset-library loads (Webflow fetches it from `main` on GitHub raw). **Anything merged to `main` goes live**, so every update goes through a pull request. Never push to `main`.

`assets_V2.html` feeds /asset-library-2 and is built by the separate `asset-library-2-update` skill. Leave it alone here.

## Input
The **"Asset Hub URLs (Current)"** tab of the Asset Hub - All URLs sheet (https://docs.google.com/spreadsheets/d/1dKaPRlgJLcyn2x8cqih2yAlLdKn3sD1d_B5szSpfJYo), exported as CSV (File > Download > Comma-separated values, with that tab open). The tab must be the full list, not only new or orphaned rows. Columns: URL, Title, Asset Package, OEM. If the user gives a sheet link instead of a CSV, ask them to export the Current tab; do not guess a tab.

## Steps
1. `git checkout main && git pull`. Confirm a clean working tree.
2. Dry run: `python3 -I build_assets.py <csv> --check`. Report links before/after, OEMs before/after, new and gone OEMs, and any skipped non-/assets/ rows (marketing pages mislabeled with an OEM are skipped on purpose).
3. If the script warns of a >10% drop, stop and ask the user whether the CSV is the full Current tab. Use `--force` only if they confirm the drop is intended.
4. Write it: `python3 -I build_assets.py <csv>`. Confirm `git diff --stat` touches only `assets.html`.
5. Branch `asset-library-update-YYYY-MM-DD`, commit with the message pattern `Update asset library with current Asset Hub All URLs export (N).` plus a body with the link and OEM counts from step 2.
6. Push the branch and open a PR to `main` with `gh pr create`. Put the step 2 summary in the PR body. Do not merge. Tell the user to ask Andres Cisneros to review and merge, and share the PR link.
7. After it is merged, the user should hard-refresh https://www.getmaintainx.com/asset-library and spot-check a few new OEMs. The weekly martech check also confirms both pages still load.

## Rules
- Do not edit `assets.html` by hand; always regenerate it from the CSV so output stays consistent (sorted by OEM, escaped URLs, same markup).
- If `gh` or git push is not permitted for the user, give them the branch and the summary and stop.
- Never change the repo's visibility or the Webflow embed. If the page shows a 404 or no assets, the likely cause is a private or renamed repo; point to #help-security.
