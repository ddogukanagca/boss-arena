"""Büyücü, şifacı, çağırıcı, keşiş, simyacı ve ozanın tam hâli (9. aşama): yeni hareketler, 3'lü vuruş, kaçış; ilk dördünün görünüşü de baştan.
Küre, ok, şişe, nota, ruh gibi uçan ve yerde kalan şeyleri oyun çizer (oyun.js); burada gövde, silah ve atış anının parıltısı vardır."""
from roller import *
from uc_rol import kombo
import roller as R_, ek_roller

def parla(G, f, k, y, renk, r=.34, yon=True):
    """atış anı: yıldız, açılan halka ve öne çizgi"""
    q = prog(f, k, k+3.4)
    if not 0 <= q <= 1: return
    G.yildiz(y, r*(1-q)+.04, renk[0], .4, 4, .15, .3); G.halka(y+V(.5*q,0,0), r*.9*q+.03, r*.9*q+.08*(1-q)+.04, renk[1], False, 1, 0, 360, 22, .3)
    if yon: G.cizgi(y, y+V(.8*q+.2,0,0), .10*(1-q), renk[1], .3)
def topla(G, f, a, b, c, renk, n=14, r=1.1):
    if a < f < b:
        for k in range(n): q = (rastgele(k)+f*.14) % 1; u = k*2.4; G.nokta(c+(SAG*math.cos(u)+KAM_UST*math.sin(u))*r*(1-q), 2.8*(1-q)+1, renk[k % 3])
def golge_yuz(G, I, parlak, ten=None, y0=.016, y1=.062, z=.018):
    """gölgede kalan yüz: yalnız ince, parlayan göz yarıkları seçilir"""
    G.kure(I.b(.052,0,.0), V(.092,.094,.124)*I.o, ten or "kara", I.Rb)
    for y in (-1,1): G.boru([I.b(.146,y*y0,z-.004), I.b(.138,y*(y0+y1)/2,z+.010), I.b(.116,y*y1,z+.030)], [.006,.015,.004], parlak, 5)
def astar(G, I, mat, kenar, h, kapali=False):
    """kapüşon: h (x, z, genişlik, yükseklik, eğim) halkalarından"""
    X, Y, Z = I.Rb[:,0], I.Rb[:,1], I.Rb[:,2]; G.loft([(I.b(x,0,z), Y, norm(Z+X*e), w*I.o, b*I.o) for x, z, w, b, e in h], mat, 14, kapak=False)
    x, z, w, b, e = h[0]; G.boru([I.b(x,0,z)+(Y*math.cos(a)*w+norm(Z+X*e)*math.sin(a)*b)*I.o for a in np.linspace(math.radians(-62),math.radians(242),16)], .015*I.o, kenar, 6); G.kure(I.b(.03,0,.03), V(.120,.120,.146)*I.o, "kara", I.Rb)
KAP = [(.172,.044,.094,.132,.46),(.124,.046,.124,.156,.34),(.050,.046,.142,.168,.16),(-.032,.034,.143,.164,.0),(-.104,.004,.118,.138,-.25),(-.166,-.046,.074,.090,-.6),(-.222,-.118,.034,.040,-.95),(-.252,-.180,.006,.008,-1.2)]
def asa_kombo(t):
    """asayla üç atış: ileri saplama, ters savurma, iki elle tepeden"""
    return kombo(t,
        ([(2.2,dict(er=(-.04,-.30,.34),sr=(124,-4,0),don=-32,el=(.38,.20,.32),egim=-3,kalca=(-.08,0,.87),al=(-.22,.12,0))),(3.9,dict(er=(-.06,-.30,.36),sr=(128,-4,0),don=-36,el=(.40,.20,.34),egim=-4,kalca=(-.09,0,.87),al=(-.22,.12,0))),
          (5.0,dict(er=(.54,-.12,.32),sr=(20,0,0),don=24,el=(-.16,.30,.12),egim=15,kalca=(.14,0,.82),ar=(.38,-.12,0)),"i"),(6.8,dict(er=(.53,-.12,.31),sr=(18,0,0),don=24,el=(-.16,.30,.12),egim=15,kalca=(.15,0,.82),ar=(.38,-.12,0))),(9.6,{})], 7.0),
        ([(1.4,dict(er=(.14,.12,.34),sr=(112,42,0),don=42,el=(-.10,.32,.14),egim=6,kalca=(.0,0,.83),ar=(.20,-.12,0),al=(-.20,.12,0))),(3.4,dict(er=(.10,.14,.38),sr=(122,44,0),don=48,el=(-.10,.32,.14),egim=4,kalca=(-.02,0,.83),ar=(.20,-.12,0),al=(-.22,.12,0))),
          (4.4,dict(er=(.46,-.36,.32),sr=(22,-44,0),don=-30,el=(.20,.34,.30),egim=13,kalca=(.16,0,.80),al=(.34,.12,0),ar=(.04,-.12,0)),"i"),(6.2,dict(er=(.44,-.38,.30),sr=(16,-48,0),don=-34,el=(.20,.34,.30),egim=13,kalca=(.17,0,.80),al=(.34,.12,0),ar=(.04,-.12,0))),(9.6,{})], 6.4),
        ([(2.4,dict(er=(.08,-.10,.70),sr=(106,0,0),el=(.10,.12,.60),don=-6,egim=-12,bas=(-12,0,0),kalca=(-.06,0,.93),ar=(.16,-.12,0),al=(-.24,.12,0))),(4.8,dict(er=(.02,-.10,.76),sr=(122,0,0),el=(.04,.12,.66),don=-8,egim=-16,bas=(-16,0,0),kalca=(-.08,0,1.00),ar=(.16,-.12,.08),al=(-.26,.12,.06),tr=25,tl=25)),
          (6.0,dict(er=(.50,-.06,.16),sr=(-2,0,0),el=(.40,.10,.20),don=6,egim=30,kalca=(.24,0,.68),ar=(.54,-.14,0),al=(-.30,.14,0)),"i"),(8.8,dict(er=(.50,-.06,.15),sr=(-4,0,0),el=(.40,.10,.19),don=6,egim=30,kalca=(.25,0,.68),ar=(.54,-.14,0),al=(-.30,.14,0))),(12.6,{})], 12))
KARE3 = dict(attack=10, attack2=10, attack3=13); FPS3 = dict(attack=15, attack2=15, attack3=15)
def degistir(i, **k): ROLLER[i].update(k)

