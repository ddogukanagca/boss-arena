"""Arenalar: 3D sahne -> ışık + sis -> düşük çözünürlük -> titrek (dither) piksel renk.
Kullanım: blender -b --factory-startup --python arenalar.py -- [katedral|aybahcesi|orman ...] [hizli]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from cekirdek import *
W, H = 640, 360
S = {}
def ton(h, k): return tuple(min(1, x*k) for x in hexrgb(h))
class Sahne(Geo):
    """m = (renk, ışıma). Yüz başına küçük renk oynaması piksel dokusu verir."""
    def ekle(s, pts, faces, mat, smooth=True): super().ekle(pts, faces, mat, smooth)
    def tas(s, c, b, renk, R=np.eye(3), oyna=.16, t=0, daral=1., is_=0.):
        k = 1 + oyna*(rastgele(c[0]*3.1, c[1]*5.7, c[2]*7.3, t)-.5)*2; s.kutu(np.asarray(c,float), b, (ton(renk,k), is_), R, daral)
    def duvar(s, x0, x1, y, z0, z1, renk, en=.9, boy=.42, der=.4, delik=None, t=0):
        z = z0; r = 0
        while z < z1-.01:
            x = x0 - (en/2 if r % 2 else 0)
            while x < x1:
                a, b = max(x,x0), min(x+en,x1); m = ((a+b)/2, z+boy/2)
                if b-a > .08 and not (delik and delik(*m)): s.tas((m[0], y+.10*rastgele(a,z,t), m[1]), (b-a-.035, der, boy-.035), renk, t=t)
                x += en
            z += boy; r += 1
    def zemin(s, x0, x1, y0, y1, renk, en=1.0, boy=.7, hali=None, t=0, oyna=.14, ara=.03):
        y = y0; r = 0
        while y < y1:
            x = x0 - (en/2 if r % 2 else 0)
            while x < x1: c = renk if not hali or not hali(x+en/2, y+boy/2) else hali(x+en/2, y+boy/2); s.tas((x+en/2, y+boy/2, -.10+.035*rastgele(x,y,t)), (en-ara, boy-ara, .2), c, oyna=oyna, t=t); x += en
            y += boy; r += 1
        s.tas(((x0+x1)/2,(y0+y1)/2,-.16), (x1-x0,y1-y0,.16), "08070e", oyna=0)
    def sutun(s, x, y, r, h, renk, kirik=False, n=10):
        M = (hexrgb(renk),0.); k = (ton(renk,1.2),0.); X, Y = V(1,0,0), V(0,1,0)
        s.tas((x,y,.16), (r*2.9,r*2.9,.32), renk); s.tas((x,y,.42), (r*2.5,r*2.5,.22), renk); z = .5; i = 0
        while z < h: b = min(.8,h-z); m = (ton(renk,1+.22*(rastgele(x,y,i)-.5)),0.); s.loft([(V(x,y,z),X,Y,r,r),(V(x,y,z+b-.04),X,Y,r*.99,r*.99)], m, n, False); z += b; i += 1
        if not kirik: s.tas((x,y,h+.12), (r*2.5,r*2.5,.24), renk); s.tas((x,y,h+.34), (r*3,r*3,.22), renk)
        else: s.loft([(V(x,y,h-.1),X,Y,r,r),(V(x+.1,y,h+r*1.1),X,Y,r*.35,r*.5)], M, n, False)
    def kemer(s, x, y, en, z0, yuk, renk, kal=.34, der=.5, n=11, kirik=()):
        """sivri (gotik) kemer taşları"""
        for yon in (-1,1):
            for i in range(n):
                if (yon,i) in kirik: continue
                p = [V(x+yon*en/2*(1-(1-math.cos(t*math.pi/2))), y, z0+yuk*math.sin(t*math.pi/2)**.85) for t in (i/n,(i+1)/n)]; d = norm(p[1]-p[0]); R = np.column_stack([np.cross(V(0,1,0),d), V(0,1,0), d]); s.tas((p[0]+p[1])/2, (kal,der,np.linalg.norm(p[1]-p[0])*.97), renk, R)
    def agac(s, p, yon, r, boy, renk, der=4, t=0, yaprak=None, egri=.35, dal=2):
        pts, rr = [p], [r]; d = norm(yon)
        for i in range(5): d = norm(d+V(*(rastgele(t,i,k)-.5 for k in (1,2,3)))*egri); pts.append(pts[-1]+d*boy/5); rr.append(r*(1-.55*(i+1)/5))
        s.boru(pts, rr, (ton(renk,.85+.3*rastgele(t)),0.), 9 if r > .2 else 6, smooth=False)
        if der:
            for k in range(dal): i = 5 if k == 0 else 3+k % 2; u = norm(d+V(*(rastgele(t,k,q)-.5 for q in (4,5,6)))*1.9); s.agac(pts[i], u, rr[i]*.8, boy*.72, renk, der-1, t*3.7+k+1, yaprak, egri, dal)
        if yaprak and der <= 1:
            for k in range(yaprak[1]): q = pts[-1]+V(*(rastgele(t,k,j)-.5 for j in (7,8,9)))*boy*.9; a = rastgele(t,k)*6.28; b = yaprak[2]; u = V(math.cos(a),.2,math.sin(a))*b; w = V(-math.sin(a),.3,math.cos(a))*b*.6; super().ekle([q-u,q-w,q+u,q+w], [(0,1,2,3)], (ton(yaprak[0],.7+.6*rastgele(t,k,1)), yaprak[3] if len(yaprak) > 3 else 0.), False)
    def parla(s, pts, mat): s.ekle(pts, [tuple(range(len(pts)))], mat, False)
def lamba(p, renk, guc, r=.3, tip="POINT"):
    l = bpy.data.lights.new("l", tip); l.color = lin(hexrgb(renk)); l.energy = guc
    if tip == "POINT": l.shadow_soft_size = r
    o = bpy.data.objects.new("l", l); o.location = tuple(p); SAHNE["s"].collection.objects.link(o); return o
def gunes(yon, renk, guc):
    from mathutils import Vector
    o = lamba((0,0,0), renk, guc, tip="SUN"); o.data.angle = .01; o.rotation_euler = Vector(yon).to_track_quat("Z","Y").to_euler()
def sahne_kur(dunya, dguc, sis, s0, s1, sg=1., hedef=2.5, egim=9, uzak=24):
    """sis: kamera uzaklığı s0..s1 arası bu renge karışır"""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; SAHNE.update(s=s); s.render.engine = "BLENDER_EEVEE"; s.render.filter_size = .4; s.eevee.taa_render_samples = 24
    s.view_settings.view_transform = "Standard"; s.render.image_settings.color_mode = "RGBA"; s.render.resolution_x, s.render.resolution_y = W, H
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*lin(hexrgb(dunya)),1); b.inputs[1].default_value = dguc
    c = bpy.data.cameras.new("k"); c.sensor_width = 36; c.lens = 36*uzak/(W*PX); k = bpy.data.objects.new("k", c); s.collection.objects.link(k); s.camera = k; a = math.radians(egim); k.location = (0,-uzak*math.cos(a),hedef+uzak*math.sin(a)); k.rotation_euler = (math.pi/2-a,0,0)
    m = bpy.data.materials.new("hepsi"); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); at = N.new("ShaderNodeAttribute"); at.attribute_name = "renk"; ai = N.new("ShaderNodeAttribute"); ai.attribute_name = "isima"
    d = N.new("ShaderNodeBsdfPrincipled"); L.new(at.outputs[0], d.inputs["Base Color"]); d.inputs["Roughness"].default_value = .75; L.new(at.outputs[0], d.inputs["Emission Color"]); L.new(ai.outputs["Fac"], d.inputs["Emission Strength"])
    e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(hexrgb(sis)),1); cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = s0, s1, sg; L.new(cd.outputs["View Distance"], mr.inputs[0])
    mn = N.new("ShaderNodeMath"); mn.operation = "SUBTRACT"; mn.use_clamp = True; L.new(mr.outputs[0], mn.inputs[0]); L.new(ai.outputs["Fac"], mn.inputs[1]); x = N.new("ShaderNodeMixShader"); L.new(mn.outputs[0], x.inputs[0]); L.new(d.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); SAHNE["m"] = m
def kat(G, ad="o"):
    me = bpy.data.meshes.new(ad); me.from_pydata(G.v, [], G.f); n = len(me.loops); R = np.ones((n,4), np.float32); I = np.zeros(n, np.float32); i = 0
    for f, (r, e) in zip(G.f, G.m): R[i:i+len(f),:3] = lin(r); I[i:i+len(f)] = e; i += len(f)
    me.attributes.new("renk","FLOAT_COLOR","CORNER").data.foreach_set("color", R.ravel()); me.attributes.new("isima","FLOAT","CORNER").data.foreach_set("value", I)
    me.polygons.foreach_set("use_smooth", G.sm); me.materials.append(SAHNE["m"]); me.update(); o = bpy.data.objects.new(ad, me); SAHNE["s"].collection.objects.link(o); return o
def bulanik(a, r):
    for ax in (0,1):
        for _ in range(3):
            p = np.pad(a, [(r+1,r) if i == ax else (0,0) for i in range(3)], mode="edge"); c = np.cumsum(p, axis=ax); n = a.shape[ax]; u = np.take(c, np.arange(2*r+1, 2*r+1+n), ax); l = np.take(c, np.arange(0, n), ax); a = (u-l)/(2*r+1)
    return a
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def bitir(yol, huzme=(), renkk=1.12, golge="1a1030", seviye=26, parlak=.55):
    s = SAHNE["s"]; s.render.filepath = GEC; bpy.ops.render.render(write_still=True); a = oku(GEC)[...,:3]; yy, xx = np.mgrid[0:H,0:W]
    for x0, x1, x2, x3, r, g in huzme:                                  # ışık huzmesi: üstte x0-x1, altta x2-x3
        t = yy/H; l, q = x0+(x2-x0)*t, x1+(x3-x1)*t; u = np.clip((xx-l)/(q-l),0,1); k = np.sin(u*math.pi)**1.5*(1-t)**.8*g; a = a + k[...,None]*np.array(hexrgb(r))*(1-a*.6)
    p = np.clip(a-.55,0,1)*1.6; a = a + (bulanik(p,4)*.8+bulanik(p,16)*1.1)*parlak
    l = a.mean(-1,keepdims=True); a = l+(a-l)*renkk; a = np.array(hexrgb(golge))*.22*(1-np.clip(l*3,0,1)) + a
    a *= (1-.42*np.clip(((xx-W/2)/(W*.62))**2+((yy-H*.55)/(H*.80))**2,0,1))[...,None]
    a = np.clip(np.round((np.clip(a,0,1) + BAYER[yy % 4, xx % 4][...,None]/seviye*.8)*seviye)/seviye,0,1); yaz(np.dstack([a,np.ones((H,W))]), yol)
def on_plan(G, yol, renk="07060c"):
    """öndeki karanlık siluetler (oyunda bulanık ve paralaks kayar)"""
    s = SAHNE["s"]; gizli = [o for o in s.collection.objects if o.type == "MESH"]; [setattr(o,"hide_render",True) for o in gizli]; o = kat(G,"on"); s.render.film_transparent = True; s.render.filepath = GEC; bpy.ops.render.render(write_still=True); a = oku(GEC); m = a[...,3] > .5
    c = np.zeros_like(a); c[m,:3] = np.clip(np.array(hexrgb(renk))+a[m,:3]*.25,0,1); c[m,3] = 1; yaz(c, yol); bpy.data.objects.remove(o); s.render.film_transparent = False; [setattr(o,"hide_render",False) for o in gizli]
AR = os.path.join(KLASOR,"arenas")
def alevcik(G, p, b):
    for k, (m, w) in enumerate((("f2581d",1),("ffb52e",.66),("fff3b0",.34))): G.parla([V(*p)+V(x*b*w,-.03*k,z*b*w) for x, z in ((-.32,0),(.32,0),(.36,.45),(.12,.8),(.05,1.3),(-.14,.8),(-.36,.5))], (hexrgb(m),2.2))
def mangal(G, x, y, h=1.2, b=1., guc=160):
    X, Y = V(1,0,0), V(0,1,0); m = (hexrgb("2c2a38"),0.); [G.boru([V(x+.34*math.cos(a),y+.34*math.sin(a),0), V(x,y,h*.75), V(x+.2*math.cos(a),y+.2*math.sin(a),h)], .045, m, 5) for a in (.5,2.6,4.7)]
    G.loft([(V(x,y,h-.1),X,Y,.12,.12),(V(x,y,h+.04),X,Y,.36,.36),(V(x,y,h+.22),X,Y,.46,.46)], m, 10); alevcik(G, (x,y-.1,h+.15), .62*b); lamba((x,y-.5,h+.9), "ff8a3a", guc)
def kapi_kanat(G, en, boy, aci, yan, y, cizici):
    """kanat yerel x 0..en; menteşe dışta"""
    G2 = Sahne(); cizici(G2, en, boy); R = Rz(aci*yan); P = np.array(G2.v)*V(-yan,1,1); P = (R@P.T).T+V(yan*en,y,0); b = len(G.v); G.v.extend(P.tolist())
    for f, m, sm in zip(G2.f, G2.m, G2.sm): G.f.append([b+i for i in (f if yan < 0 else f[::-1])]); G.m.append(m); G.sm.append(sm)

# ================= 1. YANIK KATEDRAL =================
def katedral_savas():
    sahne_kur("38284c", .8, "3a1826", 24, 52, .88); G = Sahne(); T = "5d5468"
    hali = lambda x, y: ("7c2230" if abs(x) < 1.75 else "a5692e") if abs(x) < 2.15 and rastgele(x,y,3) > .14 else None
    G.zemin(-15,15,-9,13,"4c465a",1.1,.8,hali)
    for x in (-9.2,-5.3,5.3,9.2): G.sutun(x,5.0,.48,6.6,T,kirik=(x == 9.2)); G.sutun(x,9.5,.44,6.6,T)
    for x in (-7.25,7.25): G.kemer(x,5.0,3.9,6.9,2.6,T,kirik=((1,4),(1,5),(1,6)) if x > 0 else ()); G.kemer(x,9.5,3.9,6.9,2.6,T)
    G.kemer(0,9.5,10.6,6.9,4.8,T,.5,n=16)
    pen = lambda x, z: (x*x+(z-6.0)**2 < 2.75**2) or any(abs(x-c) < .62 and 1.6 < z < 4.9+.5*(1-abs(x-c)/.62) for c in (-6.6,-4.4,4.4,6.6)); G.duvar(-13,13,12.6,0,12,T,.95,.46,.5,pen)
    c = V(0,12.35,6.0); m = (hexrgb("2a2434"),0.)                        # gül pencere
    for r in (2.75,1.75,.72): G.boru([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,2*math.pi,33)], .13, m, 6)
    for k in range(12): a = math.pi*k/6; G.boru([c+V(math.cos(a)*.72,0,math.sin(a)*.72), c+V(math.cos(a)*2.7,0,math.sin(a)*2.7)], .075, m, 5); G.boru([c+V(math.cos(a+.26+.2*math.cos(q))*(2.25+.36*math.sin(q)),0,math.sin(a+.26+.2*math.cos(q))*(2.25+.36*math.sin(q))) for q in np.linspace(0,6.28,11)], .05, m, 4)
    for k in range(12):
        for r0, r1, i in ((.72,1.75,0),(1.75,2.7,1)):
            if rastgele(k,i,8) < .20: continue
            a0, a1 = math.pi*k/6, math.pi*(k+1)/6; cm = ("ff8a2e","d8402a","ffc04a","a8283a","ffa83e")[(k*2+i*3) % 5]; G.parla([c+V(math.cos(a)*r,.12,math.sin(a)*r) for a, r in ((a0,r0),(a0,r1),((a0+a1)/2,r1*1.02),(a1,r1),(a1,r0))], (hexrgb(cm),1.25))
    G.parla([c+V(math.cos(a)*.7,.12,math.sin(a)*.7) for a in np.linspace(0,6.28,12)], (hexrgb("fff0b8"),1.7))
    for x in (-6.6,-4.4,4.4,6.6):
        for k in range(7): z = 1.65+k*.5; rastgele(x,k) > .25 and G.parla([V(x-.6,12.5,z),V(x+.6,12.5,z),V(x+.6,12.5,z+.47),V(x-.6,12.5,z+.47)], (hexrgb(("b8452c","e08a34","8c2c44")[k % 3]),.85))
    G.parla([V(-30,20,-2),V(30,20,-2),V(30,20,20),V(-30,20,20)], (hexrgb("8a3226"),.75))
    for k, (w, z) in enumerate(((5.6,.15),(4.4,.45),(3.2,.75))): G.tas((0,9.9+.5*k,z), (w,2.4,.3), "5a5064", oyna=.05)   # taht
    G.tas((0,11.2,1.6),(1.6,1.1,1.2),"3c3648"); G.tas((0,11.6,3.1),(1.7,.35,3.2),"352f42",daral=.8)
    for x in (-.78,.78): G.tas((x,11.1,2.3),(.28,1.1,.3),"8a6a34"); G.boru([V(x,11.6,4.4),V(x*1.15,11.6,5.2),V(x*.9,11.6,5.9)],[.12,.08,.01],(hexrgb("8a6a34"),0.),5)
    G.boru([V(0,11.6,4.5),V(0,11.6,6.4)],[.14,.01],(hexrgb("a88440"),0.),5)
    for x, s in ((-3.4,.2),(3.4,-.3)): mangal(G,x,8.2,1.3,1.2,260)
    for x in (-11,11): mangal(G,x,3.6,1.2,1.,200)
    for x, y, h in ((-7.25,4.9,4.6),(7.25,9.4,5.0),(-3.2,9.4,3.6),(3.2,9.4,4.2)):      # yırtık sancaklar
        g = [[V(x+u*.62+.05*math.sin(q),y-.35+.08*math.sin(q*1.3+u*2),8.2-q*h/9-(.35*rastgele(x,u) if q == 9 else 0)) for u in np.linspace(-1,1,6)] for q in range(10)]; G.levha(g,(hexrgb("8a2434"),0.),tirtik=lambda i,j: i > 6 and rastgele(i,j,x) < .3)
    for x, y in ((-2.2,3.5),(6.9,2.2),(-12,1),(11.8,-1.2),(8.6,6.5)):                    # zincir, moloz
        for k in range(16): G.tas((x+(rastgele(x,k)-.5)*2.2,y+3+(rastgele(x,k,2)-.5)*1.4,.12),(.2+.5*rastgele(x,k,3),.3,.15+.4*rastgele(x,k,4)),T,Rz(rastgele(k)*90)@Rx(rastgele(k,2)*40))
    for x in (-10.8,10.2): [G.boru([V(x+.06*(k % 2),3,11-k*.3),V(x-.06*(k % 2),3,10.72-k*.3)],.055,(hexrgb("3a3848"),0.),5) for k in range(15)]
    for k in range(9):                                                                    # yerdeki kor çatlaklar
        x, y = -11+2.6*k+rastgele(k), 1.5+4*rastgele(k,2)
        for q in range(4): d = V(.5*(rastgele(k,q)-.3),.22*(rastgele(k,q,2)-.5),0); n = V(0,.028,0); p = V(x,y,.05); G.parla([p-n,p+d-n,p+d+n,p+n],(hexrgb("ff6a1e"),1.6)); x += d[0]; y += d[1]
    kat(G); gunes((.15,.75,.75),"ff9a55",1.5); lamba((0,10,6),"ff8a3a",900,1); lamba((0,-6,9),"9a8ae0",1700,2); lamba((-12,-2,7),"5a6ae0",500,2)
    bitir(f"{AR}/katedral_savas.png", [(250,330,90,260,"ff9a4a",.34),(300,380,330,470,"ffb060",.26),(40,90,0,80,"7a7ae8",.16),(540,600,420,540,"ff8a4a",.14)])
    F = Sahne(); F.sutun(-7.5,-6.5,.6,9,"3a3444"); F.sutun(7.4,-6.8,.6,2.0,"3a3444",kirik=True); F.agac(V(5.6,-8,7.5),V(-.2,0,-1),.05,2.0,"302a38",0); [F.tas((x,-8.4,.0+.2*rastgele(x)),(.9,.7,.9*rastgele(x,1)+.3),"3a3444",Rz(40*rastgele(x))) for x in (-6.5,-5.9,5.4,6.0,6.6)]; on_plan(F,f"{AR}/katedral_on.png")
def katedral_giris(ac=0., yol=None):
    sahne_kur("34325a", 1.0, "2c2038", 25, 60, .85); G = Sahne(); T = "5a5468"; G.zemin(-15,15,-9,6,"464258",1.1,.8)
    for k in range(5): G.tas((0,4.2+.62*k,.14+.26*k),(9.4-.7*k,1.3,.28),"625c74",oyna=.06)
    z0 = 1.35; kapi = lambda x, z: abs(x) < 2.3 and z < z0+4.2+2.4*(1-(abs(x)/2.3)**2); G.duvar(-14,14,8.2,0,14,T,.95,.46,.7,kapi)
    for k, e in enumerate((5.1,5.9,6.7)): G.kemer(0,7.7-.25*k,e,z0+3.6,3.0+.38*k,("8a7c62","6a6278","5a5468")[k],.40,.5,14); [G.tas((s*e/2,7.7-.25*k,z0+1.8),(.40,.5,3.7),("8a7c62","6a6278","5a5468")[k]) for s in (-1,1)]
    for s in (-1,1):
        G.sutun(s*5.0,6.6,.5,8.2,T); G.loft([(V(s*5.0,6.6,8.7),V(1,0,0),V(0,1,0),.75,.75),(V(s*5.0,6.6,11.6),V(1,0,0),V(0,1,0),.05,.05)],(hexrgb("4a4560"),0.),6,False); G.sutun(s*9.6,7,.6,9.5,T)
        # diz çökmüş şövalye heykelleri
        x = s*7.3; m = (hexrgb("6e6a80"),0.); G.tas((x,5.4,.6),(1.7,1.4,1.2),"545068"); G.loft([(V(x,5.4,z),V(1,0,0),V(0,1,0),r,r*.8) for z, r in ((1.2,.62),(1.9,.50),(2.7,.42),(3.2,.52),(3.45,.2))],m,9,False); G.kure(V(x-s*.06,5.2,3.72),V(.27,.27,.34),m,smooth=False); [G.kure(V(x+q*.52,5.35,3.2),V(.26,.26,.22),m,smooth=False) for q in (-1,1)]
        G.boru([V(x-s*.2,4.75,1.2),V(x-s*.2,4.75,3.5)],[.09,.12],(hexrgb("8a88a0"),0.),5); G.tas((x-s*.2,4.75,3.1),(.8,.12,.14),"8a88a0"); mangal(G,s*3.7,3.2,1.25,1.15,300)
    def kanat(g, en, boy):                                                # demir kuşaklı ahşap kanat
        for i in range(5): x = en*(i+.5)/5; h = boy+2.35*(1-((en-x)/en)**2) if False else boy+2.3*(1-((en-x)/en)**2); g.tas((x,0,z0+h/2),(en/5-.03,.22,h),"6a3a2a",oyna=.2,t=i)
        for z in (.7,2.3,3.9): g.tas((en*.46,-.14,z0+z),(en*.90,.08,.26),"3a3c50",oyna=.04); [g.kure(V(en*(.12+.19*k),-.2,z0+z),.065,(hexrgb("9a9cb4"),0.),n=6,m=4) for k in range(5)]
        g.boru([V(en*.86+.22*math.cos(a),-.22,z0+1.5+.22*math.sin(a)) for a in np.linspace(0,6.28,13)],.045,(hexrgb("c89a4a"),0.),5); cat = [V(en*.95,-.14,z0+4.8),V(en*.6,-.14,z0+4.1),V(en*.72,-.14,z0+3.3),V(en*.4,-.14,z0+2.7),V(en*.5,-.14,z0+1.8)]
        for a, b in zip(cat,cat[1:]): n = V(.035,0,.02); g.parla([a-n,a+n,b+n,b-n],(hexrgb("ff7a24"),1.8))
    for s in (-1,1): kapi_kanat(G,2.3,4.1,-95*ac*1,s,7.9+.1,kanat)
    G.parla([V(-2.6,14,0),V(2.6,14,0),V(2.6,14,9),V(-2.6,14,9)],(hexrgb("ff7a30"),.3+1.1*ac)); c = V(0,7.8,10.6); [G.boru([c+V(math.cos(a)*r,-.1,math.sin(a)*r) for a in np.linspace(0,6.28,25)],.11,(hexrgb("8a7c62"),0.),5) for r in (1.35,.6)]; [G.boru([c+V(math.cos(k*.785)*.6,-.1,math.sin(k*.785)*.6),c+V(math.cos(k*.785)*1.3,-.1,math.sin(k*.785)*1.3)],.07,(hexrgb("8a7c62"),0.),4) for k in range(8)]; G.parla([c+V(math.cos(a)*1.3,-.05,math.sin(a)*1.3) for a in np.linspace(0,6.2,20)],(hexrgb("c8482a"),.9))
    kat(G); gunes((-.5,-.6,.8),"9aa0f0",2.4); lamba((0,10.5,4),"ff7a30",300+2600*ac,1); lamba((0,5,2.2),"ff7a30",1200*ac+.1,.6); h = [(290,350,250,390,"ff9a4a",.5*ac)] if ac > .05 else []
    bitir(yol or f"{AR}/katedral_giris.png", h+[(60,130,0,120,"8a90f0",.14)])

# ================= 2. AY BAHÇESİ =================
def ay(G, x, z, r, y=40):
    c = V(x,y,z); G.parla([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,6.2,48)],(hexrgb("cfd3f4"),.80)); [G.parla([c+V(a*r+math.cos(t)*b*r,-.2,e*r+math.sin(t)*b*r) for t in np.linspace(0,6.0,14)],(hexrgb("a4a9dc"),.80)) for a, e, b in ((-.35,.25,.20),(.3,-.3,.26),(.15,.5,.12),(-.2,-.5,.15),(.55,.2,.11),(-.62,-.1,.10))]
def cicek(G, x, y, t, renk="e8e4ff", b=1.):
    h = (.35+.5*rastgele(t))*b; p = V(x+.1*(rastgele(t,1)-.5),y,h); G.boru([V(x,y,0),p],.022,(hexrgb("3a5a5c"),0.),4); [G.parla([p,p+V(math.cos(a)*.13,-.05,math.sin(a)*.13+.04)*b,p+V(math.cos(a+.5)*.20,-.06,math.sin(a+.5)*.20+.04)*b,p+V(math.cos(a+1)*.13,-.05,math.sin(a+1)*.13+.04)*b],(hexrgb(renk),.55)) for a in np.arange(0,6.2,1.25)]
def bahce_savas():
    sahne_kur("343c80", .55, "4a5aa8", 27, 62, .92); G = Sahne(); M = "9a9cc4"
    hali = lambda x, y: "6a6ea4" if 3.0 < math.hypot(x*.62,(y-.5)*1.5) < 3.8 else None; G.zemin(-15,15,-9,7.6,"8c8aa8",1.25,.95,hali,oyna=.09); G.tas((0,7.9,-.25),(30,.6,.75),"70749f",oyna=0)
    G.parla([V(-60,8.2,-.5),V(60,8.2,-.5),V(60,60,-.5),V(-60,60,-.5)],(hexrgb("202a66"),.25)); G.parla([V(-60,60,-6),V(60,60,-6),V(60,60,40),V(-60,60,40)],(hexrgb("2c3680"),.65)); ay(G,0,9.4,6.6)
    for k in range(46): y = 9+k*.62; w = (.4+1.9*rastgele(k))*(1+y*.03); x = (rastgele(k,1)-.5)*(3.5+y*.18); G.parla([V(x-w,y,-.42),V(x+w,y,-.42),V(x+w,y+.10+y*.006,-.42),V(x-w,y+.10+y*.006,-.42)],(hexrgb("b8beff"),.7))
    for k in range(70): a = (rastgele(k)-.5)*80; b = rastgele(k,2)*26+4; math.hypot(a,b-9.4) > 8 and G.parla([V(a+x,58,b+z) for x, z in ((-.09,0),(0,-.09),(.09,0),(0,.09))],(hexrgb("e8eaff"),1.))
    for x, y, h in ((-18,44,7),(-27,44,10),(20,46,8),(30,44,12),(-10,50,4),(12,50,4.5)): G.loft([(V(x,y,-1),V(1,0,0),V(0,1,0),h*1.5,3),(V(x+1,y,h*.6),V(1,0,0),V(0,1,0),h*.7,2),(V(x,y,h),V(1,0,0),V(0,1,0),.4,.4)],(hexrgb("38448c"),0.),7,False)
    for x, k in ((-9.4,0),(-5.7,0),(5.7,0),(9.4,1)): G.sutun(x,6.6,.40,5.4 if not k else 3.0,M,kirik=bool(k))
    G.kemer(-7.55,6.6,3.7,5.85,2.1,M,.34,.5); G.kemer(7.55,6.6,3.7,5.85,2.1,M,.34,.5,kirik=[(1,i) for i in range(0,8)]); G.kemer(0,7.0,11.4,5.85,4.3,M,.42,.5,18,kirik=[(1,10),(1,11),(1,12),(-1,14)])
    for s, x in ((-1,-12.2),(1,12.6)): G.agac(V(x,4.6,0),V(-s*.28,0,1),.42,3.1,"b4b4d8",4,11 if s < 0 else 23,("dcd4ff",9,.17,.35),.55)
    G.agac(V(-15.5,15,-.5),V(.2,0,1),.5,3.6,"7880c0",4,31,("a8a8ec",8,.22,.2),.5); G.agac(V(15.8,17,-.5),V(-.2,0,1),.5,3.6,"7880c0",4,47,("a8a8ec",8,.22,.2),.5)
    for k in range(120): s = -1 if k % 2 else 1; x = s*(4.4+9*rastgele(k,1)); y = 5.4+1.7*rastgele(k,2); cicek(G,x,y,k,"ece8ff" if k % 4 else "b49cff")
    for s in (-1,1):                                                      # güve heykelleri
        x = s*3.9; m = (hexrgb("a8aad0"),0.); G.tas((x,6.9,.5),(1.2,1.0,1.0),M); G.loft([(V(x,6.9,z),V(1,0,0),V(0,1,0),r,r*.8) for z, r in ((1.0,.42),(1.7,.24),(2.3,.28),(2.6,.12))],m,8,False); G.kure(V(x,6.85,2.8),.2,m,smooth=False); [G.ekle([V(x,7,1.9),V(x+q*.6,7.1,3.5),V(x+q*1.35,7.1,3.2),V(x+q*1.1,7.1,2.1),V(x+q*.55,7.1,1.5)],[(0,1,2,3,4)],m,False) for q in (-1,1)]
        for x in (s*10.6,s*2.6): G.boru([V(x,6.2,0),V(x,6.2,1.9)],.06,(hexrgb("5a5e90"),0.),6); G.kure(V(x,6.2,2.15),.2,(hexrgb("ffd28a"),1.8),n=8,m=6); lamba((x,5.6,2.2),"ffb45e",170)
    for k in range(13): x = -12.5+rastgele(k)*25; y = 1+rastgele(k,2)*5; G.parla([V(x+.18*math.cos(a),y+.12*math.sin(a),.05) for a in (0,1.5,3,4.6)],(hexrgb("d8d0ff"),.3))
    kat(G); gunes((-.12,.72,.62),"c8d0ff",1.7); lamba((0,-5,9),"7a88ff",900,2); lamba((0,4,5),"b0a8ff",350,1.5)
    bitir(f"{AR}/aybahcesi_savas.png", [(250,330,140,300,"c8d0ff",.20),(330,400,360,500,"d0d4ff",.18),(80,130,20,110,"a8b0ff",.14),(510,560,540,630,"a8b0ff",.12)], golge="141a44", renkk=1.05, parlak=.34)
    F = Sahne(); F.agac(V(-8.2,-6,0),V(.12,0,1),.28,2.9,"2a2c50",4,5,("3a3c70",7,.16),.5); [cicek(F,(-1 if k % 2 else 1)*(4.0+2.6*rastgele(k)),-9.4,k,"8a88c0",1.7) for k in range(34)]; on_plan(F,f"{AR}/aybahcesi_on.png","0c0e26")
def bahce_giris(ac=0., yol=None):
    sahne_kur("343c80", .6, "4652a0", 27, 60, .9); G = Sahne(); M = "8e90b8"; G.zemin(-15,15,-9,16,"85839f",1.2,.9,oyna=.1); G.parla([V(-60,60,-6),V(60,60,-6),V(60,60,40),V(-60,60,40)],(hexrgb("2a347c"),.7)); ay(G,7.5,13.5,4.2)
    for k in range(60): a = (rastgele(k)-.5)*80; b = rastgele(k,2)*26+4; math.hypot(a-7.5*2.5,b-20) > 8 and G.parla([V(a+x,58,b+z) for x, z in ((-.09,0),(0,-.09),(.09,0),(0,.09))],(hexrgb("e8eaff"),1.))
    for s in (-1,1):
        G.duvar(min(s*3.3,s*15),max(s*3.3,s*15),7.6,0,4.2,M,.95,.46,.7); [G.tas((s*(3.8+1.0*k),7.5,4.4),(.5,.9,.5),M) for k in range(12)]
        for x, h in ((3.0,6.6),(9.4,5.4)): G.sutun(s*x,7.0,.58,h,M); G.kure(V(s*x,7.0,h+.85),.5,(hexrgb("a4a6cc"),0.),n=10,m=7)
        for k in range(150): q = rastgele(k,s,1); x = s*(3.4+9.5*q); z = 4.6-3.6*rastgele(k,s,2)**1.6; a = rastgele(k)*6.28; G.ekle([V(x+.22*math.cos(a+b),7.0-.25*rastgele(k,4),z+.17*math.sin(a+b)) for b in (0,1.6,3.1,4.7)],[(0,1,2,3)],(ton("3c6478",.7+.7*rastgele(k,5)),0.),False)
        for k in range(40): cicek(G,s*(3.8+9*rastgele(k,1,s)),5.2+1.2*rastgele(k,2),k+s*50,"ece8ff" if k % 4 else "b49cff",1.15)
        G.agac(V(s*13,9.5,0),V(-s*.2,0,1),.5,3.4,"a8a8d0",4,61+s,("d8d0ff",8,.2,.3),.5); x = s*5.0; G.boru([V(x,4.6,0),V(x,4.6,2.3)],.07,(hexrgb("4a4e80"),0.),6); G.kure(V(x,4.6,2.6),.24,(hexrgb("ffd28a"),1.8),n=8,m=6); lamba((x,4.0,2.7),"ffb45e",260)
    G.kemer(0,7.0,6.0,7.2,2.4,M,.5,.7,12)
    def kanat(g, en, boy):                                                # güve kanadı biçimli demir kapı
        m = (hexrgb("2a2c54"),0.); p = (hexrgb("c8b8ff"),1.2)
        for k in range(9): x = en*(k+.4)/9; h = 5.2+1.5*math.sin(x/en*1.57); g.boru([V(x,0,.1),V(x,0,h)],.055,m,5); g.boru([V(x,0,h),V(x,0,h+.5)],[.10,.01],m,5)
        for z in (.35,1.3,5.0): g.boru([V(0,0,z),V(en,0,z)],.07,m,5)
        K = [V(en*x,-.12,z) for x, z in ((1.,1.9),(.62,1.5),(.30,1.9),(.42,2.7),(.10,3.3),(.02,4.5),(.45,4.75),(.80,4.0),(1.,3.1))]; g.ekle([q+V(0,.06,0) for q in K],[tuple(range(9))],(hexrgb("3c3a78"),0.),False); g.boru(K,.07,p if ac > .02 else (hexrgb("8a84c8"),.25),5)
        for c, r in ((V(en*.42,-.16,3.8),.40),(V(en*.60,-.16,2.15),.26)): g.boru([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,6.28,15)],.055,p,5); g.parla([c+V(math.cos(a)*r*.45,0,math.sin(a)*r*.45) for a in np.linspace(0,6,9)],p)
    for s in (-1,1): kapi_kanat(G,2.6,5,-100*ac,s,7.0,kanat)
    G.boru([V(0,6.8,1.7),V(0,6.8,4.6)],[.13,.10],(hexrgb("8a84c8"),.2),6) if ac < .02 else None
    for s in (-1,1): G.sutun(s*5,15,.4,6,"8488b8")
    G.kemer(0,15,10,6.4,3,"8488b8",.4,.5,14); kat(G); gunes((.30,.6,.72),"c8d0ff",1.6); lamba((-4,-6,9),"8a98ff",1300,2); lamba((0,11,4),"c0b0ff",350+1900*ac,1.2); lamba((0,5,3),"c0b0ff",500*ac+.1,.8)
    bitir(yol or f"{AR}/aybahcesi_giris.png", ([(290,350,230,400,"d8d0ff",.42*ac)] if ac > .05 else [])+[(470,560,330,470,"c8d0ff",.18),(400,450,220,320,"c8d0ff",.12)], golge="141a44", renkk=1.05, parlak=.34)

# ================= 3. KADİM ORMAN =================
def dev_agac(G, x, y, r, t, h=15, renk="3e3430"):
    X, Y = V(1,0,0), V(0,1,0); H_ = [(V(x+.35*math.sin(z*.4+t),y,z),X,Y,r*(1+1.1*math.exp(-z*1.1)),r*(1+1.1*math.exp(-z*1.1))) for z in np.linspace(-.2,h,14)]; n = 13; P = []; F = []
    for c, a, b, ra, rb in H_:
        for k in range(n): q = 6.283*k/n; u = 1+.16*math.sin(k*2.6+t)+.07*rastgele(k,c[2],t); P.append(c+a*math.cos(q)*ra*u+b*math.sin(q)*rb*u)
    for i in range(13):
        for k in range(n): F.append((i*n+k,i*n+(k+1) % n,(i+1)*n+(k+1) % n,(i+1)*n+k))
    for f in F: G.ekle([P[i] for i in f],[(0,1,2,3)],(ton(renk if rastgele(f[0],t) > .22 else "40542e",.8+.4*rastgele(f[0],t,2)),0.),False)
    for k in range(6): a = 6.283*k/6+t; p = V(x+math.cos(a)*r*1.5,y+math.sin(a)*r*1.5,.55); G.boru([p,p+V(math.cos(a)*r*.9,math.sin(a)*r*.7,-.25),p+V(math.cos(a)*r*2.2,math.sin(a)*r*1.5,-.62)],[r*.36,r*.25,r*.06],(hexrgb(renk),0.),6)
def mantar(G, x, y, b, renk="58f0cc", isik=True):
    X, Y = V(1,0,0), V(0,1,0); G.boru([V(x,y,0),V(x+.05*b,y,.5*b)],[.10*b,.07*b],(hexrgb("b8c8b0"),.25),6); G.loft([(V(x+.05*b,y,(.44+z)*b),X,Y,r*b,r*b) for z, r in ((0,.36),(.08,.38),(.22,.28),(.32,.08))],(hexrgb(renk),.85),10); isik and lamba((x,y-.4,.5*b),renk,26*b)
def cimen(G, n, f, renk="4c7a3a", t=0, b=1.):
    for k in range(n):
        x, y = f(rastgele(k,t,1),rastgele(k,t,2)); h = (.18+.32*rastgele(k,t,3))*b; e = (rastgele(k,t,4)-.5)*.3*b; m = (ton(renk,.6+.8*rastgele(k,t,5)),0.); [G.ekle([V(x+q-.035*b,y,0),V(x+q+.035*b,y,0),V(x+q+e+q,y-.05,h)],[(0,1,2)],m,False) for q in (-.07*b,0,.07*b)]
def dikili(G, x, y, b, t, egim=0):
    R = Ry(egim)@Rz(20*(rastgele(t)-.5)); P = []; n = 7; m = [V(math.cos(6.283*k/n)*.62,math.sin(6.283*k/n)*.36,0)*(.85+.3*rastgele(t,k)) for k in range(n)]
    for z, s in ((-.1,1.05),(.5,1.0),(.86,.80),(1.,.45)): P += [V(x,y,0)+R@(q*s*b*.75+V(0,0,z*b*2.3)) for q in m]
    F = [(i*n+k,i*n+(k+1) % n,(i+1)*n+(k+1) % n,(i+1)*n+k) for i in range(3) for k in range(n)]+[tuple(3*n+k for k in range(n))]; [G.ekle([P[i] for i in f],[tuple(range(len(f)))],(ton("5c6664" if rastgele(t,q) > .25 else "4c6a3c",.8+.4*rastgele(t,q,1)),0.),False) for q, f in enumerate(F)]
    o = V(x,y-.40*b,0); rn = (hexrgb("7af0a0"),1.9); z = 1.25*b; [G.parla([o+R@q for q in (V(a[0],0,z+a[1]),V(a[0]+.06,0,z+a[1]),V(c[0]+.06,0,z+c[1]),V(c[0],0,z+c[1]))],rn) for a, c in (((0,-.45*b),(0,.45*b)),((0,.1*b),(.22*b,.35*b)),((0,.1*b),(-.22*b,.35*b)),((-.15*b,-.25*b),(.15*b,-.25*b)))]
def kafatasi(G, c, b, isik=1.6):
    K = (hexrgb("c8bc98"),.12); q = lambda x,y,z: c+V(x,y,z)*b; G.kure(q(0,0,0),V(.62,.5,.55)*b,K,smooth=False); G.loft([(q(0,-.42,z),V(1,0,0),V(0,1,0),w*b,.30*b) for z, w in ((.1,.42),(-.5,.30),(-1.1,.22),(-1.5,.16),(-1.62,.06))],K,9,False)
    for s in (-1,1):
        G.kure(q(.30*s,-.42,.02),V(.15,.12,.15)*b,(hexrgb("0a0c0a"),0.)); G.disk(q(.30*s,-.62,.02),.085*b,(hexrgb("8cf07a"),isik+.6)); P = [q(*p) for p in ((.40*s,0,.35),(.95*s,0,.9),(1.7*s,-.1,1.15),(2.3*s,-.1,1.9),(2.4*s,-.1,2.8))]; G.boru(P,[.17*b,.15*b,.12*b,.08*b,.01],K,7)
        for i, d in ((1,(-.05,.95)),(2,(.15,1.15)),(3,(.75,.55)),(2,(.35,-.35))): G.boru([P[i],P[i]+V(d[0]*s*.6,0,d[1]*.45)*b,P[i]+V(d[0]*s,0,d[1])*b],[.095*b,.07*b,.01],K,5)
def orman_savas():
    sahne_kur("1e4040", .85, "2f6a5a", 24, 50, .93); G = Sahne(); G.zemin(-16,16,-9,22,"3c4632",.55,.36,lambda x,y: "4e6b38" if math.sin(x*.9+1.3*math.sin(y*.8))+math.sin(y*1.3+x*.35) > .1 else "43402f",oyna=.34,t=5,ara=0); G.parla([V(-60,48,-6),V(60,48,-6),V(60,48,40),V(-60,48,40)],(hexrgb("5aa884"),.8))
    for x, y, r, t in ((-9.0,8.2,1.25,1),(9.4,8.8,1.35,2),(-13.8,4.8,1.2,3),(14.2,4.6,1.1,4),(-4.6,16,1.0,5),(5.2,17,1.05,6),(-12,18,1.3,7),(12.6,19,1.3,8),(-1.6,24,.9,9),(2.4,26,.8,10),(-7.5,25,1.,11),(8.2,26,1.,12)): dev_agac(G,x,y,r,t)
    for x, y, b, t, e in ((-5.9,6.6,1.15,1,-5),(-3.5,8.0,1.3,2,3),(3.5,8.0,1.35,3,-3),(5.9,6.6,1.1,4,7),(-8.0,4.5,.8,5,-12),(8.1,4.3,.85,6,9)): dikili(G,x,y,b,t,e)
    G.tas((0,9.2,.3),(3.6,1.8,.6),"545e58"); G.tas((0,9.3,.8),(2.6,1.3,.5),"5c6660"); kafatasi(G,V(0,9.2,2.75),.95); [G.boru([V(s*.9,9.6,.8),V(s*.7,9.7,2.2),V(s*.15,9.6,2.9)],[.16,.13,.1],(hexrgb("4a3c30"),0.),6) for s in (-1,1)]
    for k in range(17): s = -1 if k % 2 else 1; mantar(G,s*(2.3+10*rastgele(k,1)),4.4+3.6*rastgele(k,2),.5+.95*rastgele(k,3),"58f0cc" if k % 3 else "b08cff",k < 9)
    cimen(G,1500,lambda a,b: ((a-.5)*30,2.6+9*b),"5c9040",1,1.25); cimen(G,700,lambda a,b: ((a-.5)*28,-6+8*b),"48703a",2,.8)
    for k in range(13): x = -14+28*rastgele(k,9); y = 6+8*rastgele(k,8); G.boru([V(x+.2*math.sin(i*.9+k),y,12-i*(.45+.5*rastgele(k,7))) for i in range(10)],[.06]*9+[.01],(hexrgb("3c5c34"),0.),4)
    for x, y, u in ((-10.5,6.4,10),(8.2,7.2,-9)): G.boru([V(x+u*q,y,8.6+1.5*math.sin(q*3.1)-.5*q) for q in np.linspace(0,1,9)],[.42,.38,.32,.28,.24,.2,.15,.1,.03],(hexrgb("3c322e"),0.),8,smooth=False)
    kat(G); gunes((-.35,.55,.85),"d4ffb0",2.6); lamba((0,-5,9),"6aa8a0",1100,2); lamba((0,7.0,2.6),"b8e0a0",90,.6); lamba((0,13,6),"b8ffb0",900,2)
    bitir(f"{AR}/orman_savas.png", [(170,250,60,210,"d0ffb0",.30),(290,340,240,350,"d8ffc0",.30),(390,470,400,560,"c8ffb0",.24),(500,540,540,630,"b0ffc0",.16)], golge="0a2026", renkk=1.1)
    F = Sahne(); dev_agac(F,-7.7,-6.5,.7,21,12); F.boru([V(9,-7,5.9),V(7,-7,6.4),V(5.2,-7,5.9),V(4,-7,6.2)],[.4,.28,.15,.02],(hexrgb("2a2624"),0.),7); cimen(F,120,lambda a,b: ((-1 if a < .5 else 1)*(3.6+3.2*abs(2*a-1)),-9.2),"3a5a34",6,2.4); [F.boru([V(x+.15*math.sin(i+x),-7,7.5-i*.28) for i in range(8)],.05,(hexrgb("2c4428"),0.),4) for x in (4.9,5.7,6.5,7.1)]; on_plan(F,f"{AR}/orman_on.png","040c0c")
def orman_giris(ac=0., yol=None):
    sahne_kur("1e4040", .9, "2c6254", 24, 50, .93); G = Sahne(); G.zemin(-16,16,-9,22,"3c4632",.55,.36,lambda x,y: "4e6b38" if math.sin(x*.9+1.3*math.sin(y*.8))+math.sin(y*1.3+x*.35) > .1 else "43402f",oyna=.34,t=5,ara=0); G.parla([V(-60,48,-6),V(60,48,-6),V(60,48,40),V(-60,48,40)],(hexrgb("4c9478"),.75))
    for s in (-1,1): dev_agac(G,s*5.0,7.4,1.75,s+3,16,"4a3e36"); dev_agac(G,s*11,8.6,1.3,s+9); dev_agac(G,s*14.6,4.4,1.2,s+15); dev_agac(G,s*8.4,17,1.,s+21)
    for k, (z, e) in enumerate(((6.3,.5),(7.1,.42),(5.9,.3))): G.boru([V(x,7.2-.25*k,z+1.0*math.cos(x*.42)+.16*math.sin(x*2+k)) for x in np.linspace(-5,5,13)],e,(ton("4a3e36",1-.12*k),0.),8,smooth=False)
    kafatasi(G,V(0,6.2,6.55),1.0)
    def kanat(g, en, boy):                                                # örülmüş köklerden kapı
        for k in range(11): x = en*(k+.5)/11; g.boru([V(min(en,max(0,x+.30*math.sin(z*1.15+k*1.9))),.10*math.cos(z*1.5+k),z) for z in np.linspace(0,6.5,15)],[.17+.05*rastgele(k)]*15,(ton("54422f",.75+.5*rastgele(k,2)),0.),6,smooth=False)
        for k in range(16): x, z = en*rastgele(k,3), .5+5.2*rastgele(k,4); g.boru([V(x,-.15,z),V(x+.1*(rastgele(k)-.5),-.5,z+.12)],[.07,.004],(hexrgb("b8ac88"),0.),4)
        for k in range(4): z0 = 1.2+1.5*k; p = [V(en*(1-.22*i)+.05*math.sin(i*3+k),-.27,z0+.30*i*(1 if k % 2 else -1)) for i in range(4)]; [g.parla([a-V(0,0,.05),b-V(0,0,.05),b+V(0,0,.05),a+V(0,0,.05)],(hexrgb("7af0a0"),1.8)) for a, b in zip(p,p[1:])]
    for s in (-1,1): kapi_kanat(G,3.3,7,-95*ac,s,7.2,kanat)
    for x, y, b, t, e in ((-3.4,3.6,.95,1,-6),(3.4,3.6,1.,2,5),(-7.6,3.2,.75,3,-12),(7.8,3.0,.8,4,10)): dikili(G,x,y,b,t,e)
    for k in range(15): s = -1 if k % 2 else 1; mantar(G,s*(2.6+9*rastgele(k,1)),3.0+3*rastgele(k,2),.5+.9*rastgele(k,3),"58f0cc" if k % 3 else "b08cff",k < 8)
    cimen(G,1500,lambda a,b: ((-1 if a < .5 else 1)*(1.6+12.5*abs(2*a-1)),1.5+7*b),"5c9040",1,1.3); cimen(G,700,lambda a,b: ((a-.5)*28,-6+8*b),"48703a",2,.8)
    for k in range(13): x = -14+28*rastgele(k,9); abs(x) > 3 and G.boru([V(x+.2*math.sin(i*.9+k),5.5,12-i*(.4+.5*rastgele(k,7))) for i in range(10)],[.06]*9+[.01],(hexrgb("3c5c34"),0.),4)
    kat(G); gunes((-.45,-.10,.9),"d0ffb8",1.5); lamba((0,-5,9),"6aa8a0",1200,2); lamba((0,4,6.4),"c8e0b0",120,.6); lamba((0,11,3.5),"a8ffa0",200+2600*ac,1.2); lamba((0,5,3),"a8ffa0",700*ac+.1,.8)
    bitir(yol or f"{AR}/orman_giris.png", ([(280,360,210,420,"c8ffb0",.40*ac)] if ac > .05 else [])+[(120,190,20,160,"d0ffb0",.20),(450,510,470,610,"c8ffb0",.18)], golge="0a2026", renkk=1.1)
SAHNELER = dict(katedral=(katedral_savas,katedral_giris), aybahcesi=(bahce_savas,bahce_giris), orman=(orman_savas,orman_giris))
if __name__ == "__main__":
    ar = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; hiz = "hizli" in ar; ad = [a for a in ar if a in SAHNELER] or list(SAHNELER); os.makedirs(AR, exist_ok=True)
    for a in ad:
        sv, gr = SAHNELER[a]; sv(); gr()
        if not hiz:                                                       # kapı açılış kareleri
            for k in range(1,10): t = k/9; gr(t*t*(3-2*t), f"{AR}/{a}_kapi_{k}.png")
