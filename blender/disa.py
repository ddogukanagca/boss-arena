"""Karakterleri 3D oyuna aktarır: her kare için gövde üçgenleri, efekt üçgenleri ve kameraya dönük parıltılar.
Kullanım: blender -b --factory-startup --python disa.py -- [id ...]   (boşsa hepsi)
Yandan bakışa göre yazılmış yerler burada 3D'ye uyarlanır; kaynak dosyalar değişmez."""
import sys, os, types, gzip, base64, json, math
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K); sys.dont_write_bytecode = True
VERI = os.path.join(K, "..", "veri")
import numpy as np

YAMA = {
 "cekirdek": [
  ("KAM_EGIM = 13", "KAM_EGIM = 0"), ('Rz(P["yaw"]*1.45', 'Rz(P["yaw"]*.35'),
  ('s.wr, s.wl = yonv(P["sr"]), yonv(P["sl"])', 'E = Rx(P.get("eg",0)); E2 = Rx(P.get("eg",0)*.4); p0 = V(0,0,.32); s.wr, s.wl = E@yonv(P["sr"]), E2@yonv(P["sl"])'),
  ('hr = s.K + P["er"]*o;', 'hr = s.K + (E@(P["er"]-p0)+p0)*o;'), ('hl = s.K + P["el"]*o', 'hl = s.K + (E2@(P["el"]-p0)+p0)*o')],
 "roller": [
  # yakından görünen yüz: göz akı, göz bebeği, kaş, burun, kulak
  ("        G.kutu(I.b(.118*s, y*s, -.002), V(.03,.036,.056)*I.o, goz, I.Rb)", """        G.kure(I.b(.104*s, y*s, .004), V(.022,.026,.028)*I.o, "beyaz", I.Rb, n=7, m=5); G.kure(I.b(.119*s, y*s*.98, .003), V(.012,.015,.021)*I.o, "siyah" if goz == "siyah" else goz, I.Rb, n=6, m=5)
        G.boru([I.b(.119*s,y*.45*s,.044), I.b(.114*s,y*1.15*s,.052), I.b(.092*s,y*1.75*s,.040)], [.008*I.o,.010*I.o,.004*I.o], "deri", 5); G.kure(I.b(-.004,y*2.35*s,-.008), V(.026,.014,.034)*I.o, ten, I.Rb, n=6, m=5)
    G.boru([I.b(.126*s,0,.012), I.b(.146*s,0,-.030)], [.010*I.o,.018*I.o], ten, 6); G.boru([I.b(.117*s,-.024*s,-.074), I.b(.122*s,0,-.077), I.b(.117*s,.024*s,-.074)], .006*I.o, "deri", 4)"""),
  ("    for y in (-.045,.045): G.kutu(I.b(.168*s,y*s,.018), V(.03,.036,.045)*I.o, goz, I.Rb)", """    for y in (-.040,.040): G.kure(I.b(.160*s,y*s,.016), V(.018,.026,.020)*I.o, "beyaz" if goz == "siyah" else goz, I.Rb, n=7, m=5); G.kure(I.b(.175*s,y*s*.96,.015), V(.008,.013,.016)*I.o, "siyah" if goz == "siyah" else goz, I.Rb, n=6, m=5); G.boru([I.b(.174*s,y*.4*s,.046), I.b(.166*s,y*1.7*s,.050)], [.008*I.o,.006*I.o], "deri", 5)"""),
  ("d = norm(SAG*yon*math.cos(a)+KAM_UST*math.sin(a)); g = norm(np.cross(KAMERA,d))", "d = norm(V(-.25,yon,0)*math.cos(a)+KAM_UST*math.sin(a)); g = norm(np.cross(V(1,0,0),d))"),
  ("b = c+d*.08; n = b+KAMERA*o", "b = c+d*.08; n = b+V(-(o+.56)*.6,0,0)"),
  ("A, B = (V(1,0,0),V(0,1,0)) if duz else (SAG, KAM_UST); Q", "A, B = (V(1,0,0),V(0,1,0)) if duz else (V(0,1,0), KAM_UST); Q"),
  ("muhur(G, V(1.0,.6,2.85)", "muhur(G, V(1.3,0,3.3)")],
 "bosslar": [
  ("X = norm(SAG*yan*math.cos(kv)+V(-.1,.75,0)*math.sin(max(0,kv))*.8)", "X = norm(V(-.14,yan,0)*math.cos(kv)+V(-.9,0,0)*math.sin(max(0,kv)))"),
  ("ic_ = g[1:-1,1:-1]+KAMERA*.03", "ic_ = g[1:-1,1:-1]+V(-.035,0,0)"),
  ("e = SAG*math.cos(u)+KAM_UST*math.sin(u); P += [c+e*(R-b*w)", "e = SAG*math.cos(u)+(V(0,.88,0)+KAM_UST*.45)*math.sin(u); P += [c+e*(R-b*w)"),
  # ultiler boss'un çevresine yayılır
  ("for k, x in enumerate((1.9,-2.4,2.8,-3.2,3.6,1.5,-1.9)):", "for k in range(14):\n                r_ = (2.6,4.2,3.4,5.0)[k % 4]; x = r_*math.cos(k*2.4); y = r_*math.sin(k*2.4)"),
  ("t0 = 9.6+k*.8;", "t0 = 9.0+k*.45;"), ("G.halka(V(x,-.1*k,.03), .30, .38", "G.halka(V(x,y,.03), .30, .38"), ("alev(G, V(x,-.1*k+.2,0)", "alev(G, V(x,y,0)"), ("yerdalga(G, x, q*1.3, .7, ATES, -.1*k)", "yerdalga(G, x, q*1.3, .7, ATES, y)"),
  ("enumerate(((1.7,.3,2.4,.2),(-2.0,.3,2.2,-.2),(2.5,-.1,3.2,.1),(-2.8,-.1,2.9,-.1),(3.3,.2,2.3,.12),(-3.5,.2,2.0,-.1),(2.1,-.4,1.5,.35),(2.95,-.4,1.7,-.2)))", "enumerate([((2.2+.8*(q % 4))*math.cos(q*2.4),(2.2+.8*(q % 4))*math.sin(q*2.4),1.6+.45*(q % 4),.12*math.cos(q*2.4)) for q in range(16)])"),
  ("prog(f,7+k*.7,17.5+k*.22)", "prog(f,6.6+k*.35,17.5+k*.1)"), ("prog(f,7+k*.7,10+k*.7)", "prog(f,6.6+k*.35,9.6+k*.35)")]}