# ================= BÜYÜCÜ: yıldız astarlı eğri şapka, gölgede yüz, çevresinde dönen kristaller =================
def buyucu():
    t = T(**dict(BUYU_T, yaw=-26)); sk = lambda P: Iskelet(P, 1.0, omuz=.18); H = buyu_hareket(t); H["attack"], H["attack2"], H["attack3"] = asa_kombo(t)
    # E: asayı yere vurup geriye kayar (kopyası yerinde kalır)
    H["skill"] = Hareket(t, [(0,{}),(1.8,dict(er=(.34,-.20,-.02),sr=(88,0,0),el=(-.10,.40,.34),egim=20,kalca=(.0,0,.76),don=-20),"i"),(3.2,dict(er=(.40,-.26,.18),sr=(70,0,0),el=(-.16,.44,.40),egim=-10,kalca=(-.04,0,.84),don=-26,ar=(.28,-.12,.10),al=(.10,.12,.06)),"o"),(6,dict(er=(.40,-.26,.18),sr=(70,0,0),el=(-.14,.42,.36),egim=-6,kalca=(-.04,0,.82),don=-22,ar=(.26,-.12,0),al=(-.20,.12,0))),(9.6,{})])
    H["kacis"] = Hareket(t, [(0,{}),(2,dict(kalca=(0,0,.60),egim=34,er=(.20,-.10,.20),el=(.24,.10,.22),sr=(90,0,0)),"o"),(5,dict(kalca=(0,0,.60),egim=34,er=(.20,-.10,.20),el=(.24,.10,.22),sr=(90,0,0))),(7.6,{})])
    def ciz(G, I, an, f, B):
        o = I.o; hz = an == "run"; cubbe(G, I, "mor", "siyah", .80, hz, (.28,.31), 0, serit="altin")
        etek(G, I, "siyah", .46, (.135,.165), (.25,.28), satir=4, sal=V(-.10*hz,0,0), aciklik=lambda a, q: math.cos(a) > .10)                                   # arkadan dökülen ikinci kat
        govde(G, I, "mor", .94, .97, "altin"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a, b) for q, a, b in ((.30,.104,.130),(.60,.130,.170),(.92,.116,.164))], "siyah", 12)
        for y in (-1,1): G.boru([I.g(.135,y*.040,-.03), I.g(.148,y*.020,-.16), I.k(.130,y*.030,.06)], [.012,.016,.010], "altin", 5)
        G.kure(I.g(.148,0,-.05), V(.026,.042,.052)*o, "mor2", I.Rg); genkol(G, I, "mor", "siyah", "altin")
        for k in range(9):                                                                                                                                  # yüksek, sivri yaka
            a = math.radians(70+220*k/8); G.bicak(I.g(math.cos(a)*.11,math.sin(a)*.15,.0), I.Rg@norm(V(math.cos(a)*.55,math.sin(a)*.62,.80)), I.Rg@V(-math.sin(a),math.cos(a),0), .20*o, .050*o, "siyah" if k % 2 else "mor", .2, .5)
        g = np.array(B["pelerin"]); G.levha(g, "yildizkumas", tirtik=lambda i, j: i >= len(g)-2 and j % 2 == 0); G.boru([I.g(-.10,-.20,.01), I.g(-.14,0,.03), I.g(-.10,.20,.01)], .026*o, "altin", 6)
        golge_yuz(G, I, "mor2"); G.kure(I.b(-.03,0,.02), V(.120,.118,.130)*o, "sacbeyaz", I.Rb, alt=-.4); G.levha(B["sac"], "sacbeyaz")
        for y in (-1,1): G.boru([I.b(.06,y*.105,.05), I.b(.09,y*.118,-.06), I.b(.07,y*.110,-.20), I.b(.085,y*.095,-.30)], [.030,.030,.020,.004], "sacbeyaz", 6)
        R = I.Rb @ Ry(-11); c = I.b(-.005,0,.082)                                                                                                         # geniş, dalgalı kenarlı eğri şapka
        N = 24; kn = [c+R@V(math.cos(a)*(.335+.03*math.cos(3*a)), math.sin(a)*(.325+.02*math.sin(2*a)), .030*math.sin(2*a)-.030*math.cos(a)) for a in np.linspace(0,2*math.pi,N+1)]; ic = [c+R@V(math.cos(a)*.15,math.sin(a)*.15,.035) for a in np.linspace(0,2*math.pi,N+1)]
        G.levha([ic, [lerp(a,b,.5)+V(0,0,.012) for a, b in zip(ic,kn)], kn], "mor"); G.levha([[p-V(0,0,.014) for p in s] for s in (ic,kn)], "yildizkumas"); G.boru(kn, .014*o, "altin", 5)
        G.loft([(c+R@V(0,0,z), R[:,0], R[:,1], r, r) for z, r in ((.022,.170),(.080,.158))], "siyah", 14); G.kutu(c+R@V(.160,0,.052), V(.03,.060,.052)*o, "altin", R)
        G.boru([c+R@V(*p) for p in ((0,0,.06),(-.01,0,.18),(-.05,.01,.31),(-.13,.02,.42),(-.25,.03,.44),(-.33,.04,.38))], [.154,.126,.092,.060,.032,.006], "mor", 12)
        for k, (x, z, r) in enumerate(((-.02,.20,.126),(-.08,.35,.080))): G.loft([(c+R@V(x-.008*j,0,z+.03*j), R[:,0], R[:,1], r*1.03, r*1.03) for j in (0,1)], "altin", 12)
        a, b = I.hR-I.wr*.66, I.hR+I.wr*.62; G.boru([a, lerp(a,b,.3)+V(0,.012,0), lerp(a,b,.7)-V(0,.012,0), b], [.014,.022,.020,.024], "ahsap", 6); g = gen_eksen(I.wr)
        for s in (-1,1): G.boru([b, b+g*s*.11+I.wr*.05, b+g*s*.13+I.wr*.19, b+g*s*.04+I.wr*.30], [.026,.024,.018,.005], "altin", 6)
        k_ = b+I.wr*.15; G.kure(k_, V(.060,.060,.092), "mor2", n=6, m=4, smooth=False); guc = 1.4 if an in ("skill","ulti","attack","attack2","attack3") else 1.
        for k in range(3): u = f*(2*math.pi/8)+k*2.094; p = k_+g*math.cos(u)*.17+np.cross(I.wr,g)*math.sin(u)*.17; G.bicak(p-I.wr*.05, I.wr, g, .10, .020, "buz", .8, .5)   # dönen kırık kristaller
        G.disk(k_, .09*guc, "mor3", -.05, 8); G.disk(k_, .05*guc, "mor1", .1, 6)
    def fx(G, an, f, H):
        for ad, k, y, r in (("attack",4.9,V(1.0,0,1.28),.36),("attack2",4.3,V(.95,-.1,1.30),.36),("attack3",5.9,V(1.0,0,1.05),.56)):
            if an == ad: parla(G, f, k, y, MOR, r)
        if an == "skill": yerdalga(G, 0, prog(f,1.6,6), 1.5, MOR); parla(G, f, 1.6, V(.2,0,.9), MOR, .7, False)
        if an == "ulti":
            topla(G, f, 1, 10.4, V(.5,0,1.6), MOR, 20, 1.6)
            if 2 < f < 14: muhur(G, V(0,0,.03), 1.15*min(1,(f-2)/3), f*.2, MOR, kose=4)
            if 4 < f < 10.8: r = .10+.26*min(1,(f-4)/5); c = V(.62,0,1.75); G.disk(c, r*1.6, "mor3", -.1, 12); G.disk(c, r, "kara", .1, 12); G.yildiz(c, r*1.9, "mor1", -.15, 4, .12, f*.5)
            parla(G, f, 10.4, V(1.0,0,1.2), MOR, .8)
    sacu = ROLLER["buyucu"]["kumas"]["sac"]
    rol("buyucu", ad="Büyücü", acik="Yavaş uçan kürelerle ağır vurur, kara delik açar.", skill="Ayna", ulti="Kara Delik", renk="#c07bff", sk=sk, H=H, ciz=ciz, fx=fx, kare=dict(KARE3, skill=10), fps=FPS3,
        kumas=dict(sac=lambda H, r: Kumas(lambda f: (lambda I: [I.b(-.11,y,-.02) for y in (-.10,-.05,0,.05,.10)])(sk(H(f))), 8, .58, V(-8 if r else -1,0,1), .03, govde_carp(sk,H,.17)), pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.18,-.13,-.02), 9, .90, V(-9 if r else -1.2,0,1.6 if r else .1), .13, govde_carp(sk,H,.20), tavan=-.02)))
