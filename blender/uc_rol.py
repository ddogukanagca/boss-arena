"""İlk üç rolün 3'lü düz vuruş komboları ve suikastçının yeni görünüşü.
Kombo kuralı: her vuruş bir öncekinin bittiği pozdan başlar, böylece arka arkaya basınca hareket kesilmez."""
from roller import *
import roller as R_

def hilal(G, f, f0, f1, r, egim, renk, a0=-105, a1=105, c=(.05,0,1.0), en=.42, kuyruk=2.0):
    """Kılıç yayı. egim: düzlemin yatıklığı (0 yatay, -45 sağ üstten sol alta, 45 sol üstten sağ alta, -90 dikey)"""
    if not f0 < f < f1+kuyruk: return
    bas = np.clip(prog(f,f0,f1),0,1); son = np.clip(prog(f-kuyruk*.75,f0,f1),0,1)**1.3
    if bas-son < .03: return
    e = math.radians(egim); S = V(0,math.cos(e),math.sin(e)); c = V(*c); k = 1 if f <= f1 else 1-.75*(f-f1)/kuyruk; N = 26
    for m, i0, i1 in ((renk[2],1.,.55),(renk[1],.55,.2),(renk[0],.2,-.02)):
        P, F = [], []
        for i in range(N+1):
            s = i/N; t = math.radians(lerp(a0,a1,lerp(son,bas,s))); w = en*k*math.sin(math.pi*min(1,s**.75*.93+.02)); u = V(math.cos(t),0,0)+S*math.sin(t); P += [c+u*(r-w*i0), c+u*(r-w*i1)]
        for i in range(N): F.append((2*i,2*i+1,2*i+3,2*i+2))
        G.ekle(P, F, m, False)
def kombo(t, *L, yap=Hareket, k=1.):
    """L: [(anahtarlar, kesilme karesi)]. Sonraki vuruş, öncekinin kesilme anındaki pozundan başlar (yer değişimi oyunda kalır)."""
    t = dict(t, eg=0.); cik = []; bas = {}
    for anahtar, kes in L:
        h = yap(t, [(0,bas)]+anahtar) if k == 1 else yap(t, [(0,bas)]+anahtar, k); cik.append(h); p = dict(h(kes*k)); x = p["kalca"][0]
        for a in ("kalca","ar","al"): p[a] = p[a]-V(x,0,0)
        bas = p
    return cik
def yurut(p, x):
    """pozu x kadar ileri taşır"""
    p = dict(p)
    for k in ("kalca","ar","al"):
        if k in p: p[k] = tuple(np.asarray(p[k],float)+V(x,0,0))
    return p

