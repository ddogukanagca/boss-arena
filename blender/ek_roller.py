"""Ek roller: Simyacı ve Ozan (gerçek 3B çok açılı detay, sabit topoloji)."""
from cekirdek import *
from roller import *

TON.update({
    "pirinc": "3b2318 754a24 b57e38 e8be68",
    "kderi": "1b1018 392220 623c2e 8f6048",
    "gul": "360f28 732048 b23a64 e87492",
    "camyesil": "0c2824 185242 2e8c68 78d4a0",
})
ISIK.update({
    "zum1": "e2ffdc", "zum2": "68f58a", "zum3": "18a85c",
    "gul1": "ffe0ec", "gul2": "ff7aa8", "gul3": "c42d70",
})
ZUM = ("zum1", "zum2", "zum3")
GUL = ("gul1", "gul2", "gul3")

# ---------------- 3B yardımcılar (kameradan bağımsız) ----------------
def _dik(d, ref=V(0, 0, 1)):
    d = norm(d)
    r = ref if abs(np.dot(d, ref)) < .92 else V(1, 0, 0)
    u = norm(np.cross(r, d))
    v = norm(np.cross(d, u))
    return u, v

def _halka3d(G, c, nrm, r, kalin, mat, n=20, a0=0., a1=360., m=6):
    u, v = _dik(nrm)
    kapali = abs((a1 - a0) - 360.) < 1e-3
    cnt = n + 1
    H = []
    for k in range(cnt):
        t = math.radians(lerp(a0, a1, k / n))
        rad = u * math.cos(t) + v * math.sin(t)
        H.append((c + rad * r, rad, norm(nrm), kalin, kalin))
    G.loft(H, mat, m, True, kapak=not kapali)

def _yuzuk3d(G, c, nrm, r1, r2, mat, n=32, a0=0., a1=360.):
    u, v = _dik(nrm)
    P, F = [], []
    for k in range(n + 1):
        t = math.radians(lerp(a0, a1, k / n))
        q = u * math.cos(t) + v * math.sin(t)
        P += [c + q * r1, c + q * r2]
    for k in range(n):
        F.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    G.ekle(P, F, mat, False)

def _sutun3d(G, c, r, boy, renk, n=10):
    if r <= .005 or boy <= .02:
        return
    u, v = V(1, 0, 0), V(0, 1, 0)
    for m, kr, kh in ((renk[2], 1.0, 1.0), (renk[1], .64, .92), (renk[0], .30, .78)):
        H = []
        for s in (0., .25, .65, 1.):
            rk = max(.004, r * kr * (1.15 - .45 * s))
            H.append((c + V(0, 0, boy * kh * s), u, v, rk, rk))
        G.loft(H, m, n, True, kapak=False)

def _tuy3d(G, kok, yon, yan, boy, en, kalin, mat, n=7, egri=.18):
    d = norm(yon)
    y = norm(yan - d * np.dot(yan, d))
    k = norm(np.cross(d, y))
    P, F = [], []
    for i in range(n):
        s = i / (n - 1)
        w = max(.003, en * math.sin(math.pi * (s ** .72)) * (1 - .15 * s))
        tk = max(.002, kalin * (1 - .75 * s))
        p = kok + d * (boy * s) + k * (egri * boy * s * s)
        P += [p + y * w, p + k * tk, p - y * w, p - k * tk]
    for i in range(n - 1):
        for q in range(4):
            F.append((i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q))
    G.ekle(P, F, mat, True)

def _kivilcim3d(G, c, t, n, hiz, renk, tohum=0, omur=1., yer=2.8, px=2.5):
    if t < 0 or t > omur:
        return
    for i in range(n):
        a = rastgele(i, tohum) * 6.283
        el = (rastgele(i, tohum, 3) - .25) * 1.4
        h = hiz * (.4 + .6 * rastgele(i, tohum, 2))
        d = V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
        p = c + d * h * (1 - (1 - t) ** 2) + V(0, 0, -yer * t * t * .28)
        p[2] = max(p[2], .03)
        o = t / omur * (.7 + .5 * rastgele(i, 5))
        if o < 1:
            G.nokta(p, max(1.2, px * (1 - o) + .6), renk[min(len(renk) - 1, int(o * len(renk)))], 0.)

