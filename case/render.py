"""render.py <three.js package folder> <out folder> [name ...]: each case with its board in it, apart and closed.   (CadQuery, playwright)"""
import http.server, json, os, sys, tempfile, threading
import cadquery as cq
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case as C, check
THREE, OUT = map(os.path.abspath, sys.argv[1:3])
PAGE = """<style>body{margin:0}</style><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';
const M=await(await fetch('/m.json')).json(), W=2000,H=1440, r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H); r.setScissorTest(true); document.body.append(r.domElement);
const V=[[1,-150,-330,250],[1,190,330,-230],[0,-150,-330,190],[0,190,330,190]];
V.forEach(([apart,ex,ey,ez],i)=>{const s=new T.Scene(); s.background=new T.Color(0xffffff); s.add(new T.HemisphereLight(0xffffff,0x9a9a9a,1.7)); const l=new T.DirectionalLight(0xffffff,2.2); 
 for(const m of M){const g=new T.BufferGeometry(); g.setAttribute('position',new T.Float32BufferAttribute(m.v,3)); g.computeVertexNormals(); const o=new T.Mesh(g,new T.MeshStandardMaterial({color:m.c,roughness:.65,metalness:.05})); o.position.z=apart*m.d; s.add(o)}
 const c=new T.PerspectiveCamera(26,W/H,10,3000); c.up.set(0,0,1); const t=new T.Vector3(77,-80,apart?4:10), e=new T.Vector3(ex,-ey*-1,ez).multiplyScalar(apart?1.12:1); c.position.copy(t).add(e); c.lookAt(t); l.position.copy(c.position).add(new T.Vector3(-150,100,ez>0?200:-200)); l.target.position.copy(t); s.add(l,l.target);
 const x=i%2*W/2,y=i<2?H/2:0; r.setViewport(x,y,W/2,H/2); r.setScissor(x,y,W/2,H/2); r.render(s,c)}); document.title='ok';
</script>"""


def mesh(shape, col, d=0):
    v, t = shape.val().tessellate(.1, .3); return dict(v=[round(k, 3) for f in t for i in f for k in v[i].toTuple()], c=col, d=d)


tmp = tempfile.mkdtemp(); os.symlink(THREE, tmp + '/three'); open(tmp + '/index.html', 'w').write(PAGE)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=tmp, **k)

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for name in sys.argv[3:] or [k for k, v in C.SPECS.items() if not v.get('mockup')]:
        c = C.Case(name); key = c.s['boards'][0]; brd = C.DATA[key]; up = 0 if not c.frame else -28
        m = [mesh(q, 0x8f979d if 'lid' in k else 0x5d656b, {'shell': 45, 'lid': -40, 'lid-bottom': -58, 'lid-top': 42}.get(k, 0)) for k, q in c.parts().items()]
        m.append(mesh(cq.Workplane('XY').polyline([(x, -y) for x, y in brd['outline']]).close().extrude(1.6), 0x1f6b3a, up))
        m += [mesh(check.solid(q), 0xd8cf5a if n == 'header' else 0x2a7a48 if n == 'daughterboard' else 0x26282b, up) for n, q in check.things(key, c.s.get('mockup')).items()]
        json.dump(m, open(tmp + '/m.json', 'w')); g = b.new_page(viewport=dict(width=2000, height=1440)); g.on('pageerror', lambda e: print(e))
        g.goto(f'http://127.0.0.1:{srv.server_port}/'); g.wait_for_function("document.title=='ok'", timeout=90000); g.screenshot(path=os.path.join(OUT, name + '.png')); g.close(); print(name)
    b.close()