buyucu()

# ================= ŞİFACI: gözleri altın bağlı, güneş halkalı, uzun şeritli =================
def sifaci():
    t = T(**dict(BUYU_T, yaw=-26)); sk = lambda P: Iskelet(P, .98, omuz=.168); H = buyu_hareket(t); H["attack"], H["attack2"], H["attack3"] = asa_kombo(t)
    su = dict(kalca=(.04,0,.98), egim=24, don=0, bas=(-12,0,0), er=(-.16,-.36,.30), sr=(150,-20,0), el=(-.10,.38,.34), ar=(-.16,-.10,.30), al=(-.34,.10,.22), tr=50, tl=55); H["kacis"] = Hareket(t, [(0,{}),(1.4,su,"o"),(5.6,su),(7.6,{})])
    def kanat(G, I, ac, s):
        for yon in (-1,1):
            for kat, (n, L0, m) in enumerate(((7,.50,"altin2"),(6,.36,"altin1"))):
                for k in range(n):
                    a = math.radians(lerp(96,14+k*(13-2*kat),ac)+3*math.sin(s+k*.5)); L = (L0+.085*k)*(.35+.65*ac); d = norm(V(-.30,yon*math.cos(a),math.sin(a))); g = norm(np.cross(V(1,0,0),d)); c = I.g(-.14-.03*kat,yon*.05,-.06); G.ekle([c, c+d*L*.65+g*.075, c+d*L, c+d*L*.65-g*.075], [(0,1,2,3)], m, False)
    def ciz(G, I, an, f, B):
        o = I.o; hz = an == "run"; cubbe(G, I, "beyaz", "krem", .84, hz, (.27,.30), 2, serit="altin"); etek(G, I, "camgobegi", .40, (.132,.160), (.23,.26), satir=4, sal=V(-.08*hz,0,0), aciklik=lambda a, q: abs(math.sin(a)) < .55)
        govde(G, I, "beyaz", .90, .93, "altin"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a, b) for q, a, b in ((.34,.098,.124),(.62,.122,.160),(.90,.110,.156))], "krem", 12); genkol(G, I, "beyaz", ucu="altin", k=.98)
        for d, h in ((I.dR,I.hR),(I.dL,I.hL)): G.boru([lerp(d,h,.05),lerp(d,h,.16)], .076*o, "altin", 8)
        for y in (-.055,.055): G.levha(np.array(B["seritR" if y < 0 else "seritL"]), "camgobegi")
        p = [I.K+I.Rk@V(.140,y,.02) for y in (-.06,.06)]; s = V(-.06*hz,0,0); G.levha([[q+V(.10*k,0,-.15*k)+s*k for q in p] for k in range(5)], "altin"); G.levha([[lerp(p[0],p[1],u)+V(.10*k+.012,0,-.15*k)+s*k for u in (.22,.78)] for k in range(5)], "beyaz")
        G.kure(I.g(0,0,.015), V(.150,.178,.085)*o, "camgobegi", I.Rg, alt=-.35); G.kure(I.g(.140,0,-.04), V(.026,.046,.046)*o, "altin", I.Rg); G.boru([I.g(.14,0,-.09), I.g(.15,0,-.20)], [.014,.004], "altin", 5)
        G.kure(I.b(.052,0,.0), V(.092,.094,.124)*o, "ten", I.Rb); G.kure(I.b(.085,0,-.062), V(.052,.052,.046)*o, "ten", I.Rb)
        G.loft([(I.b(.030,0,z), I.Rb[:,0], I.Rb[:,1], .118*o, .104*o) for z in (-.004,.044)], "altin", 14); G.kure(I.b(.150,0,.020), V(.012,.026,.026)*o, "altin1", I.Rb)                                      # göz bağı
        G.kure(I.b(-.030,0,.036), V(.136,.130,.140)*o, "sacsari", I.Rb, alt=-.35); G.levha(B["sac"], "sacsari")
        for y in (-1,1): G.boru([I.b(.095,y*.03,.130), I.b(.115,y*.088,.075), I.b(.080,y*.122,-.04), I.b(.075,y*.116,-.20)], [.034,.032,.024,.004], "sacsari", 6)
        c = I.b(-.15,0,.10)                                                                                                                                # güneş halkası: başın arkasında ışınlar
        H_ = lambda a, r: c+(I.Rb[:,1]*math.cos(a)+I.Rb[:,2]*math.sin(a))*r*o; G.boru([H_(a,.235) for a in np.linspace(0,2*math.pi,25)], .013*o, "altin", 5)
        for k in range(12): a = 2*math.pi*k/12+.26; G.bicak(H_(a,.245), norm(H_(a,1)-c), I.Rb[:,0], (.11 if k % 2 else .065)*o, .018*o, "altin", .5, .7)
        a, b = I.hR-I.wr*.66, I.hR+I.wr*.58; G.boru([a,b], .018, "beyaz", 6); g = gen_eksen(I.wr); m = b+I.wr*.17; G.kure(b, .036, "altin"); G.kure(a, .026, "altin")
        G.boru([m+(g*math.cos(x)+I.wr*math.sin(x))*.140 for x in np.linspace(-1.57,4.71,21)], .020, "altin", 6)
        for x in (0.1,.85,1.57,2.29,3.04): q = m+(g*math.cos(x)+I.wr*math.sin(x))*.15; G.bicak(q, norm(q-m), np.cross(KAMERA,norm(q-m)), .12, .026, "altin", .5, .8)
        guc = 1.5 if an not in ("idle","run") else 1.; G.disk(m, .10*guc, "altin3", -.08, 10); G.disk(m, .06*guc, "altin1", .05, 8); G.yildiz(m, .17*guc+.02*math.sin(f), "altin2", .1, 4, .12, .4)
        if an == "ulti":
            ac = min(1,max(0,(f-3)/4.5)); ac = ac if f < 14 else max(0,1-(f-14)/3)
            if ac > .05: kanat(G, I, ac, f*.8)
    def fx(G, an, f, H):
        for ad, k, y, r in (("attack",4.7,V(1.0,0,1.28),.32),("attack2",4.3,V(.95,-.1,1.30),.32),("attack3",5.9,V(1.0,0,1.05),.50)):
            if an == ad: parla(G, f, k, y, ALTIN, r)
        if an == "skill": topla(G, f, 1, 6, V(.4,0,1.5), YES, 14); parla(G, f, 5.5, V(.8,0,1.2), YES, .5); yerdalga(G, 0, prog(f,5.5,10), 1.5, YES)
        if an == "ulti":
            if f < 16: muhur(G, V(0,0,.03), 1.5*min(1,f/4), f*.1, ALTIN, kose=4)
            for k in range(3): yerdalga(G, 0, prog(f,9.8+k*1.2,14.2+k*1.2), 2.3-.3*k, ALTIN if k % 2 else YES)
            for k in range(20):
                q = prog(f,8+k*.22,13.4+k*.2)
                if 0 <= q <= 1: a = k*2.4; c = V(1.5*math.cos(a)*rastgele(k),1.5*math.sin(a)*rastgele(k),2.6-2.5*q); G.cizgi(c, c+V(.04,0,.12), .07, ALTIN[k % 2], .3)
    def serit(y):
        return lambda H, r: Kumas(lambda f: (lambda I: [I.k(-.12,y,.06), I.k(-.12,y*1.9,.05)])(sk(H(f))), 9, .80, V(-10 if r else -2,y*8,2.5 if r else .6), .04, govde_carp(sk,H,.19), V(-1,0,.1), yercekim=6)
    rol("sifaci", ad="Şifacı", acik="Işığıyla hem vurur hem iyileştirir, düşenleri kaldırır.", skill="Işık Köprüsü", ulti="Işık Kanatları", renk="#8cf07a", sk=sk, H=H, ciz=ciz, fx=fx, kare=KARE3, fps=FPS3,
        kumas=dict(sac=lambda H, r: Kumas(lambda f: (lambda I: [I.b(-.11,y,-.02) for y in (-.11,-.055,0,.055,.11)])(sk(H(f))), 10, .84, V(-8 if r else -1,0,1), .04, govde_carp(sk,H,.18)), seritR=serit(-.06), seritL=serit(.06)))
