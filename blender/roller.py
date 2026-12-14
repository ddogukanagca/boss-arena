"""Sekiz rol: gövde çizimi, hareketler ve saldırı efektleri."""
from cekirdek import *

ATES, BUZ, MOR, ALTIN, YES, KAN, CAM, AY = (("ates1","ates2","ates3"), ("buz1","buz2","buz3"), ("mor1","mor2","mor3"), ("altin1","altin2","altin3"),
    ("yes1","yes2","yes3"), ("kan1","kan2","kan3"), ("cam1","cam2","cam3"), ("ay1","ay2","ay3"))
CELIKIZ = ("w","ay2","ay3")
def prog(f, a, b): return (f-a)/(b-a)
def ic(f, a, b): return a <= f <= b

# ---------------- ortak gövde ----------------
def bacaklar(G, I, ust, alt, k=1., zirh=None):
    o = I.o*k
    for a, z, t, aci in ((I.kR, I.zR, I.aR, I.P["tr"]), (I.kL, I.zL, I.aL, I.P["tl"])):
        G.uzuv(a, z, .088*o, .060*o, ust); G.uzuv(z, t, .066*o, .046*o, alt, 1.2)
        y = Rz(I.P["yaw"]*.6) @ Ry(aci)
        G.boru([t+y@V(-.045,0,-.03)*o, t+y@V(.04,0,-.045)*o, t+y@V(.15,0,-.062)*o], [.050*o,.056*o,.030*o], alt, 8)
        if zirh: G.kure(z + V(.02,0,0)*o, V(.075,.07,.085)*o, zirh); G.boru([lerp(z,t,.15), lerp(z,t,.9)], [.078*o,.064*o], zirh, 8)
def govde(G, I, mat, gen=1., gog=1., bel=None):
    h = []
    for t, rx, ry in ((-.10,.10,.135),(0,.112,.148),(.28,.088,.118),(.62,.122,.165),(.86,.118,.178),(1.0,.075,.11),(1.07,.045,.055)):
        R = lerp(I.Rk, I.Rg, np.clip(t,0,1)); h.append((lerp(I.K, I.G, t), norm(R[:,0]), norm(R[:,1]), rx*gog*I.o, ry*gen*I.o))
    G.loft(h, mat, 12); G.boru([I.G, I.B], [.05*I.o,.048*I.o], "ten")
    if bel: G.loft([(lerp(I.K,I.G,t), I.Rk[:,0], I.Rk[:,1], .118*gog*I.o, .150*gen*I.o) for t in (.02,.15)], bel, 12)
def kollar(G, I, ust, alt, el="ten", k=1., hangi="RL"):
    o = I.o*k
    for s, a, d, h in (("R", I.oR, I.dR, I.hR), ("L", I.oL, I.dL, I.hL)):
        if s not in hangi: continue
        G.kure(a, .078*o, ust); G.uzuv(a, d, .064*o, .050*o, ust); G.uzuv(d, h, .054*o, .038*o, alt, 1.2); G.kure(h, .052*o, el)
def kafa(G, I, ten="ten", goz="siyah", s=1.12, parla=False, ag=True):
    r = V(.122,.112,.140)*s*I.o; G.kure(I.B, r, ten, I.Rb); G.kure(I.b(.055*s,0,-.075*s), V(.065,.062,.055)*s*I.o, ten, I.Rb)
    for y in (-.052, .048):
        G.kutu(I.b(.118*s, y*s, -.002), V(.03,.036,.056)*I.o, goz, I.Rb)
def sac(G, I, mat, s=1.12, on=True):
    G.kure(I.b(-.028,0,.035), V(.138,.134,.142)*s*I.o, mat, I.Rb, alt=-.35); G.kure(I.b(-.06,0,-.03), V(.105,.122,.12)*s*I.o, mat, I.Rb)
    if on:
        for y, x, z in ((-.075,.115,.088),(0,.14,.10),(.075,.115,.085),(-.11,.04,.03)):
            G.boru([I.b(x-.06,y*.8,z+.05), I.b(x,y,z), I.b(x+.012,y*1.15,z-.065)], [.045*I.o,.036*I.o,.008*I.o], mat, 6)
def omuzluk(G, I, yan, mat, s=1., kat=2, kenar=None):
    c = I.oR if yan == "R" else I.oL; y = -1 if yan == "R" else 1; R = I.Rg @ Rx(-y*28)
    for k in range(kat):
        G.kure(c + I.Rg@V(0,y*(.035+.03*k),.035-.055*k)*I.o, V(.115,.095,.085)*s*(1-.08*k)*I.o, mat, R, alt=-.1)
    if kenar: G.loft([(c + R@V(0,y*.035,.03+z)*I.o, R[:,0], R[:,1], .122*s*I.o, .102*s*I.o) for z in (-.015,.012)], kenar, 12)
def baslik(G, I, mat, s=1.1, ic="kara", siv=.0):
    """Kapüşon: arkası sivri, yüzü açık"""
    h = []
    for t in np.linspace(0, 1, 7):
        x = lerp(.135, -.20-siv, t); r = math.sin(math.pi*lerp(.36, .985, t)); h.append((I.b(x*s, 0, (.035+.05*t - siv*.5*t*t)*s), I.Rb[:,1], norm(I.Rb[:,2]+I.Rb[:,0]*-.18), .158*s*r*I.o, .178*s*r*I.o))
    G.loft(h, mat, 12); c, a, b, ra, rb = h[0]; G.loft([(c+I.Rb[:,0]*.008*I.o, a, b, ra*.80, rb*.80), (c+I.Rb[:,0]*.012*I.o, a, b, ra*.76, rb*.76)], ic, 12, False)
def yuz_kapusonda(G, I, mat="ten", s=1.1, goz="siyah", maske=None):
    G.kure(I.b(.09,0,-.005), V(.085,.095,.115)*s*I.o, mat, I.Rb)
    if maske: G.kure(I.b(.098,0,-.055), V(.088,.1,.075)*s*I.o, maske, I.Rb)
    for y in (-.045,.045): G.kutu(I.b(.168*s,y*s,.018), V(.03,.036,.045)*I.o, goz, I.Rb)
def kilic(G, h, d, boy, en, o=1., celik="celik", kabza="altin", sap="deri"):
    g = gen_eksen(d); G.boru([h-d*.13*o, h+d*.09*o], .022*o, sap, 6); G.kure(h-d*.15*o, .032*o, kabza)
    G.boru([h+d*.09*o-g*.13*o, h+d*.10*o, h+d*.09*o+g*.13*o], [.016*o,.032*o,.016*o], kabza, 6); G.bicak(h+d*.10*o, d, g, boy*o, en*o, celik)
def hancer(G, h, d, boy=.36, en=.032, mat="celik", iz="kirmizi"):
    g = gen_eksen(d); G.boru([h-d*.09,h+d*.04], .022, "siyah", 6); G.boru([h+d*.04-g*.055,h+d*.04+g*.055], .016, iz, 6); G.bicak(h+d*.04, d, g, boy, en, mat, egri=.07)
def pelerin_ust(sk, H, gen=.155, y=-.11, z=.0):
    def u(f): I = sk(H(f)); return [I.g(y - .03*abs(q), gen*q, z) for q in np.linspace(-1, 1, 7)]
    return u
def govde_carp(sk, H, r=.15):
    def c(f): I = sk(H(f)); return [(lerp(I.K,I.G,t), r*I.o) for t in (0,.35,.7)] + [(I.zR,.10*I.o),(I.zL,.10*I.o)]
    return c

# ---------------- ortak hareketler ----------------
def bosta(T, a=.014, kol=.012):
    def h(f):
        P = {k: (v.copy() if hasattr(v,"copy") else v) for k, v in T.items()}; s = math.sin(f/8*2*math.pi); c = math.sin(f/8*2*math.pi-.9)
        P["kalca"] = P["kalca"]+V(0,0,a*s-.006); P["egim"] += 1.2*c; P["er"] = P["er"]+V(0,0,kol*c); P["el"] = P["el"]+V(0,0,kol*c); P["sr"] = P["sr"]+V(1.5*c,0,0); P["sl"] = P["sl"]+V(1.5*c,0,0); return P
    return h