def yukle(ad):
    s = open(os.path.join(K, ad+".py"), encoding="utf8").read()
    for a, b in YAMA.get(ad, []):
        if a not in s: print("YAMA YOK:", ad, a[:60])
        s = s.replace(a, b)
    m = types.ModuleType(ad); m.__file__ = os.path.join(K, ad+".py"); sys.modules[ad] = m; exec(compile(s, m.__file__, "exec"), m.__dict__); return m
C = yukle("cekirdek"); V, Geo = C.V, C.Geo

# ---- kameraya dönük parçalar oyunda çizilir: [tür, malzeme, grup, a(3), b(3), w, ek, on]
def pr(s, tur, mat, a, b=(0,0,0), w=0, ek=0, on=0): s.pr.append((tur, mat, s.grup(a), *a, *b, w, ek, on))
_ilk = Geo.__init__
def ilk(s): _ilk(s); s.pr = []; s.gr = []; s.z = None
Geo.__init__ = ilk
Geo.grup = lambda s, a: s.z if s.z is not None else int(a[0] > .42)
Geo.disk = lambda s, c, r, mat, on=0., n=14, bas=1.: r > .004 and pr(s, 0, mat, c, (bas,n,0), r, 0, on)
Geo.yildiz = lambda s, c, r, mat, on=.5, kol=4, ic=.16, don=0: r > .004 and pr(s, 1, mat, c, (kol,ic,0), r, don, on)
Geo.nokta = lambda s, c, px, mat, on=.6: pr(s, 2, mat, c, (0,0,0), px*C.PX, 0, on)
Geo.cizgi = lambda s, a, b, w, mat, on=.4, sivri=True: w > .003 and pr(s, 3, mat, a, b, w, int(sivri), on)
_halka, _ekle = Geo.halka, Geo.ekle
def halka(s, c, r1, r2, mat, duz=True, bas=1., a0=0, a1=360, n=40, on=0.):
    X, Y, Z = V(1,0,0), V(0,1,0), V(0,0,1); q = math.sqrt(.5)
    if duz: D = [(X, Y)]
    elif a1-a0 >= 359: D = [(Y, Z)]
    elif a0 < 0 and a1 <= 90: D = [(X, Z), (X, Y), (X, q*Y+q*Z), (X, q*Y-q*Z)]
    elif a0 >= 0 and a1 <= 181: D = [(X, Z), (Y, Z), (q*X+q*Y, Z), (q*X-q*Y, Z)]
    else: D = [(Y, Z)]
    for A, B in D:
        P, F = [], []
        for k in range(n+1): t = math.radians(a0+(a1-a0)*k/n); u = A*math.cos(t)+B*math.sin(t)*bas; P += [c+u*r1, c+u*r2]
        for k in range(n): F.append((2*k, 2*k+1, 2*k+3, 2*k+2))
        s.ekle(P, F, mat, False)