sifaci()

# ================= ÇAĞIRICI: geyik kafataslı, hayalet mavisi fenerli, zincirli =================
def cagirici():
    t = T(er=(.26,-.26,.16), sr=(40,-10,0), el=(.36,.18,.26), sl=(90,0,0), ar=(.16,-.14,0), al=(-.16,.14,0), egim=15, kalca=(0,0,.84), bas=(-6,0,0), yaw=-30); sk = lambda P: Iskelet(P, 1.03, omuz=.195); H = buyu_hareket(dict(t)); H["idle"] = bosta(t); H["run"] = kosu(t, 24, .38, kolR=(.10,-.30,.14), kolL=(.30,.22,.22), sr=(160,-10,0), kalk=.2)
    A1, A2, A3 = kombo(t,       # kırbaç: sağdan sola, soldan sağa, tepeden yere
        ([(2.4,dict(er=(-.20,-.38,.46),sr=(150,-30,0),don=-46,egim=4,kalca=(-.08,0,.80),al=(-.34,.14,0))),(3.6,dict(er=(-.22,-.40,.48),sr=(158,-30,0),don=-50,egim=3,kalca=(-.09,0,.80),al=(-.34,.14,0))),(5.0,dict(er=(.52,-.04,.30),sr=(4,10,0),don=34,egim=20,kalca=(.18,0,.76),ar=(.48,-.14,0),el=(.10,.34,.24)),"i"),(6.8,dict(er=(.36,.14,.14),sr=(-20,50,0),don=46,egim=20,kalca=(.20,0,.76),ar=(.48,-.14,0),el=(.06,.36,.22)),"o"),(9.6,{})], 7.2),
        ([(1.5,dict(er=(.10,.20,.40),sr=(140,60,0),don=48,egim=10,kalca=(.0,0,.78),ar=(.26,-.14,0))),(3.4,dict(er=(.06,.22,.44),sr=(150,60,0),don=54,egim=8,kalca=(-.02,0,.78),ar=(.26,-.14,0))),(4.6,dict(er=(.50,-.30,.30),sr=(4,-16,0),don=-28,egim=18,kalca=(.18,0,.76),al=(.36,.14,0)),"i"),(6.4,dict(er=(.28,-.46,.16),sr=(-20,-60,0),don=-44,egim=18,kalca=(.20,0,.76),al=(.36,.14,0)),"o"),(9.6,{})], 6.8),
        ([(2.6,dict(er=(-.06,-.22,.84),sr=(110,0,0),el=(.22,.22,.50),don=-18,egim=-12,bas=(-10,0,0),kalca=(-.06,0,.90),al=(-.30,.14,0))),(5.4,dict(er=(-.16,-.24,.88),sr=(140,0,0),el=(.22,.22,.54),don=-26,egim=-16,bas=(-12,0,0),kalca=(-.08,0,.98),al=(-.32,.14,.06),tl=25)),(7.0,dict(er=(.52,-.12,.02),sr=(-18,0,0),el=(-.06,.34,.30),don=20,egim=36,kalca=(.26,0,.64),ar=(.60,-.16,0)),"i"),(9.6,dict(er=(.52,-.12,.0),sr=(-20,0,0),el=(-.06,.34,.30),don=20,egim=36,kalca=(.27,0,.64),ar=(.60,-.16,0))),(12.6,{})], 12))
    H.update(attack=A1, attack2=A2, attack3=A3)
    go = dict(kalca=(.06,0,.56), egim=52, don=0, bas=(-30,0,0), er=(-.24,-.30,.20), sr=(180,0,0), el=(-.10,.30,.26), ar=(.40,-.14,0), al=(-.56,.14,.08), tl=35); H["kacis"] = Hareket(t, [(0,{}),(1.2,go,"o"),(5.4,go),(7.6,{})]); RUH = BUZ
    def ciz(G, I, an, f, B):
        o = I.o; hz = an == "run"; cubbe(G, I, "kcelik", "siyah", .82, hz, (.29,.31), 4, .34, sal=V(-.16 if hz else -.03,0,0)); govde(G, I, "kcelik", .97, 1.02, "kemik"); genkol(G, I, "kcelik", "kemik", "siyah")
        for k in range(5):                                                                                                                                 # göğüste kaburgalar
            for y in (-1,1): G.boru([I.g(.128,y*.012,-.06-.055*k), I.g(.132,y*(.085-.006*k),-.045-.055*k), I.g(.070,y*(.150-.008*k),-.03-.055*k)], [.014,.014,.005], "kemik", 5)
        for d, h in ((I.dR,I.hR),(I.dL,I.hL)):
            for q in (.30,.50,.70): G.boru([lerp(d,h,q),lerp(d,h,q+.06)], .100*o, "kemik", 8)
        G.kure(I.g(-.01,0,.02), V(.180,.210,.098)*o, "siyah", I.Rg, alt=-.3); g = np.array(B["pelerin"]); G.levha(g, "siyah", tirtik=lambda i, j: i >= len(g)-3 and rastgele(i,j) > .55)
        for k in range(9): a = -1.6+.4*k; G.boru([I.g(.14*math.cos(a),.17*math.sin(a),.0), I.g(.19*math.cos(a),.23*math.sin(a),-.11)], [.022,.005], "kemik", 5)
        for s in (-1,1):                                                                                                                                   # omuzlarda küçük kafatasları
            c = I.oR if s < 0 else I.oL; c = c+I.Rg@V(.02,s*.05,.07)*o; G.kure(c, V(.066,.058,.062)*o, "kemik", I.Rg); G.kutu(c+I.Rg@V(.045,0,-.045)*o, V(.05,.05,.03)*o, "kemik", I.Rg)
            for y in (-1,1): G.disk(c+I.Rg@V(.058,y*.022,.004)*o, .016, "buz2", .02, 6)
        astar(G, I, "kcelik", "siyah", KAP); G.kure(I.b(.075,0,.012), V(.100,.092,.104)*o, "kemik", I.Rb); G.loft([(I.b(x,0,z), I.Rb[:,1], I.Rb[:,2], a*o, b*o) for x, z, a, b in ((.130,-.020,.056,.046),(.200,-.050,.040,.032),(.262,-.076,.026,.020))], "kemik", 8)   # uzun geyik kafatası
        for y in (-1,1):
            G.kure(I.b(.146,y*.052,.030), V(.026,.026,.028)*o, "kara", I.Rb); G.disk(I.b(.176,y*.054,.030), .020*o, "buz2", .03, 7); G.disk(I.b(.180,y*.054,.030), .010*o, "buz1", .04, 6)
            kb = [I.b(.02,y*.085,.130), I.b(-.02,y*.170,.230), I.b(.00,y*.260,.330), I.b(.07,y*.300,.440)]; G.boru(kb, [.030,.024,.018,.004], "kemik", 6)                                                                 # çatallı boynuz
            for p, d, L in ((1,V(.5,y*.1,.9),.16),(2,V(.75,y*.2,.6),.15),(2,V(-.5,y*.4,.8),.12)): G.bicak(kb[p], I.Rb@norm(d), V(1,0,0), L*o, .016*o, "kemik", .9, .9)
        d = I.wr; G.boru([I.hR-d*.12, I.hR+d*.16], [.022,.028], "kemik", 6); G.kure(I.hR+d*.18, .038, "celik", n=8, m=5)                                                                                                        # kırbaç kabzası ve sarkan zincir
        if an not in ("attack","attack2","attack3"):
            p = I.hR+d*.20
            for k in range(9): n_ = p+norm(d*(1-k/5)+V(-.25 if hz else .02,.0,-.5-k*.2))*.075; G.boru([p,n_], .013, "celik" if k % 2 else "kcelik", 5); p = n_
            G.kure(p, .034, "celik", n=6, m=4, smooth=False)
        e = I.hL+V(0,0,-.05); G.boru([I.hL, e], .008, "altin", 4); c = e+V(.02*math.sin(f*.8),0,-.13); guc = 1.5 if an not in ("idle","run") else 1.                                                                              # sol elde ruh feneri
        for z in (-.085,.085): G.loft([(c+V(0,0,z+dz), V(1,0,0), V(0,1,0), .070, .070) for dz in (-.012,.012)], "altin", 8)
        for k in range(4): a = k*math.pi/2+.4; G.boru([c+V(.06*math.cos(a),.06*math.sin(a),-.08), c+V(.075*math.cos(a),.075*math.sin(a),0), c+V(.06*math.cos(a),.06*math.sin(a),.08)], .008, "altin", 4)
        G.disk(c, .085*guc, "buz3", -.04, 9); G.disk(c, .055*guc, "buz2", .02, 8); G.disk(c+V(0,0,.02+.01*math.sin(f*2)), .030*guc, "buz1", .05, 7)
        q = f*(2*math.pi/8)
        for k in range(2): a = q+k*math.pi; p = I.g(-.10+.42*math.cos(a),.42*math.sin(a),.10+.08*math.sin(q*2+k)); G.disk(p, .050, "buz2", .05, 8); G.disk(p, .026, "buz1", .08, 6); [G.disk(p-V(.42*-math.sin(a),.42*math.cos(a),0)*.14*j, .042*(1-j/5), "buz3", 0, 7) for j in (1,2,3)]   # çevresinde iki küçük ruh
    def fx(G, an, f, H):
        if an == "skill": topla(G, f, 1, 6, V(.4,0,1.2), RUH, 14); parla(G, f, 5.4, V(.9,0,1.1), RUH, .5); yerdalga(G, 0, prog(f,5.4,9.5), 1.2, RUH)
        if an == "ulti":
            topla(G, f, 1, 10, V(.3,0,1.2), RUH, 20, 1.6)
            if f < 16: muhur(G, V(0,0,.03), 1.3*min(1,f/4), f*.15, RUH, kose=3)
            parla(G, f, 10.2, V(.8,0,.7), RUH, .8, False); yerdalga(G, .4, prog(f,10.2,14.5), 2.0, RUH)
    rol("cagirici", ad="Çağırıcı", acik="Zinciri ve ruhlarıyla boss'u oyalar, yerden elle tutar.", skill="Ruh Takası", ulti="Mezarın Eli", renk="#7fb4ff", sk=sk, H=H, ciz=ciz, fx=fx, kare=KARE3, fps=FPS3,
        kumas=dict(pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.17), 10, .92, V(-9 if r else -1.2,0,1), .16, govde_carp(sk,H,.18))))