def kosu(T, egim=17, adim=.40, kolR=None, kolL=None, kalk=.27, **ek):
    def h(f):
        P = {k: (v.copy() if hasattr(v,"copy") else v) for k, v in T.items()}; p = f/8*2*math.pi
        def ayak(q, y):
            s, c = math.sin(q), math.cos(q); return V(-adim*c-.04, y, kalk*max(0,s)**.8 + (.05 if s > 0 else 0)*max(0,-c)), (35*max(0,-c) if s > -.25 else 0) - 18*max(0,c)*(s > 0)
        P["ar"], P["tr"] = ayak(p, -.09); P["al"], P["tl"] = ayak(p+math.pi, .09)
        P["kalca"] = P["kalca"]+V(0,0,-.045+.045*math.cos(2*p+.6)); P["egim"] = egim; P["don"] = 14*math.cos(p); P["yaw"] = P["yaw"]*.72
        s = math.cos(p)
        P["er"] = V(.10+.24*s,-.27,.12+.05*abs(s)) if kolR is None else V(*kolR)+V(.05*s,0,.03*math.sin(2*p)); P["el"] = V(.10-.24*s,.27,.12+.05*abs(s)) if kolL is None else V(*kolL)+V(-.05*s,0,.03*math.sin(2*p))
        for k, v in ek.items(): P[k] = np.asarray(v,float)+ (V(5*math.sin(2*p),0,0) if hasattr(v,"__len__") else 0)
        return P
    return h
def silah_iz(G, sk, H, f, f0, f1, a, b, renk, sure=2.4, el="R", on=.15):
    if not f0 < f <= f1+sure*.55: return
    son = min(f, f1); bas = max(f0, f-sure); D, C = [], []
    if son-bas < .15: return
    for q in np.linspace(son, bas, 16):
        I = sk(H(q)); h, d = (I.hR, I.wr) if el == "R" else (I.hL, I.wl); D.append(h+d*b*I.o); C.append(h+d*a*I.o)
    G.seritci(D, C, renk, on)
def carpma(G, c, t, r, renk, tohum=0, n=12):
    if not 0 <= t <= 1: return
    if t < .55: G.yildiz(c, r*(1-t*.9), renk[0], .7, 4, .14, .3+tohum); G.yildiz(c, r*.62*(1-t*.6), renk[1], .65, 4, .2, 1.1+tohum)
    kivilcim(G, c, t, n, r*2.0, renk, tohum)
def yerdalga(G, x, t, r, renk, y=0.):
    if 0 <= t <= 1:
        q = 1-(1-t)**2; G.halka(V(x,y,.02), r*q*(.62+.36*t), r*q, renk[1], n=44); G.halka(V(x,y,.025), r*q*.93, r*q*1.0, renk[0], n=44)
def buzdiken(G, c, boy, en, egim, mat="buz"):
    d = norm(V(egim,0,1)); g = gen_eksen(d); G.bicak(c, d, g, boy, en, mat, .8, .65)
def toz(G, x, t, n=6, gen=.5, tohum=0):
    if not 0 <= t <= 1: return
    for i in range(n):
        q = rastgele(i,tohum); yon = -1 if i % 2 else 1; r = .085*(1-t)*(.6+q); 
        if r > .02: G.disk(V(x+yon*(.12+gen*q*(1-(1-t)**2)), .1, .05+.16*q*t), r, "duman" if i % 3 else "duman2", -.4, 8)
def isin(G, x, t, en, renk, boy=4.2, y=0, on=.2):
    """gökten inen ışık sütunu"""
    if not 0 <= t <= 1: return
    w = en*math.sin(math.pi*min(1, t*.85+.15))
    for i, (m, k) in enumerate(zip(renk[::-1], (1,.66,.3))):
        o = KAMERA*(on+i*.03)+V(x,y,0); G.ekle([o-SAG*w*k, o+SAG*w*k, o+SAG*w*k+V(0,0,boy), o-SAG*w*k+V(0,0,boy)], [(0,1,2,3)], m, False)
def muhur(G, c, r, don, renk, duz=True, kose=3):
    """dönen büyü çemberi"""
    bas = 1; G.halka(c, r*.95, r, renk[1], duz, bas, n=48); G.halka(c, r*.70, r*.735, renk[2], duz, bas, n=48)
    A, B = (V(1,0,0),V(0,1,0)) if duz else (SAG, KAM_UST); Q = [c + (A*math.cos(don+2*math.pi*k/(kose*2))+B*math.sin(don+2*math.pi*k/(kose*2)))*r*.94 for k in range(kose*2)]
    for k in range(kose*2):
        a, b = Q[k], Q[(k+2) % (kose*2)]; u = norm(np.cross(b-a, np.cross(A,B)))*.014; G.ekle([a-u,b-u,b+u,a+u], [(0,1,2,3)], renk[0] if k % 2 else renk[1], False)

ROLLER = {}
def rol(i, **k): ROLLER[i] = dict(id=i, **k)
def T(**k): return {**TEMEL, **{a: (np.asarray(b,float) if hasattr(b,"__len__") else float(b)) for a, b in k.items()}}
FPS = dict(idle=8, run=13, attack=15, skill=15, ulti=14)

# 1. SAVAŞÇI: uc_rol.py içinde
rol("savasci")        # sırası korunsun diye yer tutar