# ================= SAVAŞÇI: iki elle tutulan büyük kılıç, kor rengi zırh, uzun kızıl yele =================
def savasci():
    t = T(er=(.20,-.20,.30), sr=(138,-14,0), el=(.16,.34,.02), ar=(.22,-.19,0), al=(-.22,.19,0), egim=6, kalca=(0,0,.86), yaw=-34, eg=0, iki=0, cev=0)
    def sk(P):      # iki: 1 ise sol el de kabzayı tutar
        I = Iskelet(P, 1.06, omuz=.245, kalcaE=.115); k = float(P.get("iki",0))
        if k > .01: I.dL, I.hL = ik(I.oL, lerp(I.hL, I.hR-I.wr*.24*I.o, k), .30*I.o, .30*I.o, V(-.5,0,-1)+I.Rg@V(0,.7,0))
        return I
    Y = lambda **k: dict(iki=1, **k)
    A1, A2, A3 = kombo(t,
        # 1: sağdan sola geniş yatay biçme
        ([(2.4,Y(er=(-.02,-.10,.56),sr=(152,0,0),don=-58,kalca=(-.10,0,.76),egim=10,ar=(.16,-.19,0),al=(-.34,.19,0),eg=74)),
          (4.6,Y(er=(.50,-.04,.30),sr=(0,0,0),don=14,kalca=(.30,0,.74),egim=18,ar=(.60,-.19,0),al=(-.20,.19,0),eg=76),"i"),
          (5.8,Y(er=(.24,.0,-.02),sr=(-92,0,0),don=56,kalca=(.36,0,.74),egim=18,ar=(.62,-.19,0),al=(-.14,.19,0),eg=76),"o"),
          (7.0,Y(er=(.20,.0,-.04),sr=(-104,0,0),don=58,kalca=(.36,0,.75),egim=17,ar=(.62,-.19,0),al=(-.14,.19,0),eg=76)),(10.6,{})], 6.6),
        # 2: sol alttan sağ üste yükselen kesik
        ([(1.2,Y(er=(.14,.0,-.10),sr=(-120,0,0),don=62,kalca=(.04,0,.66),egim=24,ar=(.26,-.19,0),al=(-.44,.19,0),eg=52)),
          (3.6,Y(er=(.48,-.04,.34),sr=(8,0,0),don=2,kalca=(.36,0,.80),egim=8,ar=(.30,-.19,0),al=(.62,.19,0),eg=50),"i"),
          (4.8,Y(er=(.14,-.08,.76),sr=(112,0,0),don=-40,kalca=(.42,0,.90),egim=-6,ar=(.30,-.19,0),al=(.66,.19,0),eg=44),"o"),
          (6.0,Y(er=(.08,-.08,.78),sr=(124,0,0),don=-44,kalca=(.42,0,.90),egim=-8,ar=(.30,-.19,0),al=(.66,.19,0),eg=40)),(9.6,{})], 5.6),
        # 3: kendi çevresinde döner, sonra bütün ağırlığıyla yere indirir
        ([(2.0,Y(er=(.10,-.06,.50),sr=(138,0,0),don=-46,kalca=(.04,0,.72),egim=12,ar=(.24,-.19,0),al=(-.24,.19,0),eg=78,cev=-20)),
          (10.5,Y(er=(.50,-.02,.30),sr=(0,0,0),don=0,kalca=(.55,0,.74),egim=12,ar=(.80,-.19,.04),al=(.30,.19,.04),eg=78,cev=345),"l"),
          (13.5,Y(er=(-.02,-.06,.82),sr=(128,0,0),don=-8,kalca=(.80,0,1.16),egim=-12,ar=(1.02,-.19,.36),al=(.56,.19,.26),tr=20,tl=40,eg=0,cev=360),"o"),
          (14.6,Y(er=(-.04,-.06,.84),sr=(140,0,0),don=-8,kalca=(.92,0,1.18),egim=-14,ar=(1.16,-.19,.40),al=(.66,.19,.30),tr=20,tl=40,eg=0,cev=360)),
          (17.0,Y(er=(.46,-.06,-.08),sr=(-30,0,0),don=8,kalca=(1.20,0,.60),egim=38,ar=(1.62,-.19,0),al=(.74,.19,0),eg=0,cev=360),"i"),
          (21.5,Y(er=(.46,-.06,-.10),sr=(-32,0,0),don=8,kalca=(1.20,0,.59),egim=39,ar=(1.62,-.19,0),al=(.74,.19,0),eg=0,cev=360)),(25.6,dict(cev=360))], 25))
    # E: kılıcı yerde sürüyerek hücum, aşağıdan yukarı yarma, havadan indirme
    S = Hareket(t, [(0,{}),(2,Y(er=(-.10,-.16,.02),sr=(205,0,0),don=-44,kalca=(-.12,0,.66),egim=26,ar=(.2,-.19,0),al=(-.50,.19,0))),(3.3,Y(er=(-.10,-.16,.0),sr=(205,0,0),don=-48,kalca=(-.14,0,.64),egim=30,ar=(.2,-.19,0),al=(-.54,.19,0))),
        (5,Y(er=(.46,-.10,.22),sr=(10,0,0),don=20,kalca=(.34,0,.78),egim=14,ar=(.74,-.19,0),al=(-.06,.19,.05)),"i"),(6.4,Y(er=(.10,-.08,.82),sr=(112,0,0),don=-10,kalca=(.42,0,1.20),egim=-12,ar=(.66,-.19,.42),al=(.2,.19,.34),tr=20,tl=40),"o"),(7.6,Y(er=(-.02,-.08,.84),sr=(138,0,0),don=-12,kalca=(.46,0,1.18),egim=-14,ar=(.72,-.19,.40),al=(.22,.19,.34),tr=20,tl=40)),
        (9,Y(er=(.46,-.06,-.08),sr=(-32,0,0),don=8,kalca=(.60,0,.60),egim=38,ar=(1.0,-.19,0),al=(.14,.19,0)),"i"),(11,Y(er=(.46,-.06,-.10),sr=(-34,0,0),don=8,kalca=(.60,0,.59),egim=39,ar=(1.0,-.19,0),al=(.14,.19,0))),(13.6,{})])
    # Q: kılıcı göğe kaldırır, alev dev bir kılıca dönüşür ve yere iner
    U = Hareket(t, [(0,{}),(2.4,Y(er=(.16,-.05,.66),sr=(90,0,0),kalca=(0,0,.80),egim=-4,bas=(-14,0,0))),(7.6,Y(er=(.16,-.05,.78),sr=(92,0,0),kalca=(0,0,.90),egim=-9,bas=(-18,0,0))),
        (9.2,Y(er=(-.06,-.06,.84),sr=(132,0,0),kalca=(.04,0,.84),egim=-16,ar=(.40,-.19,.16),al=(-.26,.19,0))),(10.5,Y(er=(.47,-.06,-.04),sr=(-20,0,0),don=8,kalca=(.46,0,.60),egim=36,ar=(.88,-.19,0),al=(-.06,.19,0)),"i"),(14.6,Y(er=(.47,-.06,-.06),sr=(-22,0,0),don=8,kalca=(.46,0,.59),egim=37,ar=(.88,-.19,0),al=(-.06,.19,0))),(17.6,{})])
    H = dict(idle=bosta(t), run=kosu(t, 20, .44, kolR=(-.16,-.30,.06), sr=(196,-10,0)), attack=A1, attack2=A2, attack3=A3, skill=S, ulti=U)
    om = dict(kalca=(.04,0,.60),egim=36,don=46,bas=(-14,0,0),er=(-.26,-.24,.06),sr=(196,0,0),el=(.24,.06,.30),ar=(.50,-.19,0),al=(-.56,.19,0)); H["kacis"] = Hareket(t, [(0,{}),(1.3,om,"o"),(5.0,dict(om,kalca=(.04,0,.62),egim=33)),(7.6,{})])      # boşluk: omuz önde zırhlı adım
    def yuz(G, I):
        G.kure(I.B, V(.128,.116,.146)*1.08*I.o, "ten", I.Rb); G.loft([(I.b(x,0,z), I.Rb[:,0], I.Rb[:,1], a*I.o, b*I.o) for x, z, a, b in ((.030,-.030,.116,.122),(.036,-.085,.112,.112),(.044,-.140,.080,.076),(.050,-.165,.040,.040))], "komur", 12)   # çelik çene zırhı
        for y in (-1,1):
            G.boru([I.b(.134,y*.022,.030), I.b(.130,y*.060,.036)], [.011,.008], "ates2", 5); G.boru([I.b(.144,y*.014,.052), I.b(.134,y*.074,.076)], [.013,.007], "sackizil", 5); G.kutu(I.b(.150,y*.034,-.090), V(.012,.012,.050), "ates3", I.Rb)
        G.loft([(I.b(-.004,0,z), I.Rb[:,0], I.Rb[:,1], .148*I.o, .134*I.o) for z in (.080,.116)], "altin", 12)                                              # alın bandı
    def yele(G, I, B):
        G.kure(I.b(-.034,0,.050), V(.142,.140,.142)*I.o, "kirmizi", I.Rb, alt=-.3)
        for k in range(11):                                                                                                                             # rüzgârda geriye yatmış tutamlar
            q = k/10*2-1; s = abs(q); G.boru([I.b(.085-.07*s,.115*q,.150-.06*s), I.b(-.02-.05*s,.150*q,.215-.085*s+.015*(k % 2)), I.b(-.15,.165*q,.200-.115*s), I.b(-.27-.03*(k % 3),.190*q,.120-.12*s+.03*(k % 2))], [.040,.056,.042,.004], "turuncu" if k % 4 == 1 else "kirmizi", 6)
        for q in (-.05,.055): G.boru([I.b(.10,q*.6,.155), I.b(.165,q,.125), I.b(.168,q*1.5,.060)], [.030,.024,.004], "kirmizi", 6)                          # alına düşen iki tutam
        G.levha(B["yele"], "kirmizi"); G.levha(np.array(B["yele"])[:,1:-1]+V(-.022,0,.004), "turuncu"); G.levha(np.array(B["yele"])+V(.03,0,-.02), "sackizil")
    def kilic_(G, I, an, f):
        h, d = I.hR, I.wr; g = gen_eksen(d); o = I.o; G.boru([h-d*.34*o, h+d*.10*o], .024*o, "deri", 6); G.kure(h-d*.37*o, .044*o, "altin", n=8, m=5)
        G.boru([h+d*.17*o-g*.23*o, h+d*.10*o-g*.10*o, h+d*.10*o+g*.10*o, h+d*.17*o+g*.23*o], [.012*o,.034*o,.034*o,.012*o], "altin", 6); G.kure(h+d*.11*o, V(.05,.05,.05)*o, "ates2", n=8, m=5)
        G.bicak(h+d*.12*o, d, g, 1.34*o, .104*o, "kcelik", .16, .20); k = norm(np.cross(d,g))
        for y in (-1,1): G.bicak(h+d*.16*o+g*y*.066*o, d, g, 1.16*o, .030*o, "celik", .34, .25, -.05*y); G.bicak(h+d*.16*o+k*y*.010*o, d, g, .92*o, .022*o, "ates2" if an not in ("idle","run") else "ates3", .28, .7)
        dev = np.clip(prog(f,2.4,7.6),0,1)*np.clip(prog(f,12.6,10.8),0,1) if an == "ulti" else 0.
        if dev > .02:                                                                                                                                   # alevden dev kılıç
            for m, e, b in (("ates3",.34,3.3),("ates2",.22,2.9),("ates1",.10,2.4)): G.bicak(h+d*.18, d, g, b*dev+.5, e*(.35+.65*dev), m, {"ates3":.10,"ates2":.38,"ates1":1.5}[m], .45, .06*math.sin(f*2.3)); G.bicak(h+d*.18, d, k, b*dev+.5, e*(.35+.65*dev), m, {"ates3":.10,"ates2":.38,"ates1":1.5}[m], .45, .06*math.cos(f*2.3))
        if dev > .02 or an == "skill" and 3 < f < 11 or an == "attack3" and 2 < f < 21:
            for q_ in range(12): q = (q_/12+f*.23) % 1; p = h+d*(.25+(1.15+2*dev)*q_/12); G.disk(p+V(-.03,0,.16*q), .10*(1-q*.7)*(1+dev), ATES[min(2,int(q*3))], .0, 7)
    def ciz(G, I, an, f, B):
        o = I.o; bacaklar(G, I, "komur", "kcelik", 1.16, "kcelik")
        for z, a in ((I.zR,I.aR),(I.zL,I.aL)): G.bicak(z+V(.02,0,.02), norm(V(.55,0,1)), V(0,1,0), .17*o, .050*o, "celik", .5, .7); G.boru([lerp(z,a,.55),lerp(z,a,.66)], .082*o, "altin", 8)
        etek(G, I, "siyah", .34, (.14,.18), (.22,.26), satir=4, dalga=.02, aciklik=lambda a, q: math.cos(a) > .75)
        govde(G, I, "komur", 1.18, 1.16, "deri"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a*1.22, b*1.22) for q, a, b in ((.26,.096,.120),(.46,.112,.140),(.72,.136,.182),(.92,.118,.180),(1.02,.076,.11))], "kcelik", 12)
        G.loft([(lerp(I.K,I.G,q), I.Rk[:,0], I.Rk[:,1], .156*o, .192*o) for q in (.02,.14)], "kirmizi", 12); G.kure(I.k(.168,0,.05), V(.03,.055,.055)*o, "altin", I.Rk)
        for y in (-1,1): G.boru([I.g(.168,y*.030,-.24), I.g(.186,y*.072,-.15), I.g(.168,y*.104,-.06)], [.006,.012,.006], "ates3", 5)                        # göğüste kor çatlakları
        G.kure(I.g(.178,0,-.16), V(.022,.034,.044)*o, "ates2", I.Rg)
        kollar(G, I, "komur", "kcelik", "komur", 1.22)
        for d, h in ((I.dR,I.hR),(I.dL,I.hL)): G.boru([lerp(d,h,.25),lerp(d,h,.88)], [.088*o,.066*o], "kcelik", 8); G.boru([lerp(d,h,.80),lerp(d,h,.92)], .074*o, "altin", 8)
        for k in range(16):                                                                                                                             # kürk yaka
            a = 2*math.pi*k/16; e = V(math.cos(a)*.150, math.sin(a)*.215, .035); G.boru([I.g(*(e*.75)), I.g(*(e+V(0,0,.030))), I.g(*(e*1.30+V(0,0,-.055-.02*(k % 2))))], [.062,.054,.006], "kemik" if k % 2 else "krem", 6)
        omuzluk(G, I, "L", "kcelik", 1.22, 2, "altin"); omuzluk(G, I, "R", "kcelik", 1.62, 3, "altin")
        for k, (x, z) in enumerate(((.05,.10),(-.02,.13),(-.09,.10))): G.bicak(I.oR+I.Rg@V(x,-.10,z*.8)*o, I.Rg@norm(V(-.1+.1*k-.1,-.62,.8)), V(1,0,0), (.20,.26,.20)[k]*o, .034*o, "celik", .8, .9)     # sağ omuzda dikenler
        g = np.array(B["pelerin"]); G.levha(g, "kirmizi", tirtik=lambda i, j: i >= len(g)-3 and rastgele(i,j) > .62); G.boru([I.g(-.12,-.22,.0), I.g(-.16,0,.03), I.g(-.12,.22,.0)], .030*o, "altin", 6)
        yuz(G, I); yele(G, I, B); kilic_(G, I, an, f)
    KOR = ("ates1","ates2","ates3")
    def fx(G, an, f, H):
        if an == "attack": hilal(G, f, 3.0, 5.6, 2.15, -6, KOR, -120, 120, (.05,0,1.0), .66, 2.6); carpma(G, V(1.6,0,1.0), prog(f,4.4,8), .42, ATES, 1, 12); toz(G, .2, prog(f,4.2,9), 6, .9)
        if an == "attack2": hilal(G, f, 1.8, 4.6, 2.15, -48, KOR, 118, -112, (.05,0,1.05), .64, 2.6); carpma(G, V(1.6,0,1.2), prog(f,3.5,7), .46, ATES, 2, 14)
        if an == "attack3":
            hilal(G, f, 2.4, 10.8, 2.25, 4, KOR, -160, 205, (.0,0,.95), .58, 4.2); toz(G, .1, prog(f,4,12), 8, 1.2)
            hilal(G, f, 14.8, 17.4, 2.35, -90, KOR, -135, 52, (.1,0,1.05), .85, 3.6); carpma(G, V(1.9,0,.25), prog(f,16.8,23), .95, ATES, 3, 30)
            for k in range(2): yerdalga(G, 1.7, prog(f,16.8+k*1.4,23+k*1.4), 2.4-.7*k, ATES)
            toz(G, 1.6, prog(f,17,25), 14, 1.6)
            for k in range(7):
                q = prog(f,16.8+k*.25,22.5+k*.3); a = math.radians(-75+25*k)
                if 0 <= q <= 1: G.bicak(V(1.5+.75*math.cos(a),.95*math.sin(a),0), norm(V(.35*math.cos(a),.5*math.sin(a),1)), V(0,1,0), .95*math.sin(math.pi*min(1,q*1.1+.1)), .15*(1-q*.5), "ates2" if k % 2 else "ates3", .7, .9)
        if an == "skill":
            if 2.6 < f < 5.4:
                for k in range(7): G.cizgi(V(-.5-.25*k,-.3+.1*(k % 3),.05+.05*k), V(-.9-.35*k,-.35+.12*(k % 3),.18+.12*k), .05, ATES[k % 3], .0)
            hilal(G, f, 3.8, 6.4, 2.2, -90, KOR, -80, 100, (.1,0,1.0), .8, 3); hilal(G, f, 7.8, 9.4, 2.3, -90, KOR, -135, 52, (.1,0,1.05), .8, 3); carpma(G, V(1.9,0,.3), prog(f,8.8,13.4), .8, ATES, 2, 24); yerdalga(G, 1.7, prog(f,9,13.4), 1.9, ATES)
        if an == "ulti":
            if f < 9: 
                for k in range(26): q = (rastgele(k)+f*.14) % 1; a = k*2.4+f*.2; G.nokta(V(math.cos(a)*1.5*(1-q*.7), math.sin(a)*1.5*(1-q*.7), 2.6*q), 4*(1-q)+1, ATES[k % 3])
            yerdalga(G, 0, prog(f,1.5,6), 1.8, ATES); yerdalga(G, 0, prog(f,4.5,9), 2.2, ATES); hilal(G, f, 9.0, 10.8, 3.6, -90, KOR, -120, 40, (.1,0,.9), 1.3, 3.2); carpma(G, V(2.0,0,.3), prog(f,10.3,15), 1.4, ATES, 4, 34); yerdalga(G, 1.4, prog(f,10.4,15), 3.0, ATES)
    def yeleK(H, r):
        def u(f): I = sk(H(f)); return [I.b(-.115,y,.07-.25*abs(y)) for y in np.linspace(-.095,.095,5)]
        return Kumas(u, 8, .62, V(-12 if r else -2.5,0,3 if r else .6), .05, govde_carp(sk,H,.19), V(-1.1,0,0), yercekim=7, tavan=.10)
    rol("savasci", ad="Savaşçı", acik="Dev kılıcıyla önünü biçer, boss'u yakar.", skill="Alev Hamlesi", ulti="Kızıl Yarık", renk="#f2581d", sk=sk, H=H, ciz=ciz, fx=fx, silah=dict(hep=[("R",.15,1.42,.10)]), kare=dict(attack=11, attack2=10, attack3=26), fps=dict(attack=16, attack2=16, attack3=22),
        kumas=dict(pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.20,-.15,-.02), 9, .86, V(-9 if r else -1.2,0,1.5 if r else 0), .10, govde_carp(sk,H,.20), tavan=-.02), yele=yeleK))