cagirici()

# ================= KEŞİŞ: gözü bantlı, iri tespihli, tek omzu açık =================
def kesis():
    t = T(er=(.24,-.20,.26), el=(.42,.10,.32), ar=(.26,-.15,0), al=(-.26,.17,0), egim=10, kalca=(0,0,.78), yaw=-36); sk = lambda P: Iskelet(P, 1.03, omuz=.225)
    A1, A2, A3 = kombo(t,
        ([(1.6,dict(er=(-.20,-.30,.18),don=-42,kalca=(-.08,0,.74),el=(.44,.06,.36))),(2.8,dict(er=(.64,-.02,.40),don=40,kalca=(.26,0,.70),el=(-.10,.26,.20),ar=(.54,-.15,0),egim=18),"i"),(4.2,dict(er=(.62,-.02,.40),don=40,kalca=(.28,0,.70),el=(-.10,.26,.20),ar=(.54,-.15,0),egim=18)),(7.6,{})], 4.3),
        ([(1.2,dict(er=(.10,-.28,.22),el=(-.10,.28,.10),don=34,kalca=(.04,0,.66),egim=22,ar=(.26,-.15,0))),(2.6,dict(er=(-.14,-.28,.22),el=(.54,.02,.66),don=-38,kalca=(.26,0,.82),egim=2,ar=(.28,-.15,0),al=(.40,.17,0)),"i"),(4.0,dict(er=(-.14,-.28,.22),el=(.54,.02,.68),don=-38,kalca=(.27,0,.82),egim=2,ar=(.28,-.15,0),al=(.40,.17,0))),(7.6,{})], 4.1),
        ([(2.2,dict(er=(.12,-.34,.30),el=(.06,.32,.30),don=36,kalca=(.0,0,.68),egim=16,ar=(.22,-.15,0),al=(-.34,.17,0),cev=-30)),(3.6,dict(er=(-.10,-.40,.34),el=(.20,.36,.40),don=-10,kalca=(.20,0,.92),egim=-18,ar=(.26,-.15,0),al=(.60,.10,.70),tl=-30,cev=200)),(5.0,dict(er=(-.16,-.40,.40),el=(.20,.36,.44),don=-16,kalca=(.30,0,.96),egim=-26,ar=(.28,-.15,0),al=(1.26,.0,1.08),tl=-50,cev=360),"i"),(7.0,dict(er=(-.16,-.40,.38),el=(.18,.36,.42),don=-14,kalca=(.31,0,.95),egim=-24,ar=(.28,-.15,0),al=(1.22,.0,1.04),tl=-50,cev=360)),(10.6,dict(cev=360))], 10.5))
    # E: avuçlar önde bekler; vuruş gelirse "karsilik": iki avuçla ileri patlar
    hz = dict(er=(.40,-.10,.40),el=(.46,.08,.26),don=0,egim=4,kalca=(-.06,0,.72),ar=(.22,-.18,0),al=(-.36,.18,0)); S = Hareket(t, [(0,{}),(.8,hz,"o"),(5.6,dict(hz,kalca=(-.07,0,.71))),(9.6,{})])
    vu = dict(er=(.64,-.07,.38),el=(.64,.07,.34),don=0,egim=26,kalca=(.34,0,.68),ar=(.66,-.16,0),al=(-.22,.17,0)); Ks = Hareket(t, [(0,hz),(1.6,dict(er=(-.10,-.18,.28),el=(-.10,.18,.24),egim=-4,kalca=(-.10,0,.70),ar=(.22,-.18,0),al=(-.38,.18,0))),(2.8,vu,"i"),(6.6,vu),(10.6,{})])
    U = Hareket(t, [(0,{}),(3,dict(er=(.18,-.05,.30),el=(.18,.05,.30),kalca=(0,0,.80),egim=0,bas=(8,0,0))),(6,dict(er=(.08,-.12,.82),el=(.08,.12,.82),kalca=(0,0,.92),egim=-14,bas=(-20,0,0))),(8.4,dict(er=(.02,-.14,.88),el=(.02,.14,.88),kalca=(0,0,.96),egim=-18,bas=(-22,0,0))),(9.6,dict(er=(.48,-.14,-.02),el=(.48,.14,-.02),kalca=(.12,0,.58),egim=40,ar=(.42,-.18,0),al=(-.36,.18,0)),"i"),(14.6,dict(er=(.48,-.14,-.04),el=(.48,.14,-.04),kalca=(.12,0,.57),egim=41,ar=(.42,-.18,0),al=(-.36,.18,0))),(17.6,{})])
    ya = dict(kalca=(.0,0,.56),egim=30,don=20,er=(.06,-.34,.26),el=(.36,.22,.24),ar=(.44,-.18,0),al=(-.52,.18,.04),tl=20); Kc = Hareket(t, [(0,{}),(1.2,ya,"o"),(5.4,ya),(7.6,{})])
    H = dict(idle=bosta(t,.02), run=kosu(t, 24, .50, kalk=.32), attack=A1, attack2=A2, attack3=A3, skill=S, karsilik=Ks, ulti=U, kacis=Kc); eski = ROLLER["kesis"]
    def ciz(G, I, an, f, B):
        o = I.o; bacaklar(G, I, "turuncu", "krem", 1.10)
        for z, a in ((I.zR,I.aR),(I.zL,I.aL)):
            for q in (.12,.34,.56): G.boru([lerp(z,a,q), lerp(z,a,q+.08)], .080*o, "kirmizi", 8)
        etek(G, I, "turuncu", .44, (.130,.160), (.23,.26), satir=5, aciklik=lambda a, q: abs(math.sin(a)) > .78 and q > .2, sal=V(-.06*(an == "run"),0,0)); govde(G, I, "tenkoyu", 1.14, 1.08, "kirmizi")
        G.kure(I.g(.085,-.065,-.10), V(.062,.078,.066)*o, "tenkoyu", I.Rg); G.kure(I.g(.085,.065,-.10), V(.062,.078,.066)*o, "tenkoyu", I.Rg)
        G.loft([(lerp(I.K,I.G,q)+I.Rg@V(0,y,0), I.Rg[:,0], I.Rg[:,1], a, b) for q, a, b, y in ((.08,.132,.164,0),(.45,.130,.150,.018),(.80,.150,.122,.070),(1.06,.096,.076,.118))], "turuncu", 12); G.boru([I.g(.12,.16,.02), I.g(.155,.04,-.16), I.k(.130,-.12,.08)], [.022,.030,.022], "altin", 6)
        for q in (.03,.11): G.loft([(lerp(I.K,I.G,q+d), I.Rk[:,0], I.Rk[:,1], .138*o, .170*o) for d in (0,.055)], "kirmizi", 12)
        G.kure(I.k(.140,0,.05), V(.022,.044,.044)*o, "altin", I.Rk); kollar(G, I, "tenkoyu", "tenkoyu", "krem", 1.24)
        for a, b in ((I.dR,I.hR),(I.dL,I.hL)):
            for q in (.40,.56,.72,.88): G.boru([lerp(a,b,q), lerp(a,b,q+.12)], .066*o, "krem" if q < .8 else "kirmizi", 8)
            G.kure(b, .062*o, "krem"); G.boru([lerp(a,b,.36),lerp(a,b,.42)], .074*o, "altin", 8)
        for k in range(13): a = math.pi*2*k/13; G.kure(I.g(.03+.175*math.cos(a), .185*math.sin(a), .05-.18*max(0,math.cos(a))**1.2), .048*o, "ahsap" if k % 4 else "altin", n=7, m=5)                                                # iri tespih
        G.kure(I.B, V(.128,.118,.146)*1.04*o, "tenkoyu", I.Rb); G.kure(I.b(.060,0,-.075), V(.070,.066,.056)*o, "tenkoyu", I.Rb); G.loft([(I.b(.010,0,z), I.Rb[:,0], I.Rb[:,1], .140*o, .128*o) for z in (-.006,.052)], "kirmizi", 14)     # göz bandı
        G.yildiz(I.b(.150,0,.095), .040*o, "ates2", .03, 4, .3, .78); G.disk(I.b(.146,0,.095), .020*o, "ates1", .05, 6)                                                                                                                  # alında parlayan işaret
        G.kure(I.b(-.030,0,.060), V(.124,.118,.112)*o, "sackara", I.Rb, alt=.05); G.boru([I.b(-.06,0,.150),I.b(-.07,0,.185)], .046*o, "altin", 7); G.boru([I.b(-.07,0,.18), I.b(-.10,0,.26), I.b(-.20,0,.25), I.b(-.30,0,.12)], [.050,.056,.040,.004], "sackara", 7)
        for y in (-1,1): G.boru([I.b(.02,y*.085,.10), I.b(.07,y*.115,.05), I.b(.05,y*.118,-.05)], [.020,.018,.004], "sackara", 5)
        G.levha(B["bant"], "kirmizi"); G.levha(B["kusak"], "kirmizi"); G.levha(B["kusak2"], "turuncu"); dov = an not in ("idle","run")
        for h in (I.hR,I.hL): G.disk(h, (.13 if dov else .085)+.012*math.sin(f*2), "ates3", -.10, 9); dov and G.disk(h, .080, "ates2", .05, 8)
    def fx(G, an, f, H):
        for ad, k, c, r in (("attack",2.7,V(1.0,0,1.12),.40),("attack2",2.5,V(.95,0,1.45),.40),("attack3",4.8,V(1.35,0,1.35),.62)):
            if an == ad:
                q = prog(f,k,k+3); carpma(G, c, q, r, ATES, int(k*3), 9 if ad != "attack3" else 18)
                if 0 <= q <= 1: G.halka(c, r*q+.05, r*q+.05+.09*(1-q), "ates2", False, 1, n=22, on=.2); [G.cizgi(c+V(-.15,0,y*.14), c+V(-.9*(1-q)-.15,0,y*.14), .07*(1-q), "ates2", .15) for y in (-1,0,1)]
        if an == "skill" and f < 6: q = min(1,f/.8); G.halka(V(.62,0,1.12), .34*q, .40*q, "altin1", False, 1, n=28, on=.2); G.halka(V(.62,0,1.12), .46*q, .48*q, "ates2", False, 1, f*20, f*20+250, 24, .2)
        if an == "karsilik": carpma(G, V(1.2,0,1.1), prog(f,2.6,7), .95, ATES, 5, 30); [yerdalga(G, 1.0, prog(f,2.7+k,7+k), 2.2-.5*k, ATES) for k in range(2)]; toz(G, .8, prog(f,2.8,8), 10, 1.0)
        if an == "ulti":
            topla(G, f, 1, 9, V(.1,0,1.9), ATES, 20, 1.5)
            if f < 15: muhur(G, V(0,0,.03), 1.2*min(1,f/3), f*.2, ATES, kose=4)
            yerdalga(G, .3, prog(f,9.5,14), 1.8, ATES); toz(G, .3, prog(f,9.6,15), 10, 1.0)
    def kusak(x, boy): return lambda H, r: Kumas(lambda f: (lambda I: [I.k(.02+x,-.17,.05), I.k(-.06+x,-.17,.05)])(sk(H(f))), 8, boy, V(-9 if r else -1.4,0,1), .05, govde_carp(sk,H,.12))
    rol("kesis", ad="Keşiş", acik="Vurdukça hızlanır, vuruşu elleriyle durdurur.", skill="Karşılama", ulti="Göğün Avucu", renk="#ffb45a", sk=sk, H=H, ciz=ciz, fx=fx, kare=dict(attack=8, attack2=8, attack3=11, skill=10, karsilik=11), fps=dict(attack=16, attack2=16, attack3=16, skill=15, karsilik=16),
        kumas=dict(bant=lambda H, r: Kumas(lambda f: (lambda I: [I.b(-.13,-.025,.05), I.b(-.13,.025,.01)])(sk(H(f))), 10, .70, V(-12 if r else -4.5,0,3 if r else 1.2), .02, None, V(-1.2,0,.4), yercekim=6), kusak=kusak(0,.66), kusak2=kusak(-.07,.50)))
