"""Üç boss: Kül Kral, Solgun Kraliçe, Boynuzlu Ata."""
from cekirdek import *
from roller import *
BOSSLAR = {}
BFPS = dict(idle=7, walk=8, attack=13, skill=13, ulti=13)
def boss(i, **k): BOSSLAR[i] = dict(id=i, fps=BFPS, **k)
def yuru(T, adim=.26, egim=12, kalk=.12, **ek):
    k = kosu(T, egim, adim, kalk=kalk, **ek)
    def h(f): P = k(f); P["yaw"] = T["yaw"]; P["don"] *= .5; return P
    return h
def kombo_(t, F, *L):
    """zincir hamle: her parça öncekinin kesildiği pozdan başlar (saniye)"""
    cik, bas = [], {}
    for anahtar, kes in L:
        h = Akici(t, [(0,bas)]+anahtar, F); cik.append(h); p = dict(h(kes*F)); x = p["kalca"][0]+.06; bas = dict(p, kalca=p["kalca"]-V(x,0,0))
    return cik
def alev(G, c, boy, en, f, renk=ATES, n=9, on=.2, tohum=0, sal=.05):
    """aşağısı geniş, yukarısı sivri, kıvrılan alev"""
    for kat, (m, w, h) in enumerate(((renk[2],1,1),(renk[1],.66,.84),(renk[0],.34,.6))):
        for i in range(n):
            z = i/(n-1); G.disk(c+V(math.sin(f*1.9+i*1.1+tohum)*sal*z*boy, 0, boy*h*z), max(.02,en*w*(1-z)**.7), m, on+.05*kat, 8)
def catlak(G, x0, x1, t, renk, tohum=0, y=0, w=.10):
    """yerde ilerleyen ışıklı çatlak"""
    if t <= 0: return
    n = 9; p = [V(lerp(x0,x1,i/n), y+(rastgele(i,tohum)-.5)*.34, .03) for i in range(n+1)]; son = min(1,t*2.5)*n; g = max(0,1-max(0,t-.6)/.4)
    for i in range(n):
        if i < son: G.cizgi(p[i], p[i+1], w*1.9*g+.01, renk[2], .0, False); G.cizgi(p[i], p[i+1], w*g+.01, renk[0], .05, False)

