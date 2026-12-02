#!/usr/bin/env python3
"""Build map.html: signature counts by campus building. Counts only.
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
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Petition responses on the UCLA campus map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>:root{{--bg:#fcfcfb;--ink:#0b0b0b;--sub:#52514e;--link:#1c5cab}}@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--ink:#fff;--sub:#c3c2b7;--link:#86b6ef}}}}
body{{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px}}
h1{{font-size:22px;line-height:1.25;margin:0 0 6px}}.sub{{color:var(--sub);font-size:14px}}a{{color:var(--link)}}#map{{height:560px;border-radius:6px;margin:12px 0}}
.t b{{display:block}}.t span{{display:block;font-size:13px}}</style></head><body>
<h1>Petition responses on the UCLA campus</h1>
<p class="sub">Signature rows by building of the signer's department, through {e(asof)}. A building appears when it holds {MIN} or more rows. This is a map of departments, not of people. <a href="index.html">Back to totals</a></p>
<div id="map"></div>
<p>{shown} of {N} rows are on the map. {unmapped + other} are from other UCLA units or departments not shown here, and {outside} are from outside UCLA.</p>
<p class="sub">Prepared by the petition's organizers. It is not an official UCLA or UCLA Library page. Rows are as submitted and not yet checked for duplicates. Map © OpenStreetMap contributors.</p>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>var D={json.dumps(data)};var m=L.map("map",{{scrollWheelZoom:false}}).setView([34.0705,-118.4421],16);
L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",{{maxZoom:19,attribution:"© OpenStreetMap contributors"}}).addTo(m);
function esc(s){{var d=document.createElement("div");d.textContent=s;return d.innerHTML}}
D.forEach(function(p){{var c=L.circleMarker([p.lat,p.lon],{{radius:6+Math.sqrt(p.n)*3.2,color:"#1c5cab",weight:2,fillColor:"#2a78d6",fillOpacity:.55}}).addTo(m);
var h='<div class="t"><b>'+esc(p.title)+": "+p.n+" rows</b>"+p.deps.map(function(x){{return"<span>"+esc(x.d)+": "+x.n+"</span>"}}).join("")+"</div>";c.bindTooltip(h,{{sticky:true}});c.bindPopup(h)}});</script>
</body></html>"""
assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", page.replace("leaflet@1.9.4", "leaflet")), "an email address is in the page"
assert all(p[2] >= MIN for p in pts), "a small building is shown"
assert shown + unmapped + other + outside == N, "totals disagree"
OUTP.write_text(page)
print("rows", N, "| on map", shown, "| circles", len(pts), "| other/unmapped", unmapped + other, "| outside", outside)