Geo.halka = halka
def ekle(s, pts, faces, mat, smooth=True):
    n = len(s.f); _ekle(s, pts, faces, mat, smooth); g = s.grup(np.mean(np.asarray(pts, float), 0)); s.gr += [g]*(len(s.f)-n)
Geo.ekle = ekle
R = yukle("roller")
def isin(G, x, t, en, renk, boy=4.2, y=0, on=.2):
    if not 0 <= t <= 1: return
    w = en*math.sin(math.pi*min(1, t*.85+.15))
    for i, (m, k) in enumerate(zip(renk[::-1], (1,.66,.3))): pr(G, 3, m, V(x,y,0), V(x,y,boy*1.6), w*k*2, 0, i*.04+(on if on < 0 else 0))
def gruplu(fn, nokta):      # bir efektin bütün parçaları aynı grupta kalsın (0: oyuncunun yanında, 1: hedefte)
    def y(G, c, *a, **k):
        x = c[0] if nokta else c; once = G.z
        if once is None: G.z = int(x > .42)
        try: fn(G, c, *a, **k)
        finally: G.z = once
    return y
R.isin = isin
for ad, n in (("muhur",1),("carpma",1),("kivilcim",1),("yerdalga",0),("toz",0),("isin",0),("buzdiken",1)): setattr(R, ad, gruplu(getattr(R, ad), n))
B_ = yukle("bosslar"); B_.isin = R.isin
for ad in ("uc_rol", "ek_roller", "ek_bosslar", "menzilli", "alti_rol"):
    if os.path.exists(os.path.join(K, ad+".py")):
        try: yukle(ad)
        except Exception as e: import traceback; traceback.print_exc(); print("EK HATA", ad, e)
ROLLER, BOSSLAR = R.ROLLER, B_.BOSSLAR

