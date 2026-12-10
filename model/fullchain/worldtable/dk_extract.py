import os as _os; WORK = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))  # release path: <repo>/model/fullchain
REPO = _os.path.dirname(_os.path.dirname(WORK)); KBAR = _os.environ.get("UBE_KBAR", WORK + "/worldtable/data/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat")
# Dump the Danish 2023 input-output table and energy vectors exactly as frozen model v5 builds them. Read only: nothing in the repository is written.
# Run from the v5 folder:  cd <repo>/model/wave4/ube_model_v5 && python3 -B <repo>/model/fullchain/worldtable/dk_extract.py
import json, os, sys, numpy as np
sys.path.insert(0, os.getcwd())      # the v5 folder (DJ's own repository code)
import io_model_v5 as m
OUT = WORK + "/worldtable/dk/"; os.makedirs(OUT, exist_ok=True)
M = m.IOModel(); codes = M.codes; x = np.array(M.x); v = M.vec; ene = M.ene
def tot(k): return sum(val for (use, typ), val in ene.items() if typ == k and use.startswith("V") and use[1:] in codes)
allE = {k: tot(k) for k in ("EEL", "EFJV", "ENGF", "ETOT", "EKONV")}; hh_e = {k: ene.get(("EHUSHOLD", k), 0.0) for k in allE}
np.savez(OUT + "dk_block.npz", x=x, Zd=np.array(M.Z_dom), Zi=np.array(M.Z_imp), CF=np.array(v["C_F"]), CE=np.array(v["C_E"]), CH=np.array(v["C_H"]))
json.dump(dict(codes=codes, pop=M.pop, allE=allE, hh_e=hh_e, hh_fd={k: list(map(float, a)) for k, a in M.hh_fd.items()}, hh_dom={k: list(map(float, a)) for k, a in M.hh_fd_dom.items()},
               hh_direct=M.hh, export_EEL_GJ=ene.get(("EEKSPORT", "EEL"), 0.0), export_EFJV_GJ=ene.get(("EEKSPORT", "EFJV"), 0.0)), open(OUT + "dk_meta.json", "w"))
print("industries", len(codes), "| output bn DKK", round(x.sum() / 1e3), "| population", M.pop, "| electricity exported PJ", round(ene.get(("EEKSPORT", "EEL"), 0.0) / 1e6, 1))