# ================= 2. TANK =================
def tank():
    t = T(er=(.10,-.36,.02), sr=(118,-12,0), el=(.36,.12,.14), ar=(.20,-.19,0), al=(-.18,.19,0), egim=7, kalca=(0,0,.82), yaw=-30)
    sk = lambda P: Iskelet(P, 1.06, omuz=.265, kalcaE=.13, kol=(.27,.26), bacak=(.41,.41))
    A = Hareket(t, [(0,{}),(2.8,dict(er=(-.2,-.34,.55),sr=(140,-8,0),don=-30,egim=-4,kalca=(-.06,0,.80))),(3.6,dict(er=(-.22,-.34,.58),sr=(150,-8,0),don=-34,egim=-6,kalca=(-.07,0,.80))),(5,dict(er=(.46,-.26,-.02),sr=(-22,0,0),don=26,egim=28,kalca=(.16,0,.70),el=(.1,.35,.1),ar=(.40,-.19,0)),"i"),(7,dict(er=(.45,-.26,-.05),sr=(-26,0,0),don=26,egim=28,kalca=(.16,0,.69),el=(.1,.35,.1),ar=(.40,-.19,0))),(9.7,{})])
    S = Hareket(t, [(0,{}),(3,dict(el=(.16,.16,.12),don=-28,kalca=(-.22,0,.70),egim=14,al=(-.48,.19,0))),(4,dict(el=(.14,.16,.12),don=-32,kalca=(-.25,0,.69),egim=15,al=(-.5,.19,0))),(5.6,dict(el=(.56,-.02,.18),don=16,kalca=(.52,0,.76),egim=20,ar=(.85,-.19,0),al=(.1,.19,.05)),"i"),(9,dict(el=(.56,-.02,.18),don=16,kalca=(.54,0,.74),egim=20,ar=(.85,-.19,0),al=(.1,.19,0))),(13.6,{})])
    U = Hareket(t, [(0,{}),(3,dict(el=(.34,.08,.62),er=(.0,-.36,.30),kalca=(0,0,.86),egim=-6,bas=(-10,0,0))),(4.6,dict(el=(.34,.08,.68),er=(.0,-.36,.32),kalca=(0,0,.87),egim=-8,bas=(-12,0,0))),(6,dict(el=(.42,.04,.02),er=(.26,-.22,.18),sr=(85,0,0),kalca=(0,0,.64),egim=14,al=(-.4,.19,0)),"i"),(14.5,dict(el=(.42,.04,.02),er=(.26,-.22,.2),sr=(88,0,0),kalca=(0,0,.65),egim=13,al=(-.4,.19,0))),(17.6,{})])
    H = dict(idle=bosta(t), run=kosu(t, 14, .33, kolR=(.0,-.36,.06), kolL=(.36,.12,.14), sr=(150,-12,0), kalk=.2), attack=A, skill=S, ulti=U)
    def kalkan(G, I):
        R = Rz(-38+I.P["don"]*.5) @ Ry(4); c = I.hL+R@V(.07,0,.02); Z = np.linspace(-.60,.52,9); g, k = [], []
        for z in Z:
            w = .30*(1 if z > -.2 else max(.05,1-((-.2-z)/.4)**1.6)); w *= 1 if z < .4 else .9; g.append([c+R@V(.06*math.cos(u*1.45)-.03,u*w,z) for u in np.linspace(-1,1,9)])
        G.levha(g, "kcelik"); g = np.array(g); kn = list(g[:,0])+list(g[-1])+list(g[::-1,-1])+list(g[0,::-1]); G.boru(kn, .030, "altin", 6)
        o = R[:,0]*.03; G.levha(g[1:-1,2:-2]+o*.6, "mavi"); m = c+R@V(.07,0,.02)
        for a, b in ((V(.0,0,.30),V(.0,0,-.34)),(V(0,-.17,.1),V(0,.17,.1))): G.boru([m+R@a, m+R@(a*.5+b*.5), m+R@b], [.012,.034,.012], "altin", 6)
        G.kure(m+R@V(.0,0,.10), .062, "altin")
    def ciz(G, I, an, f, B):
        bacaklar(G, I, "kcelik", "celik", 1.2, "celik"); etek(G, I, "mavi", .40, (.15,.20), (.22,.27), satir=4, dalga=.0, aciklik=lambda a, q: math.cos(a) < .55 and math.cos(a) > -.6)
        govde(G, I, "kcelik", 1.35, 1.35, "deri"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a*1.4, b*1.38) for q, a, b in ((.22,.10,.125),(.45,.125,.155),(.72,.138,.180),(.95,.112,.17),(1.04,.07,.10))], "celik", 12)
        for q in (.08,.2): G.loft([(lerp(I.K,I.G,q+d), I.Rk[:,0], I.Rk[:,1], .158*I.o+e, .205*I.o+e) for d, e in ((0,.02),(.10,0))], "celik", 12)
        G.boru([I.g(.17,-.13,-.02), I.g(.205,0,-.12), I.g(.17,.13,-.02)], .02, "altin", 6); kollar(G, I, "kcelik", "celik", "kcelik", 1.32)
        omuzluk(G, I, "L", "celik", 1.5, 3, "altin"); omuzluk(G, I, "R", "celik", 1.62, 3, "altin")
        G.kure(I.b(0,0,.01), V(.15,.145,.17)*1.06, "celik", I.Rb); G.loft([(I.b(.035,0,z), I.Rb[:,0], I.Rb[:,1], r, r*.92) for z, r in ((-.17,.115),(-.09,.155),(.0,.16))], "celik", 12)
        G.kutu(I.b(.168,0,.022), V(.05,.20,.036), "kara", I.Rb)
        for y in (-.05,.045): G.kutu(I.b(.19,y,.022), V(.02,.036,.034), "buz2", I.Rb)
        G.kutu(I.b(.17,0,-.06), V(.06,.026,.16), "altin", I.Rb); G.levha(B["tug"], "mavi"); G.levha(np.array(B["tug"])+V(0,-.03,-.015), "mavi")
        g = gen_eksen(I.wr); G.boru([I.hR-I.wr*.22, I.hR+I.wr*.62], .026, "ahsap", 6); c = I.hR+I.wr*.62; y = norm(np.cross(I.wr,g))
        R = np.column_stack([g, y, I.wr]); G.kutu(c, V(.36,.19,.21), "kcelik", R); G.kutu(c+g*.19, V(.07,.23,.25), "celik", R); G.kutu(c-g*.19, V(.07,.23,.25), "celik", R); G.kutu(c, V(.10,.205,.225), "altin", R)
        kalkan(G, I)
    def fx(G, an, f, H):
        if an == "attack": silah_iz(G, sk, H, f, 3.6, 5.1, .3, .75, CELIKIZ, 2.2); carpma(G, V(1.15,0,.15), prog(f,4.9,8.6), .4, ALTIN, 3, 14); yerdalga(G, 1.1, prog(f,5,8.6), .6, ALTIN); toz(G, 1.1, prog(f,5,9), 7, .4)
        if an == "skill":
            toz(G, -.1, prog(f,4,9), 8, .7)
            for k in range(3):
                q = prog(f, 5.3+k*.9, 10+k*.9)
                if 0 <= q <= 1: r = .35+.55*q; G.halka(V(1.0+q*.7,0,.95), r*(.72+.24*q), r, BUZ[k], False, 1, -62, 62, 20, .2)
            carpma(G, V(1.25,0,.95), prog(f,5.4,9), .5, BUZ, 5, 16)
            if 4.2 < f < 6.4:
                for k in range(6): G.cizgi(V(.4-rastgele(k)*.3,0,.3+.24*k), V(-.7-rastgele(k,2)*.6,0,.3+.24*k), .03, "buz2" if k % 2 else "buz1", -.3)
        if an == "ulti":
            q = prog(f,6,16.4)
            if 0 <= q <= 1:
                r = 1.42*(1-(1-min(1,q*4))**3); son = max(0,(q-.8)/.2); c = V(.1,0,.0)
                for a0 in range(0,180,12):
                    if rastgele(a0,int(f)) > .12+son*.8: G.halka(c, r*.965, r, "buz1" if (a0/12+int(f)) % 5 == 0 else "altin2", False, 1, a0, a0+11.5, 4, .3)
                for k in range(6):                                  # altıgen parıltılar
                    a = math.radians(22+27*k); m = c+(SAG*math.cos(a)+KAM_UST*math.sin(a))*r*.80
                    if rastgele(k,int(f/2)) > .45 and son < .5: G.halka(m, .115, .14, "altin3", False, 1, 30, 390, 6, .25)
                G.halka(V(.1,0,.02), r*.94, r, "altin2"); G.halka(V(.1,0,.02), r*.80, r*.82, "altin3")
            isin(G, .42, prog(f,5.6,9), .22, ALTIN, 3.2); carpma(G, V(.42,0,.1), prog(f,5.8,9.5), .7, ALTIN, 6, 20)
            if f < 6: kivilcim(G, V(.45,0,1.75), prog(f,1.5,6), 12, .6, ALTIN, 4)
    def tug(H, r):
        def u(f): I = sk(H(f)); return [I.b(x,0,.17) for x in (.07,0,-.07,-.13)]
        return Kumas(u, 6, .34, V(-10 if r else -3,0,3), .1, None, V(-1.4,0,.8), yercekim=5)
    rol("tank", ad="Tank", acik="Kalkanıyla takımı korur, boss'un dikkatini çeker.", skill="Kalkan Çarpması", ulti="Altın Kale", renk="#ffd95a", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(tug=tug))
tank()

# 3. SUİKASTÇI: uc_rol.py içinde
rol("suikastci")      # sırası korunsun diye yer tutar

