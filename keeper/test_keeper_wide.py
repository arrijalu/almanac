import json, unittest
from keeper_wide import parse_wsv, parse_metar

class TestParse(unittest.TestCase):
    def test_wsv(self):
        raw = json.dumps([{"timestamp": "2026-12-16T03:15:00+01:00", "value": 200.4}]).encode()
        obs, val = parse_wsv(raw, "KAUB")
        self.assertEqual(val, 200)
        self.assertEqual(obs, 1797387300)
    def test_wsv_empty_fails_closed(self):
        with self.assertRaises(ValueError):
            parse_wsv(b"[]", "KAUB")
    def test_metar(self):
        raw = json.dumps([{"icaoId": "EPWA", "obsTime": 1797400200, "temp": -3}]).encode()
        self.assertEqual(parse_metar(raw, "EPWA"), (1797400200, -30))
    def test_metar_missing_fails_closed(self):
        with self.assertRaises(ValueError):
            parse_metar(b"[]", "EPWA")

if __name__ == "__main__":
    unittest.main()
