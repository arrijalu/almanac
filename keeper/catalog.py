#!/usr/bin/env python3
"""Generate the Almanac series catalog from live public APIs.
Each WSV station and each METAR airport is one registrable series —
the Delphi-scale coverage proof (100+ markets need 100+ series).
Catalog = ready-to-register, NOT claimed on-chain; seed is a subset.
"""
import json, re, urllib.request
WSV = "https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json"
AIRPORTS = ["EPWA","EDDB","EDDM","EDDF","EGLL","LFPG","LEMD","LIRF","EHAM","LSZH","LOWW","EPKK"]

def slug(s):
    s = s.lower().replace("ö","oe").replace("ü","ue").replace("ä","ae").replace("ß","ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def main():
    req = urllib.request.Request(WSV, headers={"User-Agent": "almanac-catalog/1"})
    stations = json.loads(urllib.request.urlopen(req, timeout=60).read())
    series = []
    for st in stations:
        series.append({"series": "level-" + slug(st["water"]["shortname"]) + "-" + slug(st["shortname"]),
                       "title": f"{st['water']['longname'].title()} level at {st['longname'].title()}",
                       "source": "WSV Pegelonline", "unit": "cm", "periodSec": 900})
    for icao in AIRPORTS:
        series.append({"series": "temp-" + icao.lower(), "title": f"Temperature {icao}",
                       "source": "aviationweather METAR", "unit": "deciC", "periodSec": 1800})
    # dedupe slugs
    seen, uniq = set(), []
    for s in series:
        if s["series"] not in seen:
            seen.add(s["series"]); uniq.append(s)
    print(json.dumps({"total_series_ready": len(uniq),
                      "wsv_stations": len(stations), "metar_airports": len(AIRPORTS),
                      "first_120": uniq[:120]}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