# ================= 4. NİŞANCI =================
def nisanci():
    t = T(el=(.34,.12,.20), sl=(62,0,0), er=(.02,-.28,.02), ar=(.16,-.15,0), al=(-.16,.15,0), egim=4, yaw=-38, kalca=(0,0,.89))
    sk = lambda P: Iskelet(P, .99, omuz=.185)
    ger = dict(el=(.50,.04,.40), sl=(90,0,0), er=(.22,-.10,.42), yaw=-58, kalca=(-.02,0,.85), ar=(.28,-.15,0), al=(-.30,.15,0))
    cek_ = dict(ger, er=(-.20,-.16,.43), don=-14, kalca=(-.05,0,.84)); bir = dict(ger, er=(-.36,-.24,.40), don=-22, kalca=(-.08,0,.84), el=(.54,.04,.40))
    A = Hareket(t, [(0,{}),(1.8,ger),(4,cek_),(5,cek_),(5.5,bir,"o"),(7,bir),(9.7,{})])
    yk = lambda p: dict(p, sl=(118,0,0), egim=-12, bas=(-18,0,0), el=(.36,.04,.62), er=(p["er"][0]+.02,-.14,.30 if p is not ger else .5))
    S = Hareket(t, [(0,{}),(2,ger),(4.6,dict(cek_,kalca=(-.06,0,.74),ar=(.34,-.15,0),al=(-.42,.15,0))),(6,dict(cek_,kalca=(-.06,0,.74),ar=(.34,-.15,0),al=(-.42,.15,0))),(6.5,dict(bir,kalca=(-.12,0,.74),ar=(.34,-.15,0),al=(-.42,.15,0)),"o"),(9,dict(bir,kalca=(-.12,0,.74),ar=(.34,-.15,0),al=(-.42,.15,0))),(13.6,{})])
    U = Hareket(t, [(0,{}),(2.5,yk(ger)),(6,yk(cek_)),(7.4,yk(cek_)),(8,yk(bir),"o"),(10,yk(bir)),(13,dict(ger)),(17.6,{})])
    H = dict(idle=bosta(t), run=kosu(t, 18, .44, kolL=(.22,.20,.10), sl=(40,0,0)), attack=A, skill=S, ulti=U); cekme = dict(attack=(1.8,5.1), skill=(2,6.1), ulti=(2.5,7.5))
    def ok(G, a, d, boy=.62, uc="celik", renk=None):
        G.boru([a, a+d*boy], .014, "ahsap", 5); g = gen_eksen(d); G.bicak(a+d*boy, d, g, .12, .036, uc, .5, .8)
        for k in (-1,1): G.ekle([a, a+g*k*.045-d*.03, a+g*k*.045+d*.07, a+d*.12], [(0,1,2,3)], "kirmizi", False)
    def ciz(G, I, an, f, B):
        bacaklar(G, I, "krem", "deri"); etek(G, I, "yesil", .34, (.12,.15), (.20,.24), satir=4, aciklik=lambda a, q: abs(math.cos(a)) < .25 and q > .3); govde(G, I, "yesil", .95, .95, "deri")
        G.boru([I.g(.12,.13,-.02), I.g(.12,-.02,-.20), I.k(.10,-.13,.08)], .024, "deri", 6); kollar(G, I, "yesil", "deri", "ten", .95); G.kure(I.g(0,0,.015), V(.16,.185,.085), "yesil", I.Rg, alt=-.3)
        yuz_kapusonda(G, I, "ten", 1.06); G.boru([I.b(.12,-.07,.10), I.b(.17,-.06,.04), I.b(.16,-.09,-.05)], [.03,.028,.008], "sacsari", 6); baslik(G, I, "yesil", 1.08, "kara", .05); yuz_kapusonda(G, I, "ten", 1.10); G.levha(B["pelerin"], "yesil")
        q0, q1 = I.g(-.17,.12,-.38), I.g(-.17,-.10,.04); G.boru([q0, q1], [.05,.062], "deri", 8)
        for k in range(4): p = q1+I.Rg@V(.02*(k % 2)-.01,-.03+.02*k,0); d = norm(q1-q0); G.boru([p, p+d*.13], .011, "ahsap", 4); G.ekle([p+d*.07+V(-.03,0,0), p+d*.17+V(-.03,0,0), p+d*.17+V(.03,0,0), p+d*.07+V(.03,0,0)], [(0,1,2,3)], "beyaz" if k % 2 else "kirmizi", False)
        u = I.wl; ile = norm(np.cross(u, KAMERA)) * -1; ile = ile if np.dot(ile, V(1,0,.01)) > 0 else -ile; b0, b1 = cekme.get(an, (9,9)); ger_ = np.clip(prog(f,b0,b0+2.2),0,1) if b0 <= f <= b1 else 0
        P = [I.hL+u*.58*z+ile*(.10*math.cos(z*1.57)-.16*abs(z)**2.2-ger_*.10*abs(z)**2+.03*abs(z)**8*3) for z in np.linspace(-1,1,13)]; G.boru(P, [.012+.020*math.cos(z*1.5) for z in np.linspace(-1,1,13)], "ahsap", 6); G.boru([P[5],P[7]], .034, "altin", 6)
        s = I.hR if ger_ > 0 else lerp(P[0],P[-1],.5)
        for e in (P[0],P[-1]): G.cizgi(e, s, .022, "cam1", .02, False)
        if ger_ > 0: d = norm(I.hL-I.hR); ok(G, I.hR, d, .66)
        if ger_ > .6 and an != "attack": G.kuresel(I.hR+norm(I.hL-I.hR)*.78, .08+.05*math.sin(f*2)+(.05 if an == "ulti" else 0), CAM, .3)
    def okizi(G, a, b, w, renk=CAM): G.cizgi(a, b, w, renk[2], .3); G.cizgi(lerp(a,b,.25), b, w*.6, renk[1], .33); G.cizgi(lerp(a,b,.55), b, w*.3, renk[0], .36)
    def fx(G, an, f, H):
        y = V(.62,0,1.30)
        if an == "attack":
            q = prog(f,5.2,8)
            if 0 <= q <= 1: x = .7+q*2.4; okizi(G, V(x-.95,0,1.28), V(x,0,1.27), .09); carpma(G, y+V(.1,0,0), q*1.2, .24, CAM, 1, 7)
        if an == "skill":
            if 3.4 < f < 6.4:
                for k in range(10): q = (rastgele(k)+f*.25) % 1; a = k*2.1; G.nokta(y+(SAG*math.cos(a)+KAM_UST*math.sin(a))*.55*(1-q), 2.2, CAM[k % 3])
            for k, a in enumerate((16,5,-6,-17)):
                q = prog(f,6.1+k*.25,9.2+k*.25)
                if 0 <= q <= 1: d = SAG*math.cos(math.radians(a))+KAM_UST*math.sin(math.radians(a)); x = .1+q*2.2; okizi(G, y+d*max(0,x-1.1), y+d*x, .13)
            carpma(G, y, prog(f,6.1,9.5), .42, CAM, 2, 14)
            q = prog(f,6.2,9.6)
            if 0 <= q <= 1: G.halka(y+V(.15,0,0), .4*q+.05, .4*q+.12*(1-q)+.06, "cam2", False, 1, -70, 70, 18, .3)
        if an == "ulti":
            y = V(.28,0,1.75)
            if 3.5 < f < 7.6: muhur(G, V(0,0,.03), .8*min(1,(f-3.5)/1.5), f*.25, CAM)
            q = prog(f,7.6,9.8)
            if 0 <= q <= 1: d = norm(V(.45,0,1)); okizi(G, y+d*q*1.6, y+d*(q*1.6+1.1), .2); carpma(G, y, q, .45, CAM, 3, 14)
            for k in range(20):
                t0 = 9.6+k*.24; q = prog(f,t0,t0+1.1); x = .45+1.5*rastgele(k,7); yy = .3*(rastgele(k,8)-.5)
                if 0 <= q <= 1: z = 4*(1-q); okizi(G, V(x-.25*z,yy,z+.9), V(x,yy,z+.03), .10)
                q = prog(f,t0+1.0,t0+3.3)
                if 0 <= q <= 1: G.halka(V(x,yy,.03), .22*q, .22*q+.06*(1-q), "cam2", n=14); kivilcim(G, V(x,yy,.05), q, 4, .35, CAM, k, yon=V(0,0,1))
    rol("nisanci", ad="Nişancı", acik="Uzaktan isabetli oklar atar, yeri iyi seçmeli.", skill="Rüzgâr Yelpazesi", ulti="Ok Yağmuru", renk="#58f0cc", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.14), 8, .62, V(-9 if r else -1,0,1.5 if r else 0), .12, govde_carp(sk,H))))
nisanci()

# ---------------- cübbeliler için ortak ----------------
def cubbe(G, I, mat, ic, boy=.80, hiz=0, r1=(.27,.29), tohum=0, yirt=0., serit=None, sal=None):
    s = V(-.16*hiz,0,0) if sal is None else sal; bacaklar(G, I, ic, "deri", .85)
    g = etek(G, I, mat, boy, (.122,.152), r1, sal=s, tohum=tohum, yirt=yirt, aciklik=lambda a, q: math.cos(a-.25) > .93 and q > .25)
    if serit:
        for j in range(len(g[0])-1):
            a, b = g[-1][j], g[-1][j+1]; n = np.array([g[-2][j], g[-2][j+1]])*.45+np.array([a,b])*.55; o = (a+b)/2-I.K; o[2] = 0; o = norm(o)*.012
            if math.cos(2*math.pi*(j+.5)/18-.25) <= .93: G.ekle([n[0]+o,n[1]+o,b+o,a+o], [(0,1,2,3)], serit)
def genkol(G, I, mat, el="ten", ucu=None, hangi="RL", k=1.):
    for s, a, d, h in (("R",I.oR,I.dR,I.hR),("L",I.oL,I.dL,I.hL)):
        if s not in hangi: continue
        G.kure(a, .08*k, mat); G.uzuv(a, d, .068*k, .062*k, mat); u = norm(h-d); L = np.linalg.norm(h-d); G.boru([d-u*.02, d+u*L*.55, d+u*L*.9+V(0,0,-.03)], [.06*k,.085*k,.118*k], mat, 9)
        if ucu: G.boru([d+u*L*.80+V(0,0,-.026), d+u*L*.92+V(0,0,-.031)], [.112*k,.124*k], ucu, 9)
        G.kure(h, .05, el)
