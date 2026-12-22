#!/usr/bin/env python3
"""Copy r2: add the 9 dependents' .debs to copy r1's tree, each checked against the copy's own signed indices.
Usage: fetch_extra.py EXTRA9 TREE   (EXTRA9 lines: package version size sha256 pool-path)
The InRelease files and Packages.xz of TREE are used unchanged; each Packages.xz is first checked against its InRelease."""
import sys, os, time, hashlib, urllib.request, lzma, re
extra_f, tree = sys.argv[1:3]
TS = "20261125T000000Z"; BASE = f"https://snapshot.ubuntu.com/ubuntu/{TS}"
SUITES = ["noble", "noble-updates", "noble-security"]; COMPS = ["main", "universe"]
sha = lambda b: hashlib.sha256(b).hexdigest()
def get(url, tries=20):
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                if r.status == 200: return r.read()
        except Exception as e: err = e
        time.sleep(min(5 + i * 5, 60))
    raise SystemExit(f"FAILED after {tries}: {url} ({err})")
want = {}
for l in open(extra_f):
    p, v, size, h, fn = l.split(); want[(p, v)] = (int(size), h, fn)
print(len(want), "extra debs wanted", flush=True)
found = {}
for s in SUITES:
    inrel = open(os.path.join(tree, f"dists/{s}/InRelease"), "rb").read().decode()
    idx = {m.group(3): m.group(1) for m in re.finditer(r"^ ([0-9a-f]{64})\s+(\d+)\s+(\S+)$", inrel, re.M)}
    for c in COMPS:
        rel = f"{c}/binary-amd64/Packages.xz"
        data = open(os.path.join(tree, f"dists/{s}/{rel}"), "rb").read()
        assert sha(data) == idx[rel], f"index hash mismatch {s}/{rel}"
        for st in lzma.decompress(data).decode().split("\n\n"):
            f = dict(re.findall(r"^(Package|Version|Architecture|Filename|Size|SHA256): (.*)$", st, re.M))
            k = (f.get("Package"), f.get("Version"))
            if k in want and f.get("Architecture") == "amd64":
                found.setdefault(k, set()).add((f["Filename"], int(f["Size"]), f["SHA256"], f"{s}/{c}"))
for k, (size, h, fn) in sorted(want.items()):
    ent = found.get(k, set())
    if not ent: raise SystemExit(f"not in the copy's signed index: {k}")
    if {(e[0], e[1], e[2]) for e in ent} != {(fn, size, h)}: raise SystemExit(f"index entry differs for {k}: {ent}")
    print("index", k[0], k[1], size, h, fn, "in", ",".join(sorted(e[3] for e in ent)), flush=True)
total = 0
for k, (size, h, fn) in sorted(want.items()):
    p = os.path.join(tree, fn)
    if os.path.exists(p): raise SystemExit(f"already in the tree: {fn}")
    for i in range(10):
        d = get(f"{BASE}/{fn}")
        if sha(d) == h and len(d) == size: break
    else: raise SystemExit(f"hash never matched: {fn}")
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(d); total += len(d)
    print("ok", fn, len(d), h, flush=True)
print(f"DONE {len(want)} debs, {total} bytes", flush=True)
