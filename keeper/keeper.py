"""WSV Kaub W observation keeper. Preview only; no signer or broadcast path."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

UUID = '1d26e504-7f9e-480a-b52c-5932be6549ab'
BASE = 'https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations/' + UUID
URLS = {'station': BASE + '.json?includeTimeseries=true',
        'measurements': BASE + '/W/measurements.json?start=P1D'}


def instant(s):
    if not isinstance(s, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)', s) or s.endswith('-00:00'):
        raise ValueError('expected whole-second timestamp with explicit known offset')
    return int(datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp())


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON field')
    return obj


def decode(body):
    def invalid(s):
        raise ValueError('invalid number: ' + s)
    return json.loads(body.decode('utf-8'), parse_float=Decimal, parse_constant=invalid, object_pairs_hook=unique)


def digest(body):
    return hashlib.sha256(body).hexdigest()


def proposal(station, measurements, target):
    t = instant(target)
    s = decode(station)
    if (s['uuid'], s['shortname'], s['water']['shortname']) != (UUID, 'KAUB', 'RHEIN') or [i['unit'] for i in s['timeseries'] if i['shortname'] == 'W'] != ['cm']:
        raise ValueError('wrong station, series or unit')
    rows = decode(measurements)
    if not isinstance(rows, list):
        raise ValueError('expected measurements array')
    matches = [r['value'] for r in rows if instant(r['timestamp']) == t]
    if len(matches) != 1:
        raise ValueError('exact sample absent or ambiguous')
    cm = matches[0]
    if type(cm) not in (int, Decimal) or not 0 <= cm <= 2000 or int(cm) != cm or t <= 0:
        raise ValueError('invalid Post arguments')
    return f'gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac.Post({t}, {int(cm)}, "{digest(measurements)}")'


def capture(folder):
    folder.mkdir(parents=True, exist_ok=False)
    records = {}
    for key, url in URLS.items():
        with urlopen(url, timeout=25) as response:
            if response.status != 200 or response.geturl() != url:
                raise ValueError('unexpected status or redirect for ' + key)
            body = response.read(4_000_001)
            if len(body) > 4_000_000:
                raise ValueError('oversized response')
            (folder / (key + '.json')).write_bytes(body)
            records[key] = dict(url=url, status=response.status, headers=list(response.headers.items()), fetched_utc=datetime.now(timezone.utc).isoformat(), sha256=digest(body))
    (folder / 'capture.json').write_text(json.dumps(records, indent=2) + '\n')


def replay(folder, target):
    records = decode((folder / 'capture.json').read_bytes())
    bodies = {}
    for key, url in URLS.items():
        r = records[key]
        b = (folder / (key + '.json')).read_bytes()
        if (r['url'], r['status'], r['sha256']) != (url, 200, digest(b)):
            raise ValueError('capture mismatch: ' + key)
        bodies[key] = b
    return proposal(**bodies, target=target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true', required=True)
    parser.add_argument('--at', required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--capture', type=Path, help='new directory for live last-day responses')
    source.add_argument('--replay', type=Path, help='verify and replay saved capture')
    args = parser.parse_args()
    try:
        instant(args.at)
        if args.capture:
            capture(args.capture)
        print('DRY RUN:', replay(args.capture or args.replay, args.at))
    except (ValueError, OSError, KeyError, TypeError, OverflowError) as exc:
        sys.exit('keeper refused: ' + str(exc))


if __name__ == '__main__':
    main()
