"""Çekirdek: geometri üretici, iskelet çözücü, kumaş, piksel gölgelendirme, render.
Dünya: +X ileri (sağ), +Z yukarı, kamera -Y tarafında. Her kare sıfırdan mesh kurulur."""
import bpy, math, os, json
import numpy as np
PX = 0.0325                       # 1 piksel kaç birim
KLASOR = os.path.dirname(os.path.abspath(__file__))
V = lambda *a: np.array(a, float)
def norm(v):
    n = np.linalg.norm(v); return v / n if n > 1e-9 else v * 0
def Rx(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def lerp(a, b, t): return a + (b - a) * t
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def lin(c): return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
KAM_EGIM = 13
KAMERA = V(0, -math.cos(math.radians(KAM_EGIM)), math.sin(math.radians(KAM_EGIM)))  # kameraya doğru
KAM_UST = V(0, math.sin(math.radians(KAM_EGIM)), math.cos(math.radians(KAM_EGIM)))
SAG = V(1, 0, 0)

# ---------------- renkler: gölge, koyu, orta, açık ----------------
TON = {
 "ten": "5a2f3a a3604f dc9a73 f6cba0", "tenkoyu": "3a2030 70404a a5694f cf9468",
 "celik": "232a44 4a5878 8796b4 d8e4f2", "kcelik": "15182b 2b3350 4d5a80 8193b8",
 "altin": "54301f a0602a dda03c ffe08a", "deri": "2a1620 553028 8a5236 bd8050",
 "siyah": "0e0d1a 1c1b30 302f4c 515378", "kirmizi": "3a0f28 7c1a34 c2343c ee6e4c",
 "mavi": "161a48 28357e 3f62bd 6fa2ea", "yesil": "10281f 1d4c35 37804a 78b85a",
 "mor": "1e1240 3d2280 6c3fc0 a77bea", "beyaz": "565a86 969bc4 d4d6ea ffffff",
 "krem": "5d4a5c a08a80 d9c6a4 fff0cf", "camgobegi": "0b2c40 125a68 1f9a94 6be0c0",
 "sackizil": "431426 8c2c22 cf5a2a f79a4a", "sacsari": "5a3424 a86f2e e2b04a ffe892",
 "sacbeyaz": "4b4f7a 8c93bd c8cfe6 ffffff", "sackara": "0e0d1c 211f3a 3a3a60 646a96",
 "kemik": "3d3040 84705f c8b48c f3e8c4", "ahsap": "25141c 4c2c26 7b4c32 ab7a4a",
 "komur": "0d0a14 1d1722 342a36 57485a", "pas": "1d0e16 43202a 73383a a5604a",
 "yosun": "0e1a18 1d332a 365440 64804e", "kabuk": "120e16 2a2028 4a3a3c 766052",
 "ipek": "1c1838 3f3766 7a6ea6 bcb2dc", "kanat": "191436 3c2c68 6d55a4 a992dc",
 "buz": "20507e 3f8fca 8ad4f4 f0ffff", "tas": "1a1a28 33344a 575a74 868ba4",
 "pembe": "3f1440 84306a c85a92 f59cb8", "turuncu": "45182a 98382a dd6e30 ffb45a",
}
ISIK = {  # ışıyan (efekt) renkler
 "w": "ffffff", "ates1": "fff3b0", "ates2": "ffb52e", "ates3": "f2581d", "ates4": "9c1f2e",
 "buz1": "e8ffff", "buz2": "7fe0ff", "buz3": "2f8ff0", "mor1": "f3d9ff", "mor2": "c07bff", "mor3": "7a35e0",
 "altin1": "fffbd0", "altin2": "ffd95a", "altin3": "f09a24", "yes1": "e6ffc8", "yes2": "8cf07a", "yes3": "2fb070",
 "kan1": "ffd0d0", "kan2": "ff5468", "kan3": "b01848", "cam1": "dcfff4", "cam2": "58f0cc", "cam3": "16a090",
 "ay1": "f6ecff", "ay2": "c9b2ff", "ay3": "6f6ae0", "goz": "fffbe0", "duman": "4a4560", "duman2": "2e2a44", "kara": "0c0a18",
}
DISCIZGI = "130f20"

class Geo:
    """Yüz toplayıcı. Her yüz bir malzeme adı taşır."""
    def __init__(s): s.v, s.f, s.m, s.sm = [], [], [], []
    def ekle(s, pts, faces, mat, smooth=True):
        b = len(s.v); s.v.extend(np.asarray(pts, float).tolist())
        for f in faces: s.f.append([b + i for i in f]); s.m.append(mat); s.sm.append(smooth)
    # --- gövde parçaları
    def loft(s, halka, mat, n=10, smooth=True, kapak=True):
        """halka: [(merkez, eksenA, eksenB, ra, rb)]"""
        P, F = [], []
        for c, a, b, ra, rb in halka:
            for k in range(n):
                t = 2 * math.pi * k / n; P.append(c + a * math.cos(t) * ra + b * math.sin(t) * rb)
        for i in range(len(halka) - 1):
            for k in range(n):
                k2 = (k + 1) % n; F.append((i*n+k, i*n+k2, (i+1)*n+k2, (i+1)*n+k))
        if kapak: F.append(tuple(range(n))[::-1]); F.append(tuple((len(halka)-1)*n + k for k in range(n)))
        s.ekle(P, F, mat, smooth)
    def boru(s, pts, rr, mat, n=8, yassi=1.0, ust=None, smooth=True):
        pts = [np.asarray(p, float) for p in pts]; H = []
        for i, p in enumerate(pts):
            d = norm(pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)])
            u = ust if ust is not None else (V(0,1,0) if abs(d[1]) < .9 else V(1,0,0))
            a = norm(np.cross(u, d)); b = norm(np.cross(d, a)); r = rr[i] if hasattr(rr, "__len__") else rr
            H.append((p, a, b, r, r * yassi))
        s.loft(H, mat, n, smooth)
    def uzuv(s, a, b, ra, rb, mat, sis=1.15, n=8):
        s.boru([a, lerp(a, b, .3), lerp(a, b, .7), b], [ra, ra*sis, lerp(ra, rb, .65)*1.02, rb], mat, n)
    def kure(s, c, r, mat, R=np.eye(3), alt=-1.0, ust=1.0, n=10, m=7, smooth=True):
        r = np.ones(3) * r; H = []
        for i in range(m):
            z = lerp(alt, ust, i / (m - 1)); z = math.sin(lerp(math.asin(alt), math.asin(ust), i/(m-1)))
            q = max(math.sqrt(max(0, 1 - z*z)), .02); H.append((c + R @ V(0,0,z*r[2]), R[:,0], R[:,1], q*r[0], q*r[1]))
        s.loft(H, mat, n, smooth)
    def kutu(s, c, b, mat, R=np.eye(3), daral=1.0):
        b = np.asarray(b) / 2; P = []
        for z in (-1, 1):
            k = daral if z > 0 else 1
            for x, y in ((-1,-1),(1,-1),(1,1),(-1,1)): P.append(c + R @ (V(x*k, y*k, z) * b))
        s.ekle(P, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], mat, False)
    def bicak(s, a, d, g, boy, en, mat, kalin=.25, uc=.2, egri=0., mat2=None):
        """Kılıç gövdesi: a kök, d yön, g genişlik ekseni. Ortası sırtlı, ucu sivri."""
        k = np.cross(d, g); N = 9; P = []; F = []
        for i in range(N):
            t = i / (N - 1); w = en * (1 if t < 1 - uc else max((1 - t) / uc, 0)); c = a + d*boy*t + g*egri*t*t
            P += [c + g*w, c + k*w*kalin, c - g*w, c - k*w*kalin]
        for i in range(N - 1):
            for q in range(4): F.append((i*4+q, i*4+(q+1)%4, i*4+4+(q+1)%4, i*4+4+q))
        s.ekle(P, F[::1], mat, False)
    def levha(s, izgara, mat, kalin=.0, tirtik=None):
        """Kumaş ızgarası [satır][sütun]. tirtik: yüz silme fonksiyonu (satır, sütun)."""
        g = np.asarray(izgara); R, C, _ = g.shape; F = []
        for i in range(R-1):
            for j in range(C-1):
                if tirtik and tirtik(i, j): continue
                F.append((i*C+j, i*C+j+1, (i+1)*C+j+1, (i+1)*C+j))
        s.ekle(g.reshape(-1, 3), F, mat, True)
    # --- efektler (kameraya dönük, ışıyan)
    def disk(s, c, r, mat, on=.0, n=14, bas=1.0):
        P = [c + KAMERA*on + SAG*math.cos(2*math.pi*k/n)*r + KAM_UST*math.sin(2*math.pi*k/n)*r*bas for k in range(n)]
        s.ekle(P, [tuple(range(n))], mat, False)
    def kuresel(s, c, r, renk, on=.3):
        for i, (m, k) in enumerate(zip(renk, (1, .68, .36))): s.disk(c, r*k, m, on + i*.03)
    def yildiz(s, c, r, mat, on=.5, kol=4, ic=.16, don=0):
        P = []
        for k in range(kol*2):
            a = don + math.pi*k/kol; q = r if k % 2 == 0 else r*ic
            P.append(c + KAMERA*on + SAG*math.cos(a)*q + KAM_UST*math.sin(a)*q)
        b = len(P); P.append(c + KAMERA*on); s.ekle(P, [(b, k, (k+1) % b) for k in range(b)], mat, False)
    def nokta(s, c, px, mat, on=.6):
        r = px*PX/2; P = [c + KAMERA*on + SAG*x*r + KAM_UST*z*r for x, z in ((-1,-1),(1,-1),(1,1),(-1,1))]
        s.ekle(P, [(0,1,2,3)], mat, False)
    def cizgi(s, a, b, w, mat, on=.4, sivri=True):
        d = b - a; y = norm(np.cross(KAMERA, d)) * w/2; o = KAMERA*on
        if sivri: m = lerp(a, b, .6); P = [a+o, m-y+o, b+o, m+y+o]
        else: P = [a-y+o, b-y+o, b+y+o, a+y+o]
        s.ekle(P, [(0,1,2,3)], mat, False)
    def halka(s, c, r1, r2, mat, duz=True, bas=1., a0=0, a1=360, n=40, on=0.):
        A, B = (V(1,0,0), V(0,1,0)) if duz else (SAG, KAM_UST); P = []; F = []
        for k in range(n+1):
            t = math.radians(lerp(a0, a1, k/n)); u = A*math.cos(t) + B*math.sin(t)*bas
            P += [c + u*r1 + KAMERA*on, c + u*r2 + KAMERA*on]
        for k in range(n): F.append((2*k, 2*k+1, 2*k+3, 2*k+2))
        s.ekle(P, F, mat, False)
    def seritci(s, dis, ic, renk, on=.15):
        """Kılıç izi: dis = uç noktaları (yeniden eskiye), ic = iç kenar. Geriye doğru incelir."""
        n = len(dis)
        if n < 2: return
        for q, (m, a, b) in enumerate(zip(renk, (0, .22, .55), (.24, .58, 1.))):
            P, F = [], []
            for i in range(n):
                k = 1 - i/(n-1); w = k**.7; D, I = dis[i], lerp(dis[i], ic[i], w)
                P += [lerp(D, I, a) + KAMERA*on, lerp(D, I, b) + KAMERA*on]
            for i in range(n-1): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
            s.ekle(P, F, m, False)

