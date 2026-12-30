"""Temperatures of a combined board inside its closed case (or free on a bench), steady and after a pull.
Board: every copper layer from the board file, each net's copper kept apart (copper_model.py). Case: board top -> inner air and radiation -> lid and side walls -> outside air;
board bottom -> 4.6 mm air gap (conduction, radiation) -> lower lid -> outside air. Films follow the local temperature difference, solved by iteration.
usage (injector_energy.py first): /usr/bin/python3 temperature.py <year> <case: printed|metal|carpet|bench> <wires mW/K per harness pin> <outside air C> <load,load,...> [cell mm]"""
import sys,time,json,os; T=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,T); sys.argv,a=[sys.argv[0]],sys.argv[1:]
from copper_model import bt,np,sp,spl,pcbnew,W
Y,CASE,GW,TA=a[0],a[1],float(a[2])*1e-3,float(a[3]); LOADS=a[4].split(',')
if len(a)>5: bt.CELL=float(a[5])*1e-3
C=bt.CELL; A=C*C; SB=5.67e-8; t0=time.time()
E=json.load(open(T+'/injector_energy.json'))
def en(L,R,n,ton): r=[r for r in E if r['L']==L and r['R']==R and r['n']==n and r['ton']==ton][0]; return r
PAIR=Y=='8993'
def losses(ld):
    """load name: <rpm>-<mH>-<ohm>[-once]"""
    q=ld.split('-'); rpm,L,R=float(q[0]),float(q[1]),float(q[2]); once=len(q)>3 or not PAIR; n=2 if PAIR else 1
    ton,duty=(6.5,.8) if rpm>5000 else ((3.5 if once else 2.3),(.10 if once else .13)); e=en(L,R,n,ton); f=rpm/(120 if once else 60); p={}
    for i in range(1,5):
        on=(not PAIR) or i<3; p[f'Q{i}']=e['i0']**2*.10*duty*on; p[f'D{45+i}']=e['tvs']*1e-3*f*on; p[f'D{41+i}']=e['dio']*1e-3*f*on
    p.update({'Q5':1.3**2*.12*.6,'D201':.23,'Q7':.03,'Q8':.02,'U4':.42,'U2':.30,'L2':.05,'D9':.16,'D7':.16,'U1':.33,'U102':.1,'U14':.42,'Q101':1.0**2*.07*.6,'U10':.1,'U106':.1,'U11':.05,'U6':.05,'U7':.05,'F1':.04,'F201':.05,'Q9':.05,'Q10':.05,'Q11':.05,'Q12':.1})
    if Y=='0105': p.update({'Q6':.26,'D202':.3})
    return p
b=f'{W}/boards/drafts/one-board/one{Y}.kicad_pcb'
hold={}; orig=bt.assemble
def cap(cover,thick,stack,vias,ht,hb,*r,**k): m=orig(cover,thick,stack,vias,0.,0.,*r,**k); hold['m']=m; hold['sh']=cover.shape; return m
bt.assemble=cap; m=bt.Model(b,10.); B=hold['m'].tocsr()[:-1,:-1].tocsr(); nl,ny,nx=hold['sh']; N=nl*ny*nx; P=ny*nx
pins=[]; bd=pcbnew.LoadBoard(b); bb=bd.GetBoardEdgesBoundingBox()
for p in bd.FindFootprintByReference('J201').Pads():
    if p.GetNumber() and p.GetNetname() and 'unconnected' not in p.GetNetname(): pins.append(3*P+int((p.GetPosition().y-bb.GetTop())/1e9/C)*nx+int((p.GetPosition().x-bb.GetLeft())/1e9/C))
k,t,eps=(200.,1.2e-3,.2) if CASE=='metal' else (.2,3e-3,.9)
ee=1/(1/.9+1/eps-1); top,bot=np.arange(P),np.arange(3*P,4*P); LT,LB=np.arange(N,N+P),np.arange(N+P,N+2*P); AIR,SIDE,M=N+2*P,N+2*P+1,N+2*P+2
def sheet(o):
    i=o.reshape(ny,nx); return [(i[:,:-1].ravel(),i[:,1:].ravel(),k*t),(i[:-1].ravel(),i[1:].ravel(),k*t)]
