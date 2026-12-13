#!/usr/bin/env python3
"""Build map.html: submission counts by campus building. Counts only.
Reads the published CSV of the public_map tab (URL or local path). Rule: a building circle shows only if it
holds MIN or more signatures; smaller buildings roll into a zone circle. No names, no emails."""
import csv, io, json, html, pathlib, re, sys, urllib.request, datetime as dt
H = pathlib.Path(__file__).resolve().parent
SRC = sys.argv[1] if len(sys.argv) > 1 else "https://docs.google.com/spreadsheets/d/e/2PACX-1vQBuWSTHsvk3PeY3zCp7Y_KKMBRY-OC2bWhlS_jnrRk7PW5K9rw4EVaYCUOLkfFNX04mqrSDezJ2ZLj/pub?gid=1632362181&single=true&output=csv"
OUTP = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else H.parent / "map.html"
MIN = 5
raw = (urllib.request.urlopen(SRC, timeout=60).read().decode("utf-8") if SRC.startswith("http") else open(SRC, encoding="utf-8").read())
G = list(csv.reader(io.StringIO(raw)))
val = {r[0].strip(): r[1].strip() for r in G if len(r) > 1 and r[0].strip()}
N = int(val["total_rows"]); last = dt.datetime.strptime(val["last_timestamp"], "%Y-%m-%d %H:%M:%S")
BLD = json.loads((H / "campus_buildings.json").read_text())
LOOK = list(csv.DictReader(open(H / "department_buildings.csv", encoding="utf-8")))
e = lambda s: html.escape(s, quote=True)
by_b, by_z = {}, {}
for r in LOOK:
    n = int(val.get(r["department"], "0") or 0)
    if n: by_b.setdefault((r["building"], r["zone"]), []).append((r["department"], n))
mapped = sum(n for v in by_b.values() for _, n in v)
other = int(val["other_ucla_units"]); outside = int(val["not_at_ucla"])
unmapped = N - mapped - other - outside
assert unmapped >= 0, "counts disagree"
pts = []  # (lat, lon, count, title, [(dept, n)])
zone_roll = {}
for (b, z), deps in by_b.items():
    t = sum(n for _, n in deps)
    if t >= MIN: pts.append((BLD[b][0], BLD[b][1], t, b, sorted(deps, key=lambda x: (-x[1], x[0]))))
    else: zone_roll.setdefault(z, []).extend((f"{d} ({b})", n) for d, n in deps)
zc = {}
for r in LOOK:
    zc.setdefault(r["zone"], []).append(BLD[r["building"]])
for z, deps in zone_roll.items():
    t = sum(n for _, n in deps)
    if t >= MIN:
        la = sum(c[0] for c in zc[z]) / len(zc[z]); lo = sum(c[1] for c in zc[z]) / len(zc[z])
        pts.append((la, lo, t, f"Smaller buildings, {z}", sorted(deps, key=lambda x: (-x[1], x[0]))))
    else:
        unmapped += t  # too few to show anywhere
shown = sum(p[2] for p in pts)
data = [{"lat": p[0], "lon": p[1], "n": p[2], "title": p[3], "deps": [{"d": d, "n": n} for d, n in p[4]]} for p in pts]
asof = last.strftime("%b %-d, %Y")
pts.sort(key=lambda p: (-p[2], p[3]))
RK = 4.0   # circle radius = RK * sqrt(n), so circle AREA is proportional to the count
big = max(p[2] for p in pts) if pts else MIN
legend_vals = sorted({MIN, max(MIN, round(big / 2)), big})
legend = "".join(f'<span class="lg"><svg width="{2*RK*n**.5+4:.0f}" height="{2*RK*n**.5+4:.0f}" aria-hidden="true"><circle cx="{RK*n**.5+2:.1f}" cy="{RK*n**.5+2:.1f}" r="{RK*n**.5:.1f}" fill="#2a78d6" fill-opacity=".55" stroke="#1c5cab" stroke-width="2"/></svg> {n}</span>' for n in legend_vals)
rows = "".join(f'<tr><th scope="row">{e(p[3])}</th><td>{p[2]}</td><td>{"; ".join(e(d) + " " + str(n) for d, n in p[4])}</td><td><button type="button" class="go" data-i="{i}">Show on map</button></td></tr>' for i, p in enumerate(pts))
bl_table = (f'<h2>Buildings and counts</h2><table><caption class="sub">Same data as the map, one row per building. Each building has {MIN} or more submissions.</caption>'
            '<thead><tr><th scope="col">Building</th><th scope="col">Submissions</th><th scope="col">Departments</th><th scope="col"><span class="sr">Map</span></th></tr></thead><tbody>' + rows + '</tbody></table>')
