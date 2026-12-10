import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Convert the EXIOBASE 3.8.2 money table (2011, product by product) to arrays. Reads the unpacked files only; run with python3 -I.
import csv, json, sys, time, numpy as np
SRC = WORK + "/worldtable/data/exio382/IOT_2011_pxp/"; O = WORK + "/worldtable/npy_m/"
t0 = time.time(); csv.field_size_limit(10**9)
def table(path, nidx, nhead, keep=None):
    r = csv.reader(open(path, newline="", encoding="utf-8"), delimiter="\t"); head = [next(r) for _ in range(nhead)]
    ncol = len(head[0]) - nidx; idx, out = [], []
    for line in r:
        if keep is not None and not keep(line[0]): continue
        idx.append(line[:nidx]); out.append(np.array(line[nidx:nidx + ncol], dtype=np.float64))
    return np.vstack(out), idx, [h[nidx:nidx + ncol] for h in head]
xr = list(csv.reader(open(SRC + "x.txt", encoding="utf-8"), delimiter="\t"))[1:]
x = np.array([float(l[2]) for l in xr]); labels = [l[:2] for l in xr]; n = len(x); print("x", x.shape, "| sum MEUR", round(x.sum()))
Z = np.empty((n, n)); r = csv.reader(open(SRC + "Z.txt", newline="", encoding="utf-8"), delimiter="\t"); [next(r) for _ in range(3)]
for i, line in enumerate(r):
    assert line[:2] == labels[i]; Z[i] = np.array(line[2:], dtype=np.float64)
print("Z", Z.shape, "| negatives", int((Z < 0).sum()), "| nonzero", int((Z != 0).sum()), f"| {time.time()-t0:.0f}s"); np.save(O + "Z.npy", Z); del Z
Y, yidx, yhead = table(SRC + "Y.txt", 2, 3); assert yidx == labels; print("Y", Y.shape, "| negatives", int((Y < 0).sum())); np.save(O + "Y.npy", Y)
want = lambda s: s.startswith("Energy") or s.startswith("Emission Relevant Energy") or s.startswith("CO2 - combustion")
F, fidx, fhead = table(SRC + "satellite/F.txt", 1, 3, keep=want); FY, fyidx, fyhead = table(SRC + "satellite/F_Y.txt", 1, 3, keep=want)
assert [a[0] for a in fidx] == [a[0] for a in fyidx] and list(zip(*fhead[:2])) == [tuple(l) for l in labels]
print("F", F.shape, [a[0] for a in fidx]); print("F_Y", FY.shape)
np.save(O + "x.npy", x); np.save(O + "F.npy", F); np.save(O + "FY.npy", FY)
json.dump(dict(labels=labels, ycols=list(zip(*yhead[:2])), stress=[a[0] for a in fidx]), open(O + "labels.json", "w"))
print(f"done {time.time()-t0:.0f}s")
