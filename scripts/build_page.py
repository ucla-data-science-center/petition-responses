#!/usr/bin/env python3
"""Aggregate-only petition response page, built from the published counts-only CSV.
Reads ONLY the public_counts tab (no names, emails or free text). Usage:
  python3 scripts/build_page.py [CSV_URL_OR_PATH] [OUT_HTML]
Fails (no output written) if a count under 5 or an email address would appear."""
import collections, csv, datetime as dt, html, io, pathlib, re, sys, urllib.request
H = pathlib.Path(__file__).resolve().parent
DEFAULT = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQBuWSTHsvk3PeY3zCp7Y_KKMBRY-OC2bWhlS_jnrRk7PW5K9rw4EVaYCUOLkfFNX04mqrSDezJ2ZLj/pub?gid=1122108239&single=true&output=csv"
SRC = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
OUTP = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else H.parent / "index.html"
raw = (urllib.request.urlopen(SRC, timeout=60).read().decode("utf-8") if SRC.startswith("http") else open(SRC, encoding="utf-8").read())
G = list(csv.reader(io.StringIO(raw)))
cell = lambda r, c: (G[r][c].strip() if r < len(G) and c < len(G[r]) else "")
VERBATIM = (H / "petition_verbatim.txt").read_text()
MIN = 5
ROLES = ["UCLA faculty", "UCLA graduate student", "UCLA undergraduate student", "UCLA staff / librarian", "UCLA alum",
         "External academic, library, or research partner (other UC, repository, colleague)", "Other outside supporter"]
PETITION = "https://forms.gle/k6CbvuuAK4XcgagC6"
HISTORY = "https://ucla-data-science-center.github.io/ssda-dsc-history/history.html"
IMPACT = "https://ucla-data-science-center.github.io/dsc-stats-reports/"
import urllib.parse as U
SHARE_TEXT = "Please sign: reinstate the UCLA Library Data Science Center and DataSquad"
q = lambda s: U.quote(s, safe="")
MAIL_BODY = (
 "In August, the UCLA Library dissolved the Data Science Center as a unit and moved its staff into Research Services. "
 "DataSquad, its paid student program on real research projects, has ended.\n\n"
 "The Center brought together free workshops, data consulting, UCLA Dataverse, and a data archive whose history dates to 1961. "
 "The Library says services will continue. Questions remain about how this work will be coordinated and how the archive's stewardship and curation will be maintained.\n\n"
 "A petition asks EVCP Hunt and University Librarian Athena Jackson to reinstate the Center and DataSquad and name who is accountable for each service. "
 "Please sign it and share it with others who care about research data support at UCLA.\n\n"
 f"Read and sign the petition: {PETITION}\n"
 f"The Center's work and impact: {IMPACT}\n"
 f"History of the archive and Center: {HISTORY}\n")
ICON = lambda inner, fill=False: ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" ' + ('fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"') + '>' + inner + '</svg>')
ICONS = {
 "LinkedIn": ICON('<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>'),
 "X": ICON('<path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>', True),
 "Bluesky": ICON('<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/><line x1="15.4" y1="6.5" x2="8.6" y2="10.5"/>'),
 "Facebook": ICON('<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>'),
 "mail": ICON('<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>'),
 "link": ICON('<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>'),
}
SHARE = [("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={q(PETITION)}"),
         ("X", f"https://twitter.com/intent/tweet?text={q(SHARE_TEXT)}&url={q(PETITION)}"),
         ("Bluesky", f"https://bsky.app/intent/compose?text={q(SHARE_TEXT + ' ' + PETITION)}"),
         ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={q(PETITION)}"),
         ("Gmail", f"https://mail.google.com/mail/?view=cm&fs=1&su={q(SHARE_TEXT)}&body={q(MAIL_BODY)}"),
         ("Outlook", f"https://outlook.office.com/mail/deeplink/compose?subject={q(SHARE_TEXT)}&body={q(MAIL_BODY)}"),
         ("Email app", f"mailto:?subject={q(SHARE_TEXT)}&body={q(MAIL_BODY)}")]