def asa_poz(t): return dict(t)
BUYU_T = dict(er=(.40,-.24,.10), sr=(86,-4,0), el=(.14,.26,.06), ar=(.10,-.12,0), al=(-.10,.12,0), kalca=(0,0,.90), egim=4)
def buyu_hareket(t, kos=True):
    A = Hareket(t, [(0,{}),(2.6,dict(er=(.02,-.30,.30),sr=(118,-4,0),don=-26,el=(.34,.2,.30),egim=-3,kalca=(-.06,0,.89))),(3.6,dict(er=(.0,-.30,.32),sr=(122,-4,0),don=-30,el=(.36,.2,.32),egim=-4,kalca=(-.07,0,.89))),(5,dict(er=(.50,-.16,.30),sr=(28,0,0),don=20,el=(-.12,.3,.10),egim=14,kalca=(.10,0,.86),ar=(.26,-.12,0)),"i"),(7,dict(er=(.50,-.16,.29),sr=(26,0,0),don=20,el=(-.12,.3,.10),egim=14,kalca=(.10,0,.86),ar=(.26,-.12,0))),(9.7,{})])
    S = Hareket(t, [(0,{}),(3,dict(er=(.26,-.22,.48),sr=(90,0,0),el=(.22,.24,.46),egim=-8,bas=(-10,0,0),kalca=(0,0,.93))),(4.6,dict(er=(.26,-.22,.52),sr=(92,0,0),el=(.22,.24,.50),egim=-10,bas=(-12,0,0),kalca=(0,0,.94))),(6,dict(er=(.36,-.24,-.05),sr=(86,0,0),el=(.42,.2,.12),egim=16,kalca=(.04,0,.78),ar=(.2,-.12,0)),"i"),(10,dict(er=(.36,-.24,-.05),sr=(86,0,0),el=(.42,.2,.14),egim=15,kalca=(.04,0,.78),ar=(.2,-.12,0))),(13.6,{})])
    U = Hareket(t, [(0,{}),(3,dict(er=(.22,-.30,.30),sr=(95,-6,0),el=(.22,.34,.40),egim=-6,bas=(-10,0,0),kalca=(0,0,1.02),ar=(.08,-.1,.12),al=(-.10,.1,.10),tr=35,tl=35)),(8,dict(er=(.14,-.28,.58),sr=(90,0,0),el=(.12,.34,.58),egim=-12,bas=(-18,0,0),kalca=(0,0,1.22),ar=(.06,-.1,.32),al=(-.12,.1,.28),tr=45,tl=45)),(9.4,dict(er=(.14,-.28,.60),sr=(92,0,0),el=(.12,.34,.60),egim=-13,bas=(-18,0,0),kalca=(0,0,1.24),ar=(.06,-.1,.34),al=(-.12,.1,.30),tr=45,tl=45)),
        (10.8,dict(er=(.50,-.18,.22),sr=(36,0,0),el=(.42,.22,.22),egim=16,don=8,kalca=(.0,0,1.08),ar=(.10,-.1,.2),al=(-.2,.1,.2),tr=40,tl=40),"i"),(14.4,dict(er=(.50,-.18,.22),sr=(36,0,0),el=(.42,.22,.22),egim=15,don=8,kalca=(.0,0,1.02),ar=(.10,-.1,.14),al=(-.2,.1,.14),tr=35,tl=35)),(17.6,{})])
    return dict(idle=bosta(t), run=kosu(t, 15, .34, kolR=(.38,-.24,.12), sr=(72,-4,0), kalk=.18), attack=A, skill=S, ulti=U)

# ================= 5. BÜYÜCÜ =================
def buyucu():
    t = T(**BUYU_T); sk = lambda P: Iskelet(P, .98, omuz=.175)
    H = buyu_hareket(t)
    def ciz(G, I, an, f, B):
        cubbe(G, I, "mor", "siyah", .80, an == "run", serit="altin"); govde(G, I, "mor", .92, .95, "altin"); genkol(G, I, "mor", ucu="altin")
        G.kure(I.g(0,0,.01), V(.155,.185,.09), "siyah", I.Rg, alt=-.3); G.kutu(I.g(.15,0,-.03), V(.04,.06,.07), "altin", I.Rg)
        kafa(G, I); sac(G, I, "sacbeyaz"); G.levha(B["sac"], "sacbeyaz")
        R = I.Rb @ Ry(-9); c = I.b(-.005,0,.085)                      # geniş kenarlı şapka
        G.loft([(c+R@V(0,0,z), R[:,0], R[:,1], r, r*.94) for z, r in ((-.012,.315),(.010,.318),(.035,.175))], "mor", 18); G.loft([(c+R@V(0,0,z), R[:,0], R[:,1], r, r) for z, r in ((.025,.172),(.075,.160))], "altin", 14)
        u = [c+R@V(*p) for p in ((0,0,.06),(-.01,0,.18),(-.04,0,.29),(-.11,0,.38),(-.21,0,.40))]; G.boru(u, [.155,.125,.085,.05,.008], "mor", 12); G.boru([c+R@V(-.05,-.15,.05), c+R@V(-.16,-.2,.14), c+R@V(-.27,-.2,.13)], [.02,.03,.005], "camgobegi", 5)
        a, b = I.hR-I.wr*.62, I.hR+I.wr*.62; G.boru([a, lerp(a,b,.5), b], [.016,.022,.020], "ahsap", 6); g = gen_eksen(I.wr)
        for s in (-1,1): G.boru([b, b+g*s*.10+I.wr*.06, b+g*s*.105+I.wr*.17, b+g*s*.03+I.wr*.24], [.022,.022,.018,.006], "altin", 6)
        k = b+I.wr*.13; G.kure(k, V(.058,.058,.085), "buz", n=6, m=4, smooth=False); G.disk(k, .03, "mor1", .1, 6)
        if an in ("skill","ulti") and f > 1.5 or an == "attack" and 1.5 < f < 5.4: G.yildiz(k, .20+.05*math.sin(f*3), "mor2", .2); G.kuresel(k, .085, MOR, .25)
    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f,4.8,8.6)
            if 0 <= q <= 1:
                x = .95+q*1.6; z = 1.42-.15*q
                for k in range(7): G.disk(V(x-.12*k,0,z+.05*math.sin(f*2+k*1.2)), .15*(1-k/8), MOR[2] if k > 3 else MOR[1], .1-.02*k, 9)
                G.kuresel(V(x,0,z), .17, MOR, .3); G.yildiz(V(x,0,z), .30, "mor1", .45, 4, .12, f)
            carpma(G, V(.95,0,1.42), prog(f,4.8,7.6), .34, MOR, 2, 10)
        if an == "skill":
            if 1 < f < 6: muhur(G, V(1.05,0,.03), .80*min(1,(f-1)/2), f*.3, BUZ)
            for k, (x, y, h, e, w) in enumerate(((.62,-.15,.75,-.25,.12),(.95,.12,1.25,-.06,.17),(1.28,-.1,1.55,.08,.19),(1.6,.1,1.05,.28,.15),(1.12,-.3,.65,.0,.11),(1.5,-.28,.7,.35,.11))):
                q = prog(f,5.8+k*.28,7+k*.28)
                if q > 0 and f < 12.8: b = min(1,1-(1-min(1,q))**3); b *= 1 if f < 11 else max(.05,1-(f-11)/1.8); buzdiken(G, V(x,y,-.05), h*b, w, e)
            carpma(G, V(1.15,0,.5), prog(f,5.9,10), .62, BUZ, 5, 20); yerdalga(G, 1.12, prog(f,5.9,9.4), .9, BUZ); kivilcim(G, V(1.15,0,.8), prog(f,10.8,13.6), 20, 1., BUZ, 8)
        if an == "ulti":
            if f < 15: q = min(1,f/3); muhur(G, V(0,0,.03), .95*q, f*.18, MOR)
            if 2 < f < 14: muhur(G, V(1.0,.6,2.85), .85*min(1,(f-2)/3), -f*.2, MOR, False, 4)
            for k in range(14):
                if f < 10: q = (rastgele(k)+f*.12) % 1; a = k*2.4; G.nokta(V(math.cos(a)*.8,math.sin(a)*.3,2*q), 2.6*(1-q)+.8, MOR[k % 3])
            q = prog(f,9,11.6)
            if 0 <= q <= 1:                                           # meteor
                c = lerp(V(.35,0,3.6), V(1.2,0,.25), q**1.5); d = norm(V(-.85,0,3.3))
                for k in range(9): G.disk(c+d*.17*k+SAG*.05*math.sin(k*2+f*3), .34*(1-k/10), ("mor3","mor2")[k < 4], -.1-.02*k, 10)
                G.kure(c, .27, "komur", n=7, m=5, smooth=False); G.disk(c+V(.05,0,-.06), .17, "mor2", .35, 8); G.disk(c+V(.06,0,-.08), .09, "mor1", .4, 7)
            t2 = prog(f,11.5,16)
            if 0 <= t2 <= 1:
                r = 1.0*(1-(1-t2)**3); 
                if t2 < .5: G.kuresel(V(1.2,0,.3), r*(1.1-t2), MOR, .3)
                G.halka(V(1.2,0,.35), r*.93, r, "mor2", False, .75, 0, 180, 30, .2); isin(G, 1.2, t2*1.2, .3, MOR, 4); yerdalga(G, 1.2, t2, .88, MOR); carpma(G, V(1.2,0,.4), t2, .8, MOR, 9, 26)
    def sacu(H, r):
        def u(f): I = sk(H(f)); return [I.b(-.10,y,.0) for y in (-.10,-.05,0,.05,.10)]
        return Kumas(u, 7, .50, V(-8 if r else -1,0,1), .03, govde_carp(sk,H,.16))
    rol("buyucu", ad="Büyücü", acik="Kırılgandır ama en büyük alan hasarını verir.", skill="Buz Dikenleri", ulti="Mor Yıldız", renk="#c07bff", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(sac=sacu))
