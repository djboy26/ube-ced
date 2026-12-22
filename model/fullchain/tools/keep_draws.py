import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Wrapper (10 Dec 2026): runs worldtable/basket_intervals.py exactly as it is (same seed, same order of random draws)
# and afterwards saves what the script computes and then drops: every draw, by line.
# Usage: python3 -I keep_draws.py <out folder> <draws> <file to keep the draws in (.npz)> [variant, as basket_intervals.py]
import sys, runpy
import numpy as np

out, n, keep = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ["basket_intervals.py", out, n] + sys.argv[4:5]
g = runpy.run_path(WORK + "/worldtable/basket_intervals.py", run_name="__main__")
try:
    ids = g["ids"]; L = g["L"]; C = g["CASES"]; ch = sorted(g["draws"]); rk = list(g["RATIO_KEYS"])
    np.savez_compressed(
        keep,
        ids=np.array(ids), need=np.array([L[k]["need"] for k in ids]), name=np.array([L[k]["name"] for k in ids]),
        central=np.asarray(g["cen"]), recipe=np.asarray(g["rec0"]),
        whole=C["recipes_and_chain"], recipes_only=C["recipes_only"], chain_only=C["chain_only"],
        LIN=g["LIN"], CON=g["CON"], danes=g["DANES"], own=g["PARTS"]["own"], cal=g["PARTS"]["cal"], pick=g["PARTS"]["pick"],
        chain_keys=np.array(ch), chain=np.column_stack([g["draws"][k] for k in ch]),
        ratio_keys=np.array(rk), ratio=np.column_stack([g["ratio"][k] for k in rk]), cls=g["cls"],
    )
    print("draws kept:", keep)
except Exception as e:  # a failed save must not hide the run's own result
    print("could not keep the draws:", repr(e))