sharebar = " ".join(f'<a class="sh" href="{html.escape(h)}"' + ('' if h.startswith("mailto:") else ' target="_blank" rel="noopener"') + f'>{ICONS.get(n, ICONS["mail"])}{n}</a>' for n, h in SHARE) + \
    f' <button class="sh cp" type="button" data-url="{PETITION}">{ICONS["link"]}<span>Copy link</span></button>'
e = lambda s: html.escape(s, quote=False)
fmt = "%Y-%m-%d %H:%M:%S"
# Fixed layout of the public_counts tab (see the automation plan).
assert cell(2, 0) == "total_rows" and cell(3, 0) == "last_timestamp" and cell(4, 0) == "first_timestamp", "unexpected tab layout"
assert cell(2, 6) == "ok" and cell(3, 6) == "ok", "sheet check cells are not ok"
N = int(cell(2, 1))
last = dt.datetime.strptime(cell(3, 1), fmt); first = dt.datetime.strptime(cell(4, 1), fmt)
asof = last.strftime('%b %-d, %Y, %-I:%M %p')
shown = {cell(r, 0): int(cell(r, 1) or 0) for r in range(len(G)) if cell(r, 0) in ROLES}
other = next(int(cell(r, 1)) for r in range(len(G)) if cell(r, 0).startswith("all other answers"))
roles = sorted([(k, n) for k, n in shown.items() if n >= MIN], key=lambda kv: -kv[1])
left = other
OTHERS = "All other answers, combined"
if 0 < left < MIN:
    small, n = roles.pop()
    roles.append((f"{small}, and all other answers", n + left))
elif left:
    roles.append((OTHERS, left))
start = next(r for r in range(len(G)) if cell(r, 0).startswith("department or school")) + 1
units = []
while cell(start, 0):
    units.append((cell(start, 0), int(cell(start, 1)))); start += 1