def rastgele(*k):
    v = math.sin(sum((i+1)*12.9898*x for i, x in enumerate(k)) + 4.1) * 43758.5453; return v - math.floor(v)
def kivilcim(G, c, t, n, hiz, renk, tohum=0, omur=1., yer=3., yon=None, yay=1., px=2.4):
    """t: patlamadan beri 0..1 arası ilerleme"""
    if t < 0 or t > omur: return
    for i in range(n):
        a = rastgele(i, tohum)*6.283; h = hiz*(.35 + .65*rastgele(i, tohum, 2)); d = SAG*math.cos(a)*yay + KAM_UST*math.sin(a)
        if yon is not None: d = norm(yon + d*yay*.7)
        p = c + d*h*(1-(1-t)**2) + V(0,0,-yer*t*t*.3); p[2] = max(p[2], .02)
        o = t/omur*(.7 + .5*rastgele(i, 5))
        if o < 1: G.nokta(p, max(1.2, px*(1-o)+.6), renk[min(len(renk)-1, int(o*len(renk)))])

# ---------------- poz ----------------
TEMEL = dict(kalca=V(0,0,.90), egim=6., don=0., yaw=-32., yan=0., bas=V(0,0,0), er=V(.22,-.30,.02), el=V(.20,.26,.06),
             sr=V(70,0,0), sl=V(70,0,0), ar=V(.10,-.15,0), al=V(-.12,.15,0), tr=0., tl=0., fx=0.)
