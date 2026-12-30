# clamp energy per shot for one driver on 1 or 2 injectors, realistic and worst coils
import os,sys; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D,*['..']*5,'firmware','tools'))
import sim_inj_clamp as s, json
from concurrent.futures import ThreadPoolExecutor
jobs=[(L,R,vb,n,ton) for (R,vb) in ((16.5,14.2),(12.0,14.4)) for L in (8e-3,14e-3,20e-3,24e-3) for n in (1,2) for ton in (2.3e-3,3.5e-3,6.5e-3)]
def f(j):
    L,R,vb,n,ton=j; r=s.bench('e_%d_%d_%d_%d'%(L*1e3,R*10,n,ton*1e4),'BAT',L=L,R=R,vb=vb,n_inj=n,ton=ton,tvs_tj=100)
    return dict(L=L*1e3,R=R,n=n,ton=ton*1e3,i0=r['i0'],tvs=r['e_tvs']*1e3,dio=r['e_dio']*1e3,drv=r['e_drv']*1e3,stored=.5*n*L*1e3*(r['i0']/n)**2)
with ThreadPoolExecutor(6) as p: o=list(p.map(f,jobs))
json.dump(o,open(D+'/injector_energy.json','w'))
for r in o: print(' '.join(f'{k}={v:.2f}' for k,v in r.items()))