savasci()

# ================= TANK: yatay çekiç, kalkan darbesi, yeri sarsan çekiç =================
def tank():
    c = ROLLER["tank"]; t = dict(c["H"]["idle"](0)); eskifx = c["fx"]; K = 1.6      # K: düz vuruşlar K kat çok kareyle çizilir, yavaşken de akar
    A1, A2, A3 = kombo(t,
        ([(2.4,dict(er=(-.24,-.10,.50),sr=(140,0,0),don=-44,egim=0,kalca=(-.08,0,.78),el=(.34,.14,.16),eg=66)),
          (4.4,dict(er=(.46,-.08,.24),sr=(-4,0,0),don=24,egim=16,kalca=(.20,0,.72),el=(.10,.34,.12),ar=(.46,-.19,0),eg=66),"i"),
          (5.6,dict(er=(.20,.0,-.08),sr=(-74,0,0),don=44,egim=18,kalca=(.24,0,.71),el=(-.02,.36,.14),ar=(.48,-.19,0),eg=62),"o"),
          (6.8,dict(er=(.18,.0,-.08),sr=(-78,0,0),don=44,egim=17,kalca=(.24,0,.72),el=(-.02,.36,.14),ar=(.48,-.19,0),eg=60)),(9.6,{})], 6.4),
        ([(1.6,dict(el=(.02,.30,.16),er=(.10,-.36,.06),don=40,kalca=(-.06,0,.70),egim=14,ar=(.24,-.19,0),al=(-.42,.19,0))),
          (3.4,dict(el=(.60,-.02,.24),er=(-.12,-.38,.12),sr=(150,0,0),don=-22,kalca=(.34,0,.76),egim=16,ar=(.30,-.19,0),al=(.56,.19,0)),"i"),
          (5.4,dict(el=(.58,-.02,.24),er=(-.14,-.38,.14),sr=(150,0,0),don=-24,kalca=(.36,0,.75),egim=16,ar=(.30,-.19,0),al=(.58,.19,0))),(8.6,{})], 5.2),
        ([(3.0,dict(er=(-.12,-.22,.80),sr=(120,0,0),el=(.12,.22,.50),don=-26,egim=-8,kalca=(.0,0,.84),ar=(-.02,-.19,.0),al=(.22,.19,0))),
          (4.6,dict(er=(-.16,-.22,.82),sr=(138,0,0),el=(.12,.22,.52),don=-30,egim=-12,kalca=(.14,0,1.02),ar=(.34,-.19,.30),al=(.18,.19,.1))),
          (5.9,dict(er=(.30,-.21,.46),sr=(46,0,0),el=(.12,.29,.30),don=2,egim=14,kalca=(.38,0,.84),ar=(.70,-.19,.12),al=(.15,.19,.03))),
          (6.6,dict(er=(.46,-.20,-.06),sr=(-24,0,0),el=(.12,.34,.10),don=22,egim=34,kalca=(.52,0,.60),ar=(.88,-.19,0),al=(.14,.19,0)),"i"),
          (9.4,dict(er=(.46,-.20,-.08),sr=(-26,0,0),el=(.12,.34,.10),don=22,egim=35,kalca=(.52,0,.59),ar=(.88,-.19,0),al=(.14,.19,0))),(12.6,{})], 12), yap=Akici, k=K)
    ka = dict(kalca=(-.02,0,.60),egim=20,don=-14,el=(.50,.02,.20),er=(-.16,-.36,.16),sr=(160,-10,0),ar=(.36,-.20,0),al=(-.42,.20,0)); c["H"]["kacis"] = Hareket(t, [(0,{}),(1.2,ka,"o"),(5.6,dict(ka,kalca=(-.02,0,.62))),(7.6,{})])      # boşluk: kalkanın arkasında kayar
    c["H"].update(attack=A1, attack2=A2, attack3=A3); c["kare"] = dict(attack=16, attack2=15, attack3=21); c["silah"] = dict(hep=[("R",.30,.72,.20)], attack2=[("K",-.50,.45,.28)], skill=[("K",-.50,.45,.28)], ulti=[("K",-.50,.45,.28)]); c["fps"] = dict(c.get("fps",{}), attack=24, attack2=24, attack3=24)
    def fx(G, an, f, H):
        if an.startswith("attack"): f = f/K
        if an == "attack": hilal(G, f, 2.8, 5.2, 1.45, -14, ALTIN, en=.5); carpma(G, V(1.3,0,.9), prog(f,4.3,7.6), .38, ALTIN, 1, 10)
        elif an == "attack2":
            for k in range(3):
                q = prog(f,3.2+k*.6,6.4+k*.6)
                if 0 <= q <= 1: r = .35+.5*q; G.halka(V(1.0+q*.8,0,1.0), r*(.78+.2*q), r, BUZ[k], False, 1, 0, 360, 26)
            carpma(G, V(1.3,0,1.0), prog(f,3.2,6.4), .45, BUZ, 2, 14)
        elif an == "attack3":
            hilal(G, f, 5.0, 6.9, 1.65, -90, ALTIN, -125, 48, (.1,0,1.0), .62, 2.6); carpma(G, V(1.35,0,.2), prog(f,6.5,11), .7, ALTIN, 3, 22)
            for k in range(2): yerdalga(G, 1.3, prog(f,6.5+k*.9,11+k*.9), 1.9-.5*k, ALTIN)
            toz(G, 1.3, prog(f,6.6,12), 14, 1.3)
        else: eskifx(G, an, f, H)
    c["fx"] = fx