buyucu()

# ================= 6. ŞİFACI =================
def sifaci():
    t = T(**BUYU_T); sk = lambda P: Iskelet(P, .96, omuz=.165); H = buyu_hareket(t)
    def ciz(G, I, an, f, B):
        cubbe(G, I, "beyaz", "krem", .82, an == "run", (.26,.28), 2, serit="altin"); govde(G, I, "beyaz", .88, .92, "altin"); genkol(G, I, "beyaz", ucu="altin", k=.95)
        p = [I.K+I.Rk@V(.135,y,.0) for y in (-.05,.05)]; s = V(-.06*(an == "run"),0,0); G.levha([[q+V(.10*k,0,-.14*k)+s*k for q in p] for k in range(5)], "camgobegi")
        G.kure(I.g(0,0,.01), V(.15,.175,.08), "camgobegi", I.Rg, alt=-.35); G.kure(I.g(.13,0,-.04), .035, "altin"); kafa(G, I, goz="mavi"); sac(G, I, "sacsari"); G.levha(B["sac"], "sacsari")
        G.boru([I.b(.11,-.10,.07), I.b(.145,0,.10), I.b(.11,.10,.07)], .018, "altin", 5); G.halka(I.b(-.17,0,.12), .175, .215, "altin2", False, 1, n=24, on=-.1)
        a, b = I.hR-I.wr*.62, I.hR+I.wr*.60; G.boru([a,b], .018, "beyaz", 6); G.kure(b, .035, "altin"); g = gen_eksen(I.wr); c = b+I.wr*.15
        G.boru([c+(g*math.cos(x)+I.wr*math.sin(x))*.125 for x in np.linspace(-1.57,4.71,19)], .022, "altin", 6)
        for x in (0.5,2.6): q = c+(g*math.cos(x)+I.wr*math.sin(x))*.14; G.bicak(q, norm(q-c), np.cross(KAMERA,norm(q-c)), .13, .03, "altin", .5, .8)
        G.kuresel(c, .06+.01*math.sin(f), ALTIN, .05)
        if an in ("skill","ulti") and f > 1.5 or an == "attack" and 1.5 < f < 5.4: G.yildiz(c, .26+.05*math.sin(f*3), "altin2", .2)
    def arti(G, c, r, m): G.kutu(c+KAMERA*.5, V(r,.01,r*.34), m); G.kutu(c+KAMERA*.5, V(r*.34,.01,r), m)
    def kanat(G, I, ac, parla):
        for yon in (-1,1):
            for k in range(8):
                a = math.radians(lerp(100,12+k*9,ac) + 4*math.sin(parla+k*.4)); L = (.52+.075*k)*(.4+.6*ac); c = I.g(-.12,0,-.08); d = norm(SAG*yon*math.cos(a)+KAM_UST*math.sin(a)); g = norm(np.cross(KAMERA,d))
                for m, w, l, o in (("altin3",.075,1,-.55),("altin2",.055,.94,-.5),("altin1",.028,.82,-.45)): b = c+d*.08; n = b+KAMERA*o; G.ekle([n, n+d*L*l*.7+g*w, n+d*L*l, n+d*L*l*.7-g*w], [(0,1,2,3)], m, False)
    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f,4.8,8.6)
            if 0 <= q <= 1: x = .95+q*1.6; G.cizgi(V(x-.75,0,1.40), V(x,0,1.35), .14, "altin3", .2); G.kuresel(V(x,0,1.35), .13, ALTIN, .3); G.yildiz(V(x,0,1.35), .34, "altin1", .45, 4, .12, f*.5)
            carpma(G, V(.95,0,1.42), prog(f,4.8,7.6), .32, ALTIN, 2, 8)
        if an == "skill":
            if 1.5 < f < 13: q = min(1,(f-1.5)/3)*min(1,(13-f)/1.5); muhur(G, V(0,0,.03), 1.45*q, f*.12, YES, kose=4)
            yerdalga(G, 0, prog(f,5.8,9.5), 1.75, YES)
            for k in range(13):
                q = prog(f,5+k*.35,9.6+k*.35)
                if 0 <= q <= 1: x = (rastgele(k,2)-.5)*2.5; (arti if k % 2 else lambda G,c,r,m: G.kuresel(c,r*.5,YES))(G, V(x,(rastgele(k,3)-.5)*.6,.15+1.5*q), .17*math.sin(math.pi*(q*.9+.1)), YES[1])
            isin(G, 0, prog(f,5.6,9), .42, YES, 4, on=-1.2)
        if an == "ulti":
            I = sk(H(f)); ac = min(1,max(0,(f-3)/4.5)); ac = ac if f < 14 else max(0,1-(f-14)/3)
            if ac > .05: kanat(G, I, ac, f*.8)
            if f < 16: muhur(G, V(0,0,.03), 1.5*min(1,f/4), f*.1, ALTIN, kose=4)
            isin(G, 0, prog(f,9.6,14), .62, ALTIN, 4.3, on=-1.5); yerdalga(G, 0, prog(f,10,14.5), 1.95, ALTIN); yerdalga(G, 0, prog(f,11.4,15.6), 1.8, ALTIN)
            for k in range(22):
                q = prog(f,8+k*.22,13.4+k*.2)
                if 0 <= q <= 1: x = (rastgele(k,2)-.5)*3.4; c = V(x+.1*math.sin(q*7+k),(rastgele(k,3)-.5)*.5,2.5-2.4*q); G.cizgi(c-V(.05,0,-.07), c+V(.05,0,-.07), .06, ALTIN[k % 2], .4)
    def sacu(H, r):
        def u(f): I = sk(H(f)); return [I.b(-.10,y,-.02) for y in (-.11,-.055,0,.055,.11)]
        return Kumas(u, 9, .72, V(-8 if r else -1,0,1), .04, govde_carp(sk,H,.17))
    rol("sifaci", ad="Şifacı", acik="Takımı iyileştirir, düşenleri ayağa kaldırır.", skill="Yaşam Çemberi", ulti="Işık Kanatları", renk="#8cf07a", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(sac=sacu))
sifaci()

