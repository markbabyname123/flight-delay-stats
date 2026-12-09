# Flight Delay Stats

Live: https://flight-delay-stats-bku.pages.dev

Owned by Daniel Vahab. Free, no registration, no paid APIs.

How it updates: `.github/workflows/refresh.yml` rebuilds the site from free public data on a schedule and publishes it as the release asset `current/site.zip`. `markbabyname123/civic-sites` > `.github/workflows/daily-data-sites-deploy.yml` (which holds the Cloudflare token) deploys that snapshot to the Cloudflare Pages project `flight-delay-stats` every day. No secrets live in this repo.

## Generator notes

# Flight delay stats (BTS On-Time Performance)
Run: `python build.py`. Downloads 3 monthly zips (~25-40 MB each) ending 3 months ago; override with BTS_MONTHS=2025-08,2025-09.
BTS_LOCAL_DIR=folder uses files named YYYY_M.zip (e.g. 2025_8.zip). MIN_FLIGHTS (default 100) filters thin route/airline combos.
Untested vs real files: if a month 404s, the script skips it; the URL pattern is the BTS PREZIP convention, confirm at transtats.bts.gov.
Column names used: Reporting_Airline, Origin, Dest, OriginCityName, DestCityName, Cancelled, ArrDel15, ArrDelayMinutes.

