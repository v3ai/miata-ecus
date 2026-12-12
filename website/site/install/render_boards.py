"""usage, from the repo root: render_boards.py <folder of board models> <three.js 0.160.0 package> <out> <9697,8993,...> <whole,map,jumper,plugs,edge>
Close-ups and top views of the ordered boards for the installation guides (README.md)"""
import sys,os,json,time,re
sys.path.insert(0,'scripts'); import annotate as A
from playwright.sync_api import sync_playwright
D,T3,O,keys,shots=sys.argv[1:6]; os.makedirs(O,exist_ok=True); A.VIEWER=D; srv,port=A.serve_viewer()
def cdn(r):
    f=os.path.join(T3,r.request.url.split('three@0.160.0/')[1]); r.fulfill(path=f,content_type='application/javascript') if os.path.exists(f) else r.abort()
EXTRA=r"""
async ({year}) => {
 const v=window.__v,T=v.THREE,mb=v.PCBS['mb'+year]; if(v.ex) v.ex.removeFromParent();
 const g=v.ex=new T.Group(); mb.group.add(g); mb.group.updateWorldMatrix(true,true);
 const P=r=>{const p=v.parts.find(q=>q.pcb===mb&&q.ref===r); const b=p.box.clone(); const o=mb.group.position; b.translate(o.clone().negate()); return b;};
 const mat=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.45,clearcoat:.3,...o});
 const add=(geo,m,p)=>{const q=new T.Mesh(geo,m); if(p)q.position.set(...p); q.castShadow=q.receiveShadow=true; g.add(q); return q;};
 const tube=(pts,r,m)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p)),false,'centripetal'),120,r,20),m);
 // the barb: the sensor's vertices nearest the board's centre
 const u=P('U2'); const bb=new T.Box3(), w=new T.Vector3(), inv=mb.group.matrixWorld.clone().invert();
 mb.group.traverse(o=>{ if(!o.isMesh||o.parent===g) return; const a=o.geometry.attributes.position; for(let i=0;i<a.count;i++){ w.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
   if(w.x>u.min.x-.5&&w.x<u.min.x+4&&w.z>u.min.z&&w.z<u.max.z&&w.y>2) bb.expandByPoint(w);} });
 const c=bb.getCenter(new T.Vector3()), tip=u.min.x; v.barb=[c.x,c.y,c.z,bb.min.toArray(),bb.max.toArray()];
 const hose=mat(0xd42a1e,{roughness:.6}), R=3.6, hx=tip+7.5;
 const h=new T.Group(); h.name='hose'; g.add(h);
 const ho=tube([[hx,c.y,c.z],[tip+2,c.y,c.z],[tip-8,c.y,c.z],[tip-17,c.y+.6,c.z+4],[tip-20,c.y+1,c.z+14],[tip-20,c.y+1,c.z+60]],R,hose);
 const nyl=mat(0xf4f1e6,{roughness:.5}); const zx=tip+3.6;
 const z1=add(new T.CylinderGeometry(R+.75,R+.75,2.6,40),nyl,[zx,c.y,c.z]); z1.rotation.z=Math.PI/2;
 const hd=add(new T.BoxGeometry(4.2,4,4.8),nyl,[zx,c.y+R+1.6,c.z]); const tl=add(new T.BoxGeometry(2.4,9,1.1),nyl,[zx,c.y+R+6,c.z-.6]); tl.rotation.x=-.25;
 // jumper cap on STOCK
 const j=P('JP1'), jc=j.getCenter(new T.Vector3()); const cap=add(new T.BoxGeometry(5.0,6.2,2.5),mat(0xd42a1e),[jc.x-1.27,7.4,jc.z]);
 // sensor plug and USB cable
 const k=P('J2'),kc=k.getCenter(new T.Vector3()), blk=mat(0x1b1b1d,{roughness:.6}), dark=mat(0x2b2b2e);
 const plug=add(new T.BoxGeometry(10.2,8.6,13),mat(0x2a2a2d,{roughness:.55}),[kc.x,6.4,k.max.z+5]);
 tube([[kc.x,6.4,k.max.z+9],[kc.x,6.4,k.max.z+20],[kc.x-2,6.4,k.max.z+40],[kc.x-4,6.4,k.max.z+80]],3.6,mat(0x3a3a3e,{roughness:.8}));
 const s=P('J4'),sc=s.getCenter(new T.Vector3()); add(new T.BoxGeometry(8.4,2.6,6),mat(0xc9ccd0,{metalness:1,roughness:.3}),[sc.x,3.2,s.max.z+1]);
 add(new T.CapsuleGeometry(3.2,5.6,8,20),blk,[sc.x,3.4,s.max.z+12]).rotation.z=Math.PI/2; const bd=add(new T.BoxGeometry(11.6,6.2,18),blk,[sc.x,3.4,s.max.z+12.6]); tube([[sc.x,3.4,s.max.z+20],[sc.x,3.4,s.max.z+36],[sc.x,3.4,s.max.z+70]],2,blk);
 v.names={hose:[ho,z1,hd,tl],cap:[cap]}; v.P=P; v.mbp=mb.group.position.toArray(); return {barb:v.barb,mbp:v.mbp};
}"""
CAM=r"""
({year,at,from,fov,top}) => { const v=window.__v,T=v.THREE,mb=v.PCBS['mb'+year]; v.stopAnim(); const o=mb.group.position;
 v.scene.environment = top ? v.flatEnv : v.studio;
 v.controls.enableDamping=false; v.controls.maxDistance=1e6; v.controls.minDistance=1; v.camera.fov=fov; v.controls.target.set(at[0]+o.x,at[1]+o.y,at[2]+o.z); v.camera.position.set(from[0]+o.x,from[1]+o.y,from[2]+o.z);
 const d=v.camera.position.distanceTo(v.controls.target); v.camera.near=Math.max(1,d-260); v.camera.far=d+400; v.camera.updateProjectionMatrix(); v.controls.update(); v.camera.updateMatrixWorld(true);
 v.renderer.shadowMap.needsUpdate=true; v.requestRender();
 const cv=document.getElementById('c').getBoundingClientRect(); const px=(x,y,z)=>{const p=new T.Vector3(x,y,z).project(v.camera); return [cv.left+(p.x+1)/2*cv.width,cv.top+(1-p.y)/2*cv.height];};
 const r={}; for(const p of v.parts) if(p.pcb===mb||['D3','SW1','SW2','U1'].includes(p.ref)){ const c=p.box.getCenter(new T.Vector3()); r[(p.pcb===mb?'':'d:')+p.ref]=px(c.x,p.box.max.y,c.z);} 
 r.holes=(mb.holes||[]).map(([x,y])=>px(o.x+x-mb.centre[0],o.y+1.6,o.z+y-mb.centre[1])); const W=mb.size, e0=px(o.x-W[0]/2,o.y,o.z+80), e1=px(o.x+W[0]/2,o.y,o.z+80); r.mm={left:e0[0],px:(e1[0]-e0[0])/W[0]}; return r; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':2400,'height':1800}); pg.route('https://cdn.jsdelivr.net/**',cdn)
    def idx(route):
        s=open(D+'/index.html',encoding='utf-8').read(); i=s.rindex('</script>'); route.fulfill(body=s[:i]+A.EXPORT+s[i:],content_type='text/html; charset=utf-8')
    pg.route('**/index.html',idx); pg.on('pageerror',lambda e:print('ERR',e)); pg.goto(f'http://127.0.0.1:{port}/index.html')
    pg.wait_for_function("document.getElementById('loading').hidden",timeout=600000); pg.add_style_tag(content=A.CSS.replace('#eeede8','#ffffff')); time.sleep(3)
    pg.evaluate("()=>{window.__v.studio=window.__v.scene.environment}")
    for k in keys.split(','):
        geo=pg.evaluate(A.VIEW_JS,{'year':k,'bare':False}); time.sleep(6)
        print(k,json.dumps(pg.evaluate(EXTRA,{'year':k})),flush=True)
        SH={'whole':dict(at=[0,0,4],from_=[0,1010,4.05],fov=11.6,top=True,ex=False),
            'map':dict(at=[33,5,61],from_=[4,62,128],fov=30,top=False,ex=True),
            'jumper':dict(at=[-22,3,65],from_=[-22,104,92],fov=20,top=False,ex=True),
            'plugs':dict(at=[-14,0,80],from_=[-52,84,186],fov=32,top=False,ex=True),
            'edge':dict(at=[0,0,60],from_=[0,700,60.05],fov=10.6,top=True,ex=False)}
        for n in shots.split(','):
            s=SH[n]; pg.evaluate("(x)=>{window.__v.ex.visible=x}",s['ex']); r=pg.evaluate(CAM,dict(year=k,at=s['at'],from_=0,fov=s['fov'],top=s['top'],**{'from':s['from_']})); time.sleep(9)
            pg.screenshot(path=f'{O}/{k}_{n}.png',timeout=300000); json.dump(r,open(f'{O}/{k}_{n}.json','w')); print(k,n,flush=True)
    b.close()
