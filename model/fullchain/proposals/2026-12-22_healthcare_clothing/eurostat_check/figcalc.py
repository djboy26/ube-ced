import numpy as np, pandas as pd, json
z=np.load("figio.npz"); Z,Y,x=z["Z"],z["Y"],z["x"]; m=json.load(open("figidx.json")); C,I,FD=m["C"],m["I"],m["FD"]; nI=len(I); N=len(x)
co=pd.read_csv("co2fp_world23.csv"); co=co[co.TIME_PERIOD==2023]
fix=lambda s: {"D":"D35","O":"O84","P":"P85","J62_J63":"J62_63","C31_C32":"C31_32","C10-C12":"C10-12","C13-C15":"C13-15","E37-E39":"E37-39","J59_J60":"J59_60","M69_M70":"M69_70","M74_M75":"M74_75","N80-N82":"N80-82","Q87_Q88":"Q87_88"}.get(s,s)
t=co[co.na_item=="TOTAL"].copy(); 
t["i"]=t.nace_r2.map(fix); t=t[t.i.isin(I)]
print("orig missing", set(t.c_orig)-set(C), set(C)-set(t.c_orig))
e=np.zeros(N)
for c,i,v in zip(t.c_orig,t.i,t.OBS_VALUE):
    if c in C: e[C.index(c)*nI+I.index(i)]+=v      # kt
print("total CO2 of industries Gt",e.sum()/1e6)
xs=np.where(x>0,x,1); A=Z/xs; f=e/xs     # kt per MEUR = kg per EUR
f[x<=1]=0
m_=np.linalg.solve(np.eye(N)-A.T,f)      # kg/EUR
np.save("figmult.npy",m_)
mult=lambda c,i: m_[C.index(c)*nI+I.index(i)]
dk=C.index("DK"); pop=5.947
def fp(i,fds=("P3_S13","P3_S14","P3_S15")):
    j=I.index(i); r=[C.index(c)*nI+j for c in C]; y=Y[r][:,dk,:][:,[FD.index(q) for q in fds]].sum(1); q=m_[r]
    return y,q
tot=(Y[:,dk,:3].sum(1)@m_)/pop; print("DK consumption footprint products kg/person",tot, "with GFCF",(Y[:,dk,:].sum(1)@m_)/pop)
for i in ["Q86","Q87_88","C21","C13-15","G47","G46","C20","C26","C32" if "C32" in I else "C31_32"]:
    y,q=fp(i); print(f"{i:8} DK final demand {y.sum():9.0f} MEUR  dom {y[dk]:8.0f}  kg/person {(y@q)/pop:7.1f}  mult dom {q[dk]:.3f} imp {(y@q-y[dk]*q[dk])/max(y.sum()-y[dk],1e-9):.3f} kg/EUR")
# purchases by Q86 of C21, by origin
j=dk*nI+I.index("Q86"); 
for i in ["C21","C20","C26","C31_32","C13-15","G46","M72"]:
    r=np.array([k*nI+I.index(i) for k in range(len(C))]); z_=Z[r,j]; y=Y[r,dk,:3].sum(1)
    imp=np.arange(len(C))!=dk
    w=z_+y
    print(f"{i:7} bought by Q86 {z_.sum():7.0f} (dom {z_[dk]:6.0f}); Q86+final: mult dom {m_[r][dk]:.4f}  imports avg {(w[imp]@m_[r][imp])/w[imp].sum():.4f}  ratio {(w[imp]@m_[r][imp])/w[imp].sum()/m_[r][dk]:.2f}")
r21=np.array([k*nI+I.index("C21") for k in range(len(C))]); r20=np.array([k*nI+I.index("C20") for k in range(len(C))])
w=Z[r21][:,dk*nI:(dk+1)*nI].sum(1)+Y[r21,dk,:3].sum(1); w[dk]=0; o=np.argsort(-w)[:10]
print("imported pharma origins:",[(C[k],round(w[k]),round(m_[r21[k]],3),round(m_[r20[k]],3)) for k in o])
w2=Z[r20][:,dk*nI:(dk+1)*nI].sum(1)+Y[r20,dk,:3].sum(1); w2[dk]=0; print("imported chemicals avg mult",(w2@m_[r20])/w2.sum(),"DK chem",m_[r20[dk]])
print("Q86 direct CO2 kg/EUR",f[j],"mult",m_[j])
# contributions first tier of Q86
con=pd.Series((A[:,j]*m_).reshape(len(C),nI).sum(0),index=I).sort_values(ascending=False); print((con/m_[j]).head(14).round(3)); 
