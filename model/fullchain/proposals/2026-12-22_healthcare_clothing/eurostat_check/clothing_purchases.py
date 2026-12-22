import numpy as np, json
z=np.load("figio.npz"); Z,Y,x=z["Z"],z["Y"],z["x"]; m=json.load(open("figidx.json")); C,I=m["C"],m["I"]; nI=len(I); q=np.load("q.npy"); g=np.load("figmult.npy")
j=I.index("C13-15"); r=np.array([k*nI+j for k in range(len(C))]); dk=C.index("DK")
eu="AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split(); 
# world: energy embodied in final purchases of textiles, clothing, leather (all countries)
W=Y[r].sum(2)[:, :] if Y.ndim==3 else None
yw=Y[r][:,:,:3].sum((1,2)); 
print("world final demand C13-15 bn EUR",yw.sum()/1e3,"embodied EJ",(yw@q[r])/1e12 if q[r].max()<1e3 else 0,"CO2 Mt",(yw@g[r])/1e3)
print("units: q MJ/EUR? DK import avg",q[r].min(),q[r].max())
y=Y[r][:,dk,:3].sum(1); print("DK MEUR",y.sum(),"kWh/p",(y@q[r])/5.947/3.6,"MJ/EUR",(y@q[r])/y.sum(),"kg/EUR",(y@g[r])/y.sum(),"MJ/kgCO2",(y@q[r])/(y@g[r]))
for den,l in ((10.9,"10.9 clothing"),(13.2,"13.2 all household textiles")): print(l,"kWh/kg",(y@q[r])/5.947/3.6/den)
o=np.argsort(-y)[:10]; print([(C[k],round(y[k]),round(q[r[k]],2),round(g[r[k]],3),round(q[r[k]]/g[r[k]],1)) for k in o])
wmj=(yw@q[r])*1e6
for mt in (124*0.8,72.178*0.8/0.8): print("world MJ per kg if",mt,"Mt",wmj/(mt*1e9))
print("world MJ/kgCO2",(yw@q[r])/(yw@g[r]))
