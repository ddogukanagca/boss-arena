"""Altı arena: 360 derece gezilebilir boss odası + koridor + kapı kanadı. Çıktı: ../veri/arena_<id>.js
Merkez (0,0); +X sunak/manzara yönü; kapı x=-17.5; koridor x=-30..-17.5."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import base64, json
import cekirdek
from cekirdek import *
import arenalar as A
from arenalar import Sahne, ton, kafatasi, mantar, cicek, cimen, dikili, dev_agac, mangal, alevcik
VERI = os.path.join(KLASOR, "..", "veri"); ISIKLAR = []; PARILTI = []; ENGEL = []
A.lamba = lambda p, renk, guc, r=.3, tip="POINT": ISIKLAR.append([*[round(float(x),2) for x in p], *hexrgb(renk), guc])
Geo.disk = lambda s, c, r, mat, on=0., n=14, bas=1.: PARILTI.append([*[float(x) for x in c], r, *mat[0]])
R0, KAPI, EN = 15.0, -17.5, 2.6
TAU = 2*math.pi
def E(h, e=0.): return (hexrgb(h), e)
def yerlestir(G, fn, p, aci=0., olcu=1.):
    """alt sahneyi döndürüp yerleştirir; ışık ve parıltıları da taşır"""
    g = Sahne(); a, b = len(ISIKLAR), len(PARILTI); fn(g); M = Rz(aci); p = np.asarray(p, float); n = len(G.v)
    if g.v: G.v.extend(((M@(np.array(g.v)*olcu).T).T+p).tolist())
    for f, m, sm in zip(g.f, g.m, g.sm): G.f.append([n+i for i in f]); G.m.append(m); G.sm.append(sm)
    for L, i0 in ((ISIKLAR,a),(PARILTI,b)):
        for q in L[i0:]: q[:3] = [float(x) for x in M@(np.array(q[:3])*olcu)+p]
def kutup(r, a, z=0.): return V(r*math.cos(a), r*math.sin(a), z)
def ise(a): return abs((a+math.pi) % TAU-math.pi)                    # 0: sunak yönü, pi: kapı yönü
def engel(p, r): ENGEL.append([round(float(p[0]),2), round(float(p[1]),2), r])
def daire_zemin(G, renk, en=1.1, boy=.8, oyna=.14, ara=.03, t=0, R=R0+3):
    r = 0; y = -R
    while y < R:
        x = -R-(en/2 if r % 2 else 0)
        while x < R:
            m = (x+en/2, y+boy/2)
            if math.hypot(*m) < R: h = renk(*m) if callable(renk) else renk; G.tas((m[0],m[1],-.1+.03*rastgele(x,y,t)), (en-ara,boy-ara,.2), h, oyna=oyna, t=t)
            x += en
        y += boy; r += 1
    G.loft([(V(0,0,-.16),V(1,0,0),V(0,1,0),R+.6,R+.6),(V(0,0,-.1),V(1,0,0),V(0,1,0),R+.6,R+.6)], E("0c0a12"), 48, False)
def halka_kutu(G, r, n, b, renk, z=0., oyna=.14, atla=lambda a: False, t=0, faz=0.):
    for k in range(n):
        a = TAU*(k+faz)/n
        if not atla(a): G.tas(kutup(r,a,z), b, renk, Rz(math.degrees(a)), oyna, t)
def koridor(G, duvar_renk, zemin_renk, boy=4.6, tas_boy=.6, isik="ffb060", tavan=False):
    y = -3.2
    while y < 3.2:
        x = -31.
        while x < -15.4: G.tas((x+.6,y+.4,-.1+.03*rastgele(x,y)), (1.17,.77,.2), zemin_renk, oyna=.14); x += 1.2
        y += .8
    if duvar_renk:
        for s in (-1,1): yerlestir(G, lambda g: g.duvar(0,13.2,0,0,boy,duvar_renk,1.3,tas_boy,.6,t=s), (-30.8,s*3.5,0), 0); yerlestir(G, lambda g: g.duvar(-3.8,3.8,0,0,boy,duvar_renk,1.3,tas_boy,.6,t=s+5), (-31,0,0), 90) if s > 0 else None
    for x in (-27.5,-21.5):
        for s in (-1,1): ISIKLAR.append([x,s*2.6,2.6,*hexrgb(isik),60])
# ---- kapı kanadı: yerel x 0 (menteşe) .. EN (orta), iki yüzü de süslü
def kanat(tip):
    g = Sahne(); H_ = 6.2; en = EN
    if tip == "ahsap":
        for i in range(5): x = en*(i+.5)/5; g.tas((x,0,H_/2-.35*(5-i)*.5+.4),(en/5-.03,.26,H_-.35*(5-i)+.6),"6a3a2a",oyna=.22,t=i)
        for s in (-1,1):
            for z in (.8,2.6,4.4): g.tas((en*.48,s*.17,z),(en*.92,.08,.28),"3a3c50",oyna=.04); [g.kure(V(en*(.12+.19*k),s*.22,z),.07,E("9a9cb4"),n=6,m=4) for k in range(5)]
            g.boru([V(en*.86+.24*math.cos(a),s*.25,1.7+.24*math.sin(a)) for a in np.linspace(0,TAU,13)],.05,E("c89a4a"),5); c = [V(en*.95,s*.16,5.4),V(en*.6,s*.16,4.6),V(en*.74,s*.16,3.6),V(en*.4,s*.16,3.0),V(en*.5,s*.16,2.)]
            for a, b in zip(c,c[1:]): n = V(.045,0,.02); g.parla([a-n,a+n,b+n,b-n],E("ff7a24",1.6))
    elif tip == "guve":
        for k in range(9): x = en*(k+.4)/9; h = 5.+1.4*math.sin(x/en*1.57); g.boru([V(x,0,.05),V(x,0,h)],.06,E("34386a"),5); g.boru([V(x,0,h),V(x,0,h+.5)],[.11,.01],E("34386a"),5)
        for z in (.35,1.3,4.8): g.boru([V(0,0,z),V(en,0,z)],.08,E("34386a"),5)
        W = [V(en*x,0,z) for x, z in ((1.,1.9),(.62,1.4),(.22,1.9),(.40,2.7),(.06,3.4),(.02,4.7),(.45,5.0),(.80,4.2),(1.,3.2))]
        for s in (-1,1):
            g.ekle([q+V(0,s*.10,0) for q in W],[tuple(range(9))],E("4a4694"),False); g.boru([q+V(0,s*.13,0) for q in W],.07,E("c8b8ff",.8),5)
            for c, r in ((V(en*.42,s*.16,4.0),.45),(V(en*.60,s*.16,2.2),.28)): g.boru([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,TAU,15)],.06,E("c8b8ff",1.),5); g.parla([c+V(math.cos(a)*r*.5,0,math.sin(a)*r*.5) for a in np.linspace(0,6,9)],E("e0d6ff",1.2))
    elif tip == "kok":
        for k in range(10): x = en*(k+.5)/10; g.boru([V(min(en,max(0,x+.32*math.sin(z*1.15+k*1.9))),.14*math.cos(z*1.5+k),z) for z in np.linspace(0,6.4,14)],[.19+.06*rastgele(k)]*14,(ton("5e4a36",.75+.5*rastgele(k,2)),0.),6,smooth=False)
        for k in range(20): x, z, s = en*rastgele(k,3), .5+5.2*rastgele(k,4), -1 if k % 2 else 1; g.boru([V(x,s*.15,z),V(x+.1,s*.55,z+.14)],[.08,.004],E("b8ac88"),4)
        for s in (-1,1): yerlestir(g, lambda q: rune(q,1.5), (en*.62,s*.34,3.2), 0 if s < 0 else 180)
    elif tip == "cark":
        g.tas((en/2,0,3.1),(en,.3,6.2),"2c3850",oyna=.05)
        for s in (-1,1):
            for x, z, b in ((en/2,.25,(en,.1,.35)),(en/2,5.95,(en,.1,.35)),(.18,3.1,(.3,.1,6.)),(en-.1,3.1,(.18,.1,6.))): g.tas((x,s*.18,z),b,"b0823c",oyna=.1)
            for x, z, r, n in ((en*.98,3.2,1.5,16),(en*.4,1.3,.7,10),(en*.38,5.0,.62,9)): yerlestir(g, lambda q: cark(q,r,n,"c8964a",yarim=x > en*.9), (x,s*.26,z))
            g.parla([V(en*.98-.5*math.sin(a)*(1 if True else 0),s*.42,3.2+.5*math.cos(a)) for a in np.linspace(0,math.pi,9)],E("6fe0ff",1.3))
    elif tip == "tas":
        for z in range(7): [g.tas((en*(i+.5)/2,0,.45+.9*z),(en/2-.04,.4,.86),"4c6e78",oyna=.16,t=z) for i in range(2)]
        for s in (-1,1):
            g.boru([V(en*(.5+.28*math.sin(z*1.5)),s*.27,z) for z in np.linspace(.5,5.6,16)],[.16-.006*i for i in range(16)],E("3f8c8c"),7); g.kure(V(en*.56,s*.3,5.7),V(.24,.14,.2),E("3f8c8c"),n=7,m=5)
            for k in range(5): yerlestir(g, lambda q: rune(q,.55,"58f0dc"), (en*(.2 if k % 2 else .84),s*.24,1.+k), 0 if s < 0 else 180)
            g.parla([V(en*.99-.34*math.sin(a),s*.3,3.1+.6*math.cos(a)) for a in np.linspace(0,math.pi,7)],E("ff6a86",1.4))
    elif tip == "vitray":
        for k in range(26): x, z = en*(.5*((k*7) % 4)+.35)/2, .45+.24*k*.98; g.tas((x,0,z),(.6+.2*rastgele(k),.1,.42),"1c1428",Ry(30*(rastgele(k)-.5)))
        C = ("ff5a6e","ffb84a","a45cff","ff7ab8","5a7aff")
        for i in range(4):
            for j in range(9):
                P = [V(en*(i+a)/4+.12*math.sin(j*2+i+a*3),0,.2+.66*(j+b)+.1*math.cos(i*3+j)) for a, b in ((0,0),(1,0),(1,1),(0,1))]; [g.parla([q+V(0,s*.08,0) for q in P],E(C[(i*3+j*2) % 5],.7)) for s in (-1,1)]
        for i in range(5): g.boru([V(en*i/4,0,0),V(en*i/4,0,6.2)],.07,E("3c2c3c"),5)
        for j in range(5): g.boru([V(0,0,.1+1.5*j),V(en,0,.1+1.5*j)],.07,E("3c2c3c"),5)
    return g
def rune(g, b=1., renk="7af0a0"):
    """yerel -Y yüzüne çizilen ışıklı işaret"""
    for a, c in (((0,-.5),(0,.5)),((0,.05),(.28,.36)),((0,.05),(-.28,.36)),((-.2,-.28),(.2,-.28))):
        p, q = V(a[0],0,a[1])*b, V(c[0],0,c[1])*b; d = norm(q-p); n = np.cross(V(0,1,0),d)*.045*b; g.parla([p-n,q-n,q+n,p+n],E(renk,1.6))
def cark(g, r, n, renk, yarim=False, kal=.16, ic=.62, e=0.):
    P, F = [], []; m = n*4
    for y in (-kal/2,kal/2):
        for k in range(m+1): a = TAU*k/m; d = r*(1.12 if k % 4 in (1,2) else .95); P += [V(math.cos(a)*d,y,math.sin(a)*d), V(math.cos(a)*r*ic,y,math.sin(a)*r*ic)]
    o = 2*(m+1)
    for k in range(m):
        if yarim and math.cos(TAU*(k+.5)/m) > .05: continue
        i = 2*k; F += [(i,i+1,i+3,i+2),(o+i,o+i+2,o+i+3,o+i+1),(i,i+2,o+i+2,o+i),(i+1,o+i+1,o+i+3,i+3)]
    g.ekle(P,F,E(renk,e),False)
    if not yarim: [g.tas((0,0,0),(r*ic*2,kal*.7,r*.13),renk,Ry(k*180/3)) for k in range(3)]; g.boru([V(0,-kal,0),V(0,kal,0)],r*.2,E(renk),8)
def moloz(G, p, renk, n=12, b=1.):
    for k in range(n): t = p[0]*3+p[1]; s = (.2+.5*rastgele(t,k,3))*b; G.tas((p[0]+(rastgele(t,k)-.5)*2*b,p[1]+(rastgele(t,k,2)-.5)*2*b,s*.3),(s,s*.8,s*.7),renk,Rz(rastgele(k)*90)@Rx(rastgele(k,2)*50))
def daglar(G, renk, r=75, n=22, h=14, t=0):
    for k in range(n): a = TAU*k/n; q = h*(.45+.9*rastgele(k,t)); p = kutup(r,a,-6); G.loft([(p,V(1,0,0),V(0,1,0),q*1.2,q*1.2),(p+V(0,0,q*.65+3),V(1,0,0),V(0,1,0),q*.5,q*.5),(p+V(0,0,q+6),V(1,0,0),V(0,1,0),.4,.4)],E(renk),6,False)
def yildizlar(G, n=220, renk="e8eaff"):
    for k in range(n): a, e = TAU*rastgele(k), .12+1.2*rastgele(k,1); p = V(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))*88; u = norm(np.cross(p,V(0,0,1))); w = norm(np.cross(u,p)); s = .10+.14*rastgele(k,2); G.parla([p+u*s,p+w*s,p-u*s,p-w*s],E(renk,1.))
def duvar_halka(G, renk, n=16, r=17.5, boy=lambda k: 9., pencere=None, atla=(), en=1.25, tb=.6):
    w = r*math.tan(math.pi/n)
    for k in range(n):
        a = TAU*k/n
        if k in atla: continue
        del_ = (lambda x, z: abs(x) < EN+.1 and z < 6.6) if k == n//2 else (pencere[0] if pencere and k not in (0,) and boy(k) > 7.5 else pencere[1] if pencere and k == 0 else None)
        def f(g, k=k, del_=del_):
            g.duvar(-w-.1,w+.1,0,0,boy(k),renk,en,tb,.7,del_,t=k)
            if pencere and k != n//2 and boy(k) > 7.5: pencere[2](g,k)
        yerlestir(G, f, kutup(r,a), math.degrees(a)-90)
def kapi_cercevesi(G, renk, acik):
    for s in (-1,1): G.tas((KAPI-.1,s*(EN+.45),3.3),(1.2,.8,6.6),acik,oyna=.05); G.tas((KAPI-.1,s*(EN+.45),.4),(1.5,1.1,.8),renk); engel((KAPI,s*(EN+.6)),.8)
    G.tas((KAPI-.1,0,7.0),(1.3,2*EN+2.,.8),acik,oyna=.05); G.tas((KAPI-.1,0,7.7),(1.1,2*EN+.6,.6),renk,oyna=.05); yerlestir(G, lambda g: g.kemer(0,0,2*EN+.6,7.6,1.7,acik,.5,.8,8), (KAPI-.1,0,0), 90)

# ================= ARENALAR =================
def katedral(G):
    T = "6a6078"; daire_zemin(G, lambda x, y: ("7c2230" if abs(y) < 1.75 else "a5692e") if abs(y) < 2.15 and rastgele(x,y,3) > .12 else "4c465a")
    C = ("ff8a2e","d8402a","ffc04a","a8283a","ffa83e"); dar = lambda x, z: abs(x) < 1.15 and 2. < z < 5.6+1.4*(1-(x/1.15)**2); gul = lambda x, z: x*x+(z-8.2)**2 < 3.0**2 or (abs(x) < .1 and False)
    def cam(g, k):
        if k == 0:
            c = V(0,0,8.2); [g.boru([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,TAU,29)],.16,E("2a2434"),6) for r in (3.,1.9,.8)]
            for q in range(12):
                a = TAU*q/12; g.boru([c+V(math.cos(a)*.8,0,math.sin(a)*.8),c+V(math.cos(a)*3.,0,math.sin(a)*3.)],.09,E("2a2434"),5)
                for r0, r1, i in ((.8,1.9,0),(1.9,3.,1)): a1 = a+TAU/12; g.parla([c+V(math.cos(b)*r,.1,math.sin(b)*r) for b, r in ((a,r0),(a,r1),((a+a1)/2,r1*1.02),(a1,r1),(a1,r0))],E(C[(q*2+i*3) % 5],1.05)) if rastgele(q,i,8) > .12 else None
            g.parla([c+V(math.cos(a)*.78,.1,math.sin(a)*.78) for a in np.linspace(0,6,12)],E("fff0b8",1.4)); return
        for i in range(7):
            for j in (-1,1): z = 2.+.72*i; rastgele(k,i,j) > .2 and g.parla([V(j*.04,.1,z),V(j*1.12,.1,z),V(j*1.12,.1,z+.68),V(j*.04,.1,z+.68)],E(C[(k+i*2+j) % 5],.62))
        g.boru([V(0,0,2),V(0,0,7)],.08,E("2a2434"),5); [g.boru([V(-1.2,0,2+1.44*i),V(1.2,0,2+1.44*i)],.06,E("2a2434"),5) for i in range(4)]
    duvar_halka(G,"5d5468",boy=lambda k: 12.6 if k == 0 else 9.6 if k == 8 else (10.2,9,6,10.8,4.2,9.6,10.2,9)[k % 8],pencere=(dar,gul,cam)); kapi_cercevesi(G,"5d5468","8a7c62")
    n = 14; S = [TAU*(k+.5)/n for k in range(n)]; kirik = (3,9)
    for k, a in enumerate(S): p = kutup(13.6,a); ise(a) > kapida or (G.sutun(p[0],p[1],.5,2.6 if k in kirik else 6.4,T,kirik=k in kirik), engel(p,.95))
    for k in range(n):
        a, b = S[k], S[(k+1) % n]
        if k in kirik or (k+1) % n in kirik or max(ise(a),ise(b)) > kapida: continue
        m = (kutup(13.6,a)+kutup(13.6,b))/2; w = np.linalg.norm(kutup(13.6,a)-kutup(13.6,b)); yerlestir(G, lambda g: g.kemer(0,0,w-.3,6.8,1.9,T,.42,.6,8), m, math.degrees(math.atan2(m[1],m[0]))-90)
    for k, (w, z) in enumerate(((6.4,.15),(5.,.45),(3.6,.75))): G.tas((12.6+.5*k,0,z),(3.,w,.3),"6a6078",oyna=.05)
    G.tas((14.0,0,1.6),(1.1,1.7,1.4),"3c3648"); G.tas((14.5,0,3.2),(.4,1.9,3.6),"352f42",daral=.8); [G.boru([V(14.5,s*.85,4.9),V(14.5,s*1.2,5.8),V(14.5,s*.95,6.6)],[.14,.10,.01],E("a88440"),5) for s in (-1,1)]; G.boru([V(14.5,0,5),V(14.5,0,7.2)],[.16,.01],E("a88440"),5); engel((14,0),2.6)
    for a in (.42,-.42,1.35,-1.35,2.3,-2.3): p = kutup(11.9,a); mangal(G,p[0],p[1],1.3,1.25,170); engel(p,.6)
    for k in (1,5,8,12):                                                # yırtık sancaklar, sütunların iç yüzünde
        a = S[k]; ise(a) < 2.6 and yerlestir(G, lambda g: g.levha([[V(u*.7,-.62+.08*math.sin(q*1.3+u*2),5.9-q*.42-(.35*rastgele(k,u) if q == 8 else 0)) for u in np.linspace(-1,1,5)] for q in range(9)],E("8a2434")), kutup(13.6,a), math.degrees(a)-90)
    for a, r in ((.95,15.2),(-1.9,15.),(2.0,14.6),(-.9,12.4)): moloz(G,kutup(r,a),T,14)
    for k in range(12):
        x, y, _ = kutup(3+8.5*rastgele(k),TAU*rastgele(k,2))
        for q in range(5): d = V(.55*(rastgele(k,q)-.35),.55*(rastgele(k,q,2)-.5),0); n_ = norm(V(-d[1],d[0],0))*.035; p = V(x,y,.045); G.parla([p-n_,p+d-n_,p+d+n_,p+n_],E("ff6a1e",1.3)); x += d[0]; y += d[1]
    daglar(G,"4a2230",70,18,18); koridor(G,"5d5468","4c465a"); [mangal(G,x,s*2.7,1.2,.95,90) for x in (-27,-20.5) for s in (-1,1)]
    return dict(ad="Yanık Katedral", kapi="ahsap", gok=("1c1024","7c2e26"), sis=("4a2028",16,80,.8), gunes=((-.55,.35,.75),"ffb888",1.0), ortam="5a4878", toz="ffa04a")
def aybahcesi(G):
    # Bahçe R 40: merkezi kapıdan uzağa kaydırılır (MX), böylece kapı ve koridor yerinde kalır. KT: eski R 22'ye göre kaç kat; süslerin sayısı onunla artar, boyları aynı kalır
    # Ortada taş meydan (PL), çevresinde siper sütunları ve yıkık duvarlar, dışta rampayla çıkılan teraslar (YUKSEK; hesap.js zemin ile aynı veri)
    M, R, MX = "66647a", 40., 24.6; KT = R/22.; PL = 15.; SIPER = []; YUKSEK = []; CIC = ("4c4458","6a2438","3a3448")      # solmuş çiçekler
    def bahce(G):
        daire_zemin(G, lambda x, y: "34324a" if abs(math.hypot(x,y)-PL) < .7 or abs(math.hypot(x,y)-3.4) < .45 or abs(math.hypot(x,y)-30) < .5 else "4a4860" if abs(math.hypot(x,y)-8.8) < .4 or abs(math.hypot(x,y)-PL-1.5) < .4 else ("646278" if math.hypot(x,y) < PL else "525064") if rastgele(x,y,7) > (.10 if math.hypot(x,y) < PL else .26) else ("4c3a44" if rastgele(x,y,8) > .4 else "2e3a36"),1.35,1.02,oyna=.09,R=R+2.6); halka_kutu(G,R+2.2,int(76*KT),(.9,1.85,.7),"4a4860",-.15)
        ac = lambda a: ise(a) > math.pi-.22/KT or ise(a) < .26/KT; halka_kutu(G,R+2.,int(132*KT),(.34,.26,.95),M,.5,atla=ac); halka_kutu(G,R+2.,int(72*KT),(.5,1.88,.2),"747288",1.05,atla=ac)
        n = 32; S = [TAU*(k+.5)/n for k in range(n)]; kirik = (3,9,14,19,24,28); r = R-.2; kapida = math.pi-.44/KT
        for k, a in enumerate(S): p = kutup(r,a); ise(a) > 2.7 or (G.sutun(p[0],p[1],.46,2.8 if k in kirik else 6.4,M,kirik=k in kirik), engel(p,.9))
        for k in range(n):
            a, b = S[k], S[(k+1) % n]
            if k in kirik or (k+1) % n in kirik or max(ise(a),ise(b)) > 2.7: continue
            m = (kutup(r,a)+kutup(r,b))/2; w = np.linalg.norm(kutup(r,a)-kutup(r,b)); yerlestir(G, lambda g: g.kemer(0,0,w-.2,6.8,2.3,M,.36,.5,9), m, math.degrees(math.atan2(m[1],m[0]))-90)
        # altı siper: kırık kalın sütunlar, dibinde yıkıntı ve çiçek
        for k, a in enumerate((.72,-.72,2.36,-2.36,1.55,-1.55)):
            p = kutup((15.4,16.6)[k > 3],a); h = (4.6,3.6,3.8,4.8,4.2,3.4)[k]; G.sutun(p[0],p[1],.80,h,M,kirik=True,n=12); SIPER.append([round(float(p[0]+MX),2),round(float(p[1]),2),1.15]); engel(p,1.15)
            G.tas((p[0],p[1],1.5),(1.9,1.9,.22),"747288",oyna=.05); G.tas((p[0],p[1],h*.72),(1.8,1.8,.16),"747288",Rz(20),oyna=.05)
            u = a+(.5 if k % 2 else -.5); q = p+kutup(2.0,u); G.boru([q+kutup(.9,u+1.4,.42),q-kutup(.9,u+1.4,-.42)],.42,E("5a586c"),10,smooth=False)                                # devrilmiş parça (engel değil, üstünden geçilir gibi alçak)
            for j in range(9): e = TAU*rastgele(j,k,3); G.tas(p+kutup(1.35+.5*rastgele(j,k),e,.10),(.34,.28,.22),"504e62",Rz(90*rastgele(j)))
            for j in range(16): e = TAU*rastgele(j,k,5); cicek(G,*(p+kutup(1.3+.7*rastgele(j,k,6),e))[:2],j+k*31,CIC[j % 3],1.1)
            for j in range(3): c = p+kutup(1.32,a+math.pi+.35*(j-1)); G.boru([c,c+V(0,0,.22+.1*j)],.06,E("e8e0d0"),6); G.kure(c+V(0,0,.34+.1*j),.07,E("ffd28a",1.5),n=6,m=4)
            A.lamba(p+kutup(1.6,a+math.pi,.7),"ff7430",44)
        for k, a in enumerate((.22,.62,-.36,-.78,1.05,1.36,1.75,-1.22,-1.60,-2.05,2.10,2.42,2.72,-2.40,-2.75)): p = kutup(R+1.,a); G.agac(V(p[0],p[1],0),V(-math.cos(a)*.3,-math.sin(a)*.3,1),.50,3.5,"3a3642",5,11+k*7,None,.75); engel(p,.9)
        for k in range(int(200*KT)): a = TAU*rastgele(k,1); ise(a) < math.pi-.3/KT and ise(a) > .25/KT and cicek(G,*kutup(R+.9+.8*rastgele(k,2),a)[:2],k,CIC[k % 3],1.15)
        def heykel(g):
            m = E("5e5c70"); g.tas((0,0,.5),(1.3,1.2,1.),M); g.loft([(V(0,0,z),V(1,0,0),V(0,1,0),r,r*.8) for z, r in ((1.,.46),(1.8,.26),(2.5,.31),(2.85,.12))],m,8,False); g.kure(V(0,0,3.05),.22,m,smooth=False); [g.ekle([V(0,.1,2.),V(q*.7,.3,3.9),V(q*1.6,.3,3.5),V(q*1.3,.2,2.3),V(q*.6,.1,1.6)],[(0,1,2,3,4)],m,False) for q in (-1,1)]
        for a in (.17,-.17,.95,-.95,2.1,-2.1,2.7,-2.7): yerlestir(G,heykel,kutup(R-1.8,a),math.degrees(a)-90,1.5); engel(kutup(R-1.8,a),1.1)
        for k in range(18): a = TAU*(k+.5)/18; p = kutup(R-2.7,a); ise(a) < math.pi-.2 and (G.boru([p,p+V(0,0,2.1)],.07,E("5a5e90"),6),G.kure(p+V(0,0,2.4),.24,E("ff9a52",1.3) if k % 2 else E("26242e"),n=8,m=6),k % 2 and A.lamba(p+V(0,0,2.4),"ff8a42",80),engel(p,.3))      # fenerlerin yarısı sönük
        G.parla([kutup(95,a,-1.1) for a in np.linspace(0,TAU,40)[:-1]],E("12121c",.3))
        for k in range(90): x = R+3.6+k*.62; w = (.5+2.4*rastgele(k))*(1+x*.02); y = (rastgele(k,1)-.5)*(5+x*.22); G.parla([V(x,y-w,-1.05),V(x+.14+x*.006,y-w,-1.05),V(x+.14+x*.006,y+w,-1.05),V(x,y+w,-1.05)],E("6a6c84",.7))
        yerlestir(G, lambda g: A.ay(g,0,0,14,0), (84,0,29), -90); yildizlar(G,60,"8a8a9c"); daglar(G,"16151f",78,20,12)
        # mezar taşları, dikenli demirler, zincirde sallanan kafesler, sütun tepesinde kargalar
        for k in range(44):
            a = TAU*(k+.5*rastgele(k,21))/44; p = kutup(R-1.3-1.1*rastgele(k,22),a)
            if ise(a) > math.pi-.3 or ise(a) < .12: continue
            def mezar(g, k=k):
                h = .75+.5*rastgele(k,23); e = 9*(rastgele(k,24)-.5); Q = Rx(e)@Ry(8*(rastgele(k,25)-.5)); g.tas((0,0,.08),(.9,.5,.16),"403e50"); g.tas((0,0,h/2),(.62,.18,h),"565468",Q,oyna=.1)
                if k % 3: g.boru([Q@V(-.31,0,h/2)+V(0,0,h/2),Q@V(-.2,0,h/2)+V(0,0,h/2+.2),Q@V(.2,0,h/2)+V(0,0,h/2+.2),Q@V(.31,0,h/2)+V(0,0,h/2)],.09,E("565468"),5,smooth=False)
                else: g.tas((0,0,h+.28),(.12,.12,.6),"565468",Q,oyna=0); g.tas((0,0,h+.34),(.44,.12,.12),"565468",Q,oyna=0)
            yerlestir(G, mezar, p, math.degrees(a)-90+30*(rastgele(k,26)-.5)); engel(p,.42)
        for k in range(int(120*KT)): a = TAU*k/int(120*KT); ise(a) < math.pi-.28/KT and ise(a) > .28/KT and G.boru([kutup(R+2.,a,1.1),kutup(R+2.,a,1.75+.25*(k % 2)),kutup(R+2.-.1*(k % 3-1),a,1.95+.3*(k % 2))],[.035,.03,.004],E("1c1a24"),4)
        for k in (1,5,7,11,16,21,26,30):
            a = (S[k]+S[(k+1) % n])/2
            if ise(a) > kapida or k in kirik or (k+1) % n in kirik: continue
            p = kutup(r*math.cos(math.pi/n),a); z0 = 8.2; z1 = 3.6+1.2*rastgele(k,31)
            for q in range(int((z0-z1)/.26)): G.boru([p+V(0,0,z0-.26*q),p+V(0,0,z0-.26*q-.2)],.035+.02*(q % 2),E("24222c"),4)
            for u in range(8): e = TAU*u/8; G.boru([p+V(.08*math.cos(e),.08*math.sin(e),z1),p+V(.42*math.cos(e),.42*math.sin(e),z1-.35),p+V(.42*math.cos(e),.42*math.sin(e),z1-1.15),p+V(.1*math.cos(e),.1*math.sin(e),z1-1.35)],.03,E("24222c"),4)
            G.kure(p+V(0,0,z1-1.0),.13,E("cfc6b0"),n=6,m=5,smooth=False)
        for k, a in enumerate(S):
            if ise(a) > kapida or k % 4 != 1: continue
            c = kutup(r,a,7.0 if k not in kirik else 3.6); q = kutup(-1,a+.6*(k % 3-1)); G.kure(c+V(0,0,.22),V(.16,.16,.20),E("0e0d14"),n=7,m=5); G.kure(c+q*.14+V(0,0,.46),.11,E("0e0d14"),n=6,m=5); G.boru([c+q*.22+V(0,0,.46),c+q*.40+V(0,0,.42)],[.04,.004],E("2c2a30"),4); G.boru([c-q*.1+V(0,0,.2),c-q*.45+V(0,0,.02)],[.09,.02],E("0e0d14"),4)
            for s in (-1,1): G.kure(c+q*.22+V(-q[1],q[0],0)*.06*s+V(0,0,.50),.022,E("ff3a3a",1.5),n=4,m=3)
        for k in range(9): y = -34+7.5*k+3*rastgele(k,41); z = 22+15*rastgele(k,42); w = 9+9*rastgele(k,43); G.parla([V(79,y-w,z),V(79,y-w*.4,z+1.3),V(79,y+w*.5,z+1.6),V(79,y+w,z+.3),V(79,y+w*.3,z-1.1),V(79,y-w*.5,z-.9)],E("14131c",.55))                       # ayın önünden geçen bulutlar
        # ---- teraslar: yuvarlak taş taban, kenarda korkuluk direkleri ve fener; merkeze bakan iki rampa
        def teras(a, uz, tr, th, rampalar):
            p = kutup(uz,a); m = int(TAU*tr/1.05)
            for z in range(int(round(th/.5))):
                for k in range(m): e = TAU*(k+(z % 2)*.5)/m; G.tas(p+kutup(tr-.28,e,z*.5+.25),(.56,TAU*tr/m-.03,.48),"565468" if z % 2 else M,Rz(math.degrees(e)),oyna=.12,t=z+k)
            for k in range(m): e = TAU*k/m; G.tas(p+kutup(tr-.30,e,th-.08),(.82,TAU*tr/m+.02,.18),"86849c",Rz(math.degrees(e)),oyna=.05)          # açık renk kenar: nereye kadar basılacağı görünür
            y = -tr
            while y < tr:
                x = -tr
                while x < tr:
                    q = (x+.6,y+.5); math.hypot(*q) < tr-.55 and G.tas(p+V(q[0],q[1],th-.12),(1.17,.97,.2),"5e5c72" if rastgele(x,y,int(uz)) > .2 else "4a4658",oyna=.10); x += 1.2
                y += 1.
            R_ = []
            for e, boy, en in rampalar:
                egim = math.degrees(math.atan2(th,boy)); ad = int(boy/.62); L = math.hypot(boy,th); u = kutup(1,e); w = V(-u[1],u[0],0)
                for k in range(ad):
                    t = (k+.5)/ad; c = p+u*(tr+boy*t)+V(0,0,th*(1-t)-.10)
                    for j in range(3): G.tas(c+w*((j-1)*en/3),(L/ad-.03,en/3-.03,.2),"747288" if (k+j) % 2 else "66647a",Rz(math.degrees(e))@Ry(egim),oyna=.08,t=k)
                for s in (-1,1):                                                                                                                  # rampanın yan duvarları
                    o = p+w*s*(en/2); G.ekle([o+u*(tr-.4),o+u*(tr+boy),o+u*(tr-.4)+V(0,0,th-.16)],[(0,1,2) if s > 0 else (0,2,1)],E("4a4860"),False)
                    q = p+u*(tr+boy+.15)+w*s*(en/2+.25); G.tas((q[0],q[1],.45),(.42,.42,.9),M); G.kure(V(q[0],q[1],1.08),.17,E("ffd28a",1.4),n=7,m=5)        # rampanın başında iki küçük fener
                A.lamba(p+u*(tr+boy+.2)+V(0,0,1.3),"ffb060",50); R_.append([round(e,3),boy,en])
            for k in range(m):                                                                                                                       # dış kenarda kırık korkuluk (rampalara gelmez)
                e = TAU*k/m
                if min(abs((e-q[0]+math.pi) % TAU-math.pi) for q in rampalar) < (rampalar[0][2]/2+.5)/tr or ise(e-a) > 1.75 or rastgele(k,int(uz),5) < .25: continue
                h = .45+.35*rastgele(k,int(a*10)); G.tas(p+kutup(tr-.25,e,th+h/2),(.22,.22,h),"747288",oyna=.06)
            for k in range(26): e = TAU*rastgele(k,int(uz),9); min(abs((e-q[0]+math.pi) % TAU-math.pi) for q in rampalar) > (rampalar[0][2]/2+.9)/tr and cicek(G,*(p+kutup(tr+.35+.5*rastgele(k,3),e))[:2],k+int(a*50),CIC[k % 3],1.1)
            YUKSEK.append(dict(x=round(float(p[0]+MX),2),y=round(float(p[1]),2),r=tr,h=th,rampa=R_))
        teras(0., 29.5, 6., 2.6, ((math.pi+.95,7.,3.4),(math.pi-.95,7.,3.4)))                                                                        # büyük teras: ayın altında
        for s in (-1,1): teras(s*1.42, 27.5, 4.6, 2., ((s*1.42+math.pi+.75*s,5.6,3.),(s*1.42+math.pi-1.0*s,5.6,3.))); teras(s*2.36, 29., 3.8, 1.5, ((s*2.36+math.pi-.9*s,4.4,2.8),))
        # ---- dış halkada siperler: tek sütunlar ve yıkık duvar parçaları (daire siperlerin dizisi)
        for k, (a, uz) in enumerate(((.70,25.),(-.70,25.),(.93,31.),(-.93,31.),(1.90,24.),(-1.90,24.),(2.72,23.),(-2.72,23.))):
            p = kutup(uz,a); w = kutup(1,a+math.pi/2+.25*(k % 3-1)); parca = 3 if k < 4 else 2
            for j in range(parca):
                q = p+w*(j-(parca-1)/2)*1.5; h = (2.7,3.4,2.2)[(j+k) % 3]; SIPER.append([round(float(q[0]+MX),2),round(float(q[1]),2),1.05]); engel(q,1.05)
                for z in range(int(h/.55)): G.tas((q[0],q[1],.27+.55*z),(1.62 if z % 2 else 1.5,.78,.53),M if (z+j) % 2 else "565468",Rz(math.degrees(math.atan2(w[1],w[0]))+3*(rastgele(z,k,j)-.5)),oyna=.14,t=z+j*7)
            moloz(G,(p[0]+w[0]*3,p[1]+w[1]*3),"504e62",9,.9)
            for j in range(14): e = TAU*rastgele(j,k,15); cicek(G,*(p+kutup(1.6+1.3*rastgele(j,k,16),e))[:2],j+k*17,CIC[j % 3],1.1)
        # ---- meydanla duvar arası boş kalmasın: mezar kümeleri, çiçekler, alçak fenerler (engel değiller, hepsi alçak)
        def bos(q, pay): return all(math.hypot(q[0]+MX-t["x"],q[1]-t["y"]) > t["r"]+7.5+pay for t in YUKSEK) and all(math.hypot(q[0]+MX-x,q[1]-y) > 2.2+pay for x, y, _ in SIPER)
        for k in range(150):
            a, uz = TAU*rastgele(k,61), 18.5+19*rastgele(k,62); q = kutup(uz,a)
            if ise(a) > math.pi-.22 or not bos(q,0): continue
            if k % 5 == 0: G.tas((q[0],q[1],.10),(1.0,.55,.2),"403e50",Rz(360*rastgele(k,63)),oyna=.1); G.tas((q[0],q[1],.26),(.55,.30,.14),"565468",Rz(360*rastgele(k,64)),oyna=.1)
            elif k % 5 == 1: moloz(G,q,"504e62",5,.6)
            else: [cicek(G,q[0]+1.6*(rastgele(k,j)-.5),q[1]+1.6*(rastgele(k,j,2)-.5),k*7+j,CIC[(k+j) % 3],1.05) for j in range(7)]
    yerlestir(G, bahce, (MX,0,0))
    for q in ENGEL: q[0] = round(q[0]+MX,2)
    kapi_cercevesi(G,M,"747288"); koridor(G,"504e62","56546a",3.2)
    for s in (-1,1): [cicek(G,-30+12*rastgele(k,s),s*(2.5+.5*rastgele(k,s,2)),k+s*99,CIC[k % 3],1.1) for k in range(40)]
    return dict(ad="Ay Bahçesi", kapi="guve", gok=("14161f","5c6072"), sis=("7c8096",18,120,.80), gunes=((.72,.16,.62),"b8c2d8",1.75), ortam="626880", toz="9a94a0", hava=dict(doygun=.88, yerSis=.42, ortam=.62), alan=dict(r=R,mx=MX), siper=SIPER, yuksek=YUKSEK, q=180)

def orman(G):
    daire_zemin(G, lambda x, y: "4e6b38" if math.sin(x*.9+1.3*math.sin(y*.8))+math.sin(y*1.3+x*.35) > .1 else "4a4634",.75,.55,.30,0,5); halka_kutu(G,21,40,(7,3.6,.2),"35482c",-.15,.3)
    k = 0
    for r, n, b in ((18.2,13,1.5),(25,17,1.3),(33,19,1.2)):
        for i in range(n):
            a = TAU*(i+.5*(r > 20)+.5)/n; k += 1
            if ise(a) < (.20 if r < 20 else 0) or ise(a) > math.pi-(4.6/r): continue
            p = kutup(r+1.2*rastgele(k),a); dev_agac(G,p[0],p[1],b*(.85+.3*rastgele(k,2)),k,15,"46392f" if r < 20 else "33332f"); r < 20 and engel(p,2.0)
    for i in range(11):
        a = TAU*(i+.5)/11
        if ise(a) < 2.7: b = 1.05+.35*rastgele(i); yerlestir(G, lambda g: dikili(g,0,0,b,i+1,14*(rastgele(i)-.5)), kutup(13.2,a), math.degrees(a)-90); engel(kutup(13.2,a),.8)
    def sunak(g): g.tas((0,0,.3),(4.4,2.4,.6),"545e58"); g.tas((0,.1,.85),(3.,1.6,.5),"5c6660"); kafatasi(g,V(0,0,3.3),1.25); [g.boru([V(s*1.1,.4,.8),V(s*.9,.6,2.6),V(s*.2,.4,3.5)],[.2,.16,.12],E("4a3c30"),6) for s in (-1,1)]
    yerlestir(G,sunak,(14.6,0,0),-90); engel((14.6,0),2.1); ISIKLAR.append([13.0,0,3.2,*hexrgb("a8f090"),120])
    for i in range(34): a = TAU*rastgele(i); r = 12.2+3.6*rastgele(i,2); ise(a) < 2.8 and mantar(G,*kutup(r,a)[:2],.5+rastgele(i,3),"58f0cc" if i % 3 else "b08cff",i % 5 == 0)
    cimen(G,2600,lambda a,b: tuple(kutup(1.5+17*math.sqrt(a),b*TAU)[:2]),"5c9040",1,1.15); cimen(G,500,lambda a,b: (-30+13*a,(-1 if b < .5 else 1)*(1.2+2.6*abs(2*b-1))),"5c9040",3,1.2)
    for i in range(40): a = TAU*rastgele(i,9); p = kutup(13+6*rastgele(i,8),a); ise(a) < 2.8 and G.boru([p+V(.2*math.sin(q*.9+i),.1*math.cos(q+i),11-q*(.4+.5*rastgele(i,7))) for q in range(9)],[.06]*8+[.01],E("3c5c34"),4)
    for s in (-1,1): dev_agac(G,KAPI-.3,s*4.1,1.35,50+s,15,"54453a"); [dev_agac(G,x,s*(5.2+rastgele(x)),1.15,70+s+x,14) for x in (-21.5,-25.5,-29.5)]; engel((KAPI,s*4.1),2.)
    dev_agac(G,-33,0,1.8,91); [G.boru([V(KAPI-.2-.3*j,y,6.6+.7*j+.9*math.cos(y*.42)+.16*math.sin(y*2+j)) for y in np.linspace(-4.6,4.6,11)],.5-.08*j,(ton("54453a",1-.1*j),0.),7,smooth=False) for j in range(3)]; yerlestir(G, lambda g: kafatasi(g,V(0,0,0),.8), (KAPI-1.,0,7.1), -90); koridor(G,None,"4a4634",isik="7af0c0")
    for i in range(14): mantar(G,-30+12*rastgele(i,1),(-1 if i % 2 else 1)*(2.3+rastgele(i,2)),.5+.7*rastgele(i,3),"58f0cc" if i % 3 else "b08cff",False)
    return dict(ad="Kadim Orman", kapi="kok", gok=("12342e","4c9478"), sis=("3c7c66",11,52,.95), gunes=((.35,-.45,.82),"d4ffb0",1.1), ortam="3c6c60", toz="b8ff9a")
def saatkulesi(G):
    P_ = "b8883e"; daire_zemin(G, lambda x, y: "9c7436" if abs(math.hypot(x,y)-12.2) < .42 or abs(math.hypot(x,y)-5) < .34 else "3c4862" if math.hypot(x,y) < 12 else "323c54",.95,.7,.10)
    ROM = ("XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"); Cz = {"I":[((0,-.5),(0,.5))],"V":[((-.28,.5),(0,-.5)),((0,-.5),(.28,.5))],"X":[((-.28,-.5),(.28,.5)),((-.28,.5),(.28,-.5))]}
    def yaz3(g, m):
        x = -(len(m)-1)*.3
        for h in m:
            for a, b in Cz[h]: p, q = V(x+a[0],a[1],.05)*1.15, V(x+b[0],b[1],.05)*1.15; p[2] = q[2] = .05; d = norm(q-p); n = V(-d[1],d[0],0)*.07; g.parla([p-n,q-n,q+n,p+n],E("6fdcff",1.1))
            x += .6
    for k, m in enumerate(ROM): a = -TAU*k/12; yerlestir(G, lambda g: yaz3(g,m), kutup(10.4,a), math.degrees(a)-90)
    for k in range(60): a = TAU*k/60; b = .75 if k % 5 == 0 else .35; G.tas(kutup(11.6,a,.03),(b,.10,.06),"d8a850",Rz(math.degrees(a)),0)
    for L, w, a in ((9.2,.34,.55),(6.2,.5,-1.9)): d = kutup(1,a); n = V(-d[1],d[0],0); G.ekle([d*.6+V(0,0,.06)-n*w*.4,d*L*.75+V(0,0,.06)-n*w,d*L+V(0,0,.06),d*L*.75+V(0,0,.06)+n*w,d*.6+V(0,0,.06)+n*w*.4],[(0,1,2,3,4)],E("d8a850"),False)
    cam = lambda x, z: x*x+(z-8.4)**2 < 3.9**2
    def saat(g, k):
        if k != 0: return
        c = V(0,0,8.4); g.parla([c+V(math.cos(a)*3.9,.2,math.sin(a)*3.9) for a in np.linspace(0,TAU,40)[:-1]],E("7ac8ea",.75)); g.boru([c+V(math.cos(a)*3.95,0,math.sin(a)*3.95) for a in np.linspace(0,TAU,41)],.28,E(P_),6); g.boru([c+V(math.cos(a)*2.6,.1,math.sin(a)*2.6) for a in np.linspace(0,TAU,31)],.07,E("2c3850"),5)
        for q in range(12): a = TAU*q/12; g.boru([c+V(math.cos(a)*3.,.05,math.sin(a)*3.),c+V(math.cos(a)*3.7,.05,math.sin(a)*3.7)],.12,E("24304a"),5); g.boru([c+V(math.cos(a)*.3,.12,math.sin(a)*.3),c+V(math.cos(a)*2.6,.12,math.sin(a)*2.6)],.04,E("3c5070"),4)
        for a, L in ((1.1,3.2),(2.6,2.1)): g.boru([c+V(0,-.15,0),c+V(math.cos(a)*L*.8,-.15,math.sin(a)*L*.8),c+V(math.cos(a)*L,-.15,math.sin(a)*L)],[.14,.12,.01],E("1c2438"),5)
    duvar_halka(G,"46526e",boy=lambda k: 13.2 if k == 0 else 9.6 if k == 8 else (3.4,8.4,5.2,9.4,2.2,7.8,4.4,8.8)[k % 8],pencere=(lambda x, z: False,cam,saat),atla=(4,11)); kapi_cercevesi(G,"46526e",P_)
    for k, (a, r, z, n) in enumerate(((.75,2.9,3.2,18),(-.8,3.6,4.,20),(1.6,3.3,2.2,18),(-1.55,2.4,3.4,15),(2.35,2.6,3.6,16),(-2.4,3.2,2.6,18),(1.18,1.5,6.8,12),(-1.16,1.3,8.2,10),(2.0,1.3,7.4,10))): yerlestir(G, lambda g: cark(g,r,n,("c8964a","8c6a3c","a87c44")[k % 3],kal=.4), kutup(16.5,a,z), math.degrees(a)-90+10*(rastgele(k)-.5)); engel(kutup(16.8,a),2.)
    for k in range(10):
        a = TAU*(k+.5)/10
        if ise(a) > 2.75: continue
        p = kutup(14.2,a); h = 7.2 if k % 3 else 3.4; G.tas((p[0],p[1],.35),(1.5,1.5,.7),"46526e",Rz(math.degrees(a))); G.tas((p[0],p[1],h/2+.6),(.9,.9,h),"54617e",Rz(math.degrees(a)),daral=.9); [G.tas((p[0],p[1],z),(1.15,1.15,.25),P_,Rz(math.degrees(a)),.05) for z in (1.1,h*.6,h+.5)]; engel(p,1.05)
        if k % 3: c = p*.955+V(0,0,3.4); G.kure(c,.24,E("ffc878",1.4),n=8,m=6); A.lamba(c,"ffae5a",120)
    for k, a in enumerate((.35,1.45,-1.2,2.6,-2.0,-.45)): p = kutup(9.5+3*rastgele(k),a); L = 4.+2.6*rastgele(k,2); [G.boru([p+V(0,0,13-.36*i),p+V(.07*(i % 2),.07*((i+1) % 2),13-.36*(i+1))],.06,E("6a6f88"),4) for i in range(int(L/.36))]; k % 2 and (G.kure(p+V(0,0,13-L-.5),V(.6,.2,.6),E(P_)),G.kure(p+V(0,0,13-L-.5),V(.3,.26,.3),E("6fdcff",1.)))
    for a, r in ((2.0,12.6),(-.7,15),(-2.75,12.5)): moloz(G,kutup(r,a),"54617e",12); yerlestir(G, lambda g: cark(g,.8,10,"8c6a3c"), kutup(r-1.2,a+.1,.25), 40)
    yildizlar(G); daglar(G,"24365e",80,24,9); koridor(G,"46526e","323c54",isik="ffae5a"); return dict(ad="Kırık Saat Kulesi", kapi="cark", gok=("0a1430","3a6a9a"), sis=("2c4c78",18,90,.75), gunes=((.6,.35,.7),"a8dcff",1.15), ortam="465a90", toz="8ce4ff")
def mercan(G, p, b, renk, t, e=.35):
    def dal(q, d, r, L, der):
        u = q+d*L; G.boru([q,(q+u)/2+V(.05*math.sin(t+der),0,0),u],[r,r*.85,r*.7],E(renk,e),5); [dal(u,norm(d+V(*(rastgele(t,der,k,j)-.5 for j in (1,2)),.25*rastgele(t,k))*1.7),r*.72,L*.78,der-1) for k in range(2 if der < 3 else 3)] if der else G.kure(u,r*1.1,E(renk,e+.5),n=5,m=4)
    dal(np.asarray(p,float),V(0,0,1),.13*b,.55*b,3)
def tapinak(G):
    T = "4e7c84"; daire_zemin(G, lambda x, y: "3c8a88" if abs(math.hypot(x,y)-8) < .5 else "38606c" if rastgele(int(x),int(y)) > .3 else "2f525e",1.2,1.04,.16); halka_kutu(G,24,46,(13,3.6,.3),"4a6a60",-.22,.2)
    n = 12; S = [TAU*(k+.5)/n for k in range(n)]; kirik = (2,8,10)
    for k, a in enumerate(S): p = kutup(14.2,a); ise(a) > 2.7 or (G.sutun(p[0],p[1],.62,(1.8,3.4,2.6)[k % 3] if k in kirik else 6.6,T,kirik=k in kirik,n=8), engel(p,1.15), [G.kure(p+V(.62*math.cos(q*2.1+k),.62*math.sin(q*2.1+k),.6+.7*q),.13+.08*rastgele(k,q),E("6aa89a"),n=6,m=4) for q in range(5)])
    for k in range(n):
        a, b = S[k], S[(k+1) % n]
        if k in kirik or (k+1) % n in kirik or max(ise(a),ise(b)) > 2.7: continue
        m = (kutup(14.2,a)+kutup(14.2,b))/2; w = np.linalg.norm(kutup(14.2,a)-kutup(14.2,b)); yerlestir(G, lambda g: (g.tas((0,0,7.35),(w+.6,1.1,.7),T),g.tas((0,0,7.9),(w+1.,1.3,.35),"5c9098")), m, math.degrees(math.atan2(m[1],m[0]))-90)
    for s in (-1,1):                                                    # dev balina iskeleti
        for k in range(8): y = s; x = 17.5+k*1.9; h = 11-.7*abs(k-3); G.boru([V(x,y*(.3),h),V(x,y*h*.42,h*.92),V(x-.3,y*h*.55,h*.5),V(x-.6,y*h*.40,.0)],[.34,.36,.28,.10],E("a8c0b0"),6)
    G.boru([V(16+k*1.9,0,10.4-.6*abs(k-4)+.2*math.sin(k)) for k in range(10)],[.5]*10,E("a8c0b0"),7)
    C = ("ff6a86","58f0dc","b07cff","ffb070")
    for k in range(30): a = TAU*(k+.3*rastgele(k))/30; r = 15.6+2.4*rastgele(k,2); p = kutup(r,a); ise(a) < 2.8 and (mercan(G,p,1.1+.9*rastgele(k,3),C[k % 4],k), k % 4 == 0 and A.lamba(p*.95+V(0,0,1.2),C[k % 4],70))
    for k in range(26): a = TAU*rastgele(k,5); p = kutup(16+5*rastgele(k,6),a); ise(a) < 2.75 and G.levha([[p+V(.35*math.sin(q*.8+k),.35*math.cos(q*.7+k),q*.62)+kutup(u*.22*(1-q/11),a+1.57) for u in (-1,1)] for q in range(10)],E("2c6a4c"))
    def ana(g, r): g.loft([(V(0,0,z),V(1,0,0),V(0,1,0),q*r,q*r) for z, q in ((-.1*r,.95),(.15*r,1.),(.5*r,.8),(.75*r,.35),(.8*r,.05))],E(C[int(r*10) % 3],.75),10); [g.boru([V(math.cos(u)*.7*r,math.sin(u)*.7*r,-.1*r-q*.4*r)+V(.1*math.sin(q+u),0,0) for q in range(7)],[.04]*6+[.005],E("c8fff4",.6),4) for u in np.arange(0,6.2,.9)]
    for k in range(12): a = TAU*k/12+.2; yerlestir(G, lambda g: ana(g,.5+.5*rastgele(k)), kutup(8+10*rastgele(k,2),a,6.5+4*rastgele(k,3)))
    for k in range(9): a = TAU*k/9+.4; p = kutup(25+4*rastgele(k),a); ise(a) < 2.7 and G.loft([(p,V(1,0,0),V(0,1,0),3.6,3.),(p+V(.5,0,4+3*rastgele(k,1)),V(1,0,0),V(0,1,0),2.6,2.4),(p+V(0,0,8+5*rastgele(k,2)),V(1,0,0),V(0,1,0),.8,.8)],E("2c5a64"),7,False)
    kapi_cercevesi(G,T,"5c9098"); koridor(G,"3f6872","38606c",isik="58f0dc"); [mercan(G,(x,s*2.7,0),.9,C[int(abs(x)) % 4],x*s) for x in (-28.5,-24.5,-20) for s in (-1,1)]
    return dict(ad="Batık Tapınak", kapi="tas", gok=("2c9a9c","0c3c50"), sis=("146070",9,48,.95), gunes=((.15,.2,.95),"a8fff0",1.1), ortam="2e7080", toz="b4fff4")
def aynakatedrali(G):
    T = "58445e"; C = ("ff4a6e","ffb84a","9a5cff","ff7ac0","5a7aff"); daire_zemin(G, lambda x, y: C[int(math.atan2(y,x)/TAU*20) % 5] if 6.4 < math.hypot(x,y) < 7.3 or math.hypot(x,y) < 1.5 else "4c3c5c" if rastgele(int(x*1.3),int(y)) > .5 else "40324e",1.,1.,.12)
    dar = lambda x, z: abs(x) < 1.7 and 1.2 < z < 7.4+1.6*(1-(x/1.7)**2); gul = lambda x, z: x*x+(z-8.4)**2 < 3.7**2
    def cam(g, k):
        if k == 0:
            c = V(0,0,8.4)
            for q in range(16):
                a, b = TAU*q/16, TAU*(q+1)/16; m = (a+b)/2
                for (r0, r1), i in (((.7,1.9),0),((1.9,2.8),2),((2.8,3.65),1)): rastgele(q,i,4) > .14 and g.parla([c+V(math.cos(u)*r,.1,math.sin(u)*r) for u, r in ((a+.02,r0),(a+.02,r1),(m,r1*1.03),(b-.02,r1),(b-.02,r0))],E(C[(q+i*2) % 5],1.0))
                g.boru([c+V(math.cos(a)*.7,0,math.sin(a)*.7),c+V(math.cos(a)*3.7,0,math.sin(a)*3.7)],.07,E("241a2c"),4)
            [g.boru([c+V(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,TAU,33)],.15,E("8a6434"),6) for r in (3.7,2.8,1.9,.7)]; return
        for i in range(8):
            for j in range(4): x0, x1 = -1.65+.82*j, -1.65+.82*(j+1); z = 1.25+.95*i; d = .16*math.sin(i*2+j*3+k); rastgele(k,i,j) > .24 and dar((x0+x1)/2,z+.5) and g.parla([V(x0+.03,.1,z+d),V(x1-.03,.1,z-d),V(x1-.03,.1,z+.9+d),V(x0+.03,.1,z+.9-d)],E(C[(k+i+j*2) % 5],.66))
        [g.boru([V(x,0,1.2),V(x,0,8.4)],.07,E("241a2c"),4) for x in (-.82,0,.82)]
    duvar_halka(G,"4e3c58",boy=lambda k: 13. if k == 0 else 9.6 if k == 8 else (11,10.2,11,6.4,10.8,10.2,5.2,11)[k % 8],pencere=(dar,gul,cam)); kapi_cercevesi(G,"4e3c58","8a6434")
    for k in range(14):
        a = TAU*(k+.5)/14
        if ise(a) < 2.7: p = kutup(14.8,a); [G.sutun(p[0]+.28*math.cos(u),p[1]+.28*math.sin(u),.22,7.6,T,n=6) for u in (0,2.1,4.2)]; engel(p,.95)
    def kristal(g, b, renk, e): [g.bicak(V(x*b,y*b,-.1),norm(V(ex,ey,1)),norm(np.cross(V(0,1,0),norm(V(ex,ey,1)))),h*b,w*b,E(renk,e),.8,.4) for x, y, ex, ey, h, w in ((0,0,.05,0,2.4,.34),(.4,.1,.45,.1,1.6,.24),(-.4,-.1,-.5,0,1.4,.22),(.1,.4,.1,.5,1.2,.2),(0,-.45,-.1,-.5,1.3,.2))]
    for k, a in enumerate((.5,-.5,1.15,-1.25,1.9,-1.95,2.45,-2.5)): p = kutup(12.9,a); yerlestir(G, lambda g: kristal(g,1.+.5*rastgele(k),C[k % 5],.35), p, 70*k); A.lamba(p*.93+V(0,0,1.6),C[k % 5],85); engel(p,1.)
    for k in range(46): a = TAU*rastgele(k); p = kutup(7+8*rastgele(k,1),a,5.+6*rastgele(k,2)); b = .25+.55*rastgele(k,3); M = Rz(360*rastgele(k,4))@Rx(120*rastgele(k,5)); G.ekle([p+M@V(*q)*b for q in ((-1,0,-.5),(.2,.12,-1.1),(1,0,.1),(.1,-.1,1.2))],[(0,1,2,3)],E(C[k % 5] if k % 3 else "e8dcf4",.75 if k % 3 else .3),False)
    G.tas((14.2,0,.3),(2.6,5.,.6),T); G.tas((14.6,0,.9),(1.6,3.2,.6),"8a6434",oyna=.05); [G.boru([V(14.8,s*1.6,1.2),V(14.8,s*1.9,3.),V(14.8,s*1.1,4.6)],[.16,.12,.02],E("a87c44"),5) for s in (-1,1)]; yerlestir(G, lambda g: kristal(g,1.1,"ffb84a",.6), (14.7,0,1.2)); engel((14.3,0),2.2)
    yildizlar(G,160,"ffd8f0"); daglar(G,"3c1c4a",78,20,12); koridor(G,"4e3c58","40324e",isik="ff7ac0"); [yerlestir(G, lambda g: kristal(g,.55,C[int(abs(x)+s) % 5],.4), (x,s*2.7,0), x*30) for x in (-28,-24,-20) for s in (-1,1)]
    return dict(ad="Kırık Ayna Katedrali", kapi="vitray", gok=("1a0c2c","7a2c5c"), sis=("5a2450",17,85,.8), gunes=((.5,-.4,.75),"ffc8e0",1.0), ortam="6a4a80", toz="ff9ad0")
ARENALAR = dict(katedral=katedral, aybahcesi=aybahcesi, orman=orman, saatkulesi=saatkulesi, tapinak=tapinak, aynakatedrali=aynakatedrali)
Q = 300.
def paket(G, Q=300.):
    P, R, I = [], [], []; V_ = np.array(G.v); es = {}
    for n, (f, m, sm) in enumerate(zip(G.f, G.m, G.sm)):
        c = [int(min(1,max(0,x))*255+.5) for x in m[0]]+[int(min(255,m[1]*120))]; d = []
        for v in f:
            k = (v, *c) if sm else None
            if k in es and sm: d.append(es[k]); continue
            j = len(P); P.append(V_[v]); R.append(c); d.append(j)
            if sm: es[k] = j
        for i in range(1,len(f)-1): I += [d[0],d[i],d[i+1]]
    s = [np.clip(np.round(np.array(P)*Q),-32767,32767).astype(np.int16).tobytes(), np.array(R,np.uint8).tobytes(), np.array(I,np.uint32).tobytes()]; b = b""; o = []
    for x in s: x += b"\0"*(-len(x) % 4); o.append(len(b)); b += x
    return dict(v=len(P), n=len(I), p=o[0], c=o[1], i=o[2]), b
if __name__ == "__main__":
    os.makedirs(VERI, exist_ok=True); ar = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for ad in ar or ARENALAR:
        ISIKLAR.clear(); PARILTI.clear(); ENGEL.clear(); G = Sahne(); h = ARENALAR[ad](G); a, b1 = paket(G,h.get("q",Q)); k, b2 = paket(kanat(h["kapi"]),h.get("q",Q))
        for q in ("p","c","i"): k[q] += len(b1)
        h.update(id=ad, mesh=a, kanat=k, isik=[[round(x,3) for x in q] for q in ISIKLAR], parilti=[[round(x,3) for x in q] for q in PARILTI], engel=ENGEL)
        open(os.path.join(VERI,f"arena_{ad}.js"),"w",encoding="utf8").write(f"VERI[\"arena_{ad}\"]={{h:{json.dumps(h,ensure_ascii=False,separators=(',',':'))},b:\"{base64.b64encode(b1+b2).decode()}\"}};\n"); print(ad, a["n"]//3, "üçgen", len(b1)//1024, "KB", len(ISIKLAR), "ışık", flush=True)