KARE = {"rol": dict(idle=8,run=8,attack=10,skill=14,ulti=18,kacis=8,darbe=6), "boss": dict(idle=8,walk=8,attack=14,skill=16,ulti=20,darbe=8)}
YAW = dict(nisanci=(1.,.5), kesis=(.75,.3))          # (saldırıda, dururken) gövde dönüklüğü
EGIK = dict(savasci=42, tank=24, suikastci=48, kulkral=38, kralice=40, boynuzlu=34, sarkac=40, seraf=20)  # savuruş düzlemi yatıklığı
saldirimi = lambda an, c=None: an.startswith("attack") or an in ("skill","ulti") or bool(c) and an in c.get("hiz", ()) and an not in c.get("dongu", ())
def ek_hareket(c, tip):
    t = c["H"]["idle"](0); H, T_ = C.Hareket, {k: v for k, v in t.items()}
    if tip == "rol":
        kc = dict(kalca=V(0,0,.52), egim=46, bas=V(18,0,0), er=V(.26,-.16,-.02), el=V(.26,.16,.0), ar=V(.12,-.12,.10), al=V(-.04,.12,.06), tr=20, tl=30)
        c["H"].setdefault("kacis", H(T_, [(0,{}),(1.4,kc,"o"),(5.4,kc),(7.6,{})])); c["H"].setdefault("darbe", H(T_, [(0,{}),(1.2,dict(egim=-20,kalca=T_["kalca"]+V(-.10,0,-.04),bas=V(-22,0,0),er=V(.05,-.42,.15),el=V(.02,.42,.2)),"o"),(5.6,{})]))
    else: c["H"].setdefault("darbe", H(T_, [(0,{}),(1.6,dict(egim=T_["egim"]-20,kalca=T_["kalca"]+V(-.10,0,-.05),bas=V(-18,0,0),er=T_["er"]+V(-.2,-.12,.1),el=T_["el"]+V(-.2,.14,.12)),"o"),(4,dict(egim=T_["egim"]-16,kalca=T_["kalca"]+V(-.10,0,-.06),bas=V(-14,0,0),er=T_["er"]+V(-.2,-.12,.1),el=T_["el"]+V(-.2,.14,.12))),(7.6,{})]))
def uyarla(c, an, n):
    H = c["H"][an]; ys, yd = YAW.get(c["id"], (.55,.25)); sal = saldirimi(an, c); eg = EGIK.get(c["id"], 0) if sal else 0
    def h(f):
        P = dict(H(f))
        if "yaw" in P:
            k = 1 if not sal else max(0., min(1., 9 if an in ("attack2","attack3",*c.get("zincir",())) else f/1.5, (n-.4-f)/1.6)); P["yaw"] = P["yaw"]*(yd+(ys-yd)*(k if sal else 0)); P["eg"] = P["eg"] if "eg" in P else eg*k if sal else 0   # kombo pozları kendi yatıklığını taşır
        return P
    return h
KIRP = ((0,0),(.55,0),(1,.55),(.55,1),(0,.55))             # göz kırpma adımları: (üst kanat, alt kanat) gözlerinin kapanması; ilki açık, oyun sırayla gösterir
MAT = list(C.TON)+list(C.ISIK)
class Yazici:
    def __init__(s): s.p = []; s.n = 0
    def __call__(s, a): b = np.ascontiguousarray(a).tobytes(); b += b"\0"*(-len(b) % 4); o = s.n; s.p.append(b); s.n += len(b); return o
Q = 400.
def ucgen(G):
    """düz yüzlerin köşeleri ayrılır, yumuşak yüzlerinki paylaşılır"""
    src, mat, gr, ix, es = [], [], [], [], {}
    for f, m, sm, g in zip(G.f, G.m, G.sm, G.gr):
        mi = MAT.index(m); id_ = []
        for v in f:
            k = (v, mi) if sm else None
            if k is not None and k in es: id_.append(es[k]); continue
            j = len(src); src.append(v); mat.append(mi); gr.append(g); id_.append(j)
            if k is not None: es[k] = j
        for i in range(1, len(f)-1): ix += [id_[0], id_[i], id_[i+1]]
    return np.array(src, int), np.array(mat, np.uint8), np.array(gr, np.uint8), np.array(ix, np.uint16 if len(src) < 65535 else np.uint32)
