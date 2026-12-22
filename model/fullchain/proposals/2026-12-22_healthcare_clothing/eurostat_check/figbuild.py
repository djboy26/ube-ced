import pandas as pd, numpy as np, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
def rd(f):
    d=pd.read_csv(f,usecols=["ind_use","ind_ava","c_dest","c_orig","OBS_VALUE"],dtype={"OBS_VALUE":float})
    return d
if __name__=="__main__":
    fs=sorted(glob.glob("fig/*.csv")); print(len(fs))
    with ProcessPoolExecutor(4) as p: d=pd.concat(list(p.map(rd,fs)),ignore_index=True)
    print(d.shape); print(sorted(d.ind_use.unique())); print(sorted(d.ind_ava.unique())); print(sorted(d.c_orig.unique()))
    d.to_parquet("figaro23.parquet") if False else d.to_pickle("figaro23.pkl")