units = sorted([(k, n) for k, n in units if n >= MIN], key=lambda kv: (-kv[1], kv[0]))
covered = sum(n for _, n in units); rest = N - covered
days = {dt.date.fromisoformat(cell(r, 3)): int(cell(r, 4)) for r in range(len(G)) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", cell(r, 3))}
span = [first.date() + dt.timedelta(i) for i in range((last.date() - first.date()).days + 1)]
total = 0; running = []
for d in span:
    total += days.get(d, 0); running.append((d, total))
R = range(N)   # row count, for the page template
def bars(items):
    top = max(n for _, n in items)
    return "<table>" + "".join(
        f'<tr title="{e(k)}: {n}"><th scope="row">{e(k)}</th><td><span class="bar" style="width:{n/top*82:.1f}%"></span><b>{n}</b></td></tr>'
        for k, n in items) + "</table>"

def columns(items):
    n = len(items); w = 760 / n
    out = ['<svg viewBox="0 0 760 210" role="img" aria-label="Running total of signature rows by day">']
    for i, (d, v) in enumerate(items):
        h = v / items[-1][1] * 150; x = i * w + 2; y = 180 - h
        out.append(f'<path class="col" d="M{x:.1f} 180V{y+4:.1f}q0-4 4-4h{w-12:.1f}q4 0 4 4V180z"><title>{d:%b %-d}: {v} rows in total</title></path>')
        if i in (0, n - 1) or i == n // 2:
            out.append(f'<text x="{x+(w-4)/2:.1f}" y="{y-6:.1f}" class="v">{v}</text><text x="{x+(w-4)/2:.1f}" y="198" class="d">{d:%b %-d}</text>')
    return "".join(out) + '<line x1="0" x2="760" y1="180.5" y2="180.5"/></svg>'

to = re.search(r"^To: (.+)$", VERBATIM, re.M).group(1)
block = VERBATIM.split("\nWe request:\n", 1)[1].split("\nSignature\n", 1)[0].strip().split("\n")
items = [re.match(r"\d\. ([^:]+): (.+)", l) for l in block]
asks = "".join(f"<li><strong>{e(m.group(1))}.</strong> {e(m.group(2))}</li>" for m in items if m)
closing = next(l for l in block if l.startswith("We request a joint written response"))
assert sum(1 for m in items if m) == 4

# Approved quotes (scripts/quotes.txt): hand-approved, anonymized, never read from response data.
CONTACT = ""  # optional: an organizers' address, shown in addition to the removal form
REMOVAL_URL = "https://github.com/ucla-data-science-center/petition-responses/issues/new?template=remove-comment.yml"
QUOTE_LABELS = {"UCLA faculty", "UCLA graduate student", "UCLA undergraduate student", "UCLA staff", "UCLA alum", "External partner"}
quotes = []
for ln in (H / "quotes.txt").read_text(encoding="utf-8").splitlines():
    if ln.strip() and not ln.startswith("#"):
        lab, q = [x.strip() for x in ln.split("|", 1)]
        assert lab in QUOTE_LABELS, "quote label not allowed: " + lab
        quotes.append((lab, q))
quotes_html = ""
jq = ""
if quotes:
    jq = '<a href="#quotes">What signers say</a>'
    quotes_html = '<h2 id="quotes">What signers say</h2>' + "".join(f'<blockquote>{e(q)}<cite>{e(lab)}</cite></blockquote>' for lab, q in quotes) + \
        '<p class="sub">From an optional comment box on the form. Shown without names, departments or years, and lightly edited; [...] marks a cut. These are a few comments, not a summary of all signers.' + \
        f' To have a comment removed, <a href="{REMOVAL_URL}" target="_blank" rel="noopener">open a removal request</a> (public; no name needed)' + \
        (f' or write to {e(CONTACT)}' if CONTACT else "") + ".</p>"

linksbar = f'''<a href="{PETITION}" target="_blank" rel="noopener">Read and sign the petition</a> · <a href="{HISTORY}" target="_blank" rel="noopener">History of the Center</a> · <a href="{IMPACT}" target="_blank" rel="noopener">Service and impact</a> · <a href="map.html">Map of responses by campus building</a>'''
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Petition to reinstate the UCLA Library Data Science Center: responses</title><style>
:root{{--bg:#fcfcfb;--ink:#0b0b0b;--sub:#52514e;--bar:#2a78d6;--rule:#e1e0d9;--link:#1c5cab}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--ink:#fff;--sub:#c3c2b7;--bar:#3987e5;--rule:#2c2c2a;--link:#86b6ef}}}}
body{{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;max-width:780px;margin:28px auto;padding:0 16px}}
h1{{font-size:24px;line-height:1.25;margin:0 0 6px}} h2{{font-size:18px;margin:30px 0 8px;border-top:1px solid var(--rule);padding-top:18px}}
p{{margin:8px 0}} .sub{{color:var(--sub);font-size:14px}} a{{color:var(--link)}} li{{margin:6px 0}}
footer .share{{margin-top:6px}} .hero{{font-size:52px;font-weight:600;line-height:1.1;margin-top:8px}}
table{{width:100%;border-collapse:collapse;font-size:15px}} th{{text-align:left;font-weight:400;width:46%;padding:3px 10px 3px 0}}
td{{white-space:nowrap}} .bar{{display:inline-block;height:14px;background:var(--bar);border-radius:0 4px 4px 0;vertical-align:middle;margin-right:6px}}
td b{{font-weight:500;font-variant-numeric:tabular-nums}} tr:hover{{background:var(--rule)}}
.share{{margin:14px 0 0}} .sh{{display:inline-block;font:inherit;font-size:14px;color:var(--link);background:none;border:1px solid var(--rule);border-radius:6px;padding:4px 10px;margin:0 4px 6px 0;text-decoration:none;cursor:pointer}} .sh:hover{{background:var(--rule)}} .sh svg{{width:16px;height:16px;vertical-align:-3px;margin-right:6px}}
.jump{{display:flex;flex-wrap:wrap;gap:6px 14px;margin:16px 0 0;padding:10px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);font-size:14px}} [id]{{scroll-margin-top:12px}} a:focus-visible,button:focus-visible{{outline:2px solid var(--link);outline-offset:2px}}
.btn{{display:inline-block;background:var(--link);color:var(--bg);font-weight:600;padding:10px 18px;border-radius:8px;text-decoration:none;margin-top:6px}} .btn:hover{{opacity:.88}} .cta{{margin:14px 0 0}}
blockquote{{margin:14px 0;padding:2px 0 2px 14px;border-left:3px solid var(--bar)}} cite{{display:block;color:var(--sub);font-size:14px;font-style:normal;margin-top:4px}}
svg{{width:100%;height:auto}} .col{{fill:var(--bar)}} .col:hover{{opacity:.75}} svg text{{text-anchor:middle;font-size:13px}} .v{{fill:var(--ink)}} .d{{fill:var(--sub)}} svg line{{stroke:var(--rule)}}
</style></head><body>
<h1>Petition to reinstate the UCLA Library Data Science Center</h1>
<p class="sub">To: {e(to)}</p>
<p class="cta"><a class="btn" href="{PETITION}" target="_blank" rel="noopener">Read and sign the petition</a></p>
<nav class="jump" aria-label="On this page"><a href="#count">Count</a>{jq}<a href="#roles">Who signed</a><a href="#running">Over time</a><a href="#departments">Departments</a><a href="#requests">The requests</a><a href="#sign">Sign</a></nav>
<div class="hero" id="count">{N}</div><p>signature rows as of {asof} Pacific</p>
<p class="sub">Rows are as submitted and have not yet been checked for duplicates or test entries.</p>
{quotes_html}
<h2 id="roles">Rows by relationship to UCLA or the Center</h2>{bars(roles)}
<h2 id="running">Running total</h2>{columns(running)}<p class="sub">Total rows at the end of each day. The latest day may be incomplete.</p>
<h2 id="departments">Departments and schools with {MIN} or more rows</h2>
<p>This chart shows {covered} of {N} rows. The other {rest} are in answers with fewer than {MIN} rows each, or have no specific department.</p>
{bars(units)}
<p class="sub">As selected on the form. "Statistics" is combined with "Statistics and Data Science". "Not at UCLA" is the form's choice for people outside UCLA, not a department.</p>
<h2 id="requests">What the petition requests</h2><ol>{asks}</ol><p>{e(closing)}</p>
<h2 id="about">About this page</h2>
<p class="sub">Prepared by the petition's organizers. It is not an official UCLA or UCLA Library page. It shows totals only. Signatures are personal; affiliations do not imply institutional endorsement.</p>
<footer><h2 id="sign">Sign, share, explore</h2><p>{linksbar}</p>
<p class="share"><span class="sub">Share the petition:</span> {sharebar}</p></footer>
<script>document.querySelectorAll(".cp").forEach(function(b){{b.addEventListener("click",function(){{var u=b.dataset.url;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){{b.lastChild.textContent="Copied"}},function(){{window.location.href=u}})}})}});</script>
</body></html>"""

# Guard: counts only; quotes come from the approved file. Nothing under MIN, no email address, sums agree.
assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", page), "an email address is in the page"
assert all(n >= MIN for _, n in roles + units), "a small group is in the page"
assert sum(n for _, n in roles) == N == covered + rest == running[-1][1], "totals disagree"
OUTP.write_text(page)
print("rows", N, "| as of", asof, "| roles", len(roles), "| departments", len(units), "covering", covered)