# ================= 7. ÇAĞIRICI =================
def cagirici():
    t = T(**dict(BUYU_T, egim=14, kalca=(0,0,.86), el=(.34,.22,.18), sl=(90,0,0), bas=(-6,0,0))); sk = lambda P: Iskelet(P, .99, omuz=.18); H = buyu_hareket(t)
    H["run"] = kosu(t, 24, .34, kolR=(.2,-.28,.12), kolL=(.3,.24,.16), sr=(60,-4,0), kalk=.18)
    def ruh(G, c, r, f, yon=1, kuy=7):
        """süzülen hayalet kafatası"""
        for k in range(kuy): G.disk(c+V(-yon*r*.42*(k+1),.02*k,.06*r*math.sin(f*1.7+k)*k*.5), r*(1-k/(kuy+.6)), YES[2] if k > 1 else YES[1], -.05-.02*k, 9)
        G.disk(c, r, "yes2", .2, 12); G.disk(c+V(yon*.05*r,0,.08*r), r*.78, "yes1", .23, 12); G.disk(c+V(yon*.42*r,0,.08*r), r*.22, "kara", .26, 7); G.disk(c+V(-yon*.12*r,0,.08*r), r*.20, "kara", .26, 7); G.kutu(c+KAMERA*.26+V(yon*.2*r,0,-.55*r), V(.7*r,.01,.12*r), "kara")
    def ciz(G, I, an, f, B):
        cubbe(G, I, "kcelik", "siyah", .80, an == "run", (.28,.30), 4, .32, sal=V(-.16 if an == "run" else -.03,0,0)); govde(G, I, "kcelik", .95, 1., "kemik"); genkol(G, I, "kcelik", "kemik", "camgobegi")
        G.kure(I.g(-.01,0,.02), V(.18,.205,.095), "siyah", I.Rg, alt=-.3); G.levha(B["pelerin"], "siyah")
        for k in range(7): a = -1.2+.4*k; G.boru([I.g(.14*math.cos(a),.17*math.sin(a),.0), I.g(.18*math.cos(a),.21*math.sin(a),-.09)], [.02,.006], "kemik", 5)
        baslik(G, I, "kcelik", 1.1, "kara", .06); G.kure(I.b(.10,0,.005), V(.09,.098,.115), "kemik", I.Rb); G.kure(I.b(.15,0,-.075), V(.055,.05,.06), "kemik", I.Rb)  # kafatası maske
        for y in (-.05,.05): G.kure(I.b(.172,y,.01), V(.025,.033,.036), "siyah", I.Rb); G.nokta(I.b(.2,y,.01), 1.2, "yes2", .03); G.boru([I.b(.06,y*2.1,.12), I.b(.04,y*4.2,.18), I.b(.07,y*4.8,.30), I.b(.12,y*4.2,.36)], [.032,.028,.018,.004], "kemik", 6)
        a, b = I.hR-I.wr*.60, I.hR+I.wr*.66; G.boru([a, lerp(a,b,.35)+V(.02,0,0), lerp(a,b,.7)-V(.02,0,0), b], .02, "ahsap", 6); g = gen_eksen(I.wr); g = g if g[0] > 0 else -g; G.boru([b, b+I.wr*.12+g*.04, b+I.wr*.14+g*.16, b+I.wr*.05+g*.21], [.022,.022,.018,.008], "ahsap", 6)
        c = b+I.wr*.05+g*.21+V(0,0,-.16); G.kuresel(c, .062+.008*math.sin(f*2), YES, .02)
        for z in (-.075,.075): G.kutu(c+V(0,0,z), V(.12,.12,.025), "altin")
        for x in (-.052,.052): G.boru([c+V(x,-.04,-.07), c+V(x,-.04,.07)], .009, "altin", 4)
        q = f*(2*math.pi/8); ruh(G, I.g(-.42+.05*math.cos(q),0,.20+.06*math.sin(q)), .10, f, 1, 4)
    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f,4.6,9)
            if 0 <= q <= 1: ruh(G, V(.8+1.5*q,0,1.2+.12*math.sin(q*6)), .19, f)
            carpma(G, V(.85,0,1.3), prog(f,4.6,7), .3, YES, 2, 8)
        if an == "skill":
            if 1 < f < 13: muhur(G, V(1.15,0,.03), .75*min(1,(f-1)/2)*min(1,(13-f)), f*.25, YES, kose=3)
            q = prog(f,5.6,13)                                        # yerden çıkan ruh muhafız
            if 0 <= q <= 1:
                h = min(1,q*4)*min(1,(1-q)*5); c = V(1.15,0,-.1+1.05*h); s = math.sin(f*1.1)*.04
                for k in range(9): G.disk(V(1.15+s*k*.3,0,max(.02,c[2]-.13*k)), .30*(1-k/13), "yes3", -.05, 11)
                for k in range(3): G.halka(c+V(0,0,-.06-.11*k), .15-.02*k, .19-.02*k, "yes1", False, .55, 190, 350, 12, .1)
                for y in (-1,1): e = c+V(.34*y,0,-.10); e2 = e+V(.18*y+.12,0,.28+.2*math.sin(f*.9)*y); G.cizgi(c+V(.15*y,0,.08), e, .10, "yes2", .05, False); G.cizgi(e, e2, .08, "yes2", .06, False); [G.cizgi(e2, e2+V(.10*math.cos(x),0,.16*math.sin(x)), .04, "yes1", .1) for x in (.6,1.3,2.0)]
                ruh(G, c+V(.02,0,.26), .20, f, 1, 0)
            yerdalga(G, 1.15, prog(f,5.6,9.5), .85, YES); kivilcim(G, V(1.15,0,.2), prog(f,5.6,10), 16, 1.1, YES, 3, yon=V(0,0,1))
        if an == "ulti":
            if f < 16: muhur(G, V(.5,0,.03), 1.45*min(1,f/4), f*.15, YES, kose=3)
            for k in range(9):
                q = prog(f,4+k*.6,11+k*.6)
                if 0 <= q <= 1: a = k*2.3+q*5; r = 1.35*(1-q*.35); ruh(G, V(.5+math.cos(a)*r,math.sin(a)*.4,.25+2.2*q), .13*math.sin(math.pi*(q*.85+.15)), f, -1 if math.sin(a) > 0 else 1, 5)
            q = prog(f,9.6,16.4)
            if 0 <= q <= 1:                                           # dev kemik el yerden kavrar
                h = min(1,q*5)*min(1,(1-q)*4); kap = np.clip((q-.22)/.16,0,1); b = V(1.25,0,-.2+.65*h)
                G.cizgi(V(1.25,0,-.2), b, .42, "yes3", .0, False); G.disk(b+V(0,0,.10), .33, "yes3", .05, 12); G.disk(b+V(0,0,.12), .27, "yes2", .08, 12)
                for k in range(5):
                    a0 = math.radians(150-30*k); p = b+V(math.cos(a0)*.28,0,.12+math.sin(a0)*.25)
                    for e in range(3): a0 += kap*(-.62 if k < 2 else (.62 if k > 2 else .0))*(1); n = p+V(math.cos(a0),0,math.sin(a0))*(.36-.05*e)*h; G.cizgi(p, n, .15-.025*e, "yes3", .1+.01*e, False); G.cizgi(p, n, .09-.02*e, "yes1", .2+.01*e, False); G.disk(n, .065, "yes2", .25, 7); p = n
            carpma(G, V(1.25,0,1.0), prog(f,11.4,15), .7, YES, 6, 22); yerdalga(G, 1.25, prog(f,9.6,13), .8, YES)
    rol("cagirici", ad="Çağırıcı", acik="Ruhları savaşa çağırır, boss'u oyalar.", skill="Ruh Muhafız", ulti="Mezarın Eli", renk="#8cf07a", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.15), 9, .78, V(-8 if r else -1,0,1), .15, govde_carp(sk,H,.17))))
cagirici()

