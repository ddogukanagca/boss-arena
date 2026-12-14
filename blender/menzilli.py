"""Menzilli rollerin tam hâli (9. aşama). Her rol: yeni görünüş, 3'lü düz vuruş, yükleme karesi, E, Q ve kendi kaçışı.
Uçan şeyleri (ok, zıpkın, ejder) oyun çizer; burada yalnız gövde, silah ve atış anının parıltısı vardır."""
from roller import *
from uc_rol import kombo
import roller as R_

# ================= NİŞANCI: rüzgâr avcısı. Kemik maskeli, tüylü omuz, boyundan uzun kıvrık yay =================
def nisanci():
    t = T(el=(.36,.14,.10), sl=(74,4,0), er=(.04,-.30,.00), sr=(-60,0,0), ar=(.20,-.15,0), al=(-.20,.15,0), egim=6, yaw=-38, kalca=(0,0,.88), bas=(-4,0,0))
    sk = lambda P: Iskelet(P, 1.0, omuz=.185)
    ger = dict(el=(.50,.04,.40), sl=(90,0,0), er=(.24,-.10,.42), yaw=-58, kalca=(-.02,0,.84), ar=(.30,-.15,0), al=(-.32,.15,0), egim=4)
    cek = dict(ger, er=(-.22,-.16,.43), don=-14, kalca=(-.05,0,.83)); bir = dict(ger, er=(-.40,-.28,.40), don=-24, kalca=(-.09,0,.83), el=(.55,.04,.40))
    sadak = dict(er=(-.10,-.30,-.06), sr=(-100,0,0), don=-4)                                              # el sağ kalçadaki sadağa gider
    c2 = dict(cek, kalca=(.04,0,.74), egim=12, ar=(.42,-.15,0), al=(-.40,.15,0), el=(.53,.02,.36), sl=(84,0,0), er=(-.20,-.16,.39)); b2 = dict(c2, er=(-.38,-.28,.36), don=-24, kalca=(.0,0,.74), el=(.57,.02,.36))
    c3 = dict(cek, kalca=(-.14,0,.70), egim=-6, ar=(.36,-.17,0), al=(-.56,.17,0), el=(.50,.06,.46), sl=(52,14,0), er=(-.24,-.14,.46), don=-18, bas=(-8,0,0)); b3 = dict(c3, er=(-.46,-.34,.40), don=-34, kalca=(-.24,0,.69), el=(.55,.06,.46))   # yay yatık: üç ok yelpaze
    A1, A2, A3 = kombo(t,
        ([(1.7,ger),(3.6,cek),(4.6,cek),(5.0,bir,"o"),(6.6,bir),(9.6,{})], 6.8),
        ([(1.3,dict(ger,**sadak)),(3.3,c2),(4.2,c2),(4.6,b2,"o"),(6.2,b2),(9.6,{})], 6.4),
        ([(1.6,dict(ger,**sadak,kalca=(-.06,0,.76))),(4.6,c3),(5.8,c3),(6.3,b3,"o"),(8.6,b3),(12.6,{})], 12))
    # E: alçalır, zıpkını yayar; "cekil": halatın ucuna uçarken gövde yataydır
    zc = dict(cek, kalca=(-.04,0,.64), egim=14, ar=(.44,-.16,0), al=(-.48,.16,0), el=(.54,.02,.34), er=(-.22,-.16,.37)); zb = dict(zc, er=(-.40,-.26,.30), don=-24, kalca=(-.12,0,.63))
    S = Hareket(t, [(0,{}),(1.8,dict(ger,**sadak,kalca=(-.02,0,.72))),(4.4,zc),(5.6,zc),(6.0,zb,"o"),(8.4,zb),(12.6,{})])
    uc = dict(kalca=(.05,0,.80), egim=64, don=0, yaw=-8, bas=(-44,0,0), el=(.56,.10,.46), sl=(20,10,0), er=(-.30,-.26,.28), sr=(180,0,0), ar=(-.46,-.13,.62), al=(-.62,.13,.50), tr=60, tl=70)
    Ck = Hareket(t, [(0,uc),(3,dict(uc,kalca=(.05,0,.84),er=(-.32,-.30,.34))),(5.6,uc)])
    # Q: geri yaslanır, yayı ışıktan bir ejder dolana kadar gerer, bırakınca geri kayar
    uc1 = dict(cek, kalca=(-.10,0,.72), egim=-8, ar=(.40,-.18,0), al=(-.54,.18,0), el=(.52,.04,.50), er=(-.26,-.18,.46), bas=(-10,0,0)); uc2 = dict(uc1, kalca=(-.14,0,.68), er=(-.34,-.20,.46), egim=-12, don=-20); ub = dict(uc1, kalca=(-.34,0,.66), er=(-.50,-.40,.36), don=-40, egim=10, al=(-.74,.18,0), ar=(.22,-.18,0))
    U = Hareket(t, [(0,{}),(2.2,dict(ger,**sadak,kalca=(0,0,.70),egim=16)),(5.0,uc1),(9.4,uc2,"l"),(10.2,ub,"i"),(13.4,ub),(17.6,{})])
    # boşluk: geriye sıçrar, yüzü ileride kalır
    k1 = dict(kalca=(-.06,0,1.02), egim=-16, don=-10, yaw=-50, bas=(-4,0,0), el=(.44,.08,.34), sl=(80,0,0), er=(.02,-.24,.30), ar=(.34,-.14,.42), al=(.10,.14,.30), tr=10, tl=30)
    Kc = Hareket(t, [(0,{}),(.9,dict(kalca=(0,0,.66),egim=22,ar=(.2,-.15,0),al=(-.2,.15,0))),(2.4,k1,"o"),(4.6,dict(k1,ar=(.28,-.14,.36),al=(-.16,.14,.26))),(6.0,dict(kalca=(-.02,0,.68),egim=16,ar=(.34,-.16,0),al=(-.38,.16,0))),(7.6,{})])
    H = dict(idle=bosta(t), run=kosu(t, 20, .46, kolL=(.20,.24,.06), sl=(30,6,0), kalk=.29), attack=A1, attack2=A2, attack3=A3, skill=S, cekil=Ck, ulti=U, kacis=Kc)
    cekme = dict(attack=(1.7,4.7), attack2=(1.9,4.3), attack3=(2.4,5.9), skill=(2.4,5.7), ulti=(3.0,9.8))

    def ok(G, a, d, boy=.66, uc="celik", tuy="camgobegi"):
        G.boru([a, a+d*boy], .019, "krem", 5); g = gen_eksen(d); G.bicak(a+d*boy, d, g, .17, .050, uc, .5, .8)
        for k in (-1,1): G.ekle([a, a+g*k*.048-d*.04, a+g*k*.048+d*.08, a+d*.13], [(0,1,2,3)], tuy, False)
    def tuyler(G, I):
        # sol omuzda üst üste binen doğan tüyleri
        for kat in range(3):
            for k in range(7-kat):
                a = (k-(6-kat)/2)*.36; y = V(-.16*math.sin(a)-.02, .055+.05*kat, .045-.05*kat); d = norm(V(-.55*math.sin(a)-.12, .42+.10*kat, -.80)); p = I.oL+I.Rg@y*I.o
                G.bicak(p, I.Rg@d, I.Rg@norm(V(math.cos(a),0,-.2*math.sin(a))), (.20+.045*kat)*I.o, .036*I.o, ("yesil","camgobegi","beyaz")[(k+kat) % 3 if kat else 0], .22, .55)
    def baslik_(G, I):
        X, Y, Z = I.Rb[:,0], I.Rb[:,1], I.Rb[:,2]; halka = [(.176,.040,.094,.128,.46),(.126,.046,.124,.154,.34),(.050,.046,.142,.166,.16),(-.032,.034,.143,.162,.0),(-.104,.006,.118,.136,-.25),(-.168,-.044,.074,.090,-.6),(-.232,-.122,.034,.040,-.95),(-.268,-.196,.006,.008,-1.2)]
        G.loft([(I.b(x,0,z), Y, norm(Z+X*e), w*I.o, h*I.o) for x, z, w, h, e in halka], "yesil", 14, kapak=False)
        x, z, w, h, e = halka[0]; on = [I.b(x,0,z)+(Y*math.cos(a)*w+norm(Z+X*e)*math.sin(a)*h)*I.o for a in np.linspace(math.radians(-60),math.radians(240),16)]; G.boru(on, .015*I.o, "altin", 6); G.kure(I.b(.03,0,.03), V(.120,.120,.146)*I.o, "kara", I.Rb)
        for y in (-1,1): G.bicak(I.b(.10,y*.120,.135), I.Rb@norm(V(-.80,y*.34,.50)), I.Rb@V(0,1,0), .25*I.o, .030*I.o, "camgobegi" if y > 0 else "beyaz", .25, .6)     # başlığın iki yanında birer tüy
    def maske(G, I):
        G.kure(I.b(.058,0,.0), V(.090,.092,.122)*I.o, "ten", I.Rb)
        G.loft([(I.b(x,0,z), I.Rb[:,0], I.Rb[:,1], a*I.o, b*I.o) for x, z, a, b in ((.060,.070,.096,.088),(.072,.030,.104,.094),(.086,-.012,.094,.082),(.108,-.050,.056,.046),(.138,-.092,.010,.010))], "kemik", 12)   # gagaya benzeyen kemik maske
        for y in (-1,1): G.boru([I.b(.164,y*.016,.022), I.b(.154,y*.046,.036), I.b(.132,y*.072,.058)], [.006,.014,.005], "cam2", 5)
        G.boru([I.b(.160,0,.072), I.b(.176,0,.030), I.b(.170,0,-.020)], [.006,.012,.005], "altin", 5)
    def ciz(G, I, an, f, B):
        o = I.o; bacaklar(G, I, "siyah", "deri", .98)
        for z, a in ((I.zR,I.aR),(I.zL,I.aL)):
            for q in (.24,.44,.64): G.boru([lerp(z,a,q), lerp(z,a,q+.07)], .064*o, "krem", 8)                                                              # bacak sargıları
            G.kure(z+V(.03,0,0)*o, V(.05,.056,.066)*o, "deri")
        etek(G, I, "yesil", .36, (.12,.15), (.21,.25), satir=4, dalga=.02, aciklik=lambda a, q: math.cos(a) > .30)
        govde(G, I, "siyah", .95, .95, "deri"); G.loft([(lerp(I.K,I.G,q), I.Rg[:,0], I.Rg[:,1], a, b) for q, a, b in ((.22,.098,.130),(.50,.118,.152),(.76,.126,.176),(.95,.108,.160))], "yesil", 12)
        for y in (-.045,.045): G.boru([I.g(.134,y,-.04), I.g(.128,y*.9,-.20)], [.016,.010], "altin", 5)
        for q in (.02,.10): G.loft([(lerp(I.K,I.G,q+d), I.Rk[:,0], I.Rk[:,1], .126*o, .158*o) for d in (0,.05)], "deri", 12)
        G.kure(I.k(.130,0,.04), V(.02,.038,.038)*o, "camgobegi", I.Rk); G.boru([I.g(.125,.14,.00), I.g(.135,-.01,-.17), I.k(.105,-.14,.08)], .022, "deri", 6)
        kollar(G, I, "siyah", "yesil", "deri", .94)
        G.boru([lerp(I.dL,I.hL,.18), lerp(I.dL,I.hL,.90)], [.066*o,.054*o], "kemik", 8); G.boru([lerp(I.dR,I.hR,.30), lerp(I.dR,I.hR,.86)], [.058*o,.050*o], "deri", 8)            # yay kolunda kemik kolluk
        q0, q1 = I.k(-.10,-.20,-.26), I.k(-.02,-.20,.12); G.boru([q0, lerp(q0,q1,.5), q1], [.044,.056,.062], "deri", 8); G.boru([lerp(q0,q1,.86), q1], .066, "altin", 8)         # sağ kalçada sadak
        for k in range(5): d = norm(q1-q0); p = q1+I.Rk@V(.028*math.cos(k*2.4),.028*math.sin(k*2.4),0); G.boru([p, p+d*.15], .010, "ahsap", 4); G.ekle([p+d*.07+V(-.03,0,0), p+d*.19+V(-.03,0,0), p+d*.19+V(.03,0,0), p+d*.07+V(.03,0,0)], [(0,1,2,3)], "camgobegi" if k % 2 else "beyaz", False)
        g = np.array(B["pelerin"]); G.levha(g, "yesil", tirtik=lambda i, j: i >= len(g)-2 and (j % 2 == 0)); G.levha(g[:,2:4]+V(-.014,0,.003), "camgobegi"); G.boru([I.g(-.10,-.19,.01), I.g(-.14,0,.03), I.g(-.10,.19,.01)], .024*o, "altin", 6)
        G.kure(I.g(.0,0,.030), V(.130,.150,.070)*o, "yesil", I.Rg); tuyler(G, I); maske(G, I); baslik_(G, I)
        # yay: uçları öne kıvrık, ortası kemik kabza; gerilince kollar geri yatar
        u = I.wl; ile = norm(np.cross(u, KAMERA))*-1; ile = ile if np.dot(ile, V(1,0,.01)) > 0 else -ile; b0, b1 = cekme.get(an, (99,99)); ger_ = np.clip(prog(f,b0,b0+2.0),0,1) if b0 <= f <= b1 else 0.
        Z = np.linspace(-1,1,19); boy = .74; P = [I.hL+u*boy*z*(1-.05*ger_)+ile*(.10*math.cos(z*1.57)-.20*abs(z)**2.0-ger_*.16*abs(z)**2+.13*max(0,abs(z)-.72)**1*3.2) for z in Z]
        G.boru(P, [.010+.024*math.cos(z*1.48) for z in Z], "ahsap", 6); G.boru(P[7:12], [.026,.034,.036,.034,.026], "kemik", 8); G.boru([P[8],P[8]+(P[9]-P[8])*.4], .042, "altin", 8); G.boru([P[10],P[10]+(P[11]-P[10])*.4], .042, "altin", 8)
        for a, b in ((P[2],P[3]),(P[15],P[16])): G.boru([a,b], .024, "altin", 6)
        for e, d in ((P[0],-u),(P[-1],u)): G.bicak(e, norm(d+ile*.5), V(0,1,0), .13, .022, "kemik", .6, .8)
        s = I.hR if ger_ > 0 else lerp(P[0],P[-1],.5)
        for e in (P[0],P[-1]): G.cizgi(e, s, .020, "cam1" if ger_ > .5 else "cam2", .02, False)
        if ger_ > 0:
            d = norm(I.hL-I.hR)
            if an == "attack2": ek = (-.035,.035)
            elif an == "attack3": ek = (-.07,0.,.07)
            else: ek = (0.,)
            for e in ek: ok(G, I.hR, norm(d+u*e*1.6), .74 if an in ("skill","ulti") else .66, "altin" if an == "skill" else "celik")
            if an == "ulti" and ger_ > .6:                                                                                                                # ejder ışığı okun çevresinde toplanır
                q = np.clip(prog(f,5,9.6),0,1); p = I.hR+d*.80
                for k in range(16): a = k*.7+f*.9; G.disk(lerp(I.hR,p+d*.4,k/16)+(KAM_UST*math.cos(a)+V(0,1,0)*math.sin(a))*(.10+.10*q), .05+.05*q, CAM[k % 3], .2, 8)
                G.yildiz(p+d*.2, .22+.34*q+.05*math.sin(f*3), "cam1", .4, 4, .16, f*.2)
    def fx(G, an, f, H):
        an_kare = dict(attack=(4.7,V(.85,0,1.28)), attack2=(4.3,V(.90,0,1.14)), attack3=(6.0,V(.75,0,1.20)), skill=(5.7,V(.85,0,1.02))).get(an)
        if an_kare:
            k, y = an_kare; q = prog(f,k,k+3.2)
            if 0 <= q <= 1:
                G.yildiz(y, .34*(1-q)+.04, "cam1", .4, 4, .15, .3); G.halka(y+V(.12+.5*q,0,0), .30*q+.03, .30*q+.08*(1-q)+.04, "cam2", False, 1, 0, 360, 20, .3)
                for j in range(-1,2) if an == "attack3" else (0,): G.cizgi(y, y+V(.9*q+.25,0,.16*j*(q+.3)), .08*(1-q), "cam2", .3)
        if an == "ulti":
            if 4 < f < 10: muhur(G, V(0,0,.03), .95*min(1,(f-4)/2), f*.22, CAM)
            if f < 9.6:
                for k in range(18): q = (rastgele(k)+f*.12) % 1; a = k*2.4; G.nokta(V(.4,0,1.3)+(SAG*math.cos(a)+KAM_UST*math.sin(a))*1.3*(1-q), 3*(1-q)+1, CAM[k % 3])
            q = prog(f,10.0,13.6)
            if 0 <= q <= 1:
                y = V(.9,0,1.25); carpma(G, y, q, .8, CAM, 3, 22)
                for k in range(3): e = min(1,q*1.2+.12*k); G.halka(y+V(.5*k*q+.2,0,0), .9*e*(.80+.18*q), .9*e, CAM[k], False, 1, 0, 360, 30, .25)
            toz(G, -.2, prog(f,10,15), 10, .9)
    rol("nisanci", ad="Nişancı", acik="Uzaktan ok yağdırır, zıpkınıyla yer değiştirir.", skill="Zıpkın Oku", ulti="Ejder Oku", renk="#58f0cc", sk=sk, H=H, ciz=ciz, fx=fx, kare=dict(attack=10, attack2=10, attack3=13, skill=13, cekil=6), fps=dict(attack=15, attack2=15, attack3=15, skill=15, cekil=12, ulti=14),
        kumas=dict(pelerin=lambda H, r: Kumas(pelerin_ust(sk,H,.17,-.13,-.02), 9, .92, V(-10 if r else -1.4,0,2 if r else .2), .11, govde_carp(sk,H,.17), tavan=-.02)))
nisanci()