CSS = """:root{--bg:#fcfcfb;--ink:#0b0b0b;--sub:#52514e;--link:#1c5cab;--rule:#e1e0d9}@media (prefers-color-scheme:dark){:root{--bg:#1a1a19;--ink:#fff;--sub:#c3c2b7;--link:#86b6ef;--rule:#2c2c2a}}
body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px}
h1{font-size:22px;line-height:1.25;margin:0 0 6px}h2{font-size:18px;margin:26px 0 8px}.sub{color:var(--sub);font-size:14px}a{color:var(--link)}#map{height:560px;border-radius:6px;margin:12px 0}
.t b{display:block}.t span{display:block;font-size:13px}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-9999px}.skip:focus{left:8px;top:8px;background:var(--bg);padding:6px 10px;border:2px solid var(--link);z-index:9999}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;font-size:14px;color:var(--sub);margin:4px 0}.lg svg{vertical-align:middle}
table{width:100%;border-collapse:collapse;font-size:15px}th,td{text-align:left;padding:5px 10px 5px 0;vertical-align:top;border-bottom:1px solid var(--rule)}thead th{font-weight:600}th[scope=row]{font-weight:400}
td:nth-child(2){font-variant-numeric:tabular-nums}.go{white-space:nowrap;font:inherit;font-size:14px;color:var(--link);background:none;border:1px solid var(--rule);border-radius:6px;padding:3px 10px;cursor:pointer}
.leaflet-control .go{background:#fff;color:#0b0b0b;border:2px solid #767676;padding:5px 10px}
abbr[data-tip]{cursor:help;text-decoration:underline dotted;text-underline-offset:3px;position:relative}
abbr[data-tip]:hover::after,abbr[data-tip]:focus::after{content:attr(data-tip);position:absolute;left:0;top:100%;margin-top:4px;z-index:50;width:max-content;max-width:16rem;padding:.35rem .55rem;background:#1b1b1b;color:#fff;font:400 .85rem/1.3 system-ui,sans-serif;border-radius:4px;text-decoration:none;white-space:normal;box-shadow:0 2px 8px rgba(0,0,0,.25)}
a:focus-visible,button:focus-visible,path:focus-visible,path:focus{outline:2px solid var(--link);outline-offset:2px}
@media (max-width:640px){table,tbody,tr,th,td{display:block}thead{position:absolute;left:-9999px}td{border:0;padding:0 0 2px}th[scope=row]{border:0;padding-top:10px;font-weight:600}}"""
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Petition responses on the UCLA campus map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>{CSS}</style></head><body>
<a class="skip" href="#list">Skip to the list of buildings</a>
<h1>Petition responses on the UCLA campus</h1>
<p class="sub">Form submissions by building of the signer's department, through {e(asof)}. A building appears when it holds {MIN} or more submissions. This is a map of departments, not of people. The <a href="index.html">totals page</a> updates every 30 minutes and this map hourly, so the map can briefly show a lower total.</p>
<main>
<p class="sub">Select a circle to see its departments, or use the list below the map.</p>
<div id="map" role="region" aria-label="Map of the UCLA campus with one circle per building"></div>
<div class="key" aria-hidden="true"><span>Circle area is proportional to submissions:</span>{legend}</div>
<noscript><p class="sub">The map needs JavaScript. The list below has the same counts.</p></noscript>
<p>{shown} of {N} submissions are on the map. {unmapped + other} are from other UCLA units or departments not shown here, and {outside} are from outside UCLA.</p>
<div id="list">{bl_table}</div>
</main>
<p class="sub">Prepared by the petition's organizers. It is not an official UCLA or UCLA Library page. Submissions are as received and not yet checked for duplicates. Map © OpenStreetMap contributors.</p>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>var D={json.dumps(data)},RK={RK},HOME=[34.0705,-118.4421],ZOOM=16;
var m=L.map("map",{{scrollWheelZoom:false}}).setView(HOME,ZOOM);
L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",{{maxZoom:19,attribution:"© OpenStreetMap contributors"}}).addTo(m);
function esc(s){{var d=document.createElement("div");d.textContent=s;return d.innerHTML}}
var R=L.control({{position:"topleft"}});R.onAdd=function(){{var b=L.DomUtil.create("button","go");b.type="button";b.textContent="Reset view";b.onclick=function(){{m.closePopup();m.setView(HOME,ZOOM)}};L.DomEvent.disableClickPropagation(b);return b}};R.addTo(m);
var MK=D.map(function(p){{var c=L.circleMarker([p.lat,p.lon],{{radius:RK*Math.sqrt(p.n),color:"#1c5cab",weight:2,fillColor:"#2a78d6",fillOpacity:.55}}).addTo(m);
var h='<div class="t"><b>'+esc(p.title)+": "+p.n+" submissions</b>"+p.deps.map(function(x){{return"<span>"+esc(x.d)+": "+x.n+"</span>"}}).join("")+"</div>";
c.bindTooltip(esc(p.title)+": "+p.n);c.bindPopup(h);
c.on("popupopen",function(){{c.closeTooltip()}});c.on("mouseover",function(){{if(c.isPopupOpen())c.closeTooltip()}});
var el=c.getElement();if(el){{el.setAttribute("tabindex","0");el.setAttribute("role","button");el.setAttribute("aria-label",p.title+": "+p.n+" submissions. Press Enter for departments.");el.addEventListener("keydown",function(ev){{if(ev.key==="Enter"||ev.key===" "){{ev.preventDefault();c.openPopup()}}}})}}
return c}});
document.querySelectorAll(".go[data-i]").forEach(function(b){{b.addEventListener("click",function(){{var c=MK[+b.dataset.i];m.setView(c.getLatLng(),Math.max(m.getZoom(),16));c.openPopup();document.getElementById("map").scrollIntoView({{block:"center"}})}})}});</script>
</body></html>"""
assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", page.replace("leaflet@1.9.4", "leaflet")), "an email address is in the page"
assert all(p[2] >= MIN for p in pts), "a small building is shown"
assert shown + unmapped + other + outside == N, "totals disagree"
# Expand acronyms everywhere in the page's HTML text (markup only; the map popups use plain text).
ABBR = {"SEIS": "UCLA School of Education &amp; Information Studies",
        "YRL": "Young Research Library"}
def add_abbr(doc):
    out = []
    for part in re.split(r"(<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<title.*?</title>|<[^>]+>)", doc, flags=re.S):
        out.append(part if part.startswith("<") else re.sub(r"\b(?:" + "|".join(ABBR) + r")\b", lambda m: f'<abbr tabindex="0" data-tip="{ABBR[m.group(0)]}" aria-label="{m.group(0)}, {ABBR[m.group(0)]}">{m.group(0)}</abbr>', part))
    return "".join(out)
page = add_abbr(page)
OUTP.write_text(page)
print("rows", N, "| on map", shown, "| circles", len(pts), "| other/unmapped", unmapped + other, "| outside", outside)
