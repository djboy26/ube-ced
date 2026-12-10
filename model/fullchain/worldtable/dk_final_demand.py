import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Read the final-demand columns of the Danish 2023 input-output table (Statistics Denmark NAIO1F, as stored with model v5; read only).
import csv, json, numpy as np
SRC = REPO + "/model/wave4/ube_model_v5/_dsdata/"; D = WORK + "/worldtable/dk/"
codes = json.load(open(D + "dk_meta.json"))["codes"]; ci = {c: k for k, c in enumerate(codes)}
fd = {}
for fn, key in (("naio1f_P1_BP_2023.csv", "dom"), ("naio1f_P7AD2121_2023.csv", "imp")):
    with open(SRC + fn, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["PRISENHED"] != "V" or not r["TILGANG2"].startswith("T") or r["TILGANG2"][1:] not in ci: continue
            u = r["ANVENDELSE"]
            if u.startswith("A") and u[1:] in ci: continue
            try: v = float(r["INDHOLD"])
            except ValueError: v = 0.0
            fd.setdefault(u, {"dom": np.zeros(len(codes)), "imp": np.zeros(len(codes))})[key][ci[r["TILGANG2"][1:]]] = v
keep = {u: fd[u] for u in fd if u.startswith(("ACP", "ANPISH", "ACO", "ABI", "AL5200", "AV5300", "AE6000", "AIAE"))}
np.savez(D + "fd.npz", **{f"{u}__{k}": keep[u][k] for u in keep for k in ("dom", "imp")})
tot = lambda u: keep[u]["dom"].sum() + keep[u]["imp"].sum()
print("uses kept:", len(keep)); print("bn DKK 2023 (domestic + imported products):", {u: round(tot(u) / 1e3, 1) for u in ("ACPT", "ANPISH", "ACO", "ACOI", "ACONMI", "ACOMI", "ACOKOL", "ABI", "ABI5110", "ABI5121", "ABI5122", "ABI5131", "ABI5134", "ABI5150", "ABI5170", "AL5200", "AE6000", "AIAE")})
for u in ("ABI5110", "ABI5121", "ABI5122", "ABI5131", "ABI5134", "ABI5170"):
    t = keep[u]["dom"] + keep[u]["imp"]; o = np.argsort(-t)[:5]
    print(f"   {u}: import share {100*keep[u]['imp'].sum()/t.sum():.0f} % | " + ", ".join(f"{codes[k]} {100*t[k]/t.sum():.0f}%" for k in o))