# ================= 8. KEŞİŞ =================
def kesis():
    t = T(er=(.22,-.22,.24), el=(.40,.10,.30), ar=(.24,-.15,0), al=(-.24,.17,0), egim=9, kalca=(0,0,.79), yaw=-36); sk = lambda P: Iskelet(P, 1.0, omuz=.215)
    A = Hareket(t, [(0,{}),(1.6,dict(er=(-.16,-.28,.14),don=-34,kalca=(-.08,0,.77))),(2.8,dict(er=(.58,-.04,.36),don=34,kalca=(.18,0,.74),el=(-.02,.24,.18),ar=(.42,-.15,0),egim=14),"i"),(4,dict(er=(.56,-.04,.36),don=34,kalca=(.2,0,.74),el=(-.04,.24,.16),ar=(.42,-.15,0),egim=14)),(5.4,dict(er=(-.02,-.24,.18),don=-36,kalca=(.32,0,.78),el=(.58,.02,.48),ar=(.42,-.15,0),egim=10),"i"),(6.8,dict(er=(-.02,-.24,.18),don=-36,kalca=(.33,0,.78),el=(.58,.02,.48),ar=(.42,-.15,0),egim=10)),(9.6,{})])
    S = Hareket(t, [(0,{}),(2.6,dict(kalca=(-.08,0,.60),egim=20,er=(-.2,-.3,.1),el=(.1,.3,.1))),(4.4,dict(kalca=(.35,0,1.02),egim=-16,don=-30,er=(-.15,-.35,.3),el=(.2,.35,.35),ar=(1.15,-.1,1.05),al=(.2,.15,.25),tr=-30,tl=35),"o"),(6,dict(kalca=(.5,0,1.15),egim=-20,don=40,er=(.2,-.35,.35),el=(-.25,.3,.25),ar=(.3,-.15,.5),al=(1.32,.1,1.30),tr=40,tl=-35),"o"),(7.4,dict(kalca=(.6,0,1.1),egim=-8,don=-20,er=(-.1,-.35,.5),el=(.1,.35,.5),ar=(1.1,-.1,1.6),al=(.35,.15,.4),tr=-50,tl=40),"o"),(9,dict(kalca=(.62,0,.70),egim=26,er=(.3,-.3,.2),el=(-.2,.3,.2),ar=(1.1,-.1,0),al=(.2,.17,0)),"i"),(10.4,dict(kalca=(.6,0,.68),egim=26,er=(.3,-.3,.2),el=(-.2,.3,.2),ar=(1.1,-.1,0),al=(.2,.17,0))),(13.6,{})])
    u_ = [(0,{}),(3,dict(er=(.20,-.05,.28),el=(.20,.05,.28),kalca=(0,0,.80),egim=0,bas=(8,0,0))),(6,dict(er=(.20,-.05,.30),el=(.20,.05,.30),kalca=(0,0,.82),egim=0,bas=(8,0,0)))]
    for k in range(5): R = k % 2 == 0; u_.append((7+k,dict(er=(.60,-.05,.25+.1*(k % 3)) if R else (-.05,-.26,.2), el=(-.02,.24,.2) if R else (.60,.02,.25+.1*(k % 3)), don=32 if R else -32, kalca=(.14,0,.76), ar=(.38,-.15,0), egim=13),"l"))
    u_ += [(12.4,dict(er=(-.2,-.30,.18),el=(.42,.1,.4),don=-42,kalca=(-.05,0,.74))),(13.6,dict(er=(.60,-.02,.32),el=(-.1,.28,.16),don=38,kalca=(.24,0,.72),ar=(.5,-.15,0),egim=18),"i"),(15.4,dict(er=(.60,-.02,.32),el=(-.1,.28,.16),don=38,kalca=(.24,0,.72),ar=(.5,-.15,0),egim=18)),(17.7,{})]
    H = dict(idle=bosta(t,.02), run=kosu(t, 20, .46, kalk=.3), attack=A, skill=S, ulti=Hareket(t,u_))
    def ciz(G, I, an, f, B):
        bacaklar(G, I, "turuncu", "krem", 1.05); etek(G, I, "turuncu", .36, (.125,.155), (.21,.24), satir=4, aciklik=lambda a, q: abs(math.sin(a)) > .75, sal=V(-.05,0,0)); govde(G, I, "tenkoyu", 1.08, 1.05, "kirmizi")
        G.loft([(lerp(I.K,I.G,q)+I.Rg@V(0,y,0), I.Rg[:,0], I.Rg[:,1], a, b) for q, a, b, y in ((.1,.125,.155,0),(.45,.118,.14,.015),(.8,.138,.115,.065),(1.04,.09,.07,.11))], "turuncu", 12); kollar(G, I, "tenkoyu", "tenkoyu", "krem", 1.12)
        for a, b in ((I.dR,I.hR),(I.dL,I.hL)): G.boru([lerp(a,b,.45), lerp(a,b,.92)], [.062,.055], "krem", 8)
        kafa(G, I, "tenkoyu"); G.kure(I.b(-.03,0,.055), V(.128,.122,.125), "sackara", I.Rb, alt=.0); G.kure(I.b(-.07,0,.215), .065, "sackara"); G.boru([I.b(-.05,0,.16),I.b(-.06,0,.18)], .045, "kirmizi", 7); G.levha(B["bant"], "kirmizi"); G.levha(B["kusak"], "kirmizi")
        for k in range(11): a = math.pi*2*k/11; G.kure(I.g(.02+.15*math.cos(a), .15*math.sin(a), .03-.13*max(0,math.cos(a))), .036, "ahsap" if k % 3 else "altin", n=6, m=5)
        g = an != "idle" and an != "run"
        for h in (I.hR,I.hL): G.disk(h, .085+(.04 if g else 0)+.01*math.sin(f*2), "cam3" if not g else "cam2", -.08, 9); g and G.disk(h, .055, "cam1", .1, 8)
    def avuc(G, c, r, f):
        """ışıktan dev avuç"""
        for m, k, o in (("cam3",1.,.1),("cam2",.84,.14),("cam1",.55,.18)):
            G.disk(c, r*.60*k, m, o, 14, 1.05)
            for i, (a, L) in enumerate(((62,.95),(82,1.08),(101,1.03),(121,.88),(178,.75))): a = math.radians(a); d = SAG*math.cos(a)+KAM_UST*math.sin(a); G.cizgi(c+d*r*.35, c+d*r*L*(k*.25+.75), r*.27*k, m, o, False); G.disk(c+d*r*L*(k*.25+.75), r*.135*k, m, o, 8)
    def yumruk(G, c, r, t): G.disk(c, r, "cam3", .2, 10); G.disk(c+V(r*.2,0,0), r*.7, "cam2", .25, 9); G.disk(c+V(r*.35,0,0), r*.4, "cam1", .3, 8); [G.cizgi(c+V(-r,0,y*r*.5), c+V(-r*4,0,y*r*.5), r*.35, "cam3", .15) for y in (-1,0,1)]
    def fx(G, an, f, H):
        if an == "attack": 
            for k, (t0, c) in enumerate(((2.7,V(.98,0,1.10)),(5.3,V(1.15,0,1.25)))): q = prog(f,t0,t0+3); carpma(G, c, q, .34+.06*k, CAM, k, 9); 0 <= q <= 1 and G.halka(c, .34*q+.05, .34*q+.05+.07*(1-q), "cam2", False, 1, n=20, on=.2)
        if an == "skill":
            for s, a, b in (("aR",2.8,4.5),("aL",4.5,6.1),("aR",6.1,7.6)):
                if a < f <= b+1.4: 
                    Q = np.linspace(min(f,b), max(a,f-2.2), 14); D = [getattr(sk(H(q)),s)+V(.1,0,0) for q in Q]; C = [lerp(getattr(sk(H(q)),s), sk(H(q)).K, .55) for q in Q]; G.seritci(D, C, CAM, .2)
            for k, (t0, c) in enumerate(((4.3,V(1.2,0,1.15)),(5.9,V(1.4,0,1.4)),(7.3,V(1.2,0,1.75)))): carpma(G, c, prog(f,t0,t0+3), .36, CAM, k, 9)
            toz(G, 0, prog(f,2.8,7), 7, .5); yerdalga(G, .9, prog(f,8.9,12.4), .75, CAM); toz(G, .9, prog(f,9,13), 8, .5, 3)
        if an == "ulti":
            if 1 < f < 7: q = (f-1)/5; G.halka(V(0,0,.9), 1.1*(1-q*.6), 1.1*(1-q*.6)+.04, "cam2", False, 1, n=36, on=-.3); [G.nokta(V(0,0,1)+(SAG*math.cos(k*2.4)+KAM_UST*math.sin(k*2.4))*1.2*(1-((rastgele(k)+f*.2) % 1)), 2.4, CAM[k % 3]) for k in range(16)]
            if 6.4 < f < 12.6:
                for k in range(11): q = (rastgele(k)+f*.55) % 1; yumruk(G, V(.75+1.05*q,0,.55+1.1*rastgele(k,int(f*.55+rastgele(k)))), .12*math.sin(math.pi*(q*.8+.2)), q)
            q = prog(f,13.2,17)
            if 0 <= q <= 1: r = .85*min(1,q*4+.35)*(1 if q < .6 else (1-q)/.4); avuc(G, V(1.0+.35*q,0,1.15), r, f); yerdalga(G, 1.1, q, .95, CAM); carpma(G, V(1.35,0,1.1), q, .6, CAM, 5, 22)
    def bant(H, r):
        def u(f): I = sk(H(f)); return [I.b(-.12,-.02,.06), I.b(-.12,.02,.02)]
        return Kumas(u, 8, .48, V(-11 if r else -4,0,3 if r else 1), .02, None, V(-1.2,0,.4), yercekim=6)
    def kusak(H, r):
        def u(f): I = sk(H(f)); return [I.k(.02,-.16,.05), I.k(-.05,-.16,.05)]
        return Kumas(u, 7, .52, V(-8 if r else -1,0,1), .05, govde_carp(sk,H,.1))
    rol("kesis", ad="Keşiş", acik="Yumruk ve tekmeyle seri vurur, çabuk kaçar.", skill="Yükselen Girdap", ulti="Göğün Avucu", renk="#58f0cc", sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(bant=bant, kusak=kusak))
kesis()
