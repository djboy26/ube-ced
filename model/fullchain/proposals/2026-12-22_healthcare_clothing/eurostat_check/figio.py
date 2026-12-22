import pandas as pd, numpy as np
d=pd.read_pickle("figaro23.pkl")
VA=["B2A3G","D1","D21X31","D29X39","OP_NRES","OP_RES"]; FDs=["P3_S13","P3_S14","P3_S15","P51G","P5M"]
C=sorted(c for c in d.c_dest.unique()); I=[i for i in sorted(d.ind_use.unique()) if i not in FDs]
print(len(C),len(I))
idx=pd.MultiIndex.from_product([C,I]); 
z=d[(d.ind_ava.isin(I))&(d.c_orig!="DOM")]
pos={k:n for n,k in enumerate(idx)}; cp={c:i for i,c in enumerate(C)}; ip={c:i for i,c in enumerate(I)}; N=len(idx); nI=len(I)
z=z.assign(r=z.c_orig.map(cp)*nI+z.ind_ava.map(ip))
zi=z[z.ind_use.isin(I)]; Z=np.zeros((N,N)); np.add.at(Z,(zi.r.values,(zi.c_dest.map(cp)*nI+zi.ind_use.map(ip)).values),zi.OBS_VALUE.values)
zf=z[z.ind_use.isin(FDs)]; fp={f:i for i,f in enumerate(FDs)}
Y=np.zeros((N,len(C),len(FDs))); np.add.at(Y,(zf.r.values,zf.c_dest.map(cp).values,zf.ind_use.map(fp).values),zf.OBS_VALUE.values)
x=Z.sum(1)+Y.sum((1,2))
co=pd.read_csv("co2fp_world23.csv"); print(co.na_item.unique(), sorted(co.nace_r2.unique())[:90], co.c_orig.nunique())
np.savez("figio.npz",Z=Z.astype(np.float64),Y=Y,x=x); import json; json.dump(dict(C=C,I=I,FD=FDs),open("figidx.json","w"))
print("world output EUR trn",x.sum()/1e6, "neg x",(x<0).sum())