# ================= KÜL KRAL =================
def kulkral():
    O = 2.35
    t = T(kalca=(-.10,0,.86), egim=12, yaw=-34, er=(.20,-.32,.02), sr=(-48,-6,0), el=(.06,.36,.02), ar=(.10,-.19,0), al=(-.34,.19,0), bas=(4,0,0))
    sk = lambda P: Iskelet(P, O, omuz=.27, kalcaE=.12, kol=(.32,.31), bacak=(.44,.44), govde=.54)
    h0, h1 = (-.25,-.28,.66), (.42,-.20,-.02)
    A = Hareket(t, [(0,{}),(3.4,dict(er=h0,el=(-.1,.2,.6),sr=(128,0,0),don=-30,egim=-6,kalca=(-.22,0,.86),bas=(-4,0,0))),(5.4,dict(er=(-.28,-.28,.70),el=(-.1,.2,.64),sr=(140,0,0),don=-36,egim=-9,kalca=(-.25,0,.85))),(7,dict(er=h1,el=(.34,.1,.0),sr=(-20,0,0),don=24,egim=30,kalca=(.10,0,.70),ar=(.38,-.19,0)),"i"),(10,dict(er=h1,el=(.34,.1,.0),sr=(-21,0,0),don=24,egim=31,kalca=(.10,0,.69),ar=(.38,-.19,0))),(13.6,{})])
    S = Hareket(t, [(0,{}),(3.6,dict(er=(-.30,-.10,.16),sr=(186,0,0),don=-62,egim=14,kalca=(-.2,0,.76),el=(.1,.3,.2))),(5.6,dict(er=(-.32,-.10,.16),sr=(190,0,0),don=-68,egim=15,kalca=(-.22,0,.74),el=(.1,.3,.2))),(7.2,dict(er=(.40,-.30,.18),sr=(8,-30,0),don=26,egim=20,kalca=(.06,0,.76),ar=(.34,-.19,0),el=(-.2,.36,.2)),"i"),(8.6,dict(er=(.05,.05,.24),sr=(-10,50,0),don=62,egim=18,kalca=(.1,0,.78),ar=(.34,-.19,0),el=(-.3,.36,.2)),"o"),(11,dict(er=(.05,.05,.22),sr=(-14,50,0),don=60,egim=18,kalca=(.1,0,.78),ar=(.34,-.19,0),el=(-.3,.36,.2))),(15.6,{})])
    ek = dict(sr=(-90,0,0),er=(.36,-.16,.28),el=(.36,.08,.30))
    U = Hareket(t, [(0,{}),(4,dict(ek,er=(.34,-.16,.62),el=(.34,.08,.64),egim=-4,kalca=(-.1,0,.92),bas=(-10,0,0))),(5.6,dict(ek,er=(.34,-.16,.68),el=(.34,.08,.70),egim=-6,kalca=(-.1,0,.94),bas=(-12,0,0))),(6.8,dict(ek,er=(.36,-.16,.10),el=(.36,.08,.14),egim=20,kalca=(-.06,0,.74)),"i"),(9,dict(ek,er=(.36,-.16,.10),el=(.36,.08,.14),egim=18,kalca=(-.06,0,.75),bas=(6,0,0))),(11,dict(ek,er=(.36,-.16,.14),el=(-.10,.55,.50),sl=(90,0,0),egim=-8,kalca=(-.08,0,.84),bas=(-18,0,0))),(16,dict(ek,er=(.36,-.16,.14),el=(-.10,.55,.52),egim=-9,kalca=(-.08,0,.85),bas=(-18,0,0))),(19.6,{})])
    H = dict(idle=bosta(t,.012), walk=yuru(t, kolR=(.16,-.34,.04), kolL=(.06,.36,.06), sr=(-46,-6,0)), attack=A, skill=S, ulti=U)
    def ciz(G, I, an, f, B):
        o = O; bacaklar(G, I, "komur", "komur", 1.18, "kcelik")
        etek(G, I, "siyah", .60, (.15,.19), (.27,.30), n=26, satir=8, yirt=.5, tohum=3, aciklik=lambda a, q: math.cos(a) > .72); govde(G, I, "komur", 1.2, 1.15, "pas")
        # göğüs zırhı ve içindeki kor
        G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a*o, b*o) for q, a, b in ((.18,.100,.125),(.40,.115,.145),(.68,.168,.215),(.92,.140,.215),(1.04,.08,.12))], "kcelik", 14)
        kor = I.g(.165,0,-.17); G.kure(kor, V(.05,.075,.085)*o, "pas", I.Rg); G.disk(kor, .13+.02*math.sin(f*1.6), "ates3", .35, 9); G.disk(kor, .075, "ates1", .4, 7)
        for k, (y, z) in enumerate(((.10,-.02),(-.11,-.04),(.05,.04),(-.05,-.33),(.06,-.36))): p = I.g(.145-.03*(z < -.3),y*.95,z); G.cizgi(kor, p, .05, "ates3", .3)
        kollar(G, I, "komur", "kcelik", "kcelik", 1.28)
        for yan in "RL":
            omuzluk(G, I, yan, "kcelik", 1.72 if yan == "R" else 1.15, 3 if yan == "R" else 2, "pas"); y = -1 if yan == "R" else 1; c = I.oR if yan == "R" else I.oL
            for k in range(3): G.boru([c+I.Rg@V(.05-.07*k,y*.05,.09)*o, c+I.Rg@V(.04-.09*k,y*(.12+.02*k),.20)*o, c+I.Rg@V(.02-.12*k,y*(.14+.03*k),.31-.03*k)*o], [.036*o,.024*o,.003*o], "kcelik", 6) if yan == "R" else None
        # miğfer + yanık taç
        G.kure(I.b(0,0,.0), V(.118,.112,.15)*o, "kcelik", I.Rb); G.loft([(I.b(.03,0,z), I.Rb[:,0], I.Rb[:,1], r*o, r*.86*o) for z, r in ((-.20,.045),(-.12,.10),(-.02,.118),(.02,.118))], "komur", 10)
        for y in (-.045,.045): G.disk(I.b(.128,y,.005), .048, "ates2", .25, 6); G.disk(I.b(.135,y,.005), .024, "ates1", .3, 5)
        for z in (-.07,-.11): G.cizgi(I.b(.13,-.035,z), I.b(.13,.035,z), .03, "ates3", .2, False)
        for k in range(9):
            a = 2*math.pi*k/9+.2; L = (.17,.25,.13,.30,.18,.27,.15,.31,.20)[k]; q = V(math.cos(a)*.115,math.sin(a)*.11,.09); G.boru([I.b(*q), I.b(q[0]*1.22,q[1]*1.22,.09+L*.5), I.b(q[0]*1.18,q[1]*1.18,.09+L)], [.030*o,.020*o,.002*o], "altin" if k % 3 else "pas", 5)
        alev(G, I.b(-.02,0,.13), .42, .16, f*1.3, on=-.35, tohum=1)
        G.levha(B["pelerin"], "kirmizi", tirtik=lambda i, j: i > 9 and rastgele(j, i//2) < (i-9)*.16)
        pl = B["pelerin"]
        for j in range(0,10,2): G.disk(pl[-2][j], .05, "ates2" if (j+int(f)) % 4 else "ates3", .1, 5)
        # dev kılıç: kararmış çelik, ortası akkor
        h, d = I.hR, I.wr; g = gen_eksen(d); g = g if g[2]+g[0]*.01 > 0 else -g; G.boru([h-d*.24*o, h+d*.16*o], .026*o, "deri", 7); G.kure(h-d*.27*o, .05*o, "pas")
        G.boru([h+d*.14*o-g*.19*o-d*.07*o, h+d*.17*o, h+d*.14*o+g*.19*o-d*.07*o], [.012*o,.045*o,.012*o], "pas", 6); G.bicak(h+d*.17*o, d, g, 1.18*o, .098*o, "kcelik", uc=.22)
        sic = an == "attack" and 3 < f < 11 or an == "skill" and 3 < f < 12 or an == "ulti" and f > 2
        n = norm(np.cross(d,g)); n = n if np.dot(n,KAMERA) > 0 else -n; p = [h+d*(.22+.105*k)*o+g*(.026*o*(1 if k % 2 else -1)) for k in range(10)]
        for a, b in zip(p, p[1:]): G.cizgi(a, b, .13 if sic else .075, "ates3", .16, False); G.cizgi(a, b, .06 if sic else .03, "ates1" if sic else "ates2", .2, False)
        for k in range(8): q = (rastgele(k)+f/8) % 1; G.nokta(I.g(-.2+.5*rastgele(k,2),(rastgele(k,3)-.5)*.5,-.2+.9*q), 3*(1-q)+.8, ATES[min(2,int(q*3))], -.3 if k % 2 else .6)
    def fx(G, an, f, H):
        if an == "attack":
            silah_iz(G, sk, H, f, 5.2, 7.2, .45, 1.36, ATES, 2.6); x = 2.6; carpma(G, V(x,0,.25), prog(f,6.9,11.5), 1.1, ATES, 2, 30); yerdalga(G, x, prog(f,6.9,11.5), 1.45, ATES); toz(G, x-.4, prog(f,6.9,12), 10, 1.1); catlak(G, 1.4, 4.1, prog(f,6.9,13), ATES, 2)
            for k in range(3):
                q = prog(f,7.2+k*.5,11+k*.5)
                if 0 <= q <= 1: alev(G, V(2.1+.75*k,0,0), (1.7-.3*k)*math.sin(math.pi*min(1,q+.15)), .30*(1-q*.5), f, tohum=k)
        if an == "skill":
            silah_iz(G, sk, H, f, 5.4, 8.8, .35, 1.36, ATES, 3.0)
            q = prog(f,7.4,13)
            if 0 <= q <= 1:                                          # ateşten hilal dalga
                c = V(1.0+2.2*q,0,1.35); r = 1.25+.2*q
                for m, a, b, o in (("ates3",.0,.46,.2),("ates2",.10,.36,.25),("ates1",.2,.28,.3)):
                    P, F = [], []
                    for i in range(21): u = math.radians(-72+144*i/20); w = math.cos(math.radians(-85+170*i/20))*(1-q*.6); R = r; e = SAG*math.cos(u)+KAM_UST*math.sin(u); P += [c+e*(R-b*w)+KAMERA*o, c+e*(R-a*w)+KAMERA*o]
                    for i in range(20): F.append((2*i,2*i+1,2*i+3,2*i+2))
                    G.ekle(P, F, m, False)
                kivilcim(G, c+V(.6,0,0), q, 20, 1.3, ATES, 4, yon=V(-1,0,.2))
            toz(G, 0, prog(f,6.6,12), 10, 1.3)
        if an == "ulti":
            carpma(G, V(.85,0,.2), prog(f,6.6,11), 1.0, ATES, 3, 26); yerdalga(G, .85, prog(f,6.6,11), 1.8, ATES); yerdalga(G, .85, prog(f,8.6,13), 2.6, ATES); catlak(G, 1.0, 4.1, prog(f,6.8,19), ATES, 5, 0, .13); catlak(G, .7, -3.6, prog(f,6.8,19), ATES, 8, -.2, .11)
            if f < 6.6:
                for k in range(26): q = (rastgele(k)+f*.17) % 1; a = k*2.4; G.nokta(V(.8+math.cos(a)*2.4*(1-q), math.sin(a)*.8, 2.2*q), 4.5*(1-q)+1.4, ATES[k % 3])
            for k, x in enumerate((1.9,-2.4,2.8,-3.2,3.6,1.5,-1.9)):
                t0 = 9.6+k*.8; q = prog(f,t0,t0+4.6)
                if prog(f,t0-2.2,t0) > 0 and q < 0: G.halka(V(x,-.1*k,.03), .30, .38, "ates3", n=20)
                if 0 <= q <= 1: b = math.sin(math.pi*min(1,q*.95+.12)); alev(G, V(x,-.1*k+.2,0), 3.6*b, .42*b+.05, f, n=15, tohum=k, sal=.03); yerdalga(G, x, q*1.3, .7, ATES, -.1*k)
    boss("kulkral", ad="Kül Kral", acik="Yanan katedralin son kralı. Ağır vurur, yeri yarar.", skill="Kor Hilali", ulti="Tahtın Yangını", renk="#f2581d", arena="katedral", sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0], walk=[2], attack=[4,7,9], skill=[7,9], ulti=[6,12]),
        kumas=dict(pelerin=lambda H, r: Kumas(lambda f: [sk(H(f)).g(-.12-.04*abs(q), .235*q, .02) for q in np.linspace(-1,1,11)], 15, 2.75, V(-7 if r else -3,0,1), .13, govde_carp(sk,H,.18), yercekim=13)))
kulkral()