kesis()

# ================= SİMYACI ve OZAN: görünüş ek_roller.py'deki gibi, hareketler yeni =================
def simyaci():
    c = ROLLER["simyaci"]; t = dict(c["H"]["idle"](0)); eski = c["fx"]; ZUM = ("zum1","zum2","zum3")
    A1, A2, A3 = kombo(t,       # üç fırlatma: omuz üstünden, alttan savurma, iki elle havadan
        ([(2.2,dict(er=(-.24,-.32,.48),sr=(140,-16,0),el=(.38,.18,.28),don=-40,egim=1,kalca=(-.08,0,.82),al=(-.30,.15,0))),(3.6,dict(er=(-.28,-.33,.52),sr=(150,-18,0),el=(.40,.18,.30),don=-46,egim=-1,kalca=(-.09,0,.82),al=(-.30,.15,0))),(4.8,dict(er=(.54,-.12,.32),sr=(12,8,0),el=(-.16,.30,.12),don=32,egim=22,kalca=(.18,0,.79),ar=(.44,-.15,0)),"i"),(6.6,dict(er=(.42,-.02,.06),sr=(-22,14,0),el=(-.22,.32,.10),don=40,egim=24,kalca=(.20,0,.79),ar=(.44,-.15,0)),"o"),(9.6,{})], 6.8),
        ([(1.5,dict(er=(-.22,-.28,-.14),sr=(-130,0,0),el=(.30,.24,.30),don=-34,egim=26,kalca=(-.02,0,.70),ar=(.26,-.15,0),al=(-.36,.15,0))),(3.3,dict(er=(-.26,-.28,-.12),sr=(-140,0,0),el=(.32,.24,.32),don=-38,egim=28,kalca=(-.03,0,.69),ar=(.26,-.15,0),al=(-.36,.15,0))),(4.4,dict(er=(.50,-.14,.50),sr=(50,0,0),el=(-.14,.30,.14),don=24,egim=2,kalca=(.16,0,.86),ar=(.40,-.15,0)),"i"),(6.2,dict(er=(.40,-.10,.66),sr=(80,0,0),el=(-.16,.30,.14),don=28,egim=-2,kalca=(.17,0,.87),ar=(.40,-.15,0)),"o"),(9.6,{})], 6.4),
        ([(2.4,dict(er=(.0,-.16,.72),el=(.0,.16,.72),sr=(100,0,0),don=0,egim=-12,bas=(-12,0,0),kalca=(-.06,0,.92),ar=(.20,-.15,0),al=(-.26,.15,0))),(4.8,dict(er=(-.10,-.16,.78),el=(-.10,.16,.78),sr=(120,0,0),don=0,egim=-18,bas=(-16,0,0),kalca=(-.06,0,1.04),ar=(.22,-.15,.20),al=(-.22,.15,.16),tr=20,tl=35)),(6.0,dict(er=(.54,-.12,.20),el=(.54,.12,.20),sr=(0,0,0),don=0,egim=34,kalca=(.26,0,.66),ar=(.60,-.16,0),al=(-.30,.16,0)),"i"),(8.8,dict(er=(.50,-.14,.10),el=(.50,.14,.10),sr=(-10,0,0),don=0,egim=35,kalca=(.27,0,.66),ar=(.60,-.16,0),al=(-.30,.16,0))),(12.6,{})], 12))
    k1 = dict(kalca=(-.06,0,1.00),egim=-14,don=-8,er=(.20,-.34,.36),el=(.30,.30,.34),ar=(.34,-.14,.40),al=(.08,.14,.28),tr=10,tl=30); c["H"].update(attack=A1, attack2=A2, attack3=A3, kacis=Hareket(t, [(0,{}),(.9,dict(kalca=(0,0,.64),egim=24)),(2.4,k1,"o"),(4.6,k1),(6,dict(kalca=(0,0,.66),egim=18,ar=(.32,-.16,0),al=(-.36,.16,0))),(7.6,{})]))
    def fx(G, an, f, H):
        for ad, k, y, r in (("attack",4.6,V(.85,0,1.25),.28),("attack2",4.2,V(.80,0,1.45),.28),("attack3",5.8,V(.90,0,1.05),.46)):
            if an == ad: parla(G, f, k, y, ZUM, r)
        if an == "skill": toz(G, .2, prog(f,5.2,11), 16, 1.4); yerdalga(G, 0, prog(f,5.2,9.5), 2.0, ZUM)
        if an == "ulti":
            topla(G, f, 1, 9, V(.1,0,1.8), ZUM, 20, 1.5)
            if f < 14: muhur(G, V(0,0,.03), 1.2*min(1,f/3), f*.2, ZUM, kose=3)
            parla(G, f, 8.8, V(.8,0,.6), ZUM, .7); yerdalga(G, .3, prog(f,8.9,13), 1.6, ZUM)
    degistir("simyaci", acik="Şişeleriyle yeri asit, yağ ve ateşe boğar.", skill="Duman Perdesi", ulti="Zincirleme Kazan", renk="#c6ee3a", fx=fx, kare=KARE3, fps=FPS3)
