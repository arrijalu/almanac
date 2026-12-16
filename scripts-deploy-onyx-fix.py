#!/usr/bin/env python3
"""Deploy Almanac security-fix realms to ONYX only (new paths, addpkg
cannot overwrite): almanacdb2 + watchtower2 + arena2.
Run on Hermes #1 (.102) where gno/gnokey + deployer key live.
Steps: merge fix files into a copy of /home/hermes/almanac-wide,
gno test (must be green), rename dev paths, simulate, broadcast Onyx.
Mainnet: preview print only, NEVER broadcasts (needs new ACC).
Fix files expected in /home/hermes/almanac-fix16dec/{arena,almanacdb,watchtower}
(scp/rsync from Muse workspace fusion-16dec/fix-16dec/)."""
import subprocess, shutil, pathlib, sys, json, time

ADDR = "g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9"
SRC = pathlib.Path("/home/hermes/almanac-wide")          # full source incl p/almanactypes, render.gno
FIX = pathlib.Path("/home/hermes/almanac-fix16dec")      # patched arena/almanacdb/watchtower
WORK = pathlib.Path("/home/hermes/almanac-fix-deploy")
PASS = open("/home/hermes/.config/gno/almanac-deployer.pass").read().strip()

PKGS = [("r/almanac", f"gno.land/r/{ADDR}/almanacdb2"),
        ("r/watchtower", f"gno.land/r/{ADDR}/watchtower2"),
        ("r/arena", f"gno.land/r/{ADDR}/arena2")]
RENAMES = [("gno.land/p/dev/almanactypes_v1", f"gno.land/p/{ADDR}/almanactypes"),
           ("gno.land/r/dev/almanac_v1", f"gno.land/r/{ADDR}/almanacdb2"),
           ("gno.land/r/dev/watchtower_v1", f"gno.land/r/{ADDR}/watchtower2"),
           ("gno.land/r/dev/arena", f"gno.land/r/{ADDR}/arena2")]

def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    print("+", " ".join(cmd), "rc", r.returncode, flush=True)
    print((r.stdout + r.stderr)[-3000:], flush=True)
    return r

# 1. Fresh work tree from full source, overlay fix files.
if WORK.exists():
    shutil.rmtree(WORK)
shutil.copytree(SRC, WORK, ignore=shutil.ignore_patterns("__pycache__"))
for realm in ("arena", "almanacdb", "watchtower"):
    dst = WORK / "r" / ("almanac" if realm == "almanacdb" else realm)
    if realm == "almanacdb" and (dst / "filetests").exists():
        shutil.rmtree(dst / "filetests")  # old filetests predate creator-only Submit
    for f in (FIX / realm).rglob("*.gno"):
        rel = f.relative_to(FIX / realm)
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dst / rel)
        print("overlay", realm, rel)

# 2. Tests must be green before any deploy.
for realm in ("arena", "almanac", "watchtower"):
    r = sh(["gno", "test", "-v", f"./r/{realm}/..."], cwd=WORK)
    if r.returncode != 0:
        print("TEST FAIL", realm); sys.exit(1)
print("TESTS GREEN")

# 3. Rename dev paths in deploy copies (drop tests/filetests).
for rel, pkg in PKGS:
    d = WORK / rel
    for sub in ("filetests",):
        if (d / sub).exists():
            shutil.rmtree(d / sub)
    for f in list(d.glob("*_test.gno")):
        f.unlink()
    for f in d.glob("*.gno"):
        s = f.read_text()
        for a, b in RENAMES:
            s = s.replace(a, b)
        s = s.replace("package almanac_v1", "package almanacdb2")
        s = s.replace("package watchtower_v1", "package watchtower2")
        s = s.replace("package arena\n", "package arena2\n")
        f.write_text(s)
    (d / "gnomod.toml").write_text(f'module = "{pkg}"\ngno = "0.9"\n')

# 4. Onyx simulate -> broadcast, one realm at a time.
def addpkg(pkg, dirpath, sim, chain, remote):
    cmd = ["gnokey", "maketx", "addpkg", "-pkgpath", pkg, "-pkgdir", str(dirpath),
           "-gas-fee", "1000000ugnot", "-gas-wanted", "150000000",
           "-max-deposit", "20000000ugnot", "-chainid", chain, "-remote", remote,
           "-broadcast", "-simulate", sim, "-insecure-password-stdin", "almanac-deployer"]
    r = subprocess.run(cmd, input=PASS + "\n", capture_output=True, text=True)
    out = r.stdout + r.stderr
    print(pkg, chain, sim, "rc", r.returncode, flush=True)
    for l in out.splitlines():
        if any(k in l for k in ("HEIGHT", "TX HASH", "GAS", "error", "Error", "panic", "OK", "already")):
            print(" ", l, flush=True)
    return r.returncode, out

results = {}
for rel, pkg in PKGS:
    rc, out = addpkg(pkg, WORK / rel, "only", "onyx-1", "https://rpc.onyx.testnets.gno.land:443")
    if rc != 0:
        print("SIM FAIL", pkg); results[pkg] = {"sim_rc": rc, "tail": out[-800:]}; break
    rc, out = addpkg(pkg, WORK / rel, "test", "onyx-1", "https://rpc.onyx.testnets.gno.land:443")
    results[pkg] = {"rc": rc, "tail": out[-1200:]}
    if rc != 0:
        print("BROADCAST FAIL", pkg); break
    time.sleep(3)

# 5. Mainnet PREVIEW ONLY (no broadcast without new ACC).
print("\nMAINNET PREVIEW (not deployed, needs new ACC):")
for rel, pkg in PKGS:
    print(f"  {pkg}  dir={WORK/rel}  est. gas from Onyx sim above; "
          f"storage deposit <=20 GNOT cap per realm (max-deposit), "
          f"actual from sim GAS USED + storage at GPAS enable")
print("  Order: almanacdb2 -> watchtower2 -> arena2; GPAS enable ~1h; "
      "then register 1 series (5 GNOT) + submit + watch/resolve + arena bond/assert proof.")

ev = WORK / "evidence"; ev.mkdir(exist_ok=True)
(ev / "onyx-fix-deploy.json").write_text(json.dumps(results, indent=1))
print("DONE", list(results))
