#!/usr/bin/env python3
"""Almanac wide keeper: fetch real readings for many series, fail-closed
per series. Dry-run JSON only; signing/execution is a separate executor.
Sources: WSV Pegelonline (river levels, cm) + aviationweather METAR
(temperature, deci-C). Digest = sha256 of the raw source bytes used.
"""
import hashlib, json, sys, urllib.request
from datetime import datetime, timezone

WSV = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"
METAR = "https://aviationweather.gov/api/data/metar?ids={ids}&format=json"
RIVERS = [("rhine-kaub", "KAUB"), ("rhine-mainz", "MAINZ"),
          ("rhine-koeln", "KÖLN"), ("rhine-bonn", "BONN")]
AIRPORTS = [("temp-warsaw", "EPWA"), ("temp-berlin", "EDDB"),
            ("temp-munich", "EDDM")]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "almanac-keeper/1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def parse_wsv(raw, station):
    rows = json.loads(raw)
    if not rows:
        raise ValueError("empty measurements")
    last = rows[-1]
    obs = int(datetime.fromisoformat(last["timestamp"]).timestamp())
    return obs, int(round(float(last["value"])))

def parse_metar(raw, icao):
    rows = json.loads(raw)
    for row in rows:
        if row.get("icaoId") == icao and row.get("temp") is not None:
            return int(row["obsTime"]), int(round(float(row["temp"]) * 10))
    raise ValueError("no temp for " + icao)

def fetch_all():
    out = []
    stations = {s["shortname"]: s["uuid"] for s in json.loads(get(WSV + "/stations.json?waters=RHEIN"))}
    for series, name in RIVERS:
        try:
            url = f"{WSV}/stations/{stations[name]}/W/measurements.json?start=P1D"
            raw = get(url)
            obs, val = parse_wsv(raw, name)
            out.append({"series": series, "obs": obs, "value": val, "unit": "cm",
                        "sourceRef": f"wsv/{name.lower()}/W/{obs}",
                        "sha256": hashlib.sha256(raw).hexdigest()})
        except Exception as e:
            out.append({"series": series, "error": str(e)})
    try:
        raw = get(METAR.format(ids=",".join(i for _, i in AIRPORTS)))
        for series, icao in AIRPORTS:
            try:
                obs, val = parse_metar(raw, icao)
                out.append({"series": series, "obs": obs, "value": val, "unit": "deciC",
                            "sourceRef": f"metar/{icao.lower()}/{obs}",
                            "sha256": hashlib.sha256(raw).hexdigest()})
            except Exception as e:
                out.append({"series": series, "error": str(e)})
    except Exception as e:
        for series, _ in AIRPORTS:
            out.append({"series": series, "error": str(e)})
    return out

if __name__ == "__main__":
    rows = fetch_all()
    print(json.dumps({"fetched_at": datetime.now(timezone.utc).isoformat(),
                      "readings": rows}, indent=1, ensure_ascii=False))
    sys.exit(0 if any("value" in r for r in rows) else 1)
