# Almanac mainnet deploy evidence — 16 Dec 2026
Deployed with gnokey; preview ~5.56 GNOT from 31.70.
Balance before: 31700000ugnot verified rpc.gno.land. Tests: `gno test ./r/...` ok both before deploy.
Simulate-only before each addpkg (almanac gas used 25169809, riverwatch 22756880, fee ~0.026/0.024 GNOT).

- Almanac addpkg mainnet gnoland-1: gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac height 2319050 tx x0fqJsRWdzEWTB0P8X0EHCg72fCLFy/yY+vt65zfRsc=
- Riverwatch addpkg mainnet: gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/riverwatch height 2319052 tx JAoqnTDadb8grv8qWnkufCTIRU3c2xCkxycVA1RySl0=
- Balance after both addpkg: 31500000ugnot (0.20 GNOT spent; storage deposit presumably charged at GPAS enable).
- GPAS mainnet (https://gpas.gno.land): almanac passed, enabling at 2026-12-16T06:12:01Z (13:12 WIB); riverwatch in review queue (imports almanac, expected to pass after almanac enables, then +~1h enable delay).
- Until enabled: qrender/qfile "package not found/not available", gnoweb 404, call Open failed internal error (no tx, no watch opened). This is the inert/GPAS gate, not a deploy failure.