simyaci()
def ozan():
    c = ROLLER["ozan"]; t = dict(c["H"]["idle"](0)); GUL = ("gul1","gul2","gul3")
    A1, A2, A3 = kombo(t,       # telleri yukarıdan aşağı, aşağıdan yukarı, dönerek büyük akor
        ([(2.0,dict(er=(.14,-.34,.44),el=(.32,.16,.30),don=-26,egim=-4,kalca=(-.06,0,.87),al=(-.26,.13,0))),(3.6,dict(er=(.12,-.34,.48),el=(.34,.16,.32),don=-30,egim=-6,kalca=(-.07,0,.87),al=(-.26,.13,0))),(4.8,dict(er=(.50,-.28,.08),el=(.30,.20,.28),don=28,egim=16,kalca=(.16,0,.82),ar=(.40,-.13,0)),"i"),(6.6,dict(er=(.46,-.34,.00),el=(.28,.22,.26),don=32,egim=16,kalca=(.17,0,.82),ar=(.40,-.13,0)),"o"),(9.6,{})], 6.6),
        ([(1.4,dict(er=(.30,-.22,-.08),el=(.30,.20,.26),don=26,egim=16,kalca=(.04,0,.79),ar=(.26,-.13,0))),(3.3,dict(er=(.28,-.20,-.10),el=(.30,.20,.26),don=30,egim=18,kalca=(.03,0,.78),ar=(.26,-.13,0))),(4.4,dict(er=(.44,-.36,.56),el=(.34,.16,.34),don=-26,egim=-6,kalca=(.16,0,.90),al=(.32,.13,0)),"i"),(6.2,dict(er=(.34,-.42,.66),el=(.34,.16,.34),don=-32,egim=-8,kalca=(.17,0,.90),al=(.32,.13,0)),"o"),(9.6,{})], 6.0),
        ([(1.8,dict(er=(.18,-.30,.40),el=(.30,.18,.34),don=-20,egim=4,kalca=(.0,0,.82),cev=-30)),(4.2,dict(er=(.14,-.36,.60),el=(.30,.16,.42),don=-10,egim=-10,kalca=(.10,0,1.00),ar=(.24,-.13,.16),al=(.0,.13,.14),tr=15,tl=25,cev=240),"l"),(5.6,dict(er=(.52,-.30,.04),el=(.34,.20,.30),don=26,egim=22,kalca=(.28,0,.72),ar=(.62,-.14,0),al=(-.16,.14,0),cev=360),"i"),(8.0,dict(er=(.48,-.36,-.02),el=(.32,.22,.28),don=30,egim=22,kalca=(.29,0,.72),ar=(.62,-.14,0),al=(-.16,.14,0),cev=360)),(12.6,dict(cev=360))], 12))
    ky = dict(kalca=(-.02,0,.50),egim=-10,don=-18,bas=(-6,0,0),er=(.38,-.30,.20),el=(.30,.20,.28),ar=(.56,-.14,0),al=(-.34,.14,.02),tl=60); c["H"].update(attack=A1, attack2=A2, attack3=A3, kacis=Hareket(t, [(0,{}),(1.4,ky,"o"),(5.6,ky),(7.6,{})]))
    def fx(G, an, f, H):
        for ad, k, y, r in (("attack",4.6,V(.75,0,1.12),.32),("attack2",4.2,V(.75,0,1.20),.32),("attack3",5.4,V(.80,0,1.00),.56)):
            if an == ad: parla(G, f, k, y, GUL, r)
        if an == "skill": topla(G, f, 1, 6, V(.3,0,1.2), GUL, 14); parla(G, f, 5.6, V(.4,0,1.1), GUL, .6, False)
        if an == "ulti":
            topla(G, f, 1, 10.6, V(.2,0,1.6), GUL, 20, 1.5)
            if f < 15: muhur(G, V(0,0,.03), 1.2*min(1,f/4), f*.15, GUL, kose=4)
            parla(G, f, 10.6, V(.6,0,1.2), GUL, .9); yerdalga(G, 0, prog(f,10.6,15), 2.4, GUL)
    degistir("ozan", acik="Ritminde çaldıkça sert vurur, takımı hızlandırır, boss'u uyutur.", skill="Ahenk Halkaları", ulti="Ninni", fx=fx, kare=KARE3, fps=FPS3)
ozan()