class Parca: pass
def yuzler(G, goz):
    """goz: yalnız göz yüzleri, değilse gözler dışındaki her şey"""
    L = getattr(G, "goz", [])
    if not L and not goz: return G
    ic = [any(a <= i < b for a, b in L) == goz for i in range(len(G.f))]; p = Parca(); p.pr = G.pr; p.v = G.v
    for ad in ("f","m","sm","gr"): setattr(p, ad, [x for x, q in zip(getattr(G, ad), ic) if q])
    return p
def cevir(G, P, o):
    """cev: karakter kendi çevresinde döner (derece)"""
    a = math.radians(P.get("cev", 0.))
    if abs(math.sin(a/2)) < 1e-3: return
    x0 = P["kalca"][0]*o; c, s = math.cos(a), math.sin(a); D = lambda x, y: (x0+(x-x0)*c-y*s, (x-x0)*s+y*c)
    G.v = [[*D(x,y), z] for x, y, z in G.v]; G.pr = [(t, m, g, *D(ax,ay), az, *(D(bx,by) if t == 3 else (bx,by)), bz, *r) for t, m, g, ax, ay, az, bx, by, bz, *r in G.pr]
def vucut(I):
    """boss'un vurulabilen gövdesi: baş, göğüs, kalça, etek üstü, etek altı, iki alt kanat (x, y, z, yarıçap)"""
    o = I.o; e = lambda s: I.K+V(-.20*s**1.6,0,-1.0*s)*o
    L = [(I.B,.17), (C.lerp(I.K,I.G,.78),.20), (C.lerp(I.K,I.G,.15),.18), (e(.35),.21), (e(.66),.27), (e(.92),.30), (I.g(-.18,-.34,-.40),.20), (I.g(-.18,.34,-.40),.20)]
    return [[*(round(float(x),2) for x in p), round(r*o,2)] for p, r in L]
def gozler(c, an, f, I, KU, P, o, dx):
    """boss'un kanat gözleri: her karede [x, y, z, yarıçap]. Yüklenmiş ok buraya gelirse çok vurur"""
    G = Geo(); G.kirp = KIRP[0]; c["ciz"](G, I, an, f, KU); cevir(G, P, o); S = []
    for a, b in getattr(G, "goz", []):
        ix = sorted({i for fc in G.f[a:b] for i in fc}); p = np.array([G.v[i] for i in ix]); m = p.mean(0); r = float(np.linalg.norm(p-m, axis=1).max()); S.append([round(float(m[0]-dx),2), round(float(m[1]),2), round(float(m[2]),2), round(r*.8,2)])
    return S
def silah(c, H, n, spec, cm):
    """silahın çeyrek karelerdeki yeri: [x1,y1,z1,x2,y2,z2, ...] (oyun vuruşu buradan hesaplar)"""
    C_ = []
    for q in range((n-1)*4+1):
        f = q/4; P = H(f); I = c["sk"](P); a = math.radians(P.get("cev",0.)); x0 = P["kalca"][0]*I.o; dx = float(np.interp(f, range(n), cm)); s = []
        if callable(spec): parca = [(p, q_) for p, q_, _ in spec(I)]
        else: parca = []
        for p1, p2 in parca:
            for p in (p1, p2): x, y = x0+(p[0]-x0)*math.cos(a)-p[1]*math.sin(a), (p[0]-x0)*math.sin(a)+p[1]*math.cos(a); s += [round(float(x-dx),2), round(float(y),2), round(float(p[2]),2)]
        for el, b0, b1, r in () if callable(spec) else spec:
            h, d = (I.hR, I.wr) if el == "R" else (I.hL, I.wl) if el == "L" else (I.hL, V(0,0,1))      # K: kalkan, sol elde dik durur
            for b in (b0, b1): p = h+d*b*I.o; x, y = x0+(p[0]-x0)*math.cos(a)-p[1]*math.sin(a), (p[0]-x0)*math.sin(a)+p[1]*math.cos(a); s += [round(float(x-dx),2), round(float(y),2), round(float(p[2]),2)]
        C_.append(s)
    return C_
