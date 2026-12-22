# Primary-type energy multipliers from Eurostat: FIGARO 2023 world table + energy accounts (net domestic energy use) where reported; elsewhere CO2 x (energy per CO2).
import numpy as np, pandas as pd, json, sys
z=np.load("figio.npz"); Z,Y,x=z["Z"],z["Y"],z["x"]; m=json.load(open("figidx.json")); C,I,FD=m["C"],m["I"],m["FD"]; nI=len(I); nC=len(C); N=len(x)
fixd={"D":"D35","O":"O84","P":"P85"}
def key(s):
    s=fixd.get(s,s)
    M={"C10-C12":"C10-12","C13-C15":"C13-15","C31_C32":"C31_32","E37-E39":"E37-39","J59_J60":"J59_60","J62_J63":"J62_63","M69_M70":"M69_70","M74_M75":"M74_75","N80-N82":"N80-82","Q87_Q88":"Q87_88"}
    return M.get(s,s)
co=pd.read_csv("co2fp_world23.csv"); co=co[co.na_item=="TOTAL"].assign(i=lambda d:d.nace_r2.map(key)); co=co[co.i.isin(I)&co.c_orig.isin(C)]
E=np.zeros((nC,nI)); np.add.at(E,(co.c_orig.map(C.index).values,co.i.map(I.index).values),co.OBS_VALUE.values)     # kt CO2
pe=pd.read_csv("pefa04.csv"); pe=pe[pe.indic_pefa=="NETDOM_EUSE"].assign(i=lambda d:d.nace_r2.map(key)); eu=pe[(pe.geo=="EU27_2020")]
G=np.full((nC,nI),np.nan)                                            # TJ
for (g,i),d in pe[pe.i.isin(I)&pe.geo.isin(C)].groupby(["geo","i"]):
    d=d.sort_values("TIME_PERIOD"); G[C.index(g),I.index(i)]=d.OBS_VALUE.iloc[-1]
print("countries with energy accounts:",[C[k] for k in range(nC) if np.isfinite(G[k]).sum()>40])
has=np.isfinite(G).sum(1)>40
R=np.nansum(np.where(np.isfinite(G)&has[:,None],G,0),0)/np.maximum(np.where(np.isfinite(G)&has[:,None],E,0).sum(0),1e-9)       # TJ/kt = MJ/kg, EU average by industry
def build(elec=dict(CN=7.0,IN=7.8,US=11.7,OTH=8.0),scale=1.0):
    F=G.copy()
    for k,c in enumerate(C):
        for i in range(nI):
            if not np.isfinite(F[k,i]) or not has[k]:
                r=R[i]
                if I[i]=="D35": r=elec.get(c,elec["OTH"])
                # industries that burn little themselves: cap the EU ratio (their EU energy is mostly bought power)
                F[k,i]=E[k,i]*r*(scale if I[i]!="D35" else 1)
    return F
F=build(); 
print("industry MJ/kg EU ratio:",{i:round(R[I.index(i)],1) for i in ["D35","C20","C21","C13-15","C24","B","C19","H50","H51","Q86","G47","A01"]})
print("world industries' energy EJ",F.sum()/1e6, "DK industries PJ",F[C.index("DK")].sum()/1e3,"China EJ",F[C.index("CN")].sum()/1e6)
e=F.reshape(-1)/np.where(x>0,x,1); e[x<=1]=0; A=Z/np.where(x>0,x,1)
np.savez("figen.npz",F=F,E=E)
pop=5.947; dk=C.index("DK"); ix=lambda c,i: C.index(c)*nI+I.index(i)
lu=np.linalg.inv(np.eye(N)-A)
co2=(np.where(x>1,E.reshape(-1)/np.where(x>0,x,1),0))@lu
def rep(F,tag):
    e=np.where(x>1,F.reshape(-1)/np.where(x>0,x,1),0); q=e@lu    # TJ/MEUR = MJ/EUR
    print("==",tag,"world industries EJ",round(F.sum()/1e6))
    Yd=Y[:,dk,:3].sum(1)
    print("DK consumption footprint, products kWh/person",round(Yd@q/pop/3.6), " MJ/kgCO2",round(Yd@q/(Yd@co2),1))
    for i in ["Q86","Q87_88","C21","C20","C13-15","G47","G46"]:
        r=np.array([ix(c,i) for c in C]); y=Yd[r]; imp=np.arange(nC)!=dk
        w=Z[r][:,dk*nI:(dk+1)*nI].sum(1)+y; w[dk]=0
        print(f"  {i:7} kWh/person {(y@q[r])/pop/3.6:7.1f}  dom {q[r][dk]:6.2f} MJ/EUR  imports(all DK use) {(w@q[r])/w.sum():6.2f}  ratio {(w@q[r])/w.sum()/q[r][dk]:.2f}  MJ/kgCO2 of imports {(w@q[r])/(w@co2[r]):.1f}")
    r21=np.array([ix(c,"C21") for c in C]); r20=np.array([ix(c,"C20") for c in C])
    def imp_mult(r): w=Z[r][:,dk*nI:(dk+1)*nI].sum(1)+Yd[r]; w[dk]=0; return (w@q[r])/w.sum()
    p,ch,dkp=imp_mult(r21),imp_mult(r20),q[r21][dk]
    print(f"  imported pharma {p:.2f}, imported chemicals {ch:.2f}, Danish pharma {dkp:.2f} MJ/EUR -> ws={(p-dkp)/(ch-dkp):.3f}; pharma/chem {p/ch:.2f}")
    return q
q=rep(F,"central"); q2=rep(build(elec=dict(CN=5.5,IN=6,US=9,OTH=6)),"lower power losses"); q3=rep(build(scale=0.7),"non-EU industry energy per CO2 -30%")
np.save("q.npy",q)