tank()

# ================= SUİKASTÇI: baştan çizildi =================
def suikastci():
    t = T(er=(.30,-.27,.00), sr=(18,-24,0), el=(.10,.31,.10), sl=(-28,18,0), ar=(.26,-.15,0), al=(-.24,.16,0), egim=15, kalca=(0,0,.82), bas=(-6,0,0), yaw=-34, eg=0)
    sk = lambda P: Iskelet(P, 1.0, omuz=.185)
    A1, A2, A3 = kombo(t,
        ([(1.2,dict(er=(-.18,-.28,.46),sr=(140,0,0),don=-42,kalca=(-.06,0,.76),egim=14,el=(.26,.24,.16),eg=38)),
          (2.6,dict(er=(.50,-.14,.20),sr=(-6,0,0),don=28,kalca=(.30,0,.72),egim=24,ar=(.56,-.15,0),el=(-.18,.32,.36),sl=(150,0,0),eg=38),"i"),
          (3.4,dict(er=(.26,.0,-.06),sr=(-72,0,0),don=40,kalca=(.34,0,.72),egim=26,ar=(.58,-.15,0),el=(-.22,.32,.42),sl=(150,0,0),eg=38),"o"),(6.6,{})], 3.8),
        ([(.8,dict(er=(.10,-.10,-.04),sr=(-110,0,0),don=48,kalca=(.04,0,.72),egim=22,ar=(.24,-.15,0),al=(-.3,.16,0),el=(-.22,.30,.46),sl=(142,0,0),eg=-34)),
          (2.4,dict(er=(-.12,-.32,.10),sr=(-120,0,0),el=(.50,.14,.20),sl=(-6,0,0),don=-26,kalca=(.34,0,.72),egim=24,ar=(.28,-.15,0),al=(.60,.16,0),eg=-34),"i"),
          (3.2,dict(er=(-.16,-.34,.14),sr=(-125,0,0),el=(.28,.0,-.06),sl=(-70,0,0),don=-42,kalca=(.38,0,.71),egim=26,ar=(.28,-.15,0),al=(.62,.16,0),eg=-34),"o"),(6.6,{})], 3.6),
        ([(2.0,dict(er=(-.16,-.36,.58),sr=(120,-30,0),el=(-.16,.36,.58),sl=(120,30,0),don=0,kalca=(-.02,0,.66),egim=-4,ar=(.12,-.15,0),al=(.2,.16,0),eg=0)),
          (3.0,dict(er=(-.10,-.36,.66),sr=(118,-30,0),el=(-.10,.36,.66),sl=(118,30,0),don=0,kalca=(.30,0,1.02),egim=2,ar=(.5,-.15,.25),al=(.1,.16,.3),eg=0),"o"),
          (4.6,dict(er=(.46,.16,.04),sr=(-20,40,0),el=(.46,-.16,.10),sl=(-20,-40,0),don=0,kalca=(.80,0,.62),egim=34,ar=(1.16,-.15,0),al=(.36,.16,0),eg=0),"i"),
          (6.6,dict(er=(.30,-.42,-.02),sr=(-10,-60,0),el=(.30,.42,.0),sl=(-10,60,0),don=0,kalca=(.84,0,.62),egim=32,ar=(1.16,-.15,0),al=(.36,.16,0),eg=0),"o"),(9.6,{})], 9))
    # E: çömelir, kaybolur (4. karede oyun onu boss'un arkasına taşır), iki hançeri birden saplar
    S = Hareket(t, [(0,{}),(2.4,dict(kalca=(0,0,.56),egim=36,er=(.12,-.16,.14),sr=(150,20,0),el=(.12,.16,.14),sl=(150,-20,0),al=(-.40,.16,0),ar=(.24,-.15,0))),(3.9,dict(kalca=(0,0,.50),egim=44,er=(.14,-.14,.10),sr=(150,20,0),el=(.14,.14,.10),sl=(150,-20,0),al=(-.42,.16,0),ar=(.24,-.15,0))),
        (4.1,dict(kalca=(0,0,1.15),egim=-4,er=(-.10,-.22,.74),sr=(60,10,0),el=(-.10,.22,.74),sl=(60,-10,0),ar=(.2,-.15,.5),al=(-.2,.16,.4),tr=20,tl=40),"o"),(5,dict(kalca=(.05,0,1.2),egim=-8,er=(-.12,-.22,.78),sr=(50,10,0),el=(-.12,.22,.78),sl=(50,-10,0),ar=(.25,-.15,.5),al=(-.2,.16,.42),tr=20,tl=40)),
        (6.2,dict(kalca=(.28,0,.66),egim=36,er=(.48,-.10,.18),sr=(-30,0,0),el=(.48,.10,.18),sl=(-30,0,0),ar=(.6,-.15,0),al=(-.2,.16,0)),"i"),(9,dict(kalca=(.28,0,.65),egim=37,er=(.46,-.10,.14),sr=(-34,0,0),el=(.46,.10,.14),sl=(-34,0,0),ar=(.6,-.15,0),al=(-.2,.16,0))),(11.7,{})])
    # Q: hançerleri çaprazlar ve kaybolur (3-13. kareler oyunda görünmez), boss'un önünde belirip çapraz keser
    U = Hareket(t, [(0,{}),(1.8,dict(kalca=(0,0,.64),egim=26,er=(.30,.08,.26),sr=(70,38,0),el=(.30,-.08,.30),sl=(70,-38,0))),(3,dict(kalca=(0,0,.60),egim=30,er=(.30,.08,.26),sr=(70,38,0),el=(.30,-.08,.30),sl=(70,-38,0))),
        (12,dict(er=(-.14,-.36,.62),sr=(120,-30,0),el=(-.14,.36,.62),sl=(120,30,0),kalca=(0,0,1.1),egim=-4,ar=(.2,-.15,.4),al=(-.2,.16,.3))),(13.2,dict(er=(.46,.16,.04),sr=(-20,40,0),el=(.46,-.16,.10),sl=(-20,-40,0),kalca=(.3,0,.60),egim=34,ar=(.66,-.15,0),al=(-.14,.16,0)),"i"),
        (14,dict(er=(.24,-.44,-.02),sr=(-10,-70,0),el=(.24,.44,.0),sl=(-10,70,0),kalca=(.32,0,.58),egim=30,ar=(.66,-.15,0),al=(-.14,.16,0)),"o"),(16,dict(er=(.24,-.44,-.02),sr=(-10,-70,0),el=(.24,.44,.0),sl=(-10,70,0),kalca=(.32,0,.58),egim=30,ar=(.66,-.15,0),al=(-.14,.16,0))),(17.8,{})])
    H = dict(idle=bosta(t,.016), run=kosu(t, 32, .48, kolR=(-.22,-.30,.20), kolL=(-.28,.30,.22), sr=(192,-12,0), sl=(192,12,0), kalk=.3, bas=(-16,0,0)), attack=A1, attack2=A2, attack3=A3, skill=S, ulti=U)
    si = dict(kalca=(.06,0,.50),egim=60,don=0,bas=(-34,0,0),er=(-.34,-.30,.26),sr=(184,-14,0),el=(-.34,.30,.26),sl=(184,14,0),ar=(.42,-.15,.04),al=(-.62,.16,.10),tl=35); H["kacis"] = Hareket(t, [(0,{}),(1.0,si,"o"),(5.6,dict(si,al=(-.68,.16,.14))),(7.6,{})])      # boşluk: yere yakın sis atılımı

    def kapuson(G, I):
        # ince, öne çıkıntılı, arkaya sarkan sivri uçlu başlık (ortası: x, z, genişlik, yükseklik)
        X, Y, Z = I.Rb[:,0], I.Rb[:,1], I.Rb[:,2]; halka = [(.172,.046,.092,.134,.50),(.125,.044,.121,.156,.36),(.052,.042,.139,.166,.18),(-.028,.030,.140,.163,.0),(-.098,.004,.116,.138,-.25),(-.160,-.040,.076,.094,-.55),(-.212,-.098,.038,.046,-.9),(-.245,-.155,.007,.009,-1.2)]
        G.loft([(I.b(x,0,z), Y, norm(Z+X*e), w*I.o, h*I.o) for x, z, w, h, e in halka], "siyah", 14, kapak=False)
        x, z, w, h, e = halka[0]; on = [I.b(x,0,z)+(Y*math.cos(a)*w+norm(Z+X*e)*math.sin(a)*h)*I.o for a in np.linspace(math.radians(-58),math.radians(238),16)]; G.boru(on, .014*I.o, "kirmizi", 6)
        G.kure(I.b(.03,0,.03), V(.118,.118,.146)*I.o, "kara", I.Rb)
    def yuz(G, I):
        G.kure(I.b(.062,0,.0), V(.088,.092,.120)*I.o, "tenkoyu", I.Rb)
        P = [(.072,.062,.004),(.092,.060,-.030),(.104,.050,-.066),(.090,.036,-.104)]                        # kemik yarım maske
        G.loft([(I.b(x-.02,0,z), I.Rb[:,0], I.Rb[:,1], (x-.014)*I.o, w*1.5*I.o) for x, w, z in P], "kemik", 10)
        for y in (-.026,0,.026): G.boru([I.b(.162,y,-.040), I.b(.156,y,-.078)], .0045, "kara", 4)
        for y in (-1,1): G.boru([I.b(.140,y*.014,.016), I.b(.136,y*.040,.028), I.b(.118,y*.062,.044)], [.007,.013,.004], "kan2", 5)
    def manto(G, I):
        # omuzları örten kısa pelerin: arkada ve omuzlarda sivri uçlar
        N = 24; g = []
        for i in range(6):
            q = i/5; sr = []
            for j in range(N+1):
                a = 2*math.pi*j/N; uc = max(0,math.cos(4*a))**2; arka = max(0,-math.cos(a)); boy = .145+.085*uc+.13*arka; w = lerp(V(.085,.105),V(.205,.268),math.sin(q*1.45)**.9); sr.append(I.g(math.cos(a)*w[0]-.012, math.sin(a)*w[1], .085-boy*q**1.5*1.25))
            g.append(sr)
        G.levha(g, "siyah"); G.boru(g[-1], .011*I.o, "kirmizi", 5)
    def bicak(G, h, d):
        g = gen_eksen(d); s = norm(np.cross(d,g)); g = g if np.dot(g,V(1,0,0)) > 0 or abs(g[0]) < .2 else -g
        G.boru([h-d*.10,h+d*.06], .021, "deri", 6); G.kure(h-d*.115, .030, "celik", n=8, m=5); G.boru([h+d*.06-g*.075,h+d*.05,h+d*.06+g*.075], [.010,.024,.010], "celik", 6)
        G.bicak(h+d*.06, d, g, .56, .046, "celik", .28, .42, -.13); G.bicak(h+d*.13+g*.020+s*.0, d, g, .36, .012, "kan2", 1.6, .6, -.055)
    def ciz(G, I, an, f, B):
        o = I.o; bacaklar(G, I, "siyah", "kcelik", .95)
        for z, a in ((I.zR,I.aR),(I.zL,I.aL)):
            G.kure(z+V(.03,0,0)*o, V(.055,.06,.075)*o, "celik"); G.boru([lerp(z,a,.30),lerp(z,a,.42)], .068*o, "deri", 8); G.boru([lerp(z,a,.72),lerp(z,a,.82)], .060*o, "deri", 8)
        govde(G, I, "siyah", .94, .94, "deri"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a*1.04, b*1.04) for q, a, b in ((.30,.094,.124),(.56,.122,.162),(.80,.118,.170))], "kcelik", 12)
        for y in (-.055,.055): G.boru([I.g(.128,y,-.10), I.g(.112,y*.8,-.22)], [.020,.012], "celik", 5)
        for q in (.02,.10): G.loft([(lerp(I.K,I.G,q+d), I.Rk[:,0], I.Rk[:,1], .124*o, .156*o) for d in (0,.05)], "kirmizi", 12)
        G.kure(I.k(.128,0,.04), V(.02,.035,.035)*o, "altin", I.Rk)
        for k in range(4): y = -.10+.066*k; G.bicak(I.k(.118-abs(y)*.25,y,.0), V(.1,0,-1), V(0,1,0), .13, .014, "celik", .4, .5)      # kemerde fırlatma bıçakları
        for y in (-1,1): G.boru([I.k(-.13,y*.16,.10), I.k(-.17,-y*.10,-.10), I.k(-.18,-y*.22,-.20)], [.034,.030,.014], "deri", 6)                # belde çapraz kınlar
        kollar(G, I, "siyah", "kcelik", "deri", .92)
        for d, h in ((I.dR,I.hR),(I.dL,I.hL)): G.boru([lerp(d,h,.22),lerp(d,h,.84)], [.060*o,.050*o], "celik", 8); G.boru([lerp(d,h,.42),lerp(d,h,.58)], .061*o, "kirmizi", 8)
        for k in ("kuyrukR","kuyrukL"):
            g = np.array(B[k]); G.levha(g, "siyah"); G.levha(g[:,1:-1]*1+V(.012,0,0), "kirmizi"); G.boru(g[:,0], .009, "kirmizi", 4); G.boru(g[:,-1], .009, "kirmizi", 4)
        manto(G, I); G.kure(I.g(.02,0,.07), V(.112,.120,.050)*o, "kirmizi", I.Rg); G.levha(B["atki"], "kirmizi"); G.levha(B["atki2"], "kirmizi"); yuz(G, I); kapuson(G, I)
        for h, d in ((I.hR,I.wr),(I.hL,I.wl)): bicak(G, h, d)
    def fx(G, an, f, H):
        if an == "attack": hilal(G, f, 1.4, 3.2, 1.30, -38, KAN, en=.34, kuyruk=1.7); carpma(G, V(1.15,0,.95), prog(f,2.5,5), .26, KAN, 1, 7)
        if an == "attack2": hilal(G, f, 1.2, 3.0, 1.30, 38, KAN, 105, -105, en=.34, kuyruk=1.7); carpma(G, V(1.15,0,.95), prog(f,2.3,5), .26, KAN, 2, 7)
        if an == "attack3":
            hilal(G, f, 3.3, 5.0, 1.65, -42, KAN, en=.46, kuyruk=2.6); hilal(G, f, 3.3, 5.0, 1.68, 42, KAN, 105, -105, en=.46, kuyruk=2.6); carpma(G, V(1.5,0,.95), prog(f,4.5,8), .5, KAN, 3, 16); toz(G, .6, prog(f,4.5,9), 7, .6)
        if an == "skill": hilal(G, f, 5.1, 6.8, 1.4, -90, KAN, -110, 40, (.2,.16,1.0), .44, 2.4); hilal(G, f, 5.1, 6.8, 1.4, -90, KAN, -110, 40, (.2,-.16,1.0), .44, 2.4); carpma(G, V(1.2,0,.95), prog(f,6.1,10), .6, KAN, 4, 20)
        if an == "ulti": hilal(G, f, 12.6, 14.2, 2.3, -42, KAN, en=.7, kuyruk=3); hilal(G, f, 12.6, 14.2, 2.33, 42, KAN, 105, -105, en=.7, kuyruk=3); carpma(G, V(1.6,0,1), prog(f,13.2,17.4), .8, KAN, 7, 26)
    def at(y, boy, z):
        def k(H, r):
            def u(f): I = sk(H(f)); return [I.g(-.15,y,.06+z), I.g(-.15,y+.045,.04+z)]
            return Kumas(u, 11, boy, V(-13 if r else -5,0,4 if r else 1.6), .05, None, V(-1.3,0,.5), yercekim=6)
        return k
    def kuyruk(y0, y1):
        def k(H, r):
            def u(f): I = sk(H(f)); return [I.k(-.125+.06*abs(q)*4*abs(q), q, .03) for q in np.linspace(y0,y1,4)]
            return Kumas(u, 8, .64, V(-8 if r else -1.2,0,1 if r else 0), .06, govde_carp(sk,H,.13), V(-.6,0,0))
        return k
    rol("suikastci", ad="Suikastçı", acik="Çok hızlıdır, gölgeden girip arkadan vurur.", skill="Gölge Atılışı", ulti="Bin Kesik", renk="#ff5468", sk=sk, H=H, ciz=ciz, fx=fx, silah=dict(hep=[("R",.05,.60,.08),("L",.05,.60,.08)]), kare=dict(attack=7, attack2=7, attack3=10, skill=12), fps=dict(attack=17, attack2=17, attack3=16, skill=15),
        kumas=dict(atki=at(-.05,.95,0), atki2=at(.03,.70,-.02), kuyrukR=kuyruk(-.15,-.01), kuyrukL=kuyruk(.01,.15)))
suikastci()