def aktar(tip, c):
    ek_hareket(c, tip) if "egim" in c["H"]["idle"](0) else None; W = Yazici(); fps = {**R.FPS, **c.get("fps", {}), **c.get("hiz", {}), "kacis": 14, "darbe": 12}; A = {}; enb = 0
    for an, n in {**KARE[tip], **c.get("kare", {})}.items():
        if an not in c["H"]: continue
        H = uyarla(c, an, n); o = getattr(c["sk"](H(0)), "o", 2.3); kx = np.array([H(f)["kalca"][0]*o for f in range(n)]); sal = saldirimi(an, c); kx = kx-kx[0] if sal else kx*0
        cm = np.maximum.accumulate(kx); son = n-1-int(np.argmax((kx >= cm[-1]-1e-4)[::-1])); dongu = an in ("idle","run","walk",*c.get("dongu",()))
        eski = dict(c["H"]); c2 = dict(c, H={**c["H"], an: H}); KU = {k: y(H, an in ("run","walk")).calistir(n, dongu, fps.get(an,12)) for k, y in c["kumas"].items()}; yapi, kr = [], []; onk = None; onc = [-1, None]
        def fark(P, y, on):      # önceki kareyle aynı yapıdaysa yalnız farkı yazılır: dosya çok küçülür (motor.js ac() geri toplar)
            p = np.clip(np.round(P*Q), -32767, 32767).astype(np.int16); d = on[0] == y; r = dict(p=W(p-on[1] if d else p)); on[0], on[1] = y, p; return dict(r, d=1) if d else r
        for f in range(n):
            G = Geo(); I = c["sk"](H(f)); c["ciz"](G, I, an if an in c["H"] and an not in ("kacis","darbe") else "idle", f, {k: v[f] for k, v in KU.items()}); cevir(G, H(f), o); P = np.array(G.v); G = yuzler(G, False); key = hash((tuple(map(tuple, G.f)), tuple(G.m)))
            if key != onk: src, mat, _, ix = ucgen(G); yapi.append(dict(v=len(src), n=len(ix), i=W(ix), m=W(mat), g=int(ix.dtype == np.uint32))); onk = key; enb = max(enb, len(ix)//3)
            P = P[src]; P[:,0] -= cm[f] if f <= son else kx[f]; k = dict(y=len(yapi)-1, **fark(P, len(yapi)-1, onc))
            F = Geo()
            if an in eski and an not in ("kacis","darbe"): c["fx"](F, an, f, H)
            if F.f: s2, m2, g2, i2 = ucgen(F); p2 = np.array(F.v)[s2]; p2[:,0] -= cm[f]; k["f"] = dict(v=len(s2), n=len(i2), p=W(np.clip(np.round(p2*Q), -32767, 32767).astype(np.int16)), i=W(i2), m=W(m2), gr=W(g2), g=int(i2.dtype == np.uint32))
            L = []
            for gk, liste, dx in ((2, G.pr, cm[f] if f <= son else kx[f]), (0, F.pr, cm[f])):
                for t, m, g, ax, ay, az, bx, by, bz, w, ek, on in liste:
                    if t == 3: bx -= dx
                    L.append([t+16*(g if gk == 0 else 2), MAT.index(m), (ax-dx)*Q, ay*Q, az*Q, bx*Q, by*Q, bz*Q, w*Q*2, ek*Q, on*Q, 0])
            if L: k["r"] = W(np.clip(np.round(np.array(L, float)), -32767, 32767).astype(np.int16)); k["rn"] = len(L)
            kr.append(k)
        A[an] = dict(fps=fps.get(an,12), n=n, kok=[round(float(x),3) for x in cm], yapi=yapi, kr=kr)
        if an in c.get("zaman", {}): A[an]["zaman"] = [round(float(x),4) for x in c["zaman"][an]]      # kareler eşit aralıklı değil: her karenin saniyesi
        if tip == "boss" and c.get("vucut"): A[an]["vucut"] = [vucut(c["sk"](H(f))) for f in range(n)]
        if c.get("kirp"): A[an]["goz"] = [gozler(c, an if an not in ("kacis","darbe") else "idle", f, c["sk"](H(f)), {k: v[f] for k, v in KU.items()}, H(f), o, cm[f] if f <= son else kx[f]) for f in range(n)]
        for i, kirp in enumerate(KIRP if c.get("kirp") else ()):                             # yalnız gözler: her kırpma adımı ayrı hareket (attack_g2 gibi)
            gy, gk, onk = [], [], None; gonc = [-1, None]
            for f in range(n):
                G = Geo(); G.kirp = kirp; c["ciz"](G, c["sk"](H(f)), an if an not in ("kacis","darbe") else "idle", f, {k: v[f] for k, v in KU.items()}); cevir(G, H(f), o); P = np.array(G.v); G = yuzler(G, True); key = hash((tuple(len(x) for x in G.f), tuple(G.m)))
                if key != onk: src, mat, _, ix = ucgen(G); gy.append(dict(v=len(src), n=len(ix), i=W(ix), m=W(mat), g=int(ix.dtype == np.uint32))); onk = key
                P = P[src]; P[:,0] -= cm[f] if f <= son else kx[f]; gk.append(dict(y=len(gy)-1, **fark(P, len(gy)-1, gonc)))
            A[f"{an}_g{i}"] = dict(fps=fps.get(an,12), n=n, kok=[0]*n, yapi=gy, kr=gk)
        if sal and "silah" in c: sp = c["silah"].get(an, c["silah"]["hep"]); A[an]["silah"] = silah(c, H, n, sp, cm); A[an]["kalin"] = [x[2] for x in sp(c["sk"](H(0)))] if callable(sp) else [x[3] for x in sp]
    b = b"".join(W.p); h = dict(id=c["id"], tip=tip, ad=c["ad"], acik=c["acik"], skill=c["skill"], ulti=c["ulti"], renk=c["renk"], arena=c.get("arena"), A=A)
    open(os.path.join(VERI, c["id"]+".js"), "w", encoding="utf8").write(f"VERI[{json.dumps(c['id'])}]={{h:{json.dumps(h,ensure_ascii=False,separators=(',',':'))},z:1,b:\"{base64.b64encode(gzip.compress(b,9,mtime=0)).decode()}\"}};\n"); print(f"{c['id']}: {enb} üçgen, {len(b)//1024} KB", flush=True)
def palet():
    t = {m: [*C.TON[m].split(), "%02x%02x%02x" % tuple(int(x*255) for x in C.kenar(m))] if m in C.TON else [C.ISIK[m]] for m in MAT}
    L = [dict(id=c["id"], tip=tip, ad=c["ad"], acik=c["acik"], skill=c["skill"], ulti=c["ulti"], renk=c["renk"], arena=c.get("arena")) for tip, D in (("rol",ROLLER),("boss",BOSSLAR)) for c in D.values()]
    open(os.path.join(VERI, "palet.js"), "w", encoding="utf8").write("window.VERI=window.VERI||{};window.PALET="+json.dumps(t)+";window.KADRO="+json.dumps(L, ensure_ascii=False)+";\n")
if __name__ == "__main__":
    os.makedirs(VERI, exist_ok=True); ar = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; palet()
    for tip, D in (("rol",ROLLER),("boss",BOSSLAR)):
        for i, c in D.items():
            if ar and i not in ar: continue
            try: aktar(tip, c)
            except Exception: import traceback; print("HATA", i); traceback.print_exc()