EASE = {"s": lambda t: t*t*(3-2*t), "i": lambda t: t**2.4, "o": lambda t: 1-(1-t)**2.6, "l": lambda t: t}
class Hareket:
    """anahtarlar: [(kare, {değişenler}, ease)]; değerler temel pozun üstüne yazılır."""
    def __init__(s, temel, anahtar):
        s.k = []
        for a in anahtar:
            p = dict(temel); p.update({k: np.asarray(v, float) if hasattr(v, "__len__") else float(v) for k, v in a[1].items()})
            s.k.append((a[0], p, a[2] if len(a) > 2 else "s"))
    def __call__(s, f):
        K = s.k
        if f <= K[0][0]: return K[0][1]
        for i in range(len(K)-1):
            if f <= K[i+1][0]:
                t = EASE[K[i+1][2]]((f - K[i][0]) / (K[i+1][0] - K[i][0]))
                return {k: lerp(K[i][1][k], K[i+1][1][k], t) for k in K[i][1]}
        return K[-1][1]
class Akici(Hareket):
    """Hareket gibi, ama anahtarlarda durmaz: hız bir anahtardan ötekine taşınır (monoton kübik eğri). k: süreyi uzatır"""
    def __init__(s, temel, anahtar, k=1.):
        super().__init__(temel, anahtar); s.t = np.array([a[0]*k for a in s.k], float); s.e = {}
        for ad in s.k[0][1]:
            Y = np.array([np.asarray(a[1][ad], float) for a in s.k]); sk = Y.ndim == 1; Y = Y.reshape(len(Y), -1); h = np.diff(s.t)[:,None]; d = np.diff(Y, axis=0)/h; m = np.zeros_like(Y)
            if len(d) > 1:
                w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; ayni = d[1:]*d[:-1] > 1e-12; a, b = np.where(ayni, d[:-1], 1), np.where(ayni, d[1:], 1); m[1:-1] = np.where(ayni, (w1+w2)/(w1/a+w2/b), 0)
            s.e[ad] = (Y, m, sk)
    def __call__(s, f):
        f = min(max(f, s.t[0]), s.t[-1]); i = min(int(np.searchsorted(s.t, f, "right"))-1, len(s.t)-2); h = s.t[i+1]-s.t[i]; t = (f-s.t[i])/h; c = {}
        for ad, (Y, m, sk) in s.e.items(): v = (1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h*m[i+1]; c[ad] = float(v[0]) if sk else v
        return c
def yonv(s):
    """(dikey açı, yana açı): 0 ileri, 90 yukarı, 180 geri"""
    a, b = math.radians(s[0]), math.radians(s[1]); return V(math.cos(a)*math.cos(b), math.sin(b), math.sin(a)*math.cos(b))
def ik(a, hedef, l1, l2, kutup):
    d = hedef - a; L = np.linalg.norm(d); u = norm(d); L = min(max(L, abs(l1-l2)+.02), (l1+l2)*.995)
    x = (l1*l1 - l2*l2 + L*L) / (2*L); h = math.sqrt(max(l1*l1 - x*x, 0)); k = norm(kutup - u*np.dot(kutup, u))
    return a + u*x + k*h, a + u*L
class Iskelet:
    def __init__(s, P, o=1., govde=.50, omuz=.20, kol=(.29,.27), bacak=(.44,.44), kalcaE=.10, iki=None, dirsek=V(-.5,0,-1)):
        s.P = P; s.o = o; s.K = P["kalca"] * o
        s.Rk = Rz(P["yaw"] + P["don"]*.35) @ Ry(P["egim"]*.4) @ Rx(P["yan"])
        s.Rg = Rz(P["yaw"] + P["don"]) @ Ry(P["egim"]) @ Rx(P["yan"])
        b = P["bas"]; s.Rb = Rz(P["yaw"]*1.45 + P["don"]*.4 + b[1]) @ Ry(P["egim"]*.35 + b[0]) @ Rx(b[2])
        s.G = s.K + (s.Rk @ V(0,0,govde*.45) + s.Rg @ V(0,0,govde*.55)) * o      # omuz hizası
        s.B = s.G + (s.Rg @ V(.0,0,.05) + s.Rb @ V(.03,0,.17)) * o               # baş merkezi
        s.oR = s.G + s.Rg @ V(0,-omuz,-.03)*o; s.oL = s.G + s.Rg @ V(0,omuz,-.03)*o
        s.wr, s.wl = yonv(P["sr"]), yonv(P["sl"])
        hr = s.K + P["er"]*o; s.dR, s.hR = ik(s.oR, hr, kol[0]*o, kol[1]*o, dirsek + s.Rg@V(0,-.7,0))
        hl = s.K + P["el"]*o
        if iki is not None: hl = s.hR + s.wr*iki*o
        s.dL, s.hL = ik(s.oL, hl, kol[0]*o, kol[1]*o, dirsek + s.Rg@V(0,.7,0))
        s.kR = s.K + s.Rk @ V(0,-kalcaE,0)*o; s.kL = s.K + s.Rk @ V(0,kalcaE,0)*o
        ay = V(0,0,.09); on = norm(V(1,0,0)*.7 + s.Rk @ V(1,0,0))
        s.zR, s.aR = ik(s.kR, (P["ar"]+ay)*o, bacak[0]*o, bacak[1]*o, on + V(0,-.25,0)); s.zL, s.aL = ik(s.kL, (P["al"]+ay)*o, bacak[0]*o, bacak[1]*o, on + V(0,.25,0))
    def g(s, x, y, z): return s.G + s.Rg @ V(x,y,z)*s.o
    def b(s, x, y, z): return s.B + s.Rb @ V(x,y,z)*s.o
    def k(s, x, y, z): return s.K + s.Rk @ V(x,y,z)*s.o

def gen_eksen(d, tercih=None):
    """silahın yüzü kameraya baksın: genişlik ekseni d'ye ve kameraya dik"""
    return norm(np.cross(KAMERA, d))

# ---------------- kumaş ----------------
class Kumas:
    """Verlet pelerin/atkı: ust(f) -> [sütun] bağlantı noktaları"""
    def __init__(s, ust, satir, boy, ruzgar=V(0,0,0), yay=0., carp=None, geri=V(-1,0,0), donus=None, alt=.03, yercekim=9., tavan=None):
        s.tavan = tavan      # kumaş bağlandığı yerden en çok bu kadar yukarı uçabilir
        s.ust, s.n, s.l, s.w, s.yay, s.carp, s.geri, s.alt, s.gz = ust, satir, boy/(satir-1), ruzgar, yay, carp, geri, alt, yercekim
    def calistir(s, kareler, dongu, fps=12., alt=5):
        u0 = np.array(s.ust(0)); C = len(u0); mer = u0.mean(0)
        x = np.array([[u0[c] + (u0[c]-mer)*s.yay*i + (V(0,0,-1)*.9+s.geri*.35)*s.l*i for c in range(C)] for i in range(s.n)]); e = x.copy()
        tur = 4 if dongu else 1; on = 0 if dongu else 14; cik = []; dt = 1/fps/alt
        gen = [np.linalg.norm(u0[c+1]-u0[c]) for c in range(C-1)]; bos = 0
        for f in range(-on, kareler*tur):
            for q in range(alt):
                ff = max(0, f - 1 + (q+1)/alt); ff = ff % kareler if dongu else ff
                u = np.array(s.ust(ff)); v = (x - e) * .965; e = x.copy(); bos += dt
                tit = np.array([[math.sin(bos*7 - i*.9 + c*.8)*.5 for c in range(C)] for i in range(s.n)])[..., None] * V(.6,1,.3)
                w = s.w(ff) if callable(s.w) else s.w
                x = x + v + (V(0,0,-s.gz) + w + tit*(1.2 + np.linalg.norm(w)*.25)) * dt*dt
                for _ in range(7):
                    x[0] = u
                    for i in range(1, s.n):
                        d = x[i]-x[i-1]; L = np.linalg.norm(d, axis=1, keepdims=True)+1e-9; k = d*(1 - s.l/L)
                        if i == 1: x[i] -= k
                        else: x[i] -= k*.5; x[i-1] += k*.5
                        for c in range(C-1):
                            d = x[i,c+1]-x[i,c]; L = np.linalg.norm(d)+1e-9; h = gen[c]*(1+s.yay*i); k = d*(1-h/L)*.5; x[i,c] += k; x[i,c+1] -= k
                    if s.carp:
                        for c0, r in s.carp(ff):
                            d = x[1:]-c0; L = np.linalg.norm(d, axis=2, keepdims=True)+1e-9; x[1:] = np.where(L < r, c0 + d/L*r, x[1:])
                    x[...,2] = np.maximum(x[...,2], s.alt)
                    if s.tavan is not None: x[1:,:,2] = np.minimum(x[1:,:,2], u[:,2].max()+s.tavan)
            if f >= kareler*(tur-1): cik.append(x.copy())
        return cik
def etek(G, I, mat, boy, r0=(.15,.17), r1=(.30,.32), n=18, satir=6, merkez=None, sal=V(0,0,0), yirt=0., aciklik=None, tohum=0, dz=.02, dalga=.03):
    """Kalçadan inen kumaş; dizlere göre itilir, sal ile geride kalır."""
    g = []; o = I.o
    for i in range(satir):
        t = i/(satir-1); sr = []
        for j in range(n+1):
            a = 2*math.pi*j/n; y = lerp(V(*r0), V(*r1), t**.8)*(1+dalga*3*t*math.sin(a*4+tohum))
            R = I.Rk if t < .3 else lerp(I.Rk, Rz(I.P["yaw"]), min(1,(t-.3)*1.5))
            p = I.K + R @ V(math.cos(a)*y[0], math.sin(a)*y[1], dz)*o + V(0,0,-boy*t*o) + sal*t**1.6*o
            for k0, k1 in ((I.kR, I.zR), (I.zR, I.aR), (I.kL, I.zL), (I.zL, I.aL)):   # bacak itmesi
                if min(k0[2],k1[2])-.06*o < p[2] < max(k0[2],k1[2])+.06*o:
                    q = lerp(k0, k1, np.clip((k0[2]-p[2])/(k0[2]-k1[2]+1e-6), 0, 1)); d = (p-q)[:2]; m = .12*o
                    u = V(math.cos(a),math.sin(a)); u = (R@V(u[0],u[1],0))[:2]; fark = np.dot(q[:2]+u*m - p[:2], u)
                    if fark > 0: p[:2] += u*fark
            if yirt and i == satir-1: p[2] += boy*o*yirt*rastgele(j % n, tohum)
            p[2] = max(p[2], .02); sr.append(p)
        g.append(sr)
    G.levha(g, mat, tirtik=(lambda i, j: aciklik(2*math.pi*(j+.5)/n, i/(satir-1))) if aciklik else None)
    return np.array(g)

# ---------------- render ----------------
MAT = {}; SAHNE = {}
def malzeme(ad):
    if ad in MAT: return MAT[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
    if ad in ISIK: em.inputs[0].default_value = (*lin(hexrgb(ISIK[ad])), 1)
    else:
        t = [hexrgb(x) for x in TON[ad].split()]
        d = N.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1,1,1,1); s = N.new("ShaderNodeShaderToRGB"); L.new(d.outputs[0], s.inputs[0])
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements
        e[0].position, e[1].position = 0, .10; e.new(.40); e.new(.80)
        for i in range(4): e[i].color = (*lin(t[i]), 1)
        L.new(s.outputs[0], r.inputs[0])
        g = N.new("ShaderNodeNewGeometry"); dp = N.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = tuple(norm(V(-.85,.42,.36)))
        L.new(g.outputs["Normal"], dp.inputs[0]); gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .80; L.new(dp.outputs["Value"], gt.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(gt.outputs[0], mx.inputs[0]); L.new(r.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = (*lin(kenar(ad)), 1); L.new(mx.outputs[2], em.inputs[0])
    MAT[ad] = m; return m
def kenar(ad):
    t = hexrgb(TON[ad].split()[2]); c = hexrgb("8fc8ff"); return tuple(lerp(a, b, .5) for a, b in zip(t, c))
def kur():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; MAT.clear()
    s.render.engine = "BLENDER_EEVEE"; s.render.film_transparent = True; s.render.filter_size = .01; s.eevee.taa_render_samples = 1
    s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.image_settings.compression = 0
    c = bpy.data.cameras.new("k"); c.type = "ORTHO"; k = bpy.data.objects.new("k", c); s.collection.objects.link(k); s.camera = k
    k.rotation_euler = (math.radians(90-KAM_EGIM), 0, 0); c.clip_end = 100
    l = bpy.data.lights.new("g", "SUN"); l.energy = math.pi; l.angle = 0; g = bpy.data.objects.new("g", l); s.collection.objects.link(g)
    from mathutils import Vector
    g.rotation_euler = Vector((.50,-.62,.72)).to_track_quat("Z","Y").to_euler()
    SAHNE.update(s=s, k=k, c=c)
def oku(yol):
    im = bpy.data.images.load(yol, check_existing=False); im.colorspace_settings.name = "Non-Color"; w, h = im.size
    a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1].copy()
def yaz(a, yol):
    h, w, _ = a.shape; im = bpy.data.images.new("x", w, h, alpha=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); im.filepath_raw = yol; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
_pal = {}
def palet(mats):
    P, E = [], []
    for m in sorted(set(mats)):
        if m in ISIK: P.append(hexrgb(ISIK[m])); E.append(1)
        else:
            for x in TON[m].split(): P.append(hexrgb(x)); E.append(0)
            P.append(kenar(m)); E.append(0)
    return np.array(P), np.array(E)
GEC = os.path.join(os.environ.get("TEMP", "."), f"boss_render_{os.getpid()}.png")
def cek(G, W, H, alt=16, px=PX):
    s, k, c = SAHNE["s"], SAHNE["k"], SAHNE["c"]
    me = bpy.data.meshes.new("m"); me.from_pydata(G.v, [], G.f); ad = sorted(set(G.m)); ix = {m: i for i, m in enumerate(ad)}
    for m in ad: me.materials.append(malzeme(m))
    me.polygons.foreach_set("material_index", [ix[m] for m in G.m]); me.polygons.foreach_set("use_smooth", G.sm); me.update()
    ob = bpy.data.objects.new("o", me); s.collection.objects.link(ob)
    s.render.resolution_x, s.render.resolution_y = W, H; c.ortho_scale = max(W, H)*px
    k.location = tuple(KAM_UST*(H/2-alt)*px + KAMERA*40); s.render.filepath = GEC; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); a = oku(GEC)
    al = a[...,3] > .5; P, E = palet(G.m); d = ((a[...,None,:3]-P)**2).sum(-1); i = d.argmin(-1); o = np.zeros_like(a); o[al,:3] = P[i[al]]; o[al,3] = 1
    isik = al & (E[i] == 1); kati = al & ~isik
    # dış çizgi: katı piksellerin boş komşuları
    b = np.pad(kati, 1); kom = (b[:-2,1:-1] | b[2:,1:-1] | b[1:-1,:-2] | b[1:-1,2:]) & ~al; o[kom,:3] = hexrgb(DISCIZGI); o[kom,3] = 1
    g = np.zeros_like(o); g[isik] = o[isik]; return o, g