def build(x):
    """conductances for the temperatures x (rise over the outside air)"""
    K=lambda u:u+TA+273.15; rad=lambda e,u,v:e*SB*(K(u)**2+K(v)**2)*(K(u)+K(v)); lk=[]; d=np.zeros(M); ab=np.abs
    if CASE=='bench':
        d[top]=A*(1.32*(ab(x[top])/.155)**.25+rad(.9,x[top],0)); d[bot]=A*(.59*(ab(x[bot])/.155)**.25+rad(.9,x[bot],0)); d[N:]=1.
    else:
        SA=.65*.0245; al,s=x[AIR],x[SIDE]; f=lambda u:1.52*np.maximum(ab(u),.5)**(1/3); o=np.full(P,AIR); so=np.full(P,SIDE)
        lk+=[(top,o,A*f(x[top]-al)),(LT,o,A*f(x[LT]-al)),(np.array([SIDE]),np.array([AIR]),np.array([SA*1.42*(max(ab(al-s),.5)/.0245)**.25]))]
        lk+=[(top,LT,A*.75*rad(ee,x[top],x[LT])),(top,so,A*.25*rad(ee,x[top],s)),(bot,LB,A*(.028/.0046+rad(ee,x[bot],x[LB])))]+[(u,v,np.full(u.size,g)) for u,v,g in sheet(LT)+sheet(LB)]
        ser=lambda h:1/(1/h+t/k)
        d[LT]=A*ser(1.32*(ab(x[LT])/.155)**.25+rad(eps,x[LT],0)+.01); d[LB]=A*ser((1.0 if CASE=='carpet' else .59*(ab(x[LB])/.155)**.25+rad(eps,x[LB],0))+.01)
        d[SIDE]=.65*.033*ser(1.42*(ab(s)/.033)**.25+rad(eps,s,0)+.01)
        if CASE=='metal':       # one aluminium box: lids and sides joined round the edge
            for q in (LT,LB): e=q.reshape(ny,nx); e=np.concatenate([e[0],e[-1],e[:,0],e[:,-1]]); lk.append((e,np.full(e.size,SIDE),np.full(e.size,k*t/2)))
    if GW: np.add.at(d,pins,GW)
    r=[B.tocoo().row]; c=[B.tocoo().col]; v=[B.tocoo().data]
    for u,w,g in lk: r+=[u,w]; c+=[w,u]; v+=[-g,-g]; np.add.at(d,u,g); np.add.at(d,w,g)
    r.append(np.arange(M)); c.append(np.arange(M)); v.append(d); return sp.coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(M,M)).tocsr()
AG=6; jy,ix=np.divmod(np.arange(P),nx); g2=(jy//AG)*((nx-1)//AG+1)+ix//AG; ng=g2.max()+1
agg=np.concatenate([g2]*nl+[g2+ng,g2+2*ng,[3*ng,3*ng+1]]); R=sp.csr_matrix((np.ones(M),(agg,np.arange(M))),shape=(3*ng+2,M)); RT=R.T.tocsr()
def cg(S,q,x,tol):
    lu=spl.splu((R@S@RT).tocsc()); D=1/S.diagonal()
    x,i=spl.cg(S,q,x0=x,tol=tol,atol=0,maxiter=40000,M=spl.LinearOperator((M,M),matvec=lambda r:D*r+RT@lu.solve(R@r))); assert i==0; return x
def src(p):
    q=np.zeros(M)
    for z,w in p.items():
        if z in m.cells and w: li,cl=m.cells[z]; np.add.at(q,[li*P+j*nx+i for j,i in cl],w/len(cl))
    q[:P]+=.3/P; return q            # tracks and plug contacts, spread evenly
RJ=dict(bt.RTH_J); RJ.update({'SS36':20,'SS34':20,'NCV8402AD':30,'STM32F103C8T6':25})
val={f.GetReference():f.GetValue() for f in bd.GetFootprints()}
def show(tag,x,p):
    j={r:TA+x[[li*P+a*nx+i for a,i in cl]].mean()+p.get(r,0)*RJ.get(val[r],10) for r,(li,cl) in m.cells.items()}
    s=lambda rs:' '.join(f'{r}:{j[r]:.0f}' for r in rs)
    print(f"{Y} {CASE} wires{GW*1e3:.0f} out{TA:.0f} cell{C*1e3:.2f} {tag} | {sum(p.values())+.3:.2f}W D46={p['D46']:.2f}W | board {TA+x[:P].mean():.0f} air {TA+x[AIR]:.0f} lid {TA+x[LT].max():.0f} | {s(['D46','D47','D48','D49'])} | {s(['Q1','Q2','Q3','Q4','Q5','Q6'])} | {s(['U1','U102','U14','U4','U2','D9','D201','Q101','C22','C63','C68'])}",flush=True)
x=np.full(M,20.); st={}
for ld in LOADS:
    pull=ld.startswith('pull:'); p=losses(ld.split(':')[-1]); q=src(p)
    if pull:                                  # from the first load's steady state, minutes at this load
        x1=st[LOADS[0]].copy(); S=build(st[ld.split(':')[-1]]); cap_=np.zeros(M); cu=[35e-6,15.2e-6,15.2e-6,35e-6]
        for l in range(4): cap_[l*P:(l+1)*P]=A*(1.85e6*1.6e-3/4+3.45e6*cu[l]*(m.cover[l].ravel()>0))
        cap_[:P]+=A*1200.; cap_[LT]=cap_[LB]=A*1.6e6*t; cap_[AIR]=.8; cap_[SIDE]=.65*.033*1.6e6*t; now=0          # parts: about 30 g, 1 J/gK
        for dt,n in ((2.5,4),(5,4),(10,3),(60,4)):
            Z=S+sp.diags(cap_/dt)
            for _ in range(n): x1=cg(Z,q+cap_/dt*x1,x1,1e-6); now+=dt
            show(f'after {now:.0f} s of {ld[5:]}',x1,p)
        continue
    for it in range(12):
        S=build(x); y=cg(S,q,x,1e-6 if it<3 else 1e-7); e=np.abs(y-x)[:N].max(); x=y
        if e<.15: break
    d=S.dot(np.ones(M)); print(f'#  {it+1} rounds, last change {e:.2f} C, heat out {d.dot(x):.2f} of {q.sum():.2f} W, {time.time()-t0:.0f}s'); st[ld]=x.copy(); show(ld,x,p)
