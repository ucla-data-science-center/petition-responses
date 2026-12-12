# Petition responses

Public totals for the petition to reinstate the UCLA Library Data Science Center and DataSquad.

Live page: https://ucla-data-science-center.github.io/petition-responses/

This is a static page built by the petition's organizers. It is not an official UCLA or UCLA Library page. It shows counts of form submissions and a few approved, anonymized quotes.

## What it shows

* **Totals page (`index.html`):** the number of signature rows, rows by relationship to UCLA or the Center, a running total by day, and departments or schools with five or more rows. Updated hourly.
* **Campus map (`map.html`):** form submissions by the building of the signer's department, with a size legend and a list of the same counts for keyboard and screen-reader use. A building appears only with five or more rows. Hovering lists its departments with counts. Updated once a day.

## Privacy rules

The page publishes aggregate counts and a short list of hand-approved quotes (`scripts/quotes.txt`). No names, emails, or individual affiliations are in this repository or on the page.
* Quotes come from the form's optional comment box. Each is approved by hand, carries only the form's role label (no department, years, title or program), and is lightly edited (`[...]` marks a cut). A quote is added by pull request. Nothing is read from the response data.

* Roles and departments with fewer than five rows are not shown on the totals page.
* Buildings with fewer than five rows are rolled into a campus-zone circle or left off the map.
* Each build script fails, and nothing is committed, if an email address appears in the output, if a displayed group is under the minimum, or if the totals disagree.
* The build jobs read published counts-only CSV files. They never see the response data.

## How it works

1. The petition form writes to a private Google Sheet.
2. Formulas on two counts-only tabs of that sheet (`public_counts`, `public_map`) summarize the responses. Only those two tabs are published to the web, as CSV.
3. GitHub Actions run the build scripts on a schedule. A job commits only the file it builds (`index.html` or `map.html`) and refuses to commit anything else.
4. GitHub Pages serves the result from `main`.

| Workflow | Schedule | Builds |
|---|---|---|
| `update.yml` | every 30 minutes | `index.html` |
| `update-map.yml` | daily | `map.html` |

Both can also be run by hand from the Actions tab.

## Files

* `scripts/build_page.py`: builds the totals page from the `public_counts` CSV.
* `scripts/quotes.txt`: the approved quotes, one `Label | quote` per line.
* `scripts/build_map.py`: builds the campus map from the `public_map` CSV.
* `scripts/department_buildings.csv`: which building and campus zone each form department maps to.
* `scripts/campus_buildings.json`: building coordinates.
* `scripts/petition_verbatim.txt`: the petition text shown on the page.
* `scripts/petition_text_v1_2026-12-03.txt`: the text as signed through December 3, 2026, kept for the changes note.
* `scripts/public_map_sample.csv`: sample counts for testing the map locally.

## Run locally

Python 3 with no extra packages.

```
python3 scripts/build_page.py                       # reads the published CSV, writes index.html
python3 scripts/build_map.py                        # reads the published CSV, writes map.html
python3 scripts/build_map.py scripts/public_map_sample.csv /tmp/map.html   # use a local CSV
```

Open the map over a local server (`python3 -m http.server`), not as a `file://` page, so the map tiles load.

## Changing the mapping

To add or correct a department, edit `scripts/department_buildings.csv` and, if it is a new department, add its form answer to the `public_map` tab. Open a pull request. Do not push to `main`.

## Contributing

Changes go through a pull request. Do not add response data, names, or emails to this repository.

## License

Code: BSD-3-Clause.
