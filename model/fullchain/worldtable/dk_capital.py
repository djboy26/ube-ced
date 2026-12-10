import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Danish capital consumption 2023 by industry and asset type (Statistics Denmark, StatBank table NABK69, P.51c, current prices, m DKK;
# read 1 Dec 2026 through api.statbank.dk/v1/data/NABK69, one request per asset type) joined to the product mix of each asset type
# (investment columns of the 2023 input-output table). Output: capital coefficients, product by industry, DKK per DKK of output.
import json, numpy as np
D = WORK + "/worldtable/dk/"
ORDER = "V VMEMO 01000 02000 03000 06090 10120 13150 16000 17000 18000 19000 20000 21000 22000 23000 24000 25000 26000 27000 28000 29000 30000 31320 33000 35000 36000 37390 41430 45000 46000 47000 49000 50000 51000 52000 53000 55560 58000 59600 61000 62630 64000 65000 66000 68100 68300 68203 68204 69700 71000 72001 72002 73000 74750 77000 78000 79000 80820 84202 84101 85202 85101 86000 87880 90920 93000 94000 95000 96000 97000".split()
RAW = {
 "N11": "488829 65866 12590 733 1215 7910 7091 541 861 614 621 624 4685 35692 1879 1682 537 2111 6318 1355 11320 295 409 8719 628 20916 2521 9435 7671 2908 14024 6842 9731 17640 2424 10140 695 2768 4630 5000 12094 17126 16310 2194 3416 1991 11469 33834 56902 6004 3640 8214 1438 735 890 9792 647 264 2510 20978 234 20600 812 13663 3940 6808 2234 3167 246 905 0",
 "N111": "87755 0 " + "0 " * 45 + "30866 56889 " + "0 " * 22,
 "N1121": "60762 17635 5217 55 88 154 2284 191 192 203 126 209 882 2420 327 411 161 458 288 156 1339 81 71 537 113 1260 163 1521 948 461 2066 1537 599 798 73 1790 169 863 161 275 382 777 881 137 147 666 8846 0 0 514 263 209 82 156 59 153 18 16 414 3445 13 5558 67 4045 2409 757 919 1114 20 42 0",
 "N1122_3": "48804 10393 348 8 29 4640 27 3 6 2 5 9 9 17 4 14 2 7 3 3 9 1 4 5 2 13209 1292 4001 925 16 12 16 2173 82 3 3658 23 8 0 19 8391 2 4 0 0 4 447 14 14 1 4 3 1 0 0 6 7 0 103 8505 0 251 1 3 110 109 199 35 0 0 0",
 "N1131": "49743 1418 537 57 567 12 203 23 198 7 16 8 39 27 27 194 7 163 18 29 134 11 5 46 103 101 41 650 1478 1597 2812 1783 4734 12897 1797 743 73 149 49 46 75 164 7163 60 22 75 153 99 0 336 124 10 5 57 40 7235 25 14 448 1039 94 92 219 184 147 63 238 64 26 89 0",
 "N11P": "89575 15229 5461 418 350 1983 2905 189 357 323 395 374 1021 2082 942 841 275 1156 898 352 2692 112 172 1265 238 4970 955 2300 3597 452 3494 2377 1918 3081 486 2506 111 1415 554 360 720 4992 2044 125 158 643 1599 1041 0 935 703 1311 43 162 271 1849 54 45 732 5457 96 1438 473 6679 1059 956 747 1275 37 556 0",
 "N117": "152190 21192 1027 194 181 1121 1673 135 107 78 79 24 2734 31146 580 222 92 328 5110 815 7147 89 157 6865 172 1376 71 963 723 382 5640 1130 307 783 65 1443 320 333 3867 4301 2527 11191 6218 1872 3089 602 425 1814 0 4217 2546 6682 1306 359 521 548 543 189 813 2532 30 13261 51 2751 215 4922 131 678 163 217 0",
}
ASSET_USE = {"N111": "ABI5110", "N1121": "ABI5121", "N1122_3": "ABI5122", "N1131": "ABI5131", "N11P": "ABI5134", "N117": "ABI5170"}
def load_cfc():
    T = {}
    for a, s in RAW.items():
        v = [float(t) for t in s.split()]; assert len(v) == len(ORDER), (a, len(v)); T[a] = dict(zip(ORDER, v))
    return T
def check(T, codes):
    bad = []
    for a in T:                                   # industries add up to the published total, for every asset type
        s = sum(T[a][c] for c in codes)
        if abs(s - T[a]["V"]) > 6: bad.append((a, s, T[a]["V"]))
    for c in codes + ["V"]:                       # asset types add up to the published "fixed assets", for every industry
        s = sum(T[a][c] for a in ASSET_USE)
        if abs(s - T["N11"][c]) > 6: bad.append((c, s, T["N11"][c]))
    return bad
# Review of 3 Dec 2026: capital consumption (P51C) is valued at purchasers' prices (with VAT that cannot be deducted and the car registration tax),
# while the input-output investment columns are at basic prices. Each asset type is therefore scaled by its 2023 ratio of the two:
# the investment column's total over gross fixed capital formation at purchasers' prices (NABK69, BEHOLD=P51G, total economy, mDKK, read 3 Dec 2026).
GFCF_PURCHASERS = {"N111": 139149.0, "N1121": 92146.0, "N1122_3": 73110.0, "N1131": 49501.0, "N11P": 101588.0, "N117": 200172.0}
def build(basic_prices=True, leave_out=()):
    codes = json.load(open(D + "dk_meta.json"))["codes"]; ci = {c: k for k, c in enumerate(codes)}; n = len(codes)
    T = load_cfc(); bad = check(T, codes); assert not bad, bad
    fd = np.load(D + "fd.npz"); x = np.load(D + "dk_block.npz")["x"]
    Kdd = np.zeros((n, n)); Kmd = np.zeros((n, n)); mix = {}
    for a, u in ASSET_USE.items():
        gd = np.maximum(fd[u + "__dom"], 0.0); gm = np.maximum(fd[u + "__imp"], 0.0); tot = gd.sum() + gm.sum()
        f = tot / GFCF_PURCHASERS[a]; assert 0.7 < f < 1.0, (a, f)     # basic prices lie below purchasers' prices, by the taxes on products
        mix[a] = dict(import_share=float(gm.sum() / tot), investment_2023_mDKK=float(tot), basic_over_purchasers=float(f))
        if a in leave_out: continue
        sd, sm = gd / tot * (f if basic_prices else 1.0), gm / tot * (f if basic_prices else 1.0)
        cfc = np.array([T[a][c] for c in codes])
        Kdd += np.outer(sd, cfc); Kmd += np.outer(sm, cfc)
    xs = np.where(x > 0, x, 1.0); Kdd /= xs[None, :]; Kmd /= xs[None, :]
    cfc_tot = np.array([T["N11"][c] for c in codes])
    return dict(Kdd=Kdd, Kmd=Kmd, cfc=cfc_tot, by_asset={a: [T[a][c] for c in codes] for a in ASSET_USE}, mix=mix, total=T["N11"]["V"], codes=codes)
if __name__ == "__main__":
    R = build(); codes = R["codes"]; ci = {c: k for k, c in enumerate(codes)}; x = np.load(D + "dk_block.npz")["x"]
    print("checksums pass: every asset type adds to its published total and every industry to its published fixed-assets figure")
    print(f"capital consumption 2023: {R['total']/1e3:.1f} bn DKK = {100*R['total']/x.sum():.1f} % of output; assigned to products: {float(((R['Kdd']+R['Kmd'])@x).sum())/1e3:.1f} bn DKK")
    print("asset types:", {a: (round(sum(v) / 1e3, 1), f"import share {100*R['mix'][a]['import_share']:.0f}%", f"basic over purchasers' prices {R['mix'][a]['basic_over_purchasers']:.3f}") for a, v in R["by_asset"].items()})
    use = (R["Kdd"] + R["Kmd"]) @ x; o = np.argsort(-use)[:8]; print("capital use by product, bn DKK:", ", ".join(f"{codes[i]} {use[i]/1e3:.0f}" for i in o))
    print("share of own output:", {c: f"{100*R['cfc'][ci[c]]/x[ci[c]]:.1f}%" for c in ["01000", "10120", "35000", "36000", "37390", "41430", "46000", "47000", "49000", "61000", "68203", "68204", "86000"]})
    np.savez(D + "capital_dk.npz", Kdd=R["Kdd"], Kmd=R["Kmd"], cfc=R["cfc"]); json.dump(dict(by_asset=R["by_asset"], mix=R["mix"], total=R["total"]), open(D + "capital_dk.json", "w"))