# ================= SOLGUN KRALİÇE =================
def kralice():
    O = 2.15
    t = T(kalca=(-.06,0,1.14), egim=2, yaw=-30, er=(.26,-.30,.14), sr=(74,-6,0), el=(.28,.26,.30), sl=(90,0,0), ar=(-.06,-.08,.30), al=(-.16,.08,.26), tr=50, tl=55, bas=(6,0,0), eg=0, ron=0, cev=0, kapa=0, ac=0, sark=0, cirp=1, agiz=0)
    sk = lambda P: Iskelet(P, O, omuz=.165, kalcaE=.08, kol=(.31,.31), govde=.50)
    def ucus(b, a=.035):
        def h(f): P = bosta(b,0)(f); s = math.sin(f/8*2*math.pi); P["kalca"] = P["kalca"]+V(0,0,a*s); P["ar"] = P["ar"]+V(0,0,a*s); P["al"] = P["al"]+V(0,0,a*s); return P
        return h
    # Hamleler: anahtarlar saniyeyle. Ağırlık kuralı (her vuruşta aynı sıra): yavaş kalkış > kısa bekleyiş > önce kalça döner, silah geride sürüklenir > çok hızlı iniş >
    # hedefi aşar > vurduğu yerde donar > ağır ağır toparlanır. eg: savurma düzlemi, ron: tırpan ağzının dönüklüğü, kapa: kanatlar öne sarılı, ac: kanatlar açık, sark: kanatlar düşük, agiz: ağız açık
    F = 18; A = lambda L, b=None: Akici(t, [(0, b or {})]+L, F)
    B1, B2, B3 = kombo_(t, F,
        # sağdan sola geniş yatay biçme
        ([(.20,dict(kalca=(.0,0,1.04),egim=8,er=(.20,-.30,.10),sr=(84,-4,0),kapa=.12)),
          (.64,dict(er=(-.12,-.25,.48),sr=(160,0,0),don=-54,kalca=(-.34,0,1.18),egim=-6,eg=72,ac=.8,kapa=-.14,bas=(4,0,0),el=(.24,.18,.34),agiz=.3)),
          (.88,dict(er=(-.17,-.27,.48),sr=(172,0,0),don=-66,kalca=(-.42,0,1.12),egim=-9,eg=73,ac=.9,kapa=-.16,bas=(6,0,0),el=(.28,.14,.34),agiz=.6)),
          (.96,dict(er=(.06,-.26,.34),sr=(150,-14,0),don=-30,kalca=(.04,0,.86),egim=12,eg=74,ac=.5,kapa=-.30,el=(.06,.28,.36),agiz=1)),
          (1.04,dict(er=(.46,-.10,.08),sr=(6,-32,0),don=14,kalca=(.32,0,.68),egim=24,eg=74,ac=.2,kapa=-.52,el=(-.10,.38,.34),agiz=1)),
          (1.11,dict(er=(.24,.02,-.04),sr=(-88,-30,0),don=56,kalca=(.50,0,.62),egim=26,eg=74,ac=.1,kapa=-.62,el=(-.22,.42,.30),agiz=1)),
          (1.20,dict(er=(.14,.05,-.06),sr=(-118,-20,0),don=74,kalca=(.60,0,.58),egim=24,eg=73,ac=.2,kapa=-.50,el=(-.24,.40,.26),agiz=.8)),
          (1.40,dict(er=(.17,.04,-.04),sr=(-110,-18,0),don=66,kalca=(.57,0,.62),egim=26,eg=72,ac=.3,kapa=-.30,el=(-.20,.38,.26),agiz=.5)),
          (1.74,dict(er=(.19,.03,-.02),sr=(-106,-16,0),don=60,kalca=(.56,0,.68),egim=25,bas=(14,0,0),eg=72,ac=.2,kapa=-.12,sark=.35,el=(-.16,.36,.24),agiz=.2)),(2.55,{})], 1.50),
        # sol alttan sağ üste dönüş kesiği
        ([(.34,dict(er=(.11,.07,-.06),sr=(-130,-10,0),don=72,kalca=(.02,0,.64),egim=30,eg=56,ron=180,ac=.5,kapa=.18,el=(-.10,.34,.16),agiz=.3)),
          (.52,dict(er=(.09,.08,-.08),sr=(-138,-10,0),don=80,kalca=(-.04,0,.58),egim=33,eg=56,ron=180,ac=.6,kapa=.24,el=(-.08,.32,.14),agiz=.5)),
          (.60,dict(er=(.22,.04,-.08),sr=(-104,-26,0),don=46,kalca=(.18,0,.58),egim=22,eg=55,ron=180,ac=.3,kapa=-.20,el=(-.04,.34,.10),agiz=1)),
          (.68,dict(er=(.44,-.08,-.04),sr=(-4,-34,0),don=4,kalca=(.40,0,.64),egim=16,eg=54,ron=180,ac=.1,kapa=-.50,el=(.04,.34,.06),agiz=1)),
          (.75,dict(er=(.12,-.14,.62),sr=(96,-8,0),don=-46,kalca=(.58,0,.94),egim=-4,eg=48,ron=180,ac=.4,kapa=-.50,el=(.20,.28,.02),agiz=1)),
          (.86,dict(er=(.00,-.20,.66),sr=(142,0,0),don=-66,kalca=(.66,0,1.34),egim=-16,eg=44,ron=165,ac=.9,kapa=-.20,el=(.26,.24,.10),agiz=.7)),
          (1.10,dict(er=(.04,-.18,.60),sr=(130,0,0),don=-56,kalca=(.64,0,1.20),egim=-9,eg=44,ron=150,ac=.7,kapa=-.08,el=(.24,.24,.12),agiz=.4)),
          (1.36,dict(er=(.06,-.20,.50),sr=(124,0,0),don=-48,kalca=(.62,0,1.06),egim=-2,eg=40,ron=120,ac=.3,kapa=.0,sark=.3,el=(.24,.24,.16),agiz=.2)),(2.10,{})], 1.08),
        # kurulur, kendi çevresinde tam tur biçer, savrulup çöker
        ([(.44,dict(er=(-.10,-.22,.36),sr=(144,-12,0),don=-58,kalca=(-.02,0,.92),egim=12,eg=78,cev=-34,ac=.2,kapa=.40,agiz=.4)),
          (.68,dict(er=(-.13,-.22,.32),sr=(154,-12,0),don=-70,kalca=(-.08,0,.78),egim=18,eg=79,cev=-52,ac=.2,kapa=.55,agiz=.6)),
          (.78,dict(er=(.20,-.18,.20),sr=(70,-28,0),don=-30,kalca=(.20,0,.74),egim=14,eg=80,cev=10,ac=.5,kapa=-.10,el=(.0,.36,.34),agiz=1)),
          (1.04,dict(er=(.42,-.10,.10),sr=(10,-34,0),don=6,kalca=(.82,0,.68),egim=12,eg=80,cev=286,ac=.8,kapa=-.60,el=(-.16,.42,.40),agiz=1)),
          (1.16,dict(er=(.30,.0,.02),sr=(-54,-30,0),don=40,kalca=(1.04,0,.64),egim=18,eg=79,cev=362,ac=.4,kapa=-.62,el=(-.20,.42,.32),agiz=1)),
          (1.28,dict(er=(.18,.03,-.04),sr=(-104,-18,0),don=70,kalca=(1.16,0,.56),egim=26,eg=76,cev=382,ac=.2,kapa=-.50,el=(-.20,.40,.26),agiz=.8)),
          (1.54,dict(er=(.21,.02,-.02),sr=(-94,-18,0),don=58,kalca=(1.14,0,.62),egim=30,bas=(16,0,0),eg=74,cev=364,ac=.2,kapa=-.20,sark=.5,el=(-.14,.36,.20),agiz=.4)),
          (1.96,dict(er=(.22,.02,-.02),sr=(-92,-16,0),don=54,kalca=(1.13,0,.60),egim=32,bas=(22,0,0),eg=74,cev=360,ac=.1,kapa=-.10,sark=.8,el=(-.10,.34,.14),agiz=.2)),(2.90,dict(cev=360))], 2.9))
    # kanatlara sarınır, titreyerek bekler, birden açar; açık kanatla asılı kalır
    K_ = A([(.18,dict(ac=.5,kapa=-.2,kalca=(-.06,0,1.20),egim=-2)),(.60,dict(kapa=.95,egim=24,bas=(22,0,0),kalca=(-.10,0,1.00),er=(.14,-.22,.24),sr=(84,0,0),el=(.20,.18,.28),cirp=.2)),(.96,dict(kapa=1.12,egim=33,bas=(30,0,0),kalca=(-.14,0,.86),er=(.12,-.20,.20),sr=(86,0,0),el=(.22,.14,.24),cirp=0,tr=62,tl=66)),
            (1.20,dict(kapa=1.20,egim=37,bas=(34,0,0),kalca=(-.15,0,.78),er=(.12,-.19,.18),sr=(86,0,0),el=(.22,.13,.22),cirp=0,tr=62,tl=66)),
            (1.30,dict(kapa=-.60,ac=1,egim=-14,bas=(-22,0,0),kalca=(-.02,0,1.44),er=(.02,-.56,.40),sr=(96,-26,0),el=(.02,.58,.42),agiz=1,cirp=0)),(1.42,dict(kapa=-.80,ac=1,egim=-22,bas=(-30,0,0),kalca=(-.06,0,1.56),er=(-.06,-.62,.46),sr=(100,-32,0),el=(-.06,.64,.48),agiz=1,cirp=0)),
            (1.62,dict(kapa=-.55,ac=1,egim=-15,bas=(-22,0,0),kalca=(-.04,0,1.46),er=(-.02,-.58,.42),sr=(98,-30,0),el=(-.02,.60,.44),agiz=.8,cirp=.1)),(1.95,dict(kapa=-.45,ac=.8,egim=-8,bas=(-8,0,0),kalca=(-.04,0,1.30),er=(.06,-.50,.30),sr=(92,-22,0),el=(.06,.50,.32),agiz=.3,cirp=.4,sark=.3)),(2.80,{})])
    # sol eli geri çeker, orakları tartıp savurur, savurduğu yöne kapaklanır
    O_ = A([(.18,dict(kalca=(.0,0,1.06),don=-8,egim=8)),(.62,dict(el=(-.16,.35,.52),sl=(120,0,0),er=(.14,-.34,.16),don=38,egim=-6,kalca=(-.22,0,1.20),ac=.6,agiz=.2)),(.96,dict(el=(-.24,.38,.56),sl=(134,0,0),er=(.18,-.34,.14),don=52,egim=-11,kalca=(-.30,0,1.14),ac=.9,agiz=.5)),
            (1.04,dict(el=(-.04,.36,.50),sl=(110,0,0),er=(.08,-.36,.18),sr=(84,0,0),don=22,egim=8,kalca=(-.04,0,1.04),ac=.5,kapa=-.2,agiz=1)),(1.12,dict(el=(.54,.10,.32),sl=(10,0,0),er=(-.08,-.38,.22),sr=(100,0,0),don=-22,egim=20,kalca=(.20,0,.96),kapa=-.5,agiz=1)),
            (1.24,dict(el=(.40,-.18,.04),sl=(-50,0,0),er=(-.16,-.38,.26),sr=(112,0,0),don=-50,egim=28,kalca=(.30,0,.86),kapa=-.6,agiz=.8)),(1.50,dict(el=(.40,-.14,.04),sl=(-44,0,0),er=(-.13,-.38,.24),sr=(108,0,0),don=-42,egim=25,kalca=(.27,0,.92),kapa=-.35,sark=.2,agiz=.4)),(2.30,{})])
    # kanatlarına gömülüp pul bulutuna dönüşür
    S1 = A([(.42,dict(kapa=.95,egim=20,bas=(18,0,0),kalca=(-.08,0,1.06),er=(.14,-.22,.26),el=(.20,.18,.30),cirp=.3)),(.88,dict(kapa=1.25,egim=36,bas=(32,0,0),kalca=(-.10,0,.80),er=(.12,-.18,.20),el=(.20,.14,.22),cirp=0))])
    # buluttan tırpanı kalkık çıkar, yere saplar, çekip çıkarır
    kalk = dict(er=(-.14,-.24,.56),sr=(140,0,0),don=-38,egim=-8,kalca=(-.14,0,1.34),eg=20,ac=1,kapa=.10,el=(.10,.24,.44),agiz=.4)
    sap_ = dict(er=(.38,-.10,-.16),sr=(-50,0,0),don=30,egim=44,bas=(18,0,0),kalca=(.42,0,.60),eg=8,kapa=-.45,el=(-.10,.36,.22),agiz=.8)
    S2 = A([(.36,dict(kalk,er=(-.16,-.24,.60),sr=(152,0,0),don=-46,egim=-13,kalca=(-.20,0,1.46),kapa=-.2,agiz=.7)),(.58,dict(kalk,er=(-.18,-.24,.62),sr=(160,0,0),don=-50,egim=-16,kalca=(-.24,0,1.52),eg=14,kapa=-.28,agiz=.9)),
            (.66,dict(er=(.10,-.24,.60),sr=(128,0,0),don=-22,egim=8,kalca=(.06,0,1.22),eg=12,ac=.6,kapa=-.5,el=(.02,.32,.36),agiz=1)),(.74,dict(er=(.46,-.14,.06),sr=(2,0,0),don=14,egim=34,kalca=(.32,0,.72),eg=10,ac=.1,kapa=-.6,el=(-.10,.38,.30),agiz=1)),(.80,sap_),
            (.90,dict(sap_,egim=49,kalca=(.46,0,.53),sr=(-56,0,0),kapa=-.3)),(1.10,dict(sap_,egim=45,kalca=(.44,0,.58),kapa=-.2,sark=.4,agiz=.4)),(1.42,dict(sap_,egim=48,kalca=(.40,0,.55),kapa=-.1,sark=.7,agiz=.2)),(1.62,dict(er=(.16,-.24,.10),sr=(10,0,0),don=-14,egim=14,kalca=(.26,0,.86),eg=6,ac=.4,kapa=-.2,agiz=.2)),(2.35,{})], kalk)
    # ulti: göğe yükselir, ayı çağırır, sonunda bütün ağırlığıyla iner
    gok = dict(er=(.06,-.52,.52),sr=(96,-16,0),el=(.08,.52,.54),egim=-12,bas=(-24,0,0),kalca=(-.06,0,1.78),ar=(-.08,-.06,.90),al=(-.14,.06,.86),ac=1,kapa=-.15,cirp=1.2,agiz=.8)
    U1 = A([(.50,dict(kalca=(-.08,0,.84),egim=26,bas=(20,0,0),kapa=.85,er=(.14,-.24,.20),el=(.20,.20,.22),cirp=.3)),(.78,dict(kalca=(-.10,0,.74),egim=32,bas=(28,0,0),kapa=1.0,er=(.14,-.22,.18),el=(.20,.18,.20),cirp=.1)),(1.22,dict(gok,kalca=(-.06,0,1.74),egim=-18,cirp=.6,agiz=1)),(1.45,dict(gok,kalca=(-.06,0,1.84),agiz=1)),(1.9,gok)])
    yere = dict(er=(.42,-.12,-.10),sr=(-34,0,0),el=(.32,.18,-.06),kalca=(.14,0,.62),egim=46,bas=(20,0,0),don=10,kapa=-.6,agiz=.8)
    U3 = A([(.40,dict(gok,er=(-.10,-.20,.70),sr=(136,0,0),el=(-.02,.14,.70),kalca=(-.10,0,2.00),egim=-16,don=-16,agiz=1)),(.66,dict(gok,er=(-.14,-.20,.72),sr=(148,0,0),el=(-.04,.12,.72),kalca=(-.12,0,2.06),egim=-20,don=-20,agiz=1)),(.74,dict(gok,er=(.16,-.18,.56),sr=(100,0,0),el=(.16,.14,.52),kalca=(.02,0,1.54),egim=14,don=-4,kapa=-.8,agiz=1)),
            (.82,yere),(.92,dict(yere,kalca=(.16,0,.52),egim=52)),(1.12,dict(yere,kalca=(.14,0,.60),egim=47,kapa=-.4,sark=.5)),(1.5,dict(yere,kalca=(.12,0,.58),egim=46,sr=(-10,0,0),bas=(26,0,0),kapa=-.3,sark=.9,agiz=.3))], gok)
    # yere çöker, sarsılır, tırpana yaslanır: açık verdiği an (saniyeler orandır, oyun süreyi uzatır)
    cok = dict(er=(.34,-.22,.16),sr=(86,0,0),el=(.22,.16,-.10),egim=36,bas=(26,0,0),kalca=(-.06,0,.76),kapa=-.28,sark=1,cirp=.15,don=-8)
    Y_ = Akici(t, [(0,{}),(.20,dict(cok,egim=44,bas=(36,0,0),kalca=(-.06,0,.62),sark=1.2)),(.36,dict(cok,egim=34,kalca=(-.06,0,.79),sark=.9)),(.62,dict(cok,egim=37,kalca=(-.06,0,.75),bas=(28,0,0))),(.95,dict(cok,egim=33,kalca=(-.06,0,.785),bas=(22,0,0))),(1.28,dict(cok,egim=37,kalca=(-.06,0,.75),bas=(28,0,0))),(1.58,dict(cok,egim=36,kalca=(-.06,0,.75),sark=.8)),(2.0,{})], 10)
    class Zamanli:
        """kareleri eşit aralıklı değildir: hızlı anlarda sık, yavaş anlarda seyrek. f kare numarasıdır; zaman(f) saniye"""
        def __init__(s, h, son, *sik):
            T = [0.]
            while T[-1] < son-1e-6: x = T[-1]; T.append(x+(1/42 if any(a-.02 <= x < b for a, b in sik) else 1/13))
            s.h, s.T, s.n = h, np.array(T)*son/T[-1], len(T)
        def zaman(s, f): return float(np.interp(f, np.arange(s.n), s.T))
        def saniyede(s, x): return s.h(x*F)
        def __call__(s, f): return s.saniyede(s.zaman(f))
    Z = dict(bicme1=Zamanli(B1,2.55,(.90,1.22)), bicme2=Zamanli(B2,2.10,(.54,.88)), bicme3=Zamanli(B3,2.90,(.70,1.30)), kanat=Zamanli(K_,2.80,(1.20,1.44)), orak=Zamanli(O_,2.30,(.98,1.26)), suzul=Zamanli(S1,.88), dogus=Zamanli(S2,2.35,(.60,.92)), ulti=Zamanli(U1,1.9), ultic=Zamanli(U3,1.5,(.68,.94)))
    H = dict(idle=ucus(t), walk=ucus(dict(t, egim=14., bas=V(-6,0,0), kapa=-.2)), ultib=ucus(dict(t, **{k: V(*v) if isinstance(v, tuple) else float(v) for k, v in gok.items()}), .05), yerde=Y_, **Z)
    def tirpan(I):
        """tırpanın sapı ve ağzı: (sap altı, sap üstü, ağız yönü). Ağız her zaman savurma yönüne bakar; ron ile döner"""
        g = norm(np.cross(Rx(I.P["eg"])@V(0,1,0), I.wr)); r = math.radians(I.P["ron"]); return I.hR-I.wr*.62*O, I.hR+I.wr*.66*O, g*math.cos(r)+np.cross(I.wr,g)*math.sin(r)
    def agiz_(I, s): a, b, g = tirpan(I); return b+g*(.74*s)*O+I.wr*(.10*math.sin(s*2.0)-.40*s*s)*O
    def vuran(I): return [(I.hR-I.wr*.25*O, tirpan(I)[1], .10), (agiz_(I,0), agiz_(I,.5), .16), (agiz_(I,.5), agiz_(I,1), .13)]      # oyunun vuruş hesabı
    def goz_(G, m, d, e, r, acik, kirp=0.):
        """kanattaki canavar gözü: badem kapak, solgun ak, kan rengi iris, dikey yarık; kanadın iki yüzünde de görünür"""
        n = norm(np.cross(d,e)); ilk = len(G.f)
        def badem(k, a, b, mat, on):
            U = np.linspace(-1,1,11); P = [m+n*on+d*u*k*a+e*k*b*(1-u*u)**.8 for u in U]+[m+n*on+d*u*k*a-e*k*b*.85*(1-u*u)**.8 for u in U[::-1]]; G.ekle(P, [tuple(range(len(P)))], mat, False)
        def daire(a, b, mat, on): G.ekle([m+n*on+d*math.cos(t)*a+e*math.sin(t)*b for t in np.linspace(0,2*math.pi,15)[:-1]], [tuple(range(14))], mat, False)
        for s in (-1,1):
            h0 = .62*acik; h = h0*(1-kirp); badem(r, 1.22, h0+.24, "kara", s*.05)
            if kirp: badem(r, 1.10, h0+.10, "mor", s*.058)                                                                                                     # göz kapağı
            if kirp > .95: G.boru([m+n*s*.075+d*u*r*1.05-e*r*.30*(1-u*u) for u in np.linspace(-1,1,9)], [.012]+[.034]*7+[.012], "kara", 5); G.boru([m+n*s*.072+d*u*r*.8+e*r*(.10+.22*(1-u*u)) for u in np.linspace(-1,1,7)], [.004]+[.012]*5+[.004], "kara", 4)
            else: badem(r, 1.0, h, "ay3", s*.065); badem(r, .86, h*.80, "ay1", s*.08)
            q = min(.40, h*.74); daire(r*.40, r*q, "kan3", s*.095); daire(r*.27, r*q*.72, "kan2", s*.105); daire(r*.075, r*q*.98, "kara", s*.118)
            for k in (-.62,-.2,.25,.66): G.boru([m+n*s*.06+d*r*k*1.0+e*r*(h+.16)*(1-k*k)**.8, m+n*s*.06+d*r*k*1.35+e*r*(h+.46)], [.020,.003], "kara", 4)       # kirpik dikenleri
        G.goz = getattr(G, "goz", [])+[(ilk, len(G.f))]      # göz yüzleri gövdeden ayrı çıkarılır ki her harekette kırpabilsin
    def yuz(G, I, an, f, o):
        """çatlak porselen yüz: çukur gözlerde ince kızıl yarıklar, alında dikey üçüncü göz, siyah gözyaşları, dikişli ağız"""
        b = I.b; acik = float(np.clip(I.P["agiz"],0,1))
        for y in (-1,1):
            L = [b(.089,y*.014,-.016), b(.088,y*.036,-.004), b(.074,y*.060,.016), b(.052,y*.076,.034)]; G.boru(L, [.008*o,.021*o,.019*o,.004*o], "kara", 7)          # çekik göz çukuru
            G.boru([b(.101,y*.022,-.011), b(.100,y*.040,.001), b(.086,y*.060,.017)], [.002*o,(.0055+.004*acik)*o,.002*o], "kan2", 5); G.boru([b(.107,y*.034,-.003), b(.106,y*.042,.003)], .0030*o, "w", 4)
            G.boru([b(.094,y*.010,.022), b(.092,y*.040,.030), b(.070,y*.074,.058)], [.004*o,.010*o,.003*o], "beyaz", 5)                                              # çatık kaş kemiği
            G.boru([b(.092,y*.034,-.020), b(.088,y*.040,-.060), b(.070,y*.040,-.100)], [.0055*o,.0036*o,.0012*o], "kara", 4); G.boru([b(.082,y*.052,-.012), b(.076,y*.056,-.045)], [.003*o,.001*o], "kara", 4)
            G.boru([b(.072,y*.052,.070), b(.066,y*.036,.092), b(.058,y*.050,.108)], [.0012*o,.0026*o,.0012*o], "kara", 4)                                             # çatlaklar
        for z0, z1, r, m in ((.040,.094,.0125,"kara"),(.048,.086,.0070,"kan2"),(.054,.080,.0026,"kara")): k = {.0125:.0,.0070:.010,.0026:.016}[r]; G.boru([b(.094-.10*(z-.04)+k,0,z) for z in np.linspace(z0,z1,5)], [.0015*o,r*.8*o,r*o,r*.8*o,.0015*o], m, 6)
        a = .006+.030*acik; G.kure(b(.076,0,-.094), V(.020,.040+.004*acik,a)*o, "kara", I.Rb, n=10, m=5)                                                             # ağız: saldırırken açılır
        for k in range(-3,4):
            y = k*.0115; x = .094-abs(y)*.42
            if acik < .25: G.boru([b(x,y,-.082), b(x,y,-.106)], .0016*o, "kara", 4)
            else: [G.boru([b(x,y,-.094+q*a*.95), b(x+.002,y,-.094+q*a*.25)], [.0042*o,.0006*o], "kemik", 4) for q in (-1,1)]
    def ciz(G, I, an, f, B):
        o = O; dongu = an in ("idle","walk","ultib"); sn = Z[an].zaman(f) if an in Z else f/10; fs = f if dongu else sn*7.5; kapa, ac = float(I.P["kapa"]), float(np.clip(I.P["ac"],0,1)); cir = .5+(.5*math.sin(fs/8*4*math.pi))*float(I.P["cirp"])
        # kanatlar: üst ve alt çift, göz desenli
        for yan in (-1,1):
            for alt in (0,1):
                L = (1.02,.72)[alt]*o; a0 = math.radians((38,-26)[alt]-(34,12)[alt]*float(I.P["sark"])-(14*max(0,kapa) if not alt else 0)+(16+8*ac if not alt else -10+6*ac)*cir+10*ac*(1-alt)); kok = I.g(-.10,.05*yan,(-.02,-.16)[alt]); kv = .50-.28*cir-.30*ac; X = norm(SAG*yan*math.cos(kv)+V(-.1,.75,0)*math.sin(max(0,kv))*.8); yonler = [(Rz(-yan*(72*kapa if kapa < 0 else (48+(104,84)[alt]*i/8)*kapa))@X)*math.cos(a0)+V(0,0,1)*math.sin(a0) for i in range(9)]; yol = [np.zeros(3)]; [yol.append(yol[-1]+(yonler[i]+yonler[i+1])/16) for i in range(8)]; d = yonler[0];      # sarılırken kanat uca doğru kıvrılır
                e = X*-math.sin(a0)+V(0,0,1)*math.cos(a0); g = []
                for i in range(9):
                    s = i/8; w = (.10+.62*math.sin(min(1,s*1.02)*2.3)**1.2*(1-.22*alt))*.62*o; don = .10*math.sin(s*9); orta = kok+yol[i]*L*(1-.06*alt)+e*(.14*s*s*o*(1 if not alt else -.6)); g.append([orta+e*w*q*(1 if q > 0 else 1.0+.14*math.sin(s*19))-V(0,.10*abs(q),0)*yan*0 for q in np.linspace(-1,.62,9)])
                G.levha(g, "kanat"); g = np.array(g); ic_ = g[1:-1,1:-1]+KAMERA*.03; G.levha(ic_[::,1:6], "ipek")
                for j in (1,3,5,7): G.boru([g[i][j]*(1-i/8*.0)+KAMERA*.04 for i in range(0,9,2)], [.035,.032,.026,.02,.012], "kanat", 5)
                G.boru([p+KAMERA*.02 for p in g[:,-1]], [.07,.07,.065,.06,.055,.05,.04,.03,.01], "mor", 6)
                m = g[6][4] if not alt else g[5][4]; goz_(G, m, yonler[6-alt], e, (.40,.29)[alt]*(1+.15*ac), min(1., .42+.20*cir+.34*ac+.3*float(I.P["agiz"])), getattr(G, "kirp", (0,0))[alt])
        if hasattr(G, "kirp"): return                        # yalnız gözler isteniyor
        # dökümlü elbise: havada süzülen uzun etek; hareketin gerisinden gelir
        n, R, g = 24, 11, []; geri = [np.zeros(3)]*R if dongu or an not in H else [(sk(Z[an].saniyede(max(0,sn-.30*i/(R-1))) if an in Z else H[an](max(0,f-3.0*i/(R-1)))).K-I.K)*.92 for i in range(R)]
        for i in range(R):
            s = i/(R-1); sr = []
            for j in range(n+1):
                a = 2*math.pi*j/n; r = lerp(.095,.34,s**1.5)*(1+.10*s*math.sin(a*6+fs*.4)); p = I.K+I.Rk@V(math.cos(a)*r*.95,math.sin(a)*r*1.08,.04)*o+V(0,0,-1.02*s*o*(1-.12*rastgele(j % n,4)*(i == R-1))); p = p+geri[i]+V(-.20*s**1.6+.05*s*math.sin(fs/8*2*math.pi-s*3), .03*s*math.sin(fs/8*2*math.pi+a),0)*o
                if an == "walk": p[0] -= .22*s**1.5*o
                p[2] = max(p[2],.05); sr.append(p)
            g.append(sr)
        G.levha(g, "ipek", tirtik=lambda i, j: i > 7 and rastgele(j,9) < (i-7)*.22); ust = [[p+(p-(I.K+V(0,0,p[2]-I.K[2])))*.10 for p in s[2:11]] for s in g[:8]]; G.levha(ust, "mor", tirtik=lambda i, j: i > 5 and j % 2)
        govde(G, I, "ipek", .76, .80, "mor"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a*o, b*o) for q, a, b in ((.15,.075,.095),(.35,.072,.09),(.62,.105,.125),(.80,.105,.135),(.9,.07,.11))], "mor", 12); G.kure(I.g(.10,0,-.12), .035*o, "buz", n=6, m=4, smooth=False)
        kollar(G, I, "ipek", "ipek", "beyaz", .74)
        for h_, d_ in ((I.hR,I.dR),(I.hL,I.dL)):
            u = norm(h_-d_)
            for k in (-1,0,1): G.boru([h_, h_+u*.05*o+V(0,.02*k*o,0), h_+u*.11*o+V(0,.03*k*o,-.02*o)], [.018*o,.013*o,.003*o], "beyaz", 5)
            G.levha([[h_*(1-q)+d_*q+V(-.02*i,0,-.07*i*(.6+.4*math.sin(q*3+f*.5)))*o for q in (0.1,.5,1.0)] for i in range(5)], "kanat", tirtik=lambda i, j: i == 3 and j)
        G.kure(I.g(0,0,.02), V(.16,.185,.085)*o, "beyaz", I.Rg)                                       # tüylü yaka
        for k in range(13): a = 2*math.pi*k/13; G.boru([I.g(.12*math.cos(a),.15*math.sin(a),.03), I.g(.19*math.cos(a),.22*math.sin(a),-.01+.05*(k % 2)), I.g(.23*math.cos(a),.25*math.sin(a),-.07)], [.05*o,.035*o,.004*o], "beyaz", 5)
        G.kure(I.B, V(.098,.088,.128)*o, "beyaz", I.Rb); G.kure(I.b(.035,0,-.085), V(.05,.048,.05)*o, "beyaz", I.Rb); G.kure(I.b(-.04,0,.045), V(.115,.112,.12)*o, "ipek", I.Rb)
        yuz(G, I, an, f, o)
        for k in range(5): y = (k-2)*.05; G.boru([I.b(.03,y,.12), I.b(.0,y*1.5,.22+.07*(2-abs(k-2))), I.b(-.02,y*1.8,.28+.11*(2-abs(k-2)))], [.022*o,.013*o,.002*o], "beyaz", 5)
        for y in (-1,1):                                             # tüy duyargalar
            P = [I.b(.05+.05*s-.10*s*s, y*(.05+.30*s), .12+.40*s-.16*s*s+.02*math.sin(f/8*6.28+s*2)) for s in np.linspace(0,1,8)]; G.boru(P, [.016*o*(1-i/9) for i in range(8)], "krem", 5)
            for i in range(1,8): [G.boru([P[i], P[i]+V(.02*z,0,.085*z*(1-i/9))*o], [.010*o,.003*o], "krem", 4) for z in (-1,1)]
        # tırpan
        a, b, g = tirpan(I); G.boru([a, lerp(a,b,.5), b], .020*o, "siyah", 6); yz = norm(np.cross(I.wr, g))
        for m, e, kk in (("celik",.085,0),("ay1",.026,.05),("ay1",.026,-.05)):
            P, F = [], []
            for i in range(11): s = i/10; w = e*o*(1-s)**.6+.004; c = b+g*(.74*s)*o+I.wr*(.10*math.sin(s*2.0)-.40*s*s)*o+yz*kk; y = norm(I.wr+g*.9*s); P += [c+y*w*(.6 if kk == 0 else -2.2*(1-s)), c-y*w*(1 if kk == 0 else 3.2*(1-s)), c+yz*(.04 if kk >= 0 else -.06)]
            for i in range(10): F += [(3*i,3*i+3,3*i+5,3*i+2),(3*i+2,3*i+5,3*i+4,3*i+1)]
            G.ekle(P, F, m, False)
        G.kure(b, .045*o, "altin"); G.levha(B["tul"], "ipek", tirtik=lambda i, j: i > 8 and rastgele(i,j) < .4)
        for k in range(9): q = (rastgele(k)+fs/8) % 1; G.nokta(V((rastgele(k,2)-.5)*5,.2,3.6-2.9*q+rastgele(k,3)*.8), 2.6*math.sin(math.pi*q)+.6, AY[k % 2], -.5 if k % 2 else .7)
    def guve(G, c, r, f, yon=1):
        k = .35+.65*abs(math.sin(f*1.9));
        for y, m in ((-1,"ay2"),(1,"ay1")): G.ekle([c+KAMERA*.5, c+KAMERA*.5+V(y*r*k,0,r*.9), c+KAMERA*.5+V(y*r*k*1.15,0,r*.1), c+KAMERA*.5+V(y*r*.5*k,0,-r*.6)], [(0,1,2,3)], m, False)
        G.cizgi(c+V(0,0,-r*.4), c+V(0,0,r*.5), r*.3, "w", .55)
    def fx(G, an, f, H):                                      # izler, dalgalar ve ay oyunda çizilir (oyun.js): vuruşun gerçek yerini gösterir
        I = sk(H(f)); s = Z[an].zaman(f) if an in Z else f/F
        if an == "orak" and s < 1.08: p = I.hL+V(.12,0,.10); q = np.clip(s/.95,0,1); G.kuresel(p, .10+.26*q, AY, .4); G.yildiz(p, .3+.55*q, "ay1", .5, 4, .1, f*.3)
        if an in ("ulti","ultib"):
            for h in (I.hR, I.hL): G.kuresel(h+V(0,0,.1), .16+.05*math.sin(f*1.3), AY, .3)
    boss("kralice", ad="Solgun Kraliçe", acik="Ay ışığında yaşayan güve hükümdarı. Havadadır, tırpanı uzundur.", skill="Güve Sürüsü", ulti="Ölü Ay", renk="#c9b2ff", arena="aybahcesi", vucut=True, kirp=True, sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0,4], walk=[2], bicme1=[12,16], kanat=[16,20], ulti=[26]), zincir=("bicme2","bicme3"), dongu=("ultib",), silah=dict(hep=vuran),
        kare=dict(ultib=8, yerde=21, **{k: z.n for k, z in Z.items()}), hiz=dict(ultib=7, yerde=10, **{k: (z.n-1)/z.T[-1] for k, z in Z.items()}), zaman={k: z.T for k, z in Z.items()},        kumas=dict(tul=lambda H, r: Kumas(lambda f: [sk(H(f)).b(-.10,.085*q,.06) for q in np.linspace(-1,1,6)], 12, 1.9, V(-9 if r else -4,0,2), .10, govde_carp(sk,H,.15), yercekim=10)))
