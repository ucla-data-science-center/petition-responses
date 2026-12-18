#!/usr/bin/env python3
"""Aggregate-only petition response page, built from the published counts-only CSV.
Reads ONLY the public_counts tab (no names, emails or free text). Usage:
  python3 scripts/build_page.py [CSV_URL_OR_PATH] [OUT_HTML]
Fails (no output written) if a count under 5 or an email address would appear."""
import collections, csv, datetime as dt, html, io, os, pathlib, re, sys, urllib.request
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
def _share(n, h):
    return (f'<a class="sh" href="{html.escape(h)}"' + ('' if h.startswith("mailto:") else ' target="_blank" rel="noopener"')
            + f'>{ICONS.get(n, ICONS["mail"])}{n}</a>')
sharebar_primary = _share(*next(x for x in SHARE if x[0] == "Email app")) + \
    f' <button class="sh cp" type="button" data-url="{PETITION}">{ICONS["link"]}<span>Copy link</span></button>'
sharebar_more = " ".join(_share(n, h) for n, h in SHARE if n != "Email app")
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
EXT = "Not at UCLA / External partner or supporter"
ext_n = sum(n for k, n in units if k == EXT)
ext_show = ext_n if ext_n >= MIN else 0          # a group under MIN is not shown on its own
ALIAS = {"Statistics": "Statistics and Data Science", "Library & Information Science": "Information Studies", "Urban and Regional Planning": "Urban Planning", "Spanish": "Spanish and Portuguese", "Social Science": "Social Sciences", "Master of Social Science": "Social Sciences", "Neuroscience, Graduate": "Neuroscience", "Neuroscience, Undergraduate": "Neuroscience", "Public Health": "Fielding School of Public Health", "Medicine": "David Geffen School of Medicine", "Engineering Schoolwide Programs": "Engineering"}   # same merges as the delivered signer package
merged = collections.Counter()
for k, n in units: merged[ALIAS.get(k, k)] += n
units = list(merged.items())
units = sorted([(k, n) for k, n in units if n >= MIN and k != EXT], key=lambda kv: (-kv[1], kv[0]))
covered = sum(n for _, n in units); rest = N - covered - ext_show
days = {dt.date.fromisoformat(cell(r, 3)): int(cell(r, 4)) for r in range(len(G)) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", cell(r, 3))}
span = [first.date() + dt.timedelta(i) for i in range((last.date() - first.date()).days + 1)]
total = 0; running = []
for d in span:
    total += days.get(d, 0); running.append((d, total))
# Optional validated count: written by the delivery pipeline only after the custodians have decided
# (export_validated_count.py). Absent file = no claim on the page.
vc_html = ""
VCF = H / "validated_count.csv"
if VCF.exists():
    v = {r["key"]: r["value"] for r in csv.DictReader(open(VCF, encoding="utf-8"))}
    assert int(v["raw"]) - int(v["removed"]) == int(v["validated"]), "validated count does not add up"
    d = dt.date.fromisoformat(v["reviewed_on"]); c = dt.date.fromisoformat(v["cutoff"])
    g = {k: int(v[k]) for k in ("faculty", "students", "staff", "alumni", "outside", "units")}
    assert sum(g[k] for k in ("faculty", "students", "staff", "alumni", "outside")) == int(v["validated"]), "delivered groups do not add up"
    dt_ = dt.date.fromisoformat(v["delivered_on"])
    cells = "".join(f'<div class="tile"><b>{g[k]}</b><span>{l}</span></div>' for k, l in
                    [("faculty", "UCLA faculty"), ("students", "UCLA students"), ("staff", "UCLA staff / librarians"), ("alumni", "UCLA alumni"), ("outside", "External partners and other supporters")])
    vc_html = (f'<section class="ask" id="delivered"><h2>Delivered {dt_:%B %-d}: {int(v["validated"])} signatures</h2>'
               f'<p>Signatures through {c:%B %-d}, after custodians checked {int(v["raw"])} submissions and removed {int(v["removed"])} repeat or unusable entries. '
               f'UCLA signers come from {g["units"]} departments, schools and units.</p><div class="tiles">{cells}</div></section>\n')
R = range(N)   # row count, for the page template
def bars(items, top=None):
    top = top or max(n for _, n in items)
    return "<table>" + "".join(
        f'<tr><th scope="row">{e(k)}</th><td><span class="bar" aria-hidden="true" style="width:{n/top*82:.1f}%"></span><b>{n}</b></td></tr>'
        for k, n in items) + "</table>"

def line(items):
    """Unsmoothed cumulative line: zero-based scale, three y ticks, endpoint label, text description."""
    n = len(items); top = items[-1][1]
    if n < 2: return "", "Not enough days to draw a trend."
    ymax = max(50, -(-top // 50) * 50)
    x0, x1, y0, y1 = 46, 736, 180, 26
    X = lambda i: x0 + (x1 - x0) * (i / (n - 1) if n > 1 else 1)
    Y = lambda v: y0 - v / ymax * (y0 - y1)
    desc = f"Total form submissions by day (the last day is partial), from {items[0][0]:%b %-d} ({items[0][1]}) to {items[-1][0]:%b %-d} ({top})."
    out = [f'<svg viewBox="0 0 760 214" role="img" aria-label="{e(desc)}">']
    for v in (0, ymax // 2, ymax):
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{x0-6}" y="{Y(v)+4:.1f}" class="d y">{v}</text>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, (_, v) in enumerate(items[:-1]))
    out.append(f'<polyline class="ln" points="{pts}"/>')
    out.append(f'<line class="ln part" x1="{X(n-2):.1f}" y1="{Y(items[-2][1]):.1f}" x2="{X(n-1):.1f}" y2="{Y(top):.1f}"/>')
    out.append(f'<circle class="pt part" cx="{X(n-1):.1f}" cy="{Y(top):.1f}" r="4"/><text x="{X(n-1)-4:.1f}" y="{Y(top)-9:.1f}" class="v y">{top}</text>')
    for i in sorted({0, n // 2, n - 1}):
        out.append(f'<text x="{X(i):.1f}" y="204" class="d">{items[i][0]:%b %-d}</text>')
    return "".join(out) + "</svg>", desc

def daily_table(items):
    rows = "".join(f'<tr><th scope="row">{d:%b %-d}{" (partial day)" if i == len(items) - 1 else ""}</th><td>{v}</td><td>+{v - (items[i-1][1] if i else 0)}</td></tr>'
                   for i, (d, v) in enumerate(items))
    return ('<details class="more"><summary>View daily totals</summary><table class="plain"><caption class="sub">Cumulative form submissions at the end of each day, and new that day.</caption>'
            '<thead><tr><th scope="col">Date</th><th scope="col">Total</th><th scope="col">New</th></tr></thead><tbody>' + rows + '</tbody></table></details>')

# Relationship groups (UCLA now / alumni / outside), shared bar scale, tiles for the headline.
LONG_EXT = "External academic, library, or research partner (other UC, repository, colleague)"
SHORT = {LONG_EXT: "External academic, library, or research partner"}
role_n = dict(roles)
GROUPS = [("At UCLA now", ["UCLA faculty", "UCLA graduate student", "UCLA undergraduate student", "UCLA staff / librarian"]),
          ("UCLA alumni", ["UCLA alum"]),
          ("Outside UCLA", [LONG_EXT, "Other outside supporter"])]
rel_top = max(n for _, n in roles)
rel_html = ""
for gname, labels in GROUPS:
    rows = [(SHORT.get(k, k), role_n[k]) for k in labels if k in role_n]
    if rows:
        rel_html += f'<h3>{gname} <span class="tot">{sum(n for _, n in rows)}</span></h3>' + bars(rows, rel_top)
rest_roles = [(k, n) for k, n in roles if not any(k in g[1] for g in GROUPS)]
if rest_roles:
    rel_html += '<h3>Other answers</h3>' + bars(rest_roles, rel_top)
tile_sum = None
def _t(*ks): return sum(role_n.get(k, 0) for k in ks)
fac, stu = _t("UCLA faculty"), _t("UCLA graduate student", "UCLA undergraduate student")
stf, alu, outn = _t("UCLA staff / librarian"), _t("UCLA alum"), _t(LONG_EXT, "Other outside supporter")
tile_sum = fac + stu + stf + alu + outn
assert all(v >= MIN for v in (fac, stu, stf, alu, outn)), "a headline group is under the minimum or merged away"
tiles = "".join(f'<div class="tile"><b data-n="{v}">{v}</b><span>{l}</span></div>' for v, l in
                [(fac, "UCLA faculty"), (stu, "UCLA students"), (stf, "UCLA staff / librarians"), (alu, "UCLA alumni"), (outn, "Outside UCLA")])

# Outside UCLA: counts-only file made locally from reviewed coding of the typed institution (never raw text).
ext = {"kind": [], "institution": []}; ext_html = ""; jo = ""
EXTF = H / "external_counts.csv"
if EXTF.exists():
    one = {}
    for r in csv.DictReader(open(EXTF, encoding="utf-8")):
        if r["key"] in ext: ext[r["key"]].append((r["label"], int(r["n"])))
        else: one[r["key"]] = (r["label"], r["n"])
    assert all(n >= MIN for _, n in ext["kind"] + ext["institution"]), "a small outside group is in the file"
    ext_asof = dt.date.fromisoformat(one["asof"][0])
    ext_html = (f'<h2 id="outside">Submissions naming outside institutions</h2>'
                f'<p>{one["typed"][1]} submissions name an institution outside UCLA: {one["institutions"][1]} or more different institutions in {one["countries"][1]} countries.</p>'
                f'<p class="sub">Where they work</p>' + bars(ext["kind"]) +
                '<p class="sub">Bar lengths compare counts within this chart.</p>' +
                (f'<p class="sub">Institutions with {MIN} or more submissions</p>' + bars(ext["institution"]) + '<p class="sub">Bar lengths compare counts within this chart.</p>' if ext["institution"] else "") +
                f'<p class="sub">Why the outside counts differ: they answer different questions. {outn} chose an outside relationship to UCLA. {ext_show} chose "Not at UCLA" as their department. {one["typed"][1]} typed an institution. A person can answer one and not another, so the groups overlap but are not the same. The campus map shows only submissions whose department is in a campus building.</p>'
                f'<p class="sub">Institutions come from the text each person typed on the form, grouped by hand. Not every outside signer names one, so these are minimums. Institution counts last refreshed {ext_asof:%b %-d}.</p>')
    jo = '<a href="#outside">Outside UCLA</a>'


to = re.search(r"^To: (.+)$", VERBATIM, re.M).group(1)
block = VERBATIM.split("\nWe request:\n", 1)[1].split("\nSignature\n", 1)[0].strip().split("\n")
items = [re.match(r"\d\. ([^:]+): (.+)", l) for l in block]
asks = "".join(f"<li><strong>{e(m.group(1))}.</strong> {e(m.group(2))}</li>" for m in items if m)
closing = next(l for l in block if l.startswith("We request a joint written response"))
assert sum(1 for m in items if m) == 4

# Approved quotes (scripts/quotes.txt): hand-approved, anonymized, never read from response data.
CONTACT = "datascience@ucla.edu"  # private route; the public removal form stays as the alternative
REMOVAL_URL = "https://github.com/ucla-data-science-center/petition-responses/issues/new?template=remove-comment.yml"
QUOTE_LABELS = {"UCLA faculty", "UCLA graduate student", "UCLA undergraduate student", "UCLA staff", "UCLA alum", "External partner", "Other outside supporter"}
quotes = []
for ln in (H / "quotes.txt").read_text(encoding="utf-8").splitlines():
    if ln.strip() and not ln.startswith("#"):
        lab, svc, q = [x.strip() for x in ln.split("|", 2)]
        assert lab in QUOTE_LABELS, "quote label not allowed: " + lab
        quotes.append((lab, svc, q))
quotes_html = ""
jq = ""
if quotes:
    jq = '<a href="#quotes">Comments</a>'
    bq = lambda items: "".join(f'<blockquote>{e(t)}<cite>{e(lab)} · {e(svc)}</cite></blockquote>' for lab, svc, t in items)
    more_q = (f'<details class="more"><summary>More comments ({len(quotes) - 3})</summary>{bq(quotes[3:])}</details>' if len(quotes) > 3 else "")
    quotes_html = '<h2 id="quotes">Selected comments</h2>' + bq(quotes[:3]) + more_q + \
        '<p class="sub">From an optional comment box on the form. Labeled by role and the service mentioned. Shown without names, departments or years, and lightly edited; [...] marks a cut. These are a few comments, not a summary of all signers.' + \
        (f' To have a comment removed, write to <a href="mailto:{e(CONTACT)}">{e(CONTACT)}</a> (private)' if CONTACT else ' To have a comment removed,') + \
        f' or <a href="{REMOVAL_URL}" target="_blank" rel="noopener">open a removal request</a> (public; no name needed).</p>'

MAPLINK = '<a href="map.html">Map of submissions by campus building</a>'
bg = f'<a href="{HISTORY}" target="_blank" rel="noopener">History of the Center</a> · <a href="{IMPACT}" target="_blank" rel="noopener">Service and impact</a> · {MAPLINK}'
GLOSS = {"Transparency now": "Name who is accountable for each service.",
         "A functioning center": "Reinstate the DSC as an identifiable unit with a director.",
         "Dedicated staff and resources": "Staff and fund data stewardship, repository support, consulting and instruction.",
         "Student research training": "Reinstate DataSquad as a coordinated program with staff mentorship."}
assert [m.group(1) for m in items if m] == list(GLOSS), "request titles changed: update GLOSS"
due = re.search(r"response from Hunt and Jackson by (\w+, \w+ \d+, \d{4})", closing).group(1)
deliver = re.search(r"will be delivered on (\w+, \w+ \d+, \d{4})", closing).group(1)
asks_short = ('<section class="ask" id="ask" aria-labelledby="askh"><h2 id="askh">What is requested, and by when</h2><ol>' +
              "".join(f"<li><strong>{e(k)}.</strong> {e(v)}</li>" for k, v in GLOSS.items()) +
              f'</ol><p><strong>Signer list to be delivered:</strong> {e(deliver)}. <strong>Written response requested by:</strong> {e(due)}. '
              '<a href="#requests">Full text of the request</a></p></section>')

CONTEXT = ("On August 24 the UCLA Library dissolved the Data Science Center as a unit and moved its staff into Research Services. "
           "DataSquad, its paid student research and training program, has ended as a coordinated program. "
           "The petition asks the EVCP and University Librarian to reinstate the Center and DataSquad and to name who is accountable for each service.")
CSS2 = """
.skip{position:absolute;left:-9999px}.skip:focus{left:8px;top:8px;background:var(--bg);padding:6px 10px;border:2px solid var(--link);z-index:9}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.lede{font-size:17px;margin:12px 0 0}
details.more{margin:10px 0}details.more summary{cursor:pointer;color:var(--link);font-size:15px}
.ln{fill:none;stroke:var(--bar);stroke-width:2.5;stroke-linejoin:round}.pt{fill:var(--bar)}svg line.part{stroke:var(--bar);stroke-dasharray:5 4}.pt.part{fill:var(--bg);stroke:var(--bar);stroke-width:2}
h3{font-size:15px;margin:18px 0 4px}h3 .tot{color:var(--sub);font-weight:400;margin-left:6px}
.tiles{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 6px}.tile{flex:1 1 110px;border:1px solid var(--rule);border-radius:8px;padding:8px 12px}.tile b{display:block;font-size:26px;font-weight:600;line-height:1.2;font-variant-numeric:tabular-nums}.tile span{font-size:13px;color:var(--sub)}
.ask{border:1px solid var(--rule);border-radius:8px;padding:2px 16px 10px;margin:18px 0}.ask h2{border:0;padding-top:12px;margin-top:6px}.ask ol{padding-left:20px;margin:6px 0}
@page{margin:14mm}
@media print{:root{color-scheme:light;--bg:#fff;--ink:#000;--sub:#333;--bar:#333;--rule:#bbb;--link:#000}
body{max-width:none;margin:0;padding:0;font-size:10pt}table{font-size:10pt}.jump,.cta,.share,.skip,.btn,#cpstat,footer details,#sign{display:none}
h2,h3,p:has(+table){break-after:avoid}table,tr,svg,blockquote,.tile,.ask{break-inside:avoid}thead{display:table-header-group}svg{width:100%;height:auto}
.bar{background:none;height:0;border-top:10pt solid var(--bar);box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}svg .y{text-anchor:end}
table.plain{margin-top:8px}table.plain th,table.plain td{white-space:normal;padding:3px 10px 3px 0;text-align:left}table.plain thead th{font-weight:600;border-bottom:1px solid var(--rule)}table.plain td{font-variant-numeric:tabular-nums}
@media screen and (max-width:560px){table:not(.plain),table:not(.plain) tbody,table:not(.plain) tr,table:not(.plain) th,table:not(.plain) td{display:block;width:auto}table:not(.plain) th{padding:8px 0 0}table:not(.plain) td{white-space:normal;padding-bottom:2px}.hero{font-size:44px}.btn{display:block;text-align:center}}
"""
JS = """document.querySelectorAll(".cp").forEach(function(b){b.addEventListener("click",function(){var u=b.dataset.url,s=document.getElementById("cpstat");
function ok(){b.lastChild.textContent="Copied";s.className="sr";s.textContent="Link copied to the clipboard."}
function no(){s.className="sub";s.textContent="Could not copy automatically. Select and copy this link: "+u}
try{navigator.clipboard.writeText(u).then(ok,no)}catch(x){no()}})});
(function(){var els=document.querySelectorAll(".tile b[data-n]");if(!els.length)return;
els.forEach(function(b){var s=document.createElement("span");s.className="sr";s.textContent=b.dataset.n;b.after(s);b.setAttribute("aria-hidden","true")});
function fin(){els.forEach(function(b){b.textContent=b.dataset.n})}
if(!window.IntersectionObserver||!window.requestAnimationFrame||matchMedia("(prefers-reduced-motion:reduce)").matches)return;
addEventListener("beforeprint",fin);
var io=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;io.unobserve(x.target);var b=x.target,n=+b.dataset.n,t0=null;b.textContent="0";
function f(t){if(t0===null)t0=t;var p=Math.min((t-t0)/1000,1);b.textContent=Math.round(n*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)}
requestAnimationFrame(f)})},{threshold:.6});
els.forEach(function(b){io.observe(b)})})();"""
line_svg, line_desc = line(running)
dept_note = (f'<p>This chart shows {covered} of {N} form submissions: UCLA departments or schools with {MIN} or more. '
             + (f'{ext_show} chose "Not at UCLA / External partner or supporter", which is not a department. ' if ext_show else '')
             + f'The other {rest} are in answers with fewer than {MIN} each, or have no specific department.</p>')
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Petition to reinstate the UCLA Library Data Science Center: responses</title><style>
:root{{--bg:#fcfcfb;--ink:#0b0b0b;--sub:#52514e;--bar:#2774ae;--rule:#e1e0d9;--link:#1c5cab}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--ink:#fff;--sub:#c3c2b7;--bar:#78b8e6;--rule:#2c2c2a;--link:#86b6ef}}}}
body{{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;max-width:780px;margin:28px auto;padding:0 16px}}
h1{{font-size:24px;line-height:1.25;margin:0 0 6px}} h2{{font-size:18px;margin:30px 0 8px;border-top:1px solid var(--rule);padding-top:18px}}
p{{margin:8px 0}} .sub{{color:var(--sub);font-size:14px}} a{{color:var(--link)}} li{{margin:6px 0}}
footer .share{{margin-top:6px}} .hero{{font-size:52px;font-weight:600;line-height:1.1;margin-top:8px}}
table{{width:100%;border-collapse:collapse;font-size:15px}} th{{text-align:left;font-weight:400;width:46%;padding:3px 10px 3px 0}}
td{{white-space:nowrap}} .bar{{display:inline-block;height:14px;background:var(--bar);border-radius:0 4px 4px 0;vertical-align:middle;margin-right:6px}}
td b{{font-weight:500;font-variant-numeric:tabular-nums}} tr:hover{{background:var(--rule)}}
.share{{margin:14px 0 0}} .sh{{display:inline-block;font:inherit;font-size:14px;color:var(--link);background:none;border:1px solid var(--rule);border-radius:6px;padding:4px 10px;margin:0 4px 6px 0;text-decoration:none;cursor:pointer}} .sh:hover{{background:var(--rule)}} .sh svg{{width:16px;height:16px;vertical-align:-3px;margin-right:6px}}
.jump{{display:flex;flex-wrap:wrap;gap:6px 14px;margin:16px 0 0;padding:10px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);font-size:14px}} [id]{{scroll-margin-top:12px}} a:focus-visible,button:focus-visible,summary:focus-visible{{outline:2px solid var(--link);outline-offset:2px}}
.btn{{display:inline-block;background:var(--link);color:var(--bg);font-weight:600;padding:10px 18px;border-radius:8px;text-decoration:none;margin-top:6px}} .btn:hover{{opacity:.88}} .cta{{margin:14px 0 0}}
blockquote{{margin:14px 0;padding:2px 0 2px 14px;border-left:3px solid var(--bar)}} cite{{display:block;color:var(--sub);font-size:14px;font-style:normal;margin-top:4px}}
svg{{width:100%;height:auto}} svg text{{text-anchor:middle;font-size:13px}} .v{{fill:var(--ink)}} .d{{fill:var(--sub)}} svg line{{stroke:var(--rule)}}
{CSS2}</style></head><body>
<a class="skip" href="#main">Skip to the results</a>
<h1>Petition to reinstate the UCLA Library Data Science Center</h1>
<p class="sub">To: {e(to)}</p>
<p class="lede">{e(CONTEXT)}</p>
<p class="cta"><a class="btn" href="{PETITION}" target="_blank" rel="noopener">Read and sign the petition</a></p>
<nav class="jump" aria-label="On this page"><a href="#count">Overview</a><a href="#ask">The request</a><a href="#roles">By relationship</a><a href="#departments">Departments</a>{jo}{jq}<a href="#running">Running total</a><a href="#sign">Sign</a></nav>
<main id="main">
{vc_html}<div class="hero" id="count">{N}</div><p>form submissions as of {asof} Pacific, including later and unreviewed ones</p>
<div class="tiles">{tiles}</div>
<p class="sub">These groups account for {tile_sum} of {N} submissions; {N - tile_sum} gave other answers. Submissions are as received and have not been checked for duplicates or test entries, so this is not a count of unique people.</p>
{asks_short}
<h2 id="roles">Submissions by relationship to UCLA or the Center</h2>{rel_html}<p class="sub">Bar lengths compare counts across all groups in this chart.</p>
<h2 id="departments">Departments and schools with {MIN} or more submissions</h2>
{dept_note}
{bars(units)}
<p class="sub">Bar lengths compare counts within this chart. As selected on the form, with different names for the same department or school combined.</p>
{ext_html}
{quotes_html}
<h2 id="running">Running total</h2>{line_svg}<p class="sub">Total form submissions at the end of each day. Dashed segment and open circle: {running[-1][0]:%b %-d}, through {asof.split(", ")[-1]} Pacific, a partial day.</p>{daily_table(running)}
<h2 id="requests">Full text of the request</h2><ol>{asks}</ol><p>{e(closing)}</p>
<h2 id="about">About this page</h2>
<p class="sub" id="changes"><strong>Changes to this petition.</strong> December 9, 2026: signatures are delivered in two parts, December 17, 2026 (signatures through December 16) and early March 2027, with the supplement copied to COLASC. Earlier: on December 6 the text added COLASC as a recipient of the signer list, and on December 4 the response date moved from December 18, 2026 to January 22, 2027, after the winter campus closure. Comments in the optional box may appear on this page, without names. Totals and the map update every hour. Institution counts are refreshed by hand, about once a day. Earlier texts: <a href="scripts/petition_text_v1_2026-12-03.txt">as signed through December 3</a>, <a href="scripts/petition_text_v2_2026-12-04.txt">December 4 to 6</a>, <a href="scripts/petition_text_v3_2026-12-06.txt">December 6 to 9</a>.</p>
<p class="sub">Prepared by the petition's organizers. It is not an official UCLA or UCLA Library page. This is a self-selected petition, not a survey of UCLA opinion. It shows totals and a few approved comments. Signatures are personal; affiliations do not imply institutional endorsement.</p>
</main>
<footer><h2 id="sign">Sign and share</h2>
<p class="cta"><a class="btn" href="{PETITION}" target="_blank" rel="noopener">Read and sign the petition</a></p>
<p class="share"><span class="sub">Share it:</span> {sharebar_primary}</p>
<details class="more"><summary>More ways to share</summary><p class="share">{sharebar_more}</p></details>
<p id="cpstat" class="sr" role="status" aria-live="polite"></p>
<h2>Background</h2><p>{bg}</p></footer>
<script>{JS}</script>
</body></html>"""

# Guard: counts only; quotes come from the approved file. Nothing under MIN, no email address, sums agree.
assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", page.replace(CONTACT, "")), "an email address other than the organizers' contact is in the page"
assert all(n >= MIN for _, n in roles + units), "a small group is in the page"
assert sum(n for _, n in roles) == N == covered + ext_show + rest == running[-1][1], "totals disagree"
if os.environ.get("EXPAND_DETAILS") == "1":   # print/PDF snapshots: closed toggles would print empty
    page = page.replace('<details class="more">', '<details class="more" open>')
# First use of each acronym on the page is spelled out in the text (WCAG 3.1.4).
ABBR = {"DSC": "Data Science Center",
        "EVCP": "Executive Vice Chancellor and Provost",
        "COLASC": "Academic Senate Committee on Library and Scholarly Communication",
        "ICPSR": "Inter-university Consortium for Political and Social Research"}
def add_abbr(doc):
    """First use of each acronym on the page is spelled out in the text: 'Full name (ACR)'.
    Skipped when the full name already appears earlier in the page text."""
    import html as _h
    out, seen_text, done = [], "", set()
    pat = re.compile(r"\b(?:" + "|".join(ABBR) + r")\b")
    for part in re.split(r"(<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<title.*?</title>|<[^>]+>)", doc, flags=re.S):
        if part.startswith("<"):
            out.append(part); continue
        def sub(m):
            k = m.group(0)
            if k in done: return k
            done.add(k)
            if _h.unescape(ABBR[k]).lower() in _h.unescape(seen_text + part[:m.start()]).lower(): return k
            return f"{ABBR[k]} ({k})"
        new_part = pat.sub(sub, part)
        seen_text += part
        out.append(new_part)
    return "".join(out)
page = add_abbr(page)
OUTP.write_text(page)
print("rows", N, "| as of", asof, "| roles", len(roles), "| departments", len(units), "covering", covered)
