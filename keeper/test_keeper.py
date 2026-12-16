import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import keeper as k

HERE = Path(__file__).resolve().parent
CAP = HERE.parent / 'evidence/keeper-live'
AT = '2026-12-15T02:00:00Z'
EXPECTED = 'gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac.Post(1797300000, 216, "e3267c425566c6b422f0135a84f818be054c0999ea5dca6fc3ae09e75b820115")'


class Gate(unittest.TestCase):
    def test_saved_bytes_and_offset(self):
        self.assertEqual(k.replay(CAP, '2026-12-15T03:00:00+01:00'), EXPECTED)

    def test_cli_gate(self):
        for at, ok in [(AT, True), ('2026-12-15T02:01:00Z', False), (AT[:-1], False)]:
            r = subprocess.run([sys.executable, HERE/'keeper.py', '--once', '--replay', CAP, '--at', at], capture_output=True, text=True)
            self.assertEqual(r.returncode == 0, ok)
            self.assertEqual(r.stdout, 'DRY RUN: '+EXPECTED+'\n' if ok else '')

    def test_metadata(self):
        for change in ['unit', 'uuid', 'shortname', 'water']:
            s = json.loads((CAP/'station.json').read_bytes())
            if change == 'unit':
                next(i for i in s['timeseries'] if i['shortname']=='W')['unit']='m'
            elif change == 'water':
                s['water']['shortname'] = 'OTHER'
            else:
                s[change] = 'OTHER'
            with self.subTest(change=change), self.assertRaises(ValueError):
                k.proposal(json.dumps(s).encode(), (CAP/'measurements.json').read_bytes(), AT)

    def test_bad_sample(self):
        row = {'timestamp': AT, 'value': 216}
        for body in [b'[', json.dumps([row, row]).encode(), *[json.dumps([dict(row, **v)]).encode() for v in [{'timestamp': AT[:-1]}, {'value': 1.1}, {'value': True}, {'value': -1}, {'value': '216'}]]]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                k.proposal((CAP/'station.json').read_bytes(), body, AT)

    def test_changed_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/'copy'
            shutil.copytree(CAP, dest)
            with (dest/'measurements.json').open('ab') as f:
                f.write(b' ')
            with self.assertRaisesRegex(ValueError, 'capture mismatch'):
                k.replay(dest, AT)

    def test_http_failure(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(k, 'urlopen', side_effect=HTTPError(k.BASE, 503, 'offline', {}, None)):
            dest = Path(tmp)/'capture'
            with self.assertRaises(HTTPError):
                k.capture(dest)
            self.assertFalse((dest/'capture.json').exists())