# ================= 9. SİMYACI =================
def simyaci():
    t = T(er=(.16, -.29, .08), sr=(54, -10, 0), el=(.24, .26, .14), sl=(72, 8, 0),
          ar=(.16, -.15, 0), al=(-.16, .15, 0), egim=11, kalca=(0, 0, .87), yaw=-26, bas=(4, 0, 0))
    sk = lambda P: Iskelet(P, .99, omuz=.195, kalcaE=.105)

    A = Hareket(t, [
        (0, {}),
        (2.2, dict(er=(-.22, -.32, .44), sr=(135, -16, 0), el=(.34, .20, .24), don=-36, egim=2, kalca=(-.08, 0, .84))),
        (3.2, dict(er=(-.26, -.33, .48), sr=(148, -18, 0), el=(.36, .18, .26), don=-42, egim=0, kalca=(-.09, 0, .83))),
        (4.6, dict(er=(.52, -.14, .28), sr=(12, 8, 0), el=(-.14, .30, .12), don=30, egim=20, kalca=(.16, 0, .82), ar=(.36, -.15, 0)), "i"),
        (5.8, dict(er=(.44, -.04, .06), sr=(-22, 14, 0), el=(-.22, .32, .10), don=38, egim=22, kalca=(.18, 0, .81), ar=(.38, -.15, 0)), "o"),
        (7.2, dict(er=(.40, -.06, .08), sr=(-20, 12, 0), el=(-.18, .30, .10), don=34, egim=20, kalca=(.16, 0, .82), ar=(.36, -.15, 0))),
        (9.6, {}),
    ])
    S = Hareket(t, [
        (0, {}),
        (2.4, dict(er=(-.16, -.34, .38), el=(-.10, .34, .36), sr=(125, -12, 0), don=-28, egim=4, kalca=(-.10, 0, .80), bas=(-6, 0, 0))),
        (4.2, dict(er=(-.24, -.36, .54), el=(.24, .26, .42), sr=(150, -14, 0), don=-42, egim=-4, kalca=(-.14, 0, .78), bas=(-10, 0, 0))),
        (5.8, dict(er=(.54, -.12, .44), el=(-.18, .34, .18), sr=(36, 8, 0), don=32, egim=18, kalca=(.20, 0, .84), ar=(.44, -.15, 0)), "i"),
        (7.2, dict(er=(.46, -.02, .16), el=(-.24, .34, .14), sr=(-8, 12, 0), don=38, egim=24, kalca=(.22, 0, .80), ar=(.46, -.15, 0)), "o"),
        (10.2, dict(er=(.42, -.06, .18), el=(-.20, .32, .16), sr=(-6, 10, 0), don=32, egim=20, kalca=(.18, 0, .82), ar=(.42, -.15, 0))),
        (13.6, {}),
    ])
    U = Hareket(t, [
        (0, {}),
        (2.6, dict(er=(.10, -.32, .50), el=(.10, .32, .50), sr=(102, -8, 0), egim=-4, kalca=(-.04, 0, .82), ar=(.24, -.18, 0), al=(-.24, .18, 0), bas=(-10, 0, 0))),
        (5.4, dict(er=(.06, -.30, .66), el=(.06, .30, .66), sr=(96, -6, 0), egim=-10, kalca=(-.04, 0, .90), ar=(.26, -.18, 0), al=(-.26, .18, 0), bas=(-16, 0, 0))),
        (7.4, dict(er=(.04, -.30, .70), el=(.04, .30, .70), sr=(94, -6, 0), egim=-12, kalca=(-.04, 0, .91), ar=(.26, -.18, 0), al=(-.26, .18, 0), bas=(-18, 0, 0))),
        (9.0, dict(er=(.42, -.24, -.04), el=(.42, .24, -.04), sr=(-24, 0, 0), egim=32, kalca=(.14, 0, .68), ar=(.38, -.18, 0), al=(-.22, .18, 0), bas=(12, 0, 0)), "i"),
        (14.0, dict(er=(.42, -.24, -.06), el=(.42, .24, -.06), sr=(-26, 0, 0), egim=32, kalca=(.14, 0, .67), ar=(.38, -.18, 0), al=(-.22, .18, 0), bas=(10, 0, 0))),
        (17.6, {}),
    ])
    H = dict(
        idle=bosta(t, .015, .014),
        run=kosu(t, 20, .40, kolR=(.16, -.29, .10), kolL=(.22, .27, .14), sr=(50, -10, 0), kalk=.24),
        attack=A, skill=S, ulti=U,
    )

    def _sise(G, c, ax, r, mat_ic="zum2", mat_par="zum1"):
        ax = norm(ax)
        G.kure(c, r, "camyesil", n=9, m=6)
        G.kure(c - ax * (r * .14), r * .76, mat_ic, n=8, m=5)
        G.kure(c + ax * (r * .12), r * .36, mat_par, n=6, m=4)
        G.boru([c + ax * (r * .75), c + ax * (r * 1.55)], [r * .42, r * .34], "camyesil", 7)
        _halka3d(G, c + ax * (r * 1.15), ax, r * .44, r * .11, "pirinc", 10, m=5)
        G.boru([c + ax * (r * 1.48), c + ax * (r * 1.92)], [r * .30, r * .34], "ahsap", 6)

    def ciz(G, I, an, f, B):
        o = I.o
        # bacaklar ve pirinç tokalı çizmeler
        bacaklar(G, I, "siyah", "kderi", .98)
        for z, a in ((I.zR, I.aR), (I.zL, I.aL)):
            G.kure(z + I.Rk @ V(.03, 0, 0) * o, V(.068, .062, .068) * o, "pirinc", I.Rk)
            G.boru([lerp(z, a, .18), lerp(z, a, .82)], [.068 * o, .054 * o], "kderi", 8)
            G.boru([lerp(z, a, .22), lerp(z, a, .30)], [.074 * o, .074 * o], "pirinc", 8)

        # uzun deri simyacı paltosu (önü hafif açık, arkası tam detaylı)
        sal = V(-.10 if an == "run" else -.02, 0, 0)
        etek(G, I, "kderi", .58, (.13, .16), (.26, .29), n=20, satir=7, sal=sal,
             aciklik=lambda a, q: math.cos(a) > .76 and q > .22, dalga=.025)
        G.levha(B["kuyrukL"], "kderi")
        G.levha(B["kuyrukR"], "kderi")

        # gövde, iç yelek, kemer, çapraz kayış ve şişeler
        govde(G, I, "kderi", .98, 1.0, "deri")
        G.loft([(lerp(I.K, I.G, q), I.Rg[:, 0], I.Rg[:, 1], a * o, b * o)
                for q, a, b in ((.14, .118, .150), (.50, .128, .166), (.84, .125, .178), (1.0, .088, .125))], "kderi", 12)
        G.kutu(I.k(.128, 0, .04), V(.04, .078, .078) * o, "pirinc", I.Rk)
        # kemer etrafında 6 minik iksir şişesi (yanlar ve arka dahil)
        for k, (ang, icm) in enumerate(((1.1, "zum2"), (1.6, "ates2"), (2.15, "mor2"), (-1.1, "zum2"), (-1.65, "cam2"), (-2.2, "ates2"))):
            p = I.k(math.cos(ang) * .165, math.sin(ang) * .185, .02)
            _sise(G, p + V(0, 0, -.045 * o), V(0, 0, 1), .030 * o, icm, "w")

        # çapraz göğüs-sırt iksir bandolieri
        band = [I.g(.12, .12, .03), I.g(.14, .02, -.12), I.g(.13, -.11, -.26), I.k(.04, -.16, .06),
                I.k(-.13, -.12, .08), I.g(-.14, .0, -.16), I.g(-.11, .12, .02)]
        G.boru(band, .020 * o, "deri", 6)
        for k, idx in enumerate((1, 2)):
            p = band[idx] + I.Rg @ V(.032, 0, 0) * o
            _sise(G, p, I.Rg @ V(.15, -.25, 1), .028 * o, "zum2" if k == 0 else "cam2", "zum1")

        # yüksek koruyucu simyacı yakası ve omuz pelerini
        G.loft([(I.g(-.01, 0, z), I.Rg[:, 0], I.Rg[:, 1], rx * o, ry * o)
                for z, rx, ry in ((-.02, .145, .185), (.04, .135, .165), (.11, .148, .162))], "kderi", 14, kapak=False)
        _halka3d(G, I.g(-.01, 0, .105), I.Rg[:, 2], .154 * o, .014 * o, "pirinc", 16, m=5)

        # ---- PIRINÇ SIRT TANKI + PARLAYAN YEŞİL BORU (ARKA GÖRÜNÜM ODAĞI) ----
        tm = I.g(-.21, 0, -.14)
        R = I.Rg
        # sırt bağlantı plakası ve çift omuz kayışı
        G.kutu(I.g(-.13, 0, -.14), V(.045, .24, .34) * o, "kderi", R)
        for y in (-1, 1):
            G.boru([I.g(-.12, y * .10, .02), I.g(.02, y * .11, .05), I.g(.13, y * .10, -.04), I.g(.12, y * .11, -.24)], .020 * o, "deri", 5)
        # ana cam basınç tankı ve pirinç başlıklar
        G.loft([(tm + R @ V(0, 0, z) * o, R[:, 0], R[:, 1], .092 * o, .092 * o) for z in (-.17, .17)], "camyesil", 14)
        # içindeki parlayan zümrüt sıvı ve sabit topolojili kabarcıklar
        G.loft([(tm + R @ V(0, 0, z) * o, R[:, 0], R[:, 1], .074 * o, .074 * o) for z in (-.155, .125)], "zum2", 12)
        for k in range(3):
            bz = -.11 + ((f * .09 + k * .33) % 1.0) * .20
            G.kure(tm + R @ V(.022 * math.cos(k * 2.1), .028 * math.sin(k * 2.1), bz) * o, .022 * o, "zum1", R, n=6, m=4)
        for z, sgn in ((-.17, -1), (.17, 1)):
            G.kure(tm + R @ V(0, 0, z) * o, V(.102, .102, .055) * o, "pirinc", R,
                   alt=-1. if sgn < 0 else -.05, ust=.05 if sgn < 0 else 1., n=12, m=5)
            _halka3d(G, tm + R @ V(0, 0, z * .95) * o, R[:, 2], .104 * o, .016 * o, "altin", 14, m=5)
        # tank kafesi (4 dikey pirinç çubuk)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            off = R @ V(math.cos(a) * .100, math.sin(a) * .100, 0) * o
            G.boru([tm + off - R[:, 2] * .17 * o, tm + off + R[:, 2] * .17 * o], .012 * o, "pirinc", 5)
        # üst vana çarkı ve yan mini tüpler
        G.boru([tm + R @ V(0, 0, .21) * o, tm + R @ V(0, 0, .27) * o], .016 * o, "pirinc", 6)
        _halka3d(G, tm + R @ V(0, 0, .275) * o, R[:, 2], .055 * o, .011 * o, "altin", 12, m=5)
        for y in (-1, 1):
            sc = tm + R @ V(.02, y * .135, -.03) * o
            G.loft([(sc + R @ V(0, 0, z) * o, R[:, 0], R[:, 1], .038 * o, .038 * o) for z in (-.11, .10)], "pirinc", 10)
            G.kure(sc + R @ V(0, 0, .10) * o, .038 * o, "altin", R, n=8, m=5)
            G.kure(sc + R @ V(0, 0, -.11) * o, .038 * o, "kcelik", R, n=8, m=5)

        # parlayan yeşil besleme borusu (tanktan sağ omuz üstünden sağ kola/bele)
        b_pts = [
            tm + R @ V(.0, -.09, .14) * o,
            I.g(-.18, -.18, .06),
            I.g(-.05, -.22, .11),
            I.g(.06, -.21, .03),
            lerp(I.oR, I.dR, .45) + R @ V(-.04, -.07, .02) * o,
            lerp(I.dR, I.hR, .35) + R @ V(-.02, -.06, .01) * o,
            lerp(I.dR, I.hR, .82) + R @ V(0, -.04, .01) * o,
        ]
        G.boru(b_pts, .022 * o, "zum2", 7)
        for idx in (1, 3, 5):
            G.kure(b_pts[idx], .030 * o, "pirinc", n=7, m=5)

        # kollar, zırhlı eldivenler, omuzluk
        kollar(G, I, "kderi", "siyah", "kderi", .96)
        omuzluk(G, I, "R", "pirinc", .95, 2, "altin")
        omuzluk(G, I, "L", "kderi", .88, 2, "pirinc")
        for d_, h_ in ((I.dR, I.hR), (I.dL, I.hL)):
            u = norm(h_ - d_)
            G.boru([lerp(d_, h_, .50), lerp(d_, h_, .90)], [.066 * o, .054 * o], "kderi", 8)
            _halka3d(G, lerp(d_, h_, .54), u, .068 * o, .012 * o, "pirinc", 10, m=5)
        # sağ eldeki iksir şişesi (her kare sabit topoloji)
        _sise(G, I.hR + I.wr * (.08 * o), I.wr, .072 * o, "zum2", "zum1")

        # kafa, saç, maske ve pirinç gözlük
        kafa(G, I, "ten", "siyah", 1.05)
        sac(G, I, "sackara", 1.05)
        # yüz maskesi (çene-ağız koruyucu + filtre)
        G.kure(I.b(.082, 0, -.058), V(.088, .092, .068) * o, "kderi", I.Rb)
        for y in (-1, 1):
            G.boru([I.b(.095, y * .065, -.058), I.b(.125, y * .095, -.068)], [.028 * o, .024 * o], "pirinc", 7)
        # başı arkadan saran deri gözlük kayışı ve arka toka
        _halka3d(G, I.b(-.008, 0, .022), I.Rb[:, 2], .136 * o, .016 * o, "kderi", 16, m=5)
        G.kutu(I.b(-.142, 0, .022), V(.026, .048, .044) * o, "pirinc", I.Rb)
        # pirinç simyacı gözlüğü (çift 3B mercek + zümrüt cam)
        G.boru([I.b(.135, -.022, .026), I.b(.135, .022, .026)], .012 * o, "pirinc", 5)
        for y, r_m in ((-.050, .046), (.050, .042)):
            c = I.b(.112, y, .026)
            ax = I.Rb[:, 0]
            G.loft([(c + ax * z * o, I.Rb[:, 1], I.Rb[:, 2], r_m * o, r_m * o) for z in (-.01, .038)], "pirinc", 12)
            G.kure(c + ax * (.034 * o), V(.018, r_m * .82, r_m * .82) * o, "zum2", I.Rb, n=10, m=5)
            G.kure(c + ax * (.044 * o) + I.Rb[:, 2] * (.012 * o), .012 * o, "zum1", I.Rb, n=6, m=4)
        # sağ gözde ikincil büyüteç halkası
        _halka3d(G, I.b(.162, -.050, .026), I.Rb[:, 0], .032 * o, .009 * o, "altin", 10, m=5)

    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f, 4.4, 6.8)
            if 0 <= q <= 1:
                p = V(.50 + 1.15 * q, -.10 * (1 - q), 1.32 + .42 * math.sin(math.pi * q) - .98 * q)
                G.kure(p, .085, "zum2", n=8, m=5)
                G.kure(p, .050, "zum1", n=6, m=4)
                for k in range(5):
                    qs = max(0., q - .07 * (k + 1))
                    ps = V(.50 + 1.15 * qs, -.10 * (1 - qs), 1.32 + .42 * math.sin(math.pi * qs) - .98 * qs)
                    G.disk(ps, .075 * (1 - k / 6), ZUM[min(2, k // 2 + 1)], 0., 8)
            q2 = prog(f, 6.5, 9.6)
            if 0 <= q2 <= 1:
                c = V(1.65, 0, .18)
                G.halka(V(1.65, 0, .03), .72 * q2 * .68, .72 * q2 + .04, "zum2", True, n=28)
                G.halka(V(1.65, 0, .04), .55 * q2 * .85, .55 * q2 + .02, "zum1", True, n=24)
                if q2 < .55:
                    G.kure(c + V(0, 0, .18 * q2), .34 * (1 - q2), "zum2", n=10, m=6)
                _kivilcim3d(G, c, q2, 16, 1.1, ZUM, 11)

        if an == "skill":
            # Zümrüt Alev: dev şişe fırlatılır ve 3B zümrüt alev çemberi tutuşur
            q = prog(f, 5.4, 7.3)
            if 0 <= q <= 1:
                p = V(.50 + 1.05 * q, 0, 1.48 + .65 * math.sin(math.pi * q) - 1.32 * q)
                G.kure(p, .13, "zum2", n=10, m=6)
                G.kure(p, .075, "zum1", n=8, m=5)
            q2 = prog(f, 7.1, 13.4)
            if 0 <= q2 <= 1:
                cx = 1.55
                b = math.sin(math.pi * min(1., q2 * 1.15 + .08))
                r_alan = 1.05 * min(1., q2 * 2.5)
                G.halka(V(cx, 0, .03), r_alan * .76, r_alan, "zum2", True, n=36)
                G.halka(V(cx, 0, .04), r_alan * .42, r_alan * .52, "zum3", True, n=28)
                _sutun3d(G, V(cx, 0, .02), .26 * b, 1.45 * b, ZUM, 10)
                for k in range(6):
                    a = k * math.pi / 3 + f * .14
                    px, py = cx + math.cos(a) * .72 * min(1., q2 * 2.2), math.sin(a) * .72 * min(1., q2 * 2.2)
                    hk = (.85 + .35 * math.sin(f * 1.8 + k)) * b
                    _sutun3d(G, V(px, py, .02), .16 * b, hk, ZUM, 8)
                _kivilcim3d(G, V(cx, 0, .25), q2, 22, 1.45, ZUM, 21)

        if an == "ulti":
            # Zincirleme Kazan: 3B simya çemberi, merkez kazan ve 360° zincirleme patlamalar
            if 1.0 < f < 16.5:
                sc = min(1., (f - 1.) / 3.) * min(1., (16.5 - f) / 2.2)
                muhur(G, V(.55, 0, .03), 1.45 * sc, f * .22, ZUM, True, 4)
            if f < 9.0:
                for k in range(18):
                    q = (rastgele(k, 7) + f * .15) % 1.
                    a = k * 2.39 + f * .35
                    r = 1.25 * (1 - q * .55)
                    G.nokta(V(.55 + math.cos(a) * r, math.sin(a) * r, 2.0 * q), 3.0 * (1 - q) + .8, ZUM[k % 3], 0.)
            qc = prog(f, 8.6, 16.6)
            if 0 <= qc <= 1:
                cx = 1.05
                b = math.sin(math.pi * min(1., qc * 1.15 + .10))
                # 3B hayalet kazan gövdesi ve taşan zümrüt sütun
                if b > .05:
                    G.loft([(V(cx, 0, z), V(1, 0, 0), V(0, 1, 0), r * b, r * b)
                            for z, r in ((.02, .38), (.26, .52), (.54, .44), (.66, .50))], "zum3", 14, True, False)
                    _halka3d(G, V(cx, 0, .66), V(0, 0, 1), .50 * b, .045 * b + .005, "altin2", 16, m=5)
                _sutun3d(G, V(cx, 0, .35), .36 * b, 2.55 * b, ZUM, 12)
                yerdalga(G, cx, qc, 1.75, ZUM)
                # 6 zincirleme patlama 360 derece etrafta
                for k in range(6):
                    t0 = 9.4 + k * .75
                    qk = prog(f, t0, t0 + 4.4)
                    a = k * math.pi / 3 + .35
                    px, py = cx + math.cos(a) * 1.25, math.sin(a) * 1.25
                    if 0 <= qk <= 1:
                        bk = math.sin(math.pi * min(1., qk * 1.05 + .12))
                        G.boru([V(cx, 0, .58), lerp(V(cx, 0, .58), V(px, py, .45), .5) + V(0, 0, .42), V(px, py, .12)],
                               [.04 * bk + .005, .06 * bk + .005, .04 * bk + .005], "zum1", 5)
                        _sutun3d(G, V(px, py, .02), .26 * bk, 1.95 * bk, ZUM if k % 2 == 0 else ALTIN, 9)
                        G.halka(V(px, py, .03), .65 * qk * .70, .65 * qk + .04, "zum2", True, n=22)
                        _kivilcim3d(G, V(px, py, .3), qk, 10, 1.25, ZUM, 30 + k)

    def kuyruk(yan):
        def fn(H, r):
            def u(f):
                I = sk(H(f))
                return [I.k(-.13, yan * (.03 + .09 * q), .04) for q in (0., .5, 1.)]
            return Kumas(u, 8, .58, V(-9 if r else -1.5, yan * .6, 1.4 if r else .3), .08, govde_carp(sk, H, .15))
        return fn

    rol("simyaci", ad="Simyacı", acik="İksir şişeleri fırlatır, alanı zümrüt alevle yakar.",
        skill="Zümrüt Alev", ulti="Zincirleme Kazan", renk="#68f58a",
        sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(kuyrukL=kuyruk(1), kuyrukR=kuyruk(-1)))
simyaci()

# ================= 10. OZAN =================
def ozan():
    t = T(er=(.28, -.16, .14), sr=(62, 18, 0), el=(.26, .20, .24), sl=(78, -14, 0),
          ar=(.14, -.13, 0), al=(-.14, .13, 0), egim=3, kalca=(0, 0, .89), yaw=-28, bas=(2, 0, 0))
    sk = lambda P: Iskelet(P, .98, omuz=.175, kalcaE=.095)

    def bosta_ozan(T0):
        b0 = bosta(T0, .016, .014)
        def h(f):
            P = b0(f)
            s = math.sin(f / 8 * 4 * math.pi)
            P["er"] = P["er"] + V(.03 * s, -.02 * s, .035 * math.cos(f / 8 * 4 * math.pi))
            P["don"] += 3.5 * math.sin(f / 8 * 2 * math.pi)
            return P
        return h

    A = Hareket(t, [
        (0, {}),
        (2.0, dict(er=(.18, -.28, .22), el=(.32, .16, .30), don=-22, egim=-2, kalca=(-.05, 0, .88))),
        (3.2, dict(er=(.24, -.04, .14), el=(.34, .14, .32), don=-12, egim=0, kalca=(-.04, 0, .89))),
        (4.8, dict(er=(.46, -.34, .34), el=(.30, .20, .28), don=26, egim=10, kalca=(.10, 0, .88), ar=(.28, -.13, 0)), "i"),
        (6.4, dict(er=(.44, -.36, .32), el=(.28, .22, .26), don=28, egim=10, kalca=(.10, 0, .88), ar=(.28, -.13, 0)), "o"),
        (9.6, {}),
    ])
    S = Hareket(t, [
        (0, {}),
        (2.6, dict(el=(.22, .20, .42), er=(.24, -.10, .32), don=-18, egim=-6, kalca=(-.06, 0, .92), bas=(-8, 0, 0))),
        (4.6, dict(el=(.24, .18, .50), er=(.26, -.02, .42), don=-24, egim=-10, kalca=(-.06, 0, .95), bas=(-12, 0, 0))),
        (6.2, dict(el=(.36, .16, .46), er=(.44, -.38, .44), don=28, egim=10, kalca=(.08, 0, .90), ar=(.26, -.13, 0)), "i"),
        (9.8, dict(el=(.34, .18, .44), er=(.42, -.38, .42), don=26, egim=8, kalca=(.08, 0, .90), ar=(.26, -.13, 0))),
        (13.6, {}),
    ])
    U = Hareket(t, [
        (0, {}),
        (3.0, dict(el=(.20, .24, .46), er=(.22, -.20, .42), egim=-8, kalca=(0, 0, 1.04), ar=(.06, -.10, .14), al=(-.10, .10, .12), tr=35, tl=38, bas=(-12, 0, 0))),
        (6.8, dict(el=(.14, .34, .60), er=(.14, -.34, .60), egim=-14, kalca=(0, 0, 1.22), ar=(.04, -.10, .32), al=(-.12, .10, .28), tr=44, tl=46, bas=(-18, 0, 0))),
        (9.6, dict(el=(.18, .28, .62), er=(.22, -.08, .50), egim=-12, kalca=(0, 0, 1.24), ar=(.04, -.10, .34), al=(-.12, .10, .30), tr=44, tl=46, bas=(-18, 0, 0))),
        (11.2, dict(el=(.34, .36, .34), er=(.42, -.44, .38), don=24, egim=12, kalca=(.06, 0, .92), ar=(.22, -.13, 0), al=(-.20, .13, 0), tr=0, tl=0, bas=(4, 0, 0)), "i"),
        (14.6, dict(el=(.34, .36, .34), er=(.42, -.44, .38), don=24, egim=10, kalca=(.06, 0, .91), ar=(.22, -.13, 0), al=(-.20, .13, 0), tr=0, tl=0)),
        (17.6, {}),
    ])
    H = dict(
        idle=bosta_ozan(t),
        run=kosu(t, 16, .38, kolL=(.24, .22, .22), kolR=(.16, -.28, .12), kalk=.22),
        attack=A, skill=S, ulti=U,
    )

    def _nota3d(G, c, s, aci, mat="altin2", mat2="gul1"):
        R = Rz(aci) @ Ry(10)
        G.kure(c, V(.09, .065, .072) * s, mat, R, n=9, m=6)
        sap = [c + R @ V(.07, 0, .02) * s, c + R @ V(.07, 0, .34) * s]
        G.boru(sap, .018 * s, mat, 6)
        bayrak = [sap[1], sap[1] + R @ V(.11, 0, -.05) * s, sap[1] + R @ V(.17, 0, -.15) * s, sap[1] + R @ V(.12, 0, -.23) * s]
        G.boru(bayrak, [.024 * s, .028 * s, .020 * s, .006 * s], mat2, 5)

    def ciz(G, I, an, f, B):
        o = I.o
        # çizmeler ve gül-kadife kıvrımlı konçlar
        bacaklar(G, I, "siyah", "kderi", .92)
        for z, a in ((I.zR, I.aR), (I.zL, I.aL)):
            G.boru([lerp(z, a, .16), lerp(z, a, .32)], [.072 * o, .060 * o], "gul", 9)
            G.boru([lerp(z, a, .14), lerp(z, a, .18)], [.076 * o, .074 * o], "altin", 9)

        # gül rengi kuyruklu ceket (önü açık peplum + iki uzun kırlangıç kuyruğu)
        etek(G, I, "gul", .34, (.118, .148), (.20, .23), n=18, satir=5,
             aciklik=lambda a, q: math.cos(a) > .32, sal=V(-.05 if an == "run" else -.01, 0, 0))
        G.levha(B["kuyrukL"], "gul")
        G.levha(B["kuyrukR"], "gul")
        # kuyruk altın şerit kenarları (sabit topoloji, kumaş kenarından)
        for key in ("kuyrukL", "kuyrukR"):
            g = B[key]
            G.boru([p for p in g[:, 0]], .012 * o, "altin", 5)
            G.boru([p for p in g[:, -1]], .012 * o, "altin", 5)

        # gövde, fırfırlı krem gömlek yakası, ön ve arka altın işlemeler
        govde(G, I, "gul", .92, .94, "altin")
        G.loft([(lerp(I.K, I.G, q) + I.Rg @ V(.03, 0, 0) * o, I.Rg[:, 0], I.Rg[:, 1], a * o, b * o)
                for q, a, b in ((.32, .082, .062), (.64, .108, .072), (.92, .092, .062))], "krem", 10)
        for y in (-1, 1):
            G.boru([I.g(.11, y * .065, -.02), I.g(.125, y * .075, -.16), I.k(.11, y * .06, .04)], .014 * o, "altin", 5)
        # arka sırt dikişi ve altın düğmeler
        G.boru([I.g(-.105, 0, .02), I.g(-.115, 0, -.18), I.k(-.115, 0, .06)], .013 * o, "altin", 5)
        for k in range(3):
            G.kure(I.k(-.12, -.035 + .035 * k, .05), .016 * o, "altin", n=6, m=4)
        # yüksek kraliyet yakası
        G.loft([(I.g(-.015, 0, z), I.Rg[:, 0], I.Rg[:, 1], rx * o, ry * o)
                for z, rx, ry in ((.0, .125, .155), (.085, .142, .165))], "gul", 14, kapak=False)
        _halka3d(G, I.g(-.015, 0, .085), I.Rg[:, 2], .152 * o, .012 * o, "altin", 16, m=5)
        # asimetrik omuz pelerini
        G.levha(B["pelerin"], "gul")
        G.boru([p for p in B["pelerin"][-1]], .013 * o, "altin", 5)

        # kollar, dantel manşetler ve altın omuz apoletleri
        kollar(G, I, "gul", "krem", "ten", .90)
        for d_, h_ in ((I.dR, I.hR), (I.dL, I.hL)):
            u = norm(h_ - d_)
            G.boru([lerp(d_, h_, .58), lerp(d_, h_, .88)], [.056 * o, .082 * o], "krem", 9)
            _halka3d(G, lerp(d_, h_, .62), u, .060 * o, .011 * o, "altin", 10, m=5)
        omuzluk(G, I, "L", "altin", .92, 2, "gul")
        omuzluk(G, I, "R", "gul", .82, 1, "altin")

        # kafa, saç ve geniş tüylü ozan şapkası
        kafa(G, I, "ten", "mor", 1.04)
        sac(G, I, "sackara", 1.04)
        R = I.Rb @ Ry(-11) @ Rx(7)
        sc = I.b(-.01, 0, .095)
        # geniş asimetrik şapka kenarı (solu yukarı kıvrık)
        h_brim = [(sc + R @ V(0, 0, dz) * o, R[:, 0], R[:, 1], s_r * o, s_r * .95 * o)
                  for s_r, dz in ((.155, .020), (.24, .012), (.335, -.018))]
        G.loft(h_brim, "gul", 18)
        # kenar altın şerit halkası
        _halka3d(G, sc + R @ V(0, 0, -.016) * o, R[:, 2], .332 * o, .013 * o, "altin", 22, m=5)
        # şapka tacı ve altın bant
        G.loft([(sc + R @ V(0, 0, z) * o, R[:, 0], R[:, 1], r * o, r * .95 * o)
                for z, r in ((.01, .155), (.08, .148), (.19, .125), (.24, .095))], "gul", 16)
        G.loft([(sc + R @ V(0, 0, z) * o, R[:, 0], R[:, 1], r * o, r * .95 * o)
                for z, r in ((.02, .160), (.068, .154))], "altin", 16)
        G.kure(sc + R @ V(.04, .145, .055) * o, .028 * o, "gul2", R, n=7, m=5)
        # görkemli 3B şapka tüyü (arkadan ve yandan net siluet)
        kok = sc + R @ V(.03, .145, .065) * o
        t_yon = R @ V(-.65, .36, .68)
        t_yan = R @ V(.20, .92, -.25)
        _tuy3d(G, kok, t_yon, t_yan, .48 * o, .092 * o, .022 * o, "beyaz", 9, .24)
        _tuy3d(G, kok + norm(t_yon) * (.04 * o), R @ V(-.72, .22, .56), t_yan, .36 * o, .062 * o, .016 * o, "pembe", 7, .20)

        # ---- ALTIN ARP-LAVTA (3B ENSTRÜMAN) ----
        lc = I.hL + I.Rg @ V(.04, -.04, -.04) * o
        # enstrüman gövde eksenleri: el-gövde yönünden temiz 3B çerçeve
        ax_u = norm(I.Rg @ V(.22, .55, .80))
        ax_f = norm(I.Rg @ V(.90, -.36, -.10))
        ax_f = norm(ax_f - ax_u * np.dot(ax_f, ax_u))
        ax_n = norm(np.cross(ax_f, ax_u))
        RL = np.column_stack([ax_f, ax_n, ax_u])
        # armut biçimli ses kutusu (altın kaburgalı ahşap gövde)
        G.kure(lc - ax_u * (.16 * o), V(.14, .078, .165) * o, "ahsap", RL, n=12, m=7)
        G.kure(lc - ax_u * (.16 * o) - ax_n * (.018 * o), V(.145, .072, .170) * o, "altin", RL, n=12, m=7)
        # ses deliği halkası (ön yüzde)
        _halka3d(G, lc - ax_u * (.14 * o) + ax_n * (.072 * o), ax_n, .052 * o, .011 * o, "altin", 14, m=5)
        G.kure(lc - ax_u * (.14 * o) + ax_n * (.066 * o), V(.044, .012, .044) * o, "siyah", RL, n=10, m=5)
        # S-kıvrımlı altın arp çerçevesi (sol ve sağ sütun + üst kemer)
        sol_kol = [lc + RL @ V(-.10, 0, -.04) * o, lc + RL @ V(-.16, 0, .14) * o,
                   lc + RL @ V(-.12, 0, .34) * o, lc + RL @ V(.02, 0, .44) * o]
        sag_kol = [lc + RL @ V(.11, 0, -.04) * o, lc + RL @ V(.18, 0, .12) * o,
                   lc + RL @ V(.15, 0, .30) * o, lc + RL @ V(.02, 0, .44) * o]
        G.boru(sol_kol, [.024 * o, .022 * o, .020 * o, .018 * o], "altin", 7)
        G.boru(sag_kol, [.024 * o, .022 * o, .020 * o, .018 * o], "altin", 7)
        G.kure(lc + RL @ V(.02, 0, .47) * o, .034 * o, "altin", RL, n=8, m=5)
        # 5 ışıldayan altın tel (her kare sabit topoloji)
        for k in range(5):
            q = -1. + 2. * k / 4.
            p0 = lc + RL @ V(.085 * q, .025, -.05) * o
            p1 = lc + RL @ V(.105 * q, .010, .36 - .04 * abs(q)) * o
            G.boru([p0, p1], .0055 * o, "altin1", 4)

    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f, 4.4, 8.6)
            if 0 <= q <= 1:
                x = .75 + 1.85 * q
                z = 1.24 + .10 * math.sin(q * 6.28)
                _yuzuk3d(G, V(x, 0, z), V(1, 0, 0), .18 + .16 * q, .23 + .16 * q, "gul2", 24)
                _yuzuk3d(G, V(x - .14, 0, z), V(1, 0, 0), .12 + .14 * q, .15 + .14 * q, "altin2", 20)
                _nota3d(G, V(x + .08, .12 * math.sin(q * 8), z), .55, f * 38, "altin1", "gul2")
            _kivilcim3d(G, V(.85, 0, 1.25), prog(f, 4.4, 7.6), 12, .9, GUL, 41)

        if an == "skill":
            # Ahenk Halkaları: 3B eğimli ve yatay genişleyen ses halkaları + dönen notalar
            q = prog(f, 5.6, 13.0)
            if 0 <= q <= 1:
                c = V(.15, 0, 1.05)
                for k, (nrm, col) in enumerate(((V(0, 0, 1), "gul2"), (V(.35, .25, 1), "altin2"),
                                                (V(-.3, .4, 1), "gul1"), (V(1, 0, .2), "altin1"))):
                    qk = prog(f, 5.6 + k * .7, 11.4 + k * .6)
                    if 0 <= qk <= 1:
                        r = .25 + 1.55 * (1 - (1 - qk) ** 2)
                        w = .085 * (1 - qk * .65) + .02
                        _yuzuk3d(G, c, nrm, r - w, r, col, 36)
                G.halka(V(.15, 0, .03), 1.5 * q * .82, 1.5 * q + .04, "altin2", True, n=40)
                for k in range(6):
                    a = k * math.pi / 3 + f * .45
                    r = .45 + 1.25 * min(1., q * 1.4)
                    z = .65 + .95 * (.5 + .5 * math.sin(f * .8 + k))
                    ns = .52 * math.sin(math.pi * min(1., q + .08))
                    if ns > .04:
                        _nota3d(G, V(.15 + math.cos(a) * r, math.sin(a) * r, z), ns,
                                math.degrees(a), "altin2" if k % 2 == 0 else "gul2", "w")
                _kivilcim3d(G, c, q, 20, 1.6, GUL, 52)

        if an == "ulti":
            # Büyük Kreşendo: çok katlı 3B dizek halkaları, 8 armonik ışık sütunu ve yükselen notalar
            if 1.5 < f < 16.8:
                sc = min(1., (f - 1.5) / 3.5) * min(1., (16.8 - f) / 2.2)
                if sc > .04:
                    for k, z in enumerate((.03, .55, 1.15, 1.75)):
                        r = (1.65 - .12 * k) * sc
                        G.halka(V(0, 0, z), r * .94, r, "altin2" if k % 2 == 0 else "gul2", True, n=44)
                    for k in range(8):
                        a = k * math.pi / 4 + f * .32
                        z = .35 + ((f * .12 + k * .125) % 1.) * 2.1
                        r = (1.15 + .25 * math.sin(f + k)) * sc
                        _nota3d(G, V(math.cos(a) * r, math.sin(a) * r, z), .58 * sc, math.degrees(a) + 90,
                                "altin1" if k % 2 else "gul1", "gul2")
            q = prog(f, 10.6, 17.2)
            if 0 <= q <= 1:
                b = math.sin(math.pi * min(1., q * 1.1 + .12))
                for k in range(3):
                    qk = prog(f, 10.6 + k * .8, 16.0 + k * .6)
                    if 0 <= qk <= 1:
                        r = 2.2 * (1 - (1 - qk) ** 2)
                        G.halka(V(0, 0, .04 + .04 * k), r * .88, r + .03, GUL[k], True, n=44)
                        _yuzuk3d(G, V(0, 0, 1.1), V(math.cos(k * 1.1), math.sin(k * 1.1), .6), r * .72, r * .72 + .07 * (1 - qk), ALTIN[k], 36)
                for k in range(8):
                    a = k * math.pi / 4
                    px, py = math.cos(a) * 1.55, math.sin(a) * 1.55
                    _sutun3d(G, V(px, py, .02), .19 * b, (2.4 + .45 * math.sin(k * 1.7 + f)) * b,
                             GUL if k % 2 == 0 else ALTIN, 8)
                _kivilcim3d(G, V(0, 0, 1.1), q, 26, 2.0, ALTIN, 63)

    def kuyruk(yan):
        def fn(H, r):
            def u(f):
                I = sk(H(f))
                return [I.k(-.12, yan * (.02 + .08 * q), .04) for q in (0., .5, 1.)]
            return Kumas(u, 9, .74, V(-10 if r else -1.8, yan * .7, 1.8 if r else .3), .10, govde_carp(sk, H, .15))
        return fn

    def pelerin(H, r):
        def u(f):
            I = sk(H(f))
            return [I.g(-.10 - .02 * abs(q), -.04 + .18 * q, .02) for q in np.linspace(0, 1, 6)]
        return Kumas(u, 8, .54, V(-9 if r else -1.6, 1.0, 1.4 if r else .2), .12, govde_carp(sk, H, .15))

    rol("ozan", ad="Ozan", acik="Altın arp-lavtasıyla ses halkaları ve yıkıcı akorlar yayar.",
        skill="Ahenk Halkaları", ulti="Büyük Kreşendo", renk="#ff7aa8",
        sk=sk, H=H, ciz=ciz, fx=fx, kumas=dict(kuyrukL=kuyruk(1), kuyrukR=kuyruk(-1), pelerin=pelerin))
ozan()
