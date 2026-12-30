# board_thermal.py's model with every net's copper kept apart: no copper conduction across an isolation gap
import os,sys,time,types; W=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*5))
sys.path[:0]=[W+'/scripts/kicad9']; import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, pcbnew
from PIL import Image, ImageDraw
src=open(W+'/firmware/tools/board_thermal.py').read()
def rep(a,b):
    global src; assert src.count(a)==1,a; src=src.replace(a,b)
rep("        link(idx[L][:, :-1], idx[L][:, 1:], 2 * s[:, :-1] * s[:, 1:] / (s[:, :-1] + s[:, 1:]))\n        link(idx[L][:-1, :], idx[L][1:, :], 2 * s[:-1, :] * s[1:, :] / (s[:-1, :] + s[1:, :]))",
"""        q = NET[L]; f = K_FR4_XY * total / nl
        link(idx[L][:, :-1], idx[L][:, 1:], np.where(q[:, :-1] == q[:, 1:], 2 * s[:, :-1] * s[:, 1:] / (s[:, :-1] + s[:, 1:]), f))
        link(idx[L][:-1, :], idx[L][1:, :], np.where(q[:-1, :] == q[1:, :], 2 * s[:-1, :] * s[1:, :] / (s[:-1, :] + s[1:, :]), f))""")
rep("            self.cover = np.array([raster(filled, b.GetLayerName(i), nx, ny) for i in ids])","            NET[:] = netmap(b, ids, nx, ny, x0, y0); self.cover = np.array([(n > 0).astype(float) for n in NET])")
bt=types.ModuleType('bt'); bt.__file__=W+'/firmware/tools/board_thermal.py'
def netmap(b,ids,nx,ny,x0,y0):
    S=4; out=[]; k=S/(bt.CELL*1e9); X,Y=x0*1e9,y0*1e9
    def poly(d,ps,v):
        for i in range(ps.OutlineCount()):
            o=ps.Outline(i); pts=[((o.CPoint(j).x-X)*k,(o.CPoint(j).y-Y)*k) for j in range(o.PointCount())]
            if len(pts)>2: d.polygon(pts,fill=v)
    for l in ids:
        im=Image.new('I',(nx*S,ny*S),0); d=ImageDraw.Draw(im)
        for z in b.Zones():
            if z.IsOnLayer(l): poly(d,z.GetFilledPolysList(l),z.GetNetCode()+1)
        def item(it):
            s=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s,l,0,5000,pcbnew.ERROR_INSIDE); poly(d,s,it.GetNetCode()+1)
        for t in b.GetTracks():
            if t.IsOnLayer(l): item(t)
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.IsOnLayer(l): item(p)
        a=np.asarray(im)[S//2::S,S//2::S][:ny,:nx].copy(); a[0,:]=a[-1,:]=0; a[:,0]=a[:,-1]=0; out.append(a)
    return out
class CG:
    def __init__(self,m): self.m=m.tocsr(); self.M=sp.diags(1/self.m.diagonal())
    def solve(self,b):
        x,info=spl.cg(self.m,b,tol=1e-6,atol=0,maxiter=30000,M=self.M); assert info==0,info; return x
bt.NET=[]; bt.netmap=netmap; exec(compile(src,'bt','exec'),bt.__dict__); 
class L: csc_matrix=sp.csc_matrix
bt.spl=types.SimpleNamespace(splu=CG,spsolve=spl.spsolve); bt.RTH_J.update({'SS36':20.0,'ES1D':20.0})
if __name__=='__main__':
    b,name=sys.argv[1:3]; h=float(sys.argv[3]); cases=sys.argv[4].split(','); t=time.time()
    m=bt.Model(b,h); print(f'# {name} h={h} set up {time.time()-t:.0f}s',flush=True)
    for c in cases:
        case,mh=c.split(':'); p=bt.losses(case,float(mh))
        if 'U3' not in m.cells: p['U14']+=p.pop('U3')
        r=m.rise(p); f=lambda rs:' '.join(f'{x}:{r[x][2]:.0f}' for x in rs if x in r)
        print(f"{name} h{h:.0f} {case} {mh}mH total {sum(p.values()):.1f}W mean {m.mean:.0f} | {f(['D46','D47','D48','D49'])} | {f(['D42','D43'])} | {f(['Q%d'%i for i in range(1,9)])} | {f(['Q101','U2','U4','U3','U14','D9','D7','U1'])}",flush=True)
