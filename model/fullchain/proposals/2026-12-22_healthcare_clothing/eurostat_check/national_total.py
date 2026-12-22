import numpy as np, json, pandas as pd
z=np.load("figio.npz"); Y=z["Y"]; m=json.load(open("figidx.json")); C,I=m["C"],m["I"]; q=np.load("q.npy"); dk=C.index("DK"); pop=5.947
prod=Y[:,dk,:3].sum(1)@q/pop/3.6; cap=Y[:,dk,3:].sum(1)@q/pop/3.6
pe=pd.read_csv("pefa04.csv"); h=pe[(pe.indic_pefa=="NETDOM_EUSE")&(pe.geo=="DK")&(pe.nace_r2.isin(["TOTAL_HH","HH","TOTAL"]))]; print(h[["nace_r2","TIME_PERIOD","OBS_VALUE"]])
hh=float(h[(h.nace_r2=="HH")&(h.TIME_PERIOD==2023)].OBS_VALUE.iloc[0])/pop/3600*1e3*1e0
print("products",prod,"investment",cap,"households direct kWh",hh*1.0)
