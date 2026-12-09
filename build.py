"""Flight delay stats. Data: BTS Reporting Carrier On-Time Performance (public domain), ~2 month lag.
BTS_MONTHS="2025-08,2025-09" or default = 3 months ending 3 months ago."""
import csv, io, os, urllib.request, zipfile
from collections import defaultdict
from datetime import date
from common import *

MIN_FLIGHTS = int(os.getenv("MIN_FLIGHTS", "100"))
URL = "https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{y}_{m}.zip"
CARRIERS = {"AA": "American", "DL": "Delta", "UA": "United", "WN": "Southwest", "B6": "JetBlue", "AS": "Alaska", "NK": "Spirit",
            "F9": "Frontier", "G4": "Allegiant", "HA": "Hawaiian", "OO": "SkyWest", "YX": "Republic", "MQ": "Envoy", "9E": "Endeavor", "OH": "PSA", "YV": "Mesa", "QX": "Horizon", "C5": "CommuteAir"}

def months():
    env = os.getenv("BTS_MONTHS")
    if env: return [tuple(m.split("-")) for m in env.split(",")]
    t = date.today(); idx = t.year * 12 + t.month - 1 - 3
    return [(str((idx - k) // 12), f"{(idx - k) % 12 + 1}") for k in range(3)]

def read_month(y, m):
    path = os.getenv("BTS_LOCAL_DIR")
    try:
        if path: z = zipfile.ZipFile(f"{path}/{y}_{m}.zip")
        else: z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL.format(y=y, m=m), timeout=600).read()))
    except Exception as e:
        print("skip", y, m, e); return
    with z:
        yield from csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8-sig"))

def aggregate(rows):
    agg, city = defaultdict(lambda: [0, 0, 0, 0.0, 0]), {}
    for r in rows:
        o, d, c = r["Origin"], r["Dest"], r["Reporting_Airline"]
        city[o], city[d] = r.get("OriginCityName", o), r.get("DestCityName", d)
        a = agg[(o, d, c)]; a[0] += 1
        if r["Cancelled"] in ("1", "1.00"): a[2] += 1; continue
        if r["ArrDel15"] not in ("", None): a[4] += 1; a[1] += int(float(r["ArrDel15"])); a[3] += float(r["ArrDelayMinutes"] or 0)
    return agg, city

def build(agg, city, label):
    site = Site(f"Data: U.S. DOT Bureau of Transportation Statistics, public domain. {label}. A delay means arriving 15+ minutes late. Not affiliated with BTS.")
    routes, air = defaultdict(list), defaultdict(list)
    for (o, d, c), (n, dl, cx, mins, arr) in agg.items():
        if n < MIN_FLIGHTS or not arr: continue
        row = (c, n, 100 * dl / arr, 100 * cx / n, mins / arr)
        routes[(o, d)].append(row); air[o].append((d, row))
    for (o, d), rows in routes.items():
        tot = sum(r[1] for r in rows); late = sum(r[1] * r[2] for r in rows) / tot
        rows.sort(key=lambda r: r[2])
        site.page(f"/route/{o.lower()}-{d.lower()}/", f"{o} to {d} Flight Delays: {city[o]} to {city[d]}",
                  f"{late:.0f}% of flights from {city[o]} to {city[d]} arrive 15+ minutes late. Delay and cancellation rates by airline ({label}).",
                  f"<h1>{escape(city[o])} ({o}) to {escape(city[d])} ({d})</h1><div class=stats><div><b>{late:.0f}%</b><span>arrive 15+ min late</span></div><div><b>{tot:,}</b><span>flights analyzed</span></div></div>" +
                  table(["Airline", "Flights", "Late", "Cancelled", "Avg delay (min)"], [(CARRIERS.get(c, c), f"{n:,}", f"{l:.0f}%", f"{x:.1f}%", f"{m:.0f}") for c, n, l, x, m in rows]))
    for o, lst in air.items():
        best = {}
        for d, r in lst: best[d] = best.get(d, 0) + r[1]
        site.page(f"/airport/{o.lower()}/", f"{o} Departures: Delay Statistics by Destination", f"On-time stats for flights departing {city[o]} ({o}).",
                  f"<h1>Departures from {escape(city[o])} ({o})</h1><ul class=grid>" +
                  "".join(f'<li><a href="/route/{o.lower()}-{d.lower()}/">{o} to {d}</a></li>' for d in sorted(best, key=lambda k: -best[k])) + "</ul>")
    site.page("/", f"{SITE_NAME}: Flight Delay Statistics", "Delay and cancellation rates for US flight routes by airline.",
              "<h1>Flight delay statistics</h1><p class=lede>Pick a departure airport.</p><ul class=grid>" +
              "".join(f'<li><a href="/airport/{o.lower()}/">{o}</a> {escape(city[o])}</li>' for o in sorted(air)) + "</ul>")
    site.finish()

if __name__ == "__main__":
    ms = months()
    def all_rows():
        for y, m in ms: yield from read_month(y, m)
    agg, city = aggregate(all_rows()); build(agg, city, "Data for " + ", ".join(f"{y}-{int(m):02d}" for y, m in ms))
