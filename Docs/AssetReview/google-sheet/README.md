# Google Sheet for Asset Review

Every review made on the Asset Review page (or with `review.py review`) is also written to a Google Sheet,
so the team can follow reviews without running the page:

**Sheet:** [Spin Rivals – Asset Review](https://docs.google.com/spreadsheets/d/13QULo86ZB-51JE3ED2XsNdIyEMkTaE2tCrlBypp8v1E/edit)

| Tab | What's in it |
|---|---|
| **Reviews** | One row per generation (key `asset/generation`), updated in place: stage (Design, 3D, Rig, Unity) and kind, verdict (approved, rejected design, failed, pending, superseded), why the design was rejected or why it failed, notes, reviewer, who made it (agent or human, name, model), tool, prompt version, what it was made from, the file in the repo. Verdicts and asset types are colour-coded like the review page. |
| **History** | One row per review decision, appended and never changed: who decided what, and when. |

The markdown files in `Docs/AssetReview/assets/` stay the source of truth; the Sheet is a copy for the team.
If a push fails (no network), nothing is lost: run `python review.py sheet-sync` to send everything again.

## Setup (once, about five minutes)

1. Open the Sheet, then **Extensions > Apps Script**.
2. Replace the code in `Code.gs` with [`sheet-sync.gs`](sheet-sync.gs) and save.
3. In the function menu pick **setup**, click **Run**, and allow access when asked. Open **Execution log**:
   it prints the token. (It also adds the colours to both tabs.)
4. **Deploy > New deployment > Web app**: *Execute as: Me*, *Who has access: Anyone*. Copy the **/exec** URL.
   "Anyone" is needed because the review server calls it without a Google sign-in; the token stops anyone else
   from writing.
5. In `Docs/AssetReview`, copy `sheet.example.json` to `sheet.json` and fill in the URL and the token.
   `sheet.json` is ignored by Git: share it with reviewers directly, never commit it.
6. Check it: `python review.py sheet-test`, then send the existing reviews: `python review.py sheet-sync`.
7. Restart `serve.bat`. The page footer shows *Reviews go to the Google Sheet*.

**Changing the script later:** paste the new code, then **Deploy > Manage deployments**, edit the deployment
and pick **Version: New version**, so the URL stays the same.

**Token leaked?** Apps Script **Project Settings > Script properties**: change `TOKEN`, then update
everyone's `sheet.json`.

## For agents

Read the Sheet with the Google Sheets connector (tab `Reviews`), or with
`GET <url>?action=reviews&token=<token>`. Never write review rows into the Sheet by hand: the review page and
`review.py` keep it in step with the markdown files.
