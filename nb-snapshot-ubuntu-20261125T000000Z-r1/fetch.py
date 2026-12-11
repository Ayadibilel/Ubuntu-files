#!/usr/bin/env python3
"""Download the snapshot's signed indices and the 89 pinned .debs, retrying each file until it verifies.
Usage: fetch.py PINS EXTRAS OUTDIR"""
import sys, os, time, hashlib, urllib.request, lzma, gzip, re
pins_f, extras_f, out = sys.argv[1:4]
TS = "20261125T000000Z"; BASE = f"https://snapshot.ubuntu.com/ubuntu/{TS}"
SUITES = ["noble", "noble-updates", "noble-security"]; COMPS = ["main", "universe"]
def get(url, tries=60):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                if r.status == 200: return r.read()
        except Exception as e:
            err = e
        time.sleep(min(5 + i * 5, 60))
    raise SystemExit(f"FAILED after {tries}: {url} ({err})")
def save(rel, data):
    p = os.path.join(out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)
sha = lambda b: hashlib.sha256(b).hexdigest()
want = {}
for l in open(pins_f):
    c, p, v, a, h = l.split(); want[(p, v, a)] = h
for l in open(extras_f):
    p, o, v, a, h = l.split(); want[(p, v, a)] = h
print(len(want), "pinned debs", flush=True)
files = {}  # (p,v,a) -> (Filename, SHA256 from index)
for s in SUITES:
    inrel = get(f"{BASE}/dists/{s}/InRelease"); save(f"dists/{s}/InRelease", inrel)
    idx = {}
    for m in re.finditer(r"^ ([0-9a-f]{64})\s+(\d+)\s+(\S+)$", inrel.decode(), re.M): idx[m.group(3)] = m.group(1)
    for c in COMPS:
        rel = f"{c}/binary-amd64/Packages.xz"
        data = get(f"{BASE}/dists/{s}/{rel}")
        assert sha(data) == idx[rel], f"index hash mismatch {s}/{rel}"
        save(f"dists/{s}/{rel}", data)
        for st in lzma.decompress(data).decode().split("\n\n"):
            f = dict(re.findall(r"^(Package|Version|Architecture|Filename|SHA256): (.*)$", st, re.M))
            k = (f.get("Package"), f.get("Version"), f.get("Architecture"))
            if k in want: files[k] = (f["Filename"], f["SHA256"])
    print(s, "indices OK", flush=True)
miss = [k for k in want if k not in files]
if miss: raise SystemExit(f"not in signed index: {miss}")
bad = [k for k in want if want[k] != files[k][1]]
if bad: raise SystemExit(f"pin sha256 differs from signed index: {bad}")
total = 0
for k, (fn, h) in sorted(files.items()):
    p = os.path.join(out, fn)
    if os.path.exists(p) and sha(open(p, "rb").read()) == h: total += os.path.getsize(p); continue
    for i in range(20):
        d = get(f"{BASE}/{fn}")
        if sha(d) == h: break
    else: raise SystemExit(f"hash never matched: {fn}")
    save(fn, d); total += len(d); print("ok", fn, flush=True)
with open(os.path.join(out, "SHA256SUMS"), "w") as o:
    for root, _, fs in os.walk(out):
        for n in sorted(fs):
            if n == "SHA256SUMS": continue
            q = os.path.join(root, n); o.write(f"{sha(open(q,'rb').read())}  {os.path.relpath(q, out)}\n")
print(f"DONE {len(files)} debs, {total} bytes", flush=True)