kralice()

# ================= BOYNUZLU ATA =================
def boynuzlu():
    O = 2.35
    t = T(kalca=(-.22,0,.80), egim=38, yaw=-32, er=(.62,-.42,-.36), sr=(-30,0,0), el=(.52,.42,-.28), sl=(-30,0,0), ar=(.04,-.18,0), al=(-.42,.18,0), bas=(2,0,0))
    sk = lambda P: Iskelet(P, O, omuz=.345, kalcaE=.13, kol=(.48,.50), bacak=(.46,.46), govde=.60, dirsek=V(-.8,0,-.4))
    A = Hareket(t, [(0,{}),(3.4,dict(er=(-.05,-.46,.90),don=-38,egim=8,kalca=(-.3,0,.86),bas=(-10,0,0))),(5,dict(er=(-.10,-.46,.95),don=-44,egim=4,kalca=(-.32,0,.86),bas=(-12,0,0))),(6.4,dict(er=(.80,-.10,-.20),don=30,egim=48,kalca=(.02,0,.70),ar=(.30,-.18,0),el=(.0,.46,.5)),"i"),(7.8,dict(er=(.50,.10,-.45),don=34,egim=48,kalca=(.04,0,.70),ar=(.30,-.18,0),el=(-.05,.46,.85)),"o"),(9,dict(er=(.1,-.40,-.2),don=-30,egim=46,kalca=(.08,0,.72),ar=(.30,-.18,0),el=(.84,.06,-.05)),"i"),(10.4,dict(er=(.1,-.40,-.2),don=-32,egim=46,kalca=(.08,0,.72),ar=(.30,-.18,0),el=(.55,-.08,-.40)),"o"),(13.6,{})])
    S = Hareket(t, [(0,{}),(4,dict(er=(.22,-.36,.86),el=(.22,.36,.86),egim=2,kalca=(-.24,0,.92),bas=(-14,0,0))),(5.6,dict(er=(.2,-.36,.92),el=(.2,.36,.92),egim=-2,kalca=(-.25,0,.94),bas=(-16,0,0))),(7,dict(er=(.60,-.26,-.60),el=(.60,.26,-.60),egim=58,kalca=(-.08,0,.66),bas=(-18,0,0)),"i"),(12,dict(er=(.60,-.26,-.60),el=(.60,.26,-.60),egim=57,kalca=(-.08,0,.66),bas=(-20,0,0))),(15.6,{})])
    U = Hareket(t, [(0,{}),(3.4,dict(egim=56,kalca=(-.24,0,.66),er=(.46,-.40,-.5),el=(.4,.4,-.5),bas=(22,0,0))),(6,dict(egim=-6,kalca=(-.2,0,.96),yaw=-60,er=(-.62,-.50,.62),el=(.80,.30,.66),bas=(-28,0,0)),"o"),(15.4,dict(egim=-9,kalca=(-.2,0,.97),yaw=-60,er=(-.64,-.50,.68),el=(.82,.30,.72),bas=(-32,0,0))),(19.6,{})])
    H = dict(idle=bosta(t,.018,.02), walk=yuru(t, .30, 40, .14, kolR=(.58,-.42,-.28), kolL=(.50,.42,-.24)), attack=A, skill=S, ulti=U)
    def pence(G, I, h, d, yan):
        u = norm(h-d); u = norm(u+V(.35,0,-.1)); yy = norm(np.cross(u,V(0,0,1)));
        for k in range(4): s = (k-1.5)*.045*O; a = h+yy*s; b = a+u*.15*O+yy*s*.8; G.boru([a, b], [.030*O,.026*O], "kabuk", 5); G.boru([b, b+(u*.75+V(0,0,-.5))*.12*O, b+(u*.7+V(0,0,-1))*.21*O], [.026*O,.020*O,.002*O], "kemik", 5)
    def boynuz(G, I, parla, f):
        for y in (-1,1):
            P = [I.b(*p) for p in ((-.04,.08*y,.13),(-.16,.28*y,.26),(-.20,.52*y,.44),(-.08,.70*y,.68),(.10,.74*y,.92))]; G.boru(P, [.052*O,.044*O,.036*O,.024*O,.004*O], "kemik", 7)
            for i, (kx, ky, kz, L) in enumerate(((.24,.04,.18,1),(.28,.10,.24,1),(-.20,.16,.24,1),(.22,.16,.20,1))):
                k = P[min(3,1+i % 3)] if i < 3 else P[3]; b = k+I.Rb@V(kx,ky*y,kz)*O; m = lerp(k,b,.55)+I.Rb@V(0,0,-.03)*O; G.boru([k, m, b], [.030*O,.021*O,.003*O], "kemik", 5)
                if parla: G.disk(b, .07+.03*math.sin(f+i), "yes2", .1, 7); G.disk(b, .035, "yes1", .15, 6)
            for i in (1,2): G.levha([[P[i]+V(.03*j,0,-.10*k)*O*(1+.2*math.sin(f/8*6.28+k)) for j in (-1,0,1)] for k in range(4)], "yosun", tirtik=lambda a, b: a == 2 and b)
    def ciz(G, I, an, f, B):
        o = O; bacaklar(G, I, "kabuk", "kabuk", 1.15); etek(G, I, "komur", .86, (.17,.20), (.36,.36), n=28, satir=9, yirt=.42, tohum=7, sal=V(-.16,0,0), dalga=.05); etek(G, I, "siyah", .50, (.185,.215), (.30,.32), n=24, satir=6, yirt=.75, tohum=2, sal=V(-.08,0,0)); govde(G, I, "komur", 1.35, 1.3)
        for k in range(5): z = -.10-.075*k; G.boru([I.g(-.05,-.17+.012*k,z+.03), I.g(.150-.012*k,-.11,z-.01), I.g(.185-.016*k,0,z-.03), I.g(.150-.012*k,.11,z-.01), I.g(-.05,.17-.012*k,z+.03)], [.012*o,.018*o,.018*o,.018*o,.012*o], "kemik", 5)   # kaburga
        G.disk(I.g(.17,0,-.22), .20+.03*math.sin(f/8*6.28), "yes3", .1, 9); G.disk(I.g(.18,0,-.22), .11, "yes1", .15, 7)
        for a, d, h in ((I.oR,I.dR,I.hR),(I.oL,I.dL,I.hL)):
            G.uzuv(a, d, .105*o, .052*o, "komur", 1.2); G.uzuv(d, h, .060*o, .050*o, "kabuk", 1.55); G.kure(h, .068*o, "kabuk")
            for s in (.25,.6): p = lerp(d,h,s); G.boru([p, p+V(-.16,0,.08)*o], [.03*o,.002*o], "kemik", 5)
            pence(G, I, h, d, 1)
        # sırtta yosun yelesi
        G.kure(I.g(-.06,0,-.02), V(.23,.37,.19)*o, "siyah", I.Rg);
        for k in range(44):
            a = (k % 11)/10*math.pi-math.pi/2; s = k//11; c = I.g(.02-.10*s*math.cos(a), math.sin(a)*(.36-.04*s), .13-.12*s+.05*math.cos(a)); u = .8+.5*rastgele(k); G.boru([c, c+V(-.10,0,.03)*o*u, c+V(-.22-.02*math.sin(f/8*6.28+k),0,-.06-.07*s)*o*u], [.062*o,.042*o,.002*o], "yosun" if k % 5 == 0 else "siyah" if k % 2 else "komur", 5)
        G.levha(B["pelerin"], "siyah", tirtik=lambda i, j: i > 7 and rastgele(j,i//2) < (i-7)*.2)
        for k in range(5): c = I.g(-.10-.03*k,-.20+.1*k,.09); G.boru([c,c+V(0,0,.05)*o], .012*o, "krem", 5); G.kure(c+V(0,0,.05)*o, V(.035,.035,.022)*o, "camgobegi" if k % 2 else "turuncu", alt=-.1)
        # geyik kafatası
        R = I.Rb@Ry(22); c = I.b(.02,0,.02); o = O*1.32; q = lambda x,y,z: c+R@V(x,y,z)*o
        G.kure(q(-.02,0,.02), V(.125,.105,.105)*o, "kemik", R); G.loft([(q(x,0,z), R[:,1], R[:,2], w*o, h*o) for x, z, w, h in ((.03,.0,.090,.080),(.12,-.02,.066,.062),(.22,-.035,.048,.044),(.31,-.04,.044,.034),(.335,-.045,.02,.016))], "kemik", 10)
        G.loft([(q(x,0,z), R[:,1], R[:,2], w*o, h*o) for x, z, w, h in ((.0,-.085-.03*(an == "ulti"),.06,.028),(.14,-.10-.06*(an == "ulti"),.044,.022),(.27,-.095-.08*(an == "ulti"),.028,.014))], "kemik", 8)
        for y in (-1,1): G.kure(q(.055,.072*y,.018), V(.036,.026,.036)*o, "siyah", R); G.disk(q(.07,.086*y,.018), .062, "yes2", .12, 7); G.disk(q(.072,.088*y,.018), .03, "yes1", .16, 6); G.kure(q(.30,.030*y,-.025), V(.018,.012,.01)*o, "siyah", R)
        boynuz(G, I, an == "ulti" and 4 < f < 18 or an == "skill" and 3 < f < 13, f)
        for k in range(10): z = (rastgele(k)+f/8) % 1; G.nokta(V((rastgele(k,2)-.5)*5.5+.3*math.sin(z*6+k),.2,.3+3.6*rastgele(k,3)+.5*z), 3*math.sin(math.pi*z)+.5, YES[k % 2], -.6 if k % 2 else .7)
    def kok(G, x, y, t, boy, egim=.2, tohum=0):
        """yerden fışkıran dikenli kök"""
        if t <= 0 or t >= 1: return
        h = min(1,t*5)**.6*min(1,(1-t)*4); P = [V(x+egim*boy*s*s+.10*math.sin(s*5+tohum), y, -.1+boy*s*h) for s in np.linspace(0,1,8)]; G.boru(P, [.24*(1-i/8)**.8+.01 for i in range(8)], "kabuk", 7)
        for i in range(1,7): s = 1 if i % 2 else -1; G.boru([P[i], P[i]+V(.17*s,-.04,.10)*(1-i/9)], [.045*(1-i/9),.004], "kemik", 4)
        G.cizgi(P[1]+V(0,-.1,0), P[6]+V(0,-.1,0), .05, "yes2", .15)
    def pence_iz(G, sk, H, f, f0, f1, el):
        for k in (-1,0,1):
            son, bas = min(f,f1), max(f0,f-2.4)
            if f0 < f <= f1+1.4 and son-bas > .2:
                D = []; C = []
                for q in np.linspace(son,bas,14): I = sk(H(q)); h, d = (I.hR,I.dR) if el == "R" else (I.hL,I.dL); u = norm(h-d); D.append(h+u*(.42+.26*k)); C.append(h+u*(.24+.26*k))
                G.seritci(D, C, YES, .4)
    def fx(G, an, f, H):
        if an == "attack":
            pence_iz(G, sk, H, f, 4.9, 7.6, "R"); pence_iz(G, sk, H, f, 7.7, 10.2, "L"); carpma(G, V(2.3,0,1.2), prog(f,6.3,9.6), .8, YES, 1, 16); carpma(G, V(2.5,0,1.4), prog(f,8.9,12.6), .95, YES, 2, 18); toz(G, 1.8, prog(f,6.4,11), 8, .9)
        if an == "skill":
            carpma(G, V(1.4,0,.15), prog(f,6.9,10.5), .9, YES, 3, 20); yerdalga(G, 1.4, prog(f,6.9,11), 1.5, YES); toz(G, 1.4, prog(f,6.9,12), 10, 1.4); catlak(G, 1.4, 4.1, prog(f,6.9,14), YES, 4)
            for k, (x, y, b, e) in enumerate(((1.9,-.1,1.5,.15),(2.35,.15,2.1,.05),(2.8,-.1,2.6,-.05),(3.25,.15,2.2,.10),(3.65,-.1,1.6,.2),(2.6,-.35,1.1,-.3),(3.1,-.35,1.2,.3))): kok(G, x, y, prog(f,7.2+k*.42,14.6+k*.15), b, e, k)
        if an == "ulti":
            if f < 5:
                for k in range(24): q = (rastgele(k)+f*.2) % 1; a = k*2.4; G.nokta(V(math.cos(a)*3.2*(1-q),math.sin(a)*.7,.2+2.4*q), 4*(1-q)+1.2, YES[k % 3])
            b = V(.1,0,3.9)
            for k in range(4):
                q = prog(f,5.6+k*1.5,10+k*1.5)
                if 0 <= q <= 1: r = 3.2*q+.4; G.halka(b, r, r+.14*(1-q)+.02, YES[min(2,int(q*3))], False, .8, n=44, on=-.6)
            for k, (x, y, bo, e) in enumerate(((1.7,.3,2.4,.2),(-2.0,.3,2.2,-.2),(2.5,-.1,3.2,.1),(-2.8,-.1,2.9,-.1),(3.3,.2,2.3,.12),(-3.5,.2,2.0,-.1),(2.1,-.4,1.5,.35),(2.95,-.4,1.7,-.2))):
                kok(G, x, y, prog(f,7+k*.7,17.5+k*.22), bo, e, k); yerdalga(G, x, prog(f,7+k*.7,10+k*.7), .6, YES, y)
            if f > 5: muhur(G, V(0,0,.03), 3.4*min(1,(f-5)/3)*min(1,(20-f)/2), f*.08, YES, kose=4)
    boss("boynuzlu", ad="Boynuzlu Ata", acik="Ormanın kafataslı bekçisi. Uzun pençeli, toprağı yönetir.", skill="Diken Kökler", ulti="Ormanın Çığlığı", renk="#8cf07a", arena="orman", sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0], walk=[2], attack=[4,6,9], skill=[7,11], ulti=[6,12]),
        kumas=dict(pelerin=lambda H, r: Kumas(lambda f: [sk(H(f)).g(-.14-.05*(1-q*q), .27*q, -.06) for q in np.linspace(-1,1,10)], 13, 2.3, V(-5 if r else -2,0,0), .10, govde_carp(sk,H,.20), yercekim=13)))
boynuzlu()
