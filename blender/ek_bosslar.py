"""Ek bosslar: Kırık Sarkaç, Uçurum Yılanı, Kırık Seraf (gerçek 3B çok açılı detay, sabit topoloji)."""
from cekirdek import *
from roller import *
from bosslar import *

TON.update({
    "pirinc": "3b2318 754a24 b57e38 e8be68",
    "yildizkumas": "0a0b1e 161a42 26306e 4a5da6",
    "abis": "08141e 122b3c 1f5062 468894",
    "karin": "2a2e38 56626a 8c9ca0 c8d6d2",
    "yuzgec": "0c2030 1a4658 348088 74c8c0",
    "prizma": "364068 6d7eb2 b2c6ea f2f8ff",
    "obsidyen": "0c0c16 1b1c2e 333652 5c6288",
    "vitray1": "400e26 8a1a38 d83248 ff7a6e",
    "vitray2": "121e54 24449c 447ce0 96c8ff",
    "vitray3": "4e2812 9c541a e4982a ffe47a",
    "vitray4": "26104a 522494 8e48d8 d29aff",
})
ISIK.update({
    "zaman1": "e6ffff", "zaman2": "64e8ff", "zaman3": "1e88c8",
    "abis1": "d8fff2", "abis2": "4ef0c8", "abis3": "148c8a",
    "priz1": "ffffff", "priz2": "c8ecff", "priz3": "7ca8ff",
    "vit1": "fff2c4", "vit2": "ff78a8", "vit3": "68a8ff",
})
ZAMAN = ("zaman1", "zaman2", "zaman3")
ABIS = ("abis1", "abis2", "abis3")
PRIZ = ("priz1", "priz2", "priz3")
VIT = ("vit1", "vit2", "vit3")

# ---------------- 3B yardımcılar (kameradan bağımsız) ----------------
def _dik(d, ref=V(0, 0, 1)):
    d = norm(d)
    r = ref if abs(np.dot(d, ref)) < .92 else V(1, 0, 0)
    u = norm(np.cross(r, d))
    v = norm(np.cross(d, u))
    return u, v

def _halka3d(G, c, nrm, r, kalin, mat, n=22, a0=0., a1=360., m=6, eksen=None):
    u, v = eksen if eksen is not None else _dik(nrm)
    kapali = abs((a1 - a0) - 360.) < 1e-3
    H = []
    for k in range(n + 1):
        t = math.radians(lerp(a0, a1, k / n))
        rad = u * math.cos(t) + v * math.sin(t)
        H.append((c + rad * r, rad, norm(nrm), kalin, kalin))
    G.loft(H, mat, m, True, kapak=not kapali)

def _yuzuk3d(G, c, nrm, r1, r2, mat, n=36, a0=0., a1=360.):
    u, v = _dik(nrm)
    P, F = [], []
    for k in range(n + 1):
        t = math.radians(lerp(a0, a1, k / n))
        q = u * math.cos(t) + v * math.sin(t)
        P += [c + q * r1, c + q * r2]
    for k in range(n):
        F.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    G.ekle(P, F, mat, False)

def _prizma(G, c, R, rx, ry, h, mat, n=6):
    """Çift sivri kristal prizma (yüzsüz baş, vitray kırıkları ve mızrak ucu)."""
    H = [
        (c - R[:, 2] * h, R[:, 0], R[:, 1], .003, .003),
        (c - R[:, 2] * (h * .28), R[:, 0], R[:, 1], rx * .85, ry * .85),
        (c + R[:, 2] * (h * .22), R[:, 0], R[:, 1], rx, ry),
        (c + R[:, 2] * h, R[:, 0], R[:, 1], .003, .003),
    ]
    G.loft(H, mat, n, False, kapak=False)

def _tuy3d(G, kok, yon, yan, boy, en, kalin, mat, n=7, egri=.12):
    """Gerçek 3B kalınlıklı vitray kanat tüyü (her yönden net görünür)."""
    d = norm(yon)
    y = norm(yan - d * np.dot(yan, d))
    k = norm(np.cross(d, y))
    P, F = [], []
    for i in range(n):
        s = i / (n - 1)
        w = max(.003, en * math.sin(math.pi * (s ** .68)) * (1.0 - .18 * s))
        tk = max(.002, kalin * (1.0 - .70 * s))
        p = kok + d * (boy * s) + k * (egri * boy * s * s)
        P += [p + y * w, p + k * tk, p - y * w, p - k * tk]
    for i in range(n - 1):
        for q in range(4):
            F.append((i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q))
    G.ekle(P, F, mat, False)

def _sutun3d(G, c, r, boy, renk, n=10):
    if r <= .006 or boy <= .03:
        return
    u, v = V(1, 0, 0), V(0, 1, 0)
    for m, kr, kh in ((renk[2], 1.0, 1.0), (renk[1], .64, .92), (renk[0], .30, .78)):
        H = []
        for s in (0., .25, .65, 1.):
            rk = max(.005, r * kr * (1.15 - .40 * s))
            H.append((c + V(0, 0, boy * kh * s), u, v, rk, rk))
        G.loft(H, m, n, True, kapak=False)

def _kivilcim3d(G, c, t, n, hiz, renk, tohum=0, omur=1., yer=2.8, px=2.8):
    if t < 0 or t > omur:
        return
    for i in range(n):
        a = rastgele(i, tohum) * 6.283
        el = (rastgele(i, tohum, 3) - .22) * 1.45
        h = hiz * (.4 + .6 * rastgele(i, tohum, 2))
        d = V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))
        p = c + d * h * (1 - (1 - t) ** 2) + V(0, 0, -yer * t * t * .28)
        p[2] = max(p[2], .03)
        o = t / omur * (.7 + .5 * rastgele(i, 5))
        if o < 1:
            G.nokta(p, max(1.2, px * (1 - o) + .7), renk[min(len(renk) - 1, int(o * len(renk)))], 0.)

# ================= 4. KIRIK SARKAÇ (saatkulesi) =================
def sarkac():
    O = 2.30
    t = T(kalca=(-.06, 0, .94), egim=14, yaw=-28, er=(.26, -.28, .10), sr=(66, -12, 0),
          el=(.24, .28, .24), sl=(78, 12, 0), ar=(.14, -.16, 0), al=(-.22, .16, 0), bas=(5, 0, 0))
    sk = lambda P: Iskelet(P, O, omuz=.215, kalcaE=.095, kol=(.38, .38), bacak=(.48, .48), govde=.58)

    def bosta_sarkac(T0):
        b0 = bosta(T0, .012, .010)
        def h(f):
            P = b0(f)
            tik = math.sin(f / 8 * 2 * math.pi)
            tik2 = math.sin(f / 8 * 4 * math.pi)
            P["bas"] = P["bas"] + V(2.0 * tik, 5.5 * (tik + .25 * tik2), 3.0 * tik)
            return P
        return h

    A = Hareket(t, [
        (0, {}),
        (3.2, dict(er=(-.26, -.36, .60), el=(.02, .22, .52), sr=(148, -14, 0), don=-42, egim=-6, kalca=(-.20, 0, .94), bas=(-6, 0, 0))),
        (5.2, dict(er=(-.30, -.38, .66), el=(.0, .20, .56), sr=(158, -16, 0), don=-48, egim=-8, kalca=(-.22, 0, .94))),
        (6.8, dict(er=(.48, -.16, .16), el=(-.14, .34, .18), sr=(0, 8, 0), don=28, egim=24, kalca=(.14, 0, .82), ar=(.40, -.16, 0)), "i"),
        (8.6, dict(er=(.18, .12, -.04), el=(-.26, .34, .14), sr=(-46, 28, 0), don=52, egim=26, kalca=(.18, 0, .80), ar=(.42, -.16, 0)), "o"),
        (10.4, dict(er=(.16, .12, -.05), el=(-.24, .32, .14), sr=(-48, 26, 0), don=48, egim=24, kalca=(.16, 0, .82), ar=(.40, -.16, 0))),
        (13.6, {}),
    ])
    S = Hareket(t, [
        (0, {}),
        (3.2, dict(er=(.22, -.28, .22), sr=(88, 0, 0), el=(-.06, .34, .46), don=18, egim=4, kalca=(-.10, 0, .92), bas=(-4, 0, 0))),
        (5.4, dict(er=(.26, -.28, -.06), sr=(88, 0, 0), el=(.02, .32, .54), don=22, egim=8, kalca=(-.08, 0, .88), bas=(-6, 0, 0))),
        (7.2, dict(er=(.26, -.28, -.08), sr=(88, 0, 0), el=(.60, .06, .38), don=-20, egim=18, kalca=(.04, 0, .88), ar=(.26, -.16, 0)), "i"),
        (12.2, dict(er=(.26, -.28, -.08), sr=(88, 0, 0), el=(.60, .06, .40), don=-20, egim=16, kalca=(.04, 0, .89), ar=(.26, -.16, 0))),
        (15.6, {}),
    ])
    U = Hareket(t, [
        (0, {}),
        (3.4, dict(er=(.12, -.44, .56), el=(.12, .44, .56), sr=(104, -18, 0), egim=-8, kalca=(-.06, 0, 1.12), ar=(.02, -.12, .16), al=(-.14, .12, .14), tr=34, tl=38, bas=(-14, 0, 0))),
        (7.8, dict(er=(.06, -.48, .66), el=(.06, .48, .66), sr=(96, -16, 0), egim=-14, kalca=(-.06, 0, 1.24), ar=(.0, -.12, .28), al=(-.14, .12, .26), tr=42, tl=46, bas=(-20, 0, 0))),
        (9.4, dict(er=(.06, -.48, .68), el=(.06, .48, .68), sr=(96, -16, 0), egim=-15, kalca=(-.06, 0, 1.25), ar=(.0, -.12, .28), al=(-.14, .12, .26), tr=42, tl=46, bas=(-20, 0, 0))),
        (11.0, dict(er=(.38, -.14, .06), el=(.30, .18, .12), sr=(-86, 0, 0), egim=24, kalca=(.04, 0, .86), ar=(.22, -.16, 0), al=(-.22, .16, 0), tr=0, tl=0, bas=(10, 0, 0)), "i"),
        (16.0, dict(er=(.38, -.14, .06), el=(.30, .18, .12), sr=(-86, 0, 0), egim=22, kalca=(.04, 0, .87), ar=(.22, -.16, 0), al=(-.22, .16, 0), tr=0, tl=0, bas=(8, 0, 0))),
        (19.6, {}),
    ])
    H = dict(
        idle=bosta_sarkac(t),
        walk=yuru(t, .28, 16, .12, kolR=(.22, -.30, .10), kolL=(.20, .30, .22), sr=(64, -12, 0)),
        attack=A, skill=S, ulti=U,
    )

    def ciz(G, I, an, f, B):
        o = O
        # ince mekanik bacaklar + pirinç diz eklemleri
        bacaklar(G, I, "komur", "komur", .94, "pirinc")
        for z in (I.zR, I.zL):
            _halka3d(G, z, I.Rk[:, 1], .072 * o, .016 * o, "altin", 12, m=5)

        # uzun yırtık yıldız kumaşı cübbe + pirinç kemer katmanı
        etek(G, I, "yildizkumas", .94, (.12, .148), (.30, .32), n=24, satir=9, yirt=.38, tohum=5,
             sal=V(-.12 if an == "walk" else -.04, 0, 0), aciklik=lambda a, q: math.cos(a) > .82 and q > .32)
        etek(G, I, "siyah", .52, (.135, .162), (.24, .26), n=20, satir=5, yirt=.62, tohum=9,
             sal=V(-.06, 0, 0), aciklik=lambda a, q: abs(math.cos(a)) < .25 and q > .35)

        # zayıf, kemikli saat-mekanizma gövde + pirinç kaburga kafesi (ön ve arka)
        govde(G, I, "siyah", .85, .82, "pirinc")
        for k in range(5):
            z = -.08 - .078 * k
            rk = 1.0 - .06 * k
            G.boru([I.g(-.11 * rk, -.13 * rk, z + .02), I.g(.02, -.15 * rk, z),
                    I.g(.135 * rk, 0, z - .025), I.g(.02, .15 * rk, z), I.g(-.11 * rk, .13 * rk, z + .02)],
                   [.014 * o, .018 * o, .020 * o, .018 * o, .014 * o], "pirinc", 5)
        # göğüs kafesi içindeki parlayan camgöbeği sarkaç çekirdeği (3B küre)
        kalp = I.g(.075, 0, -.20)
        G.kure(kalp, .062 * o, "zaman2", I.Rg, n=10, m=6)
        G.kure(kalp, .034 * o, "zaman1", I.Rg, n=8, m=5)
        # arka omurga mekanizması ve sırt dişlileri (yakın arka görünüm)
        G.boru([I.g(-.115, 0, .03), I.g(-.13, 0, -.22), I.k(-.11, 0, .06)], [.024 * o, .028 * o, .022 * o], "pirinc", 6)
        for kz, kr in ((-.08, .085), (-.22, .068), (-.34, .052)):
            _halka3d(G, I.g(-.14, 0, kz), I.Rg[:, 0], kr * o, .012 * o, "altin", 12, m=5)

        # uzun zayıf kollar, gotik omuzluklar, pirinç pençe parmaklar
        kollar(G, I, "yildizkumas", "pirinc", "kemik", .88)
        for yan in ("R", "L"):
            omuzluk(G, I, yan, "kcelik", 1.25, 3, "pirinc")
            y = -1 if yan == "R" else 1
            c = I.oR if yan == "R" else I.oL
            for k in range(3):
                G.boru([c + I.Rg @ V(.04 - .05 * k, y * .06, .06) * o,
                        c + I.Rg @ V(.02 - .07 * k, y * (.13 + .02 * k), .18) * o,
                        c + I.Rg @ V(-.01 - .09 * k, y * (.16 + .03 * k), .29 - .03 * k) * o],
                       [.024 * o, .016 * o, .003 * o], "pirinc", 5)
        for h_, d_ in ((I.hR, I.dR), (I.hL, I.dL)):
            u = norm(h_ - d_)
            r_, v_ = _dik(u)
            G.boru([lerp(d_, h_, .58), lerp(d_, h_, .90)], [.052 * o, .078 * o], "yildizkumas", 8)
            for k in (-1, 0, 1):
                G.boru([h_, h_ + u * .06 * o + r_ * (k * .022 * o), h_ + u * .13 * o + r_ * (k * .028 * o) - v_ * .02 * o],
                       [.014 * o, .010 * o, .002 * o], "kemik", 5)

        # kapüşon + çatlak kemik maske + TEK parlayan cyan göz
        baslik(G, I, "yildizkumas", 1.16, "kara", .15)
        _halka3d(G, I.b(.125, 0, .035), I.Rb[:, 0], .165 * o, .014 * o, "pirinc", 16, m=5)
        # uzun kemik maske (keskin elmacık ve çene)
        G.loft([(I.b(.095 + dx, 0, z), I.Rb[:, 1], I.Rb[:, 0], ry * o, rx * o)
                for z, dx, ry, rx in ((-.125, .025, .034, .035), (-.06, .048, .068, .052),
                                      (.015, .052, .086, .056), (.085, .035, .072, .048), (.125, .012, .030, .024))], "kemik", 12)
        # maske üzerindeki derin çatlak çizgisi (sağ üstten çeneye)
        G.boru([I.b(.142, -.025, .095), I.b(.156, -.010, .030), I.b(.158, .014, -.025), I.b(.135, .005, -.105)],
               .008 * o, "siyah", 5)
        # sol göz boş karanlık çukur, sağ göz TEK parlayan camgöbeği saat gözü
        G.kure(I.b(.145, .042, .018), V(.022, .028, .034) * o, "kara", I.Rb, n=8, m=5)
        G.kure(I.b(.145, -.042, .018), V(.022, .028, .034) * o, "kara", I.Rb, n=8, m=5)
        G.kure(I.b(.156, -.042, .018), V(.018, .024, .026) * o, "zaman2", I.Rb, n=8, m=5)
        G.kure(I.b(.164, -.042, .018), .012 * o, "zaman1", I.Rb, n=6, m=4)
        _halka3d(G, I.b(.158, -.042, .018), I.Rb[:, 0], .032 * o, .007 * o, "pirinc", 12, m=4)

        # ---- BAŞIN ARKASINDA KIRIK PİRİNÇ DİŞLİ HALE (3B +Y/-Y DÜZLEMİNDE) ----
        hc = I.b(-.14, 0, .06)
        nrm_h = I.Rb[:, 0]
        ay, az = I.Rb[:, 1], I.Rb[:, 2]
        r_hale = .26 * o
        don_h = f * (14. if an == "ulti" else 4.5)
        # kırık dış çark (~265 derece sağlam yay, sağ üstü kırık eksik)
        _halka3d(G, hc, nrm_h, r_hale, .022 * o, "pirinc", 24, -45. + don_h, 220. + don_h, 6, (ay, az))
        _halka3d(G, hc, nrm_h, r_hale * .68, .014 * o, "altin", 20, -35. + don_h, 230. + don_h, 5, (ay, az))
        # 14 dişli çark dişi (sağlam yay boyunca radyal)
        for k in range(14):
            a = math.radians(lerp(-40. + don_h, 215. + don_h, k / 13.))
            rad = ay * math.cos(a) + az * math.sin(a)
            tan = -ay * math.sin(a) + az * math.cos(a)
            Rt = np.column_stack([nrm_h, tan, rad])
            G.kutu(hc + rad * (r_hale + .032 * o), V(.032, .034, .052) * o, "pirinc" if k % 3 else "altin", Rt)
        # kırık boşlukta havada süzülen kopmuş dişli parçası (sabit topoloji!)
        kop_d = 6. * math.sin(f * .8)
        a_kop = math.radians(272. + don_h + kop_d)
        rad_k = ay * math.cos(a_kop) + az * math.sin(a_kop)
        tan_k = -ay * math.sin(a_kop) + az * math.cos(a_kop)
        _halka3d(G, hc + rad_k * (.04 * o), nrm_h, r_hale, .020 * o, "pirinc", 6, 255. + don_h + kop_d, 290. + don_h + kop_d, 5, (ay, az))
        G.kutu(hc + rad_k * (r_hale + .07 * o), V(.030, .034, .050) * o, "altin", np.column_stack([nrm_h, tan_k, rad_k]))
        # halenin içindeki dönen akrep ve yelkovan
        for ang, boy_k, mat_k in ((math.radians(90 - f * 18), r_hale * .85, "altin"),
                                  (math.radians(210 - f * 4), r_hale * .58, "pirinc")):
            dk = ay * math.cos(ang) + az * math.sin(ang)
            gk = -ay * math.sin(ang) + az * math.cos(ang)
            G.bicak(hc - dk * (.04 * o), dk, gk, boy_k, .024 * o, mat_k, .45, .35)

        # ---- YILDIZ KUMAŞI PELERİN + İŞLEMELİ YILDIZLAR (ARKA GÖRÜNÜM) ----
        pl = B["pelerin"]
        G.levha(pl, "yildizkumas", tirtik=lambda i, j: i > 10 and rastgele(j, i // 2) < (i - 10) * .17)
        # pelerinin arka yüzünde sabit topolojili parlayan yıldız düğümleri
        for r_i, c_j in ((3, 2), (4, 7), (6, 4), (7, 8), (8, 2), (9, 6), (10, 5)):
            p_c = pl[r_i][c_j]
            v1 = pl[r_i + 1][c_j] - pl[r_i - 1][c_j]
            v2 = pl[r_i][c_j + 1] - pl[r_i][c_j - 1]
            n_p = norm(np.cross(v1, v2))
            if np.dot(n_p, I.Rg[:, 0]) > 0:
                n_p = -n_p
            G.kure(p_c + n_p * (.025 * o), .024 * o, "zaman1" if (r_i + c_j) % 2 else "altin1", n=6, m=4)

        # ---- SARKAÇ TIRPANI ----
        h, d = I.hR, I.wr
        u_w, v_w = _dik(d, I.Rg[:, 1])
        # genişlik yönü ileri/dışarı baksın
        if np.dot(u_w, I.Rg[:, 0]) < 0:
            u_w = -u_w
            v_w = -v_w
        alt_uc = h - d * (.70 * o)
        ust_uc = h + d * (.84 * o)
        G.boru([alt_uc, lerp(alt_uc, ust_uc, .5), ust_uc], [.020 * o, .024 * o, .026 * o], "kcelik", 7)
        G.kure(alt_uc - d * (.04 * o), V(.038, .038, .062) * o, "pirinc", np.column_stack([u_w, v_w, d]))
        # tırpan başındaki büyük saat çarkı
        _halka3d(G, ust_uc, v_w, .11 * o, .018 * o, "pirinc", 14, m=5)
        G.kure(ust_uc, .052 * o, "altin", n=8, m=5)
        # hilal biçimli devasa tırpan bıçağı (3B sırtlı loft)
        H_b = []
        for i in range(11):
            s = i / 10.
            c_b = ust_uc + u_w * (.92 * o * s) + d * ((.14 * math.sin(s * 2.2) - .42 * s * s) * o)
            t_b = norm(u_w * .92 + d * (.31 * math.cos(s * 2.2) - .84 * s))
            n_b = norm(np.cross(t_b, v_w))
            w_b = max(.005, .105 * o * ((1. - s) ** .55))
            H_b.append((c_b, n_b, v_w, w_b, max(.003, w_b * .28)))
        G.loft(H_b, "celik", 4, False)
        # bıçağın iç keskin parlayan camgöbeği kenarı
        ken_pts = [ust_uc + u_w * (.90 * o * (i / 9.)) + d * ((.10 * math.sin((i / 9.) * 2.2) - .48 * (i / 9.) ** 2 - .06 * (1 - i / 9.)) * o)
                   for i in range(10)]
        G.boru(ken_pts, [.014 * o * (1 - i / 11.) + .003 for i in range(10)], "zaman2", 5)
        # sallanan pirinç sarkaç ağırlığı (tırpan boynundan aşağı)
        sal_a = math.radians(18. * math.sin(f * .85))
        s_yon = norm(-d * math.cos(sal_a) + u_w * math.sin(sal_a))
        s_kok = ust_uc - d * (.06 * o) + u_w * (.12 * o)
        s_uc = s_kok + s_yon * (.42 * o)
        G.boru([s_kok, s_uc], .012 * o, "pirinc", 5)
        _halka3d(G, s_uc, v_w, .078 * o, .016 * o, "altin", 12, m=5)
        G.kure(s_uc, .048 * o, "zaman2", n=8, m=5)

    def fx(G, an, f, H):
        if an == "attack":
            silah_iz(G, sk, H, f, 5.2, 8.6, .55, 1.55, ZAMAN, 2.8, "R", 0.)
            q = prog(f, 6.8, 11.4)
            if 0 <= q <= 1:
                c = V(2.45, 0, 1.35)
                _yuzuk3d(G, c, V(.2, .1, 1), 1.35 * q * .75, 1.35 * q + .05, "zaman2", 32)
                G.halka(V(2.45, 0, .04), 1.55 * q * .78, 1.55 * q + .04, "zaman3", True, n=36)
                _kivilcim3d(G, c, q, 22, 1.9, ZAMAN, 101)

        if an == "skill":
            # Zaman Mührü: yerde ve havada dönen dev 3B saat kadranı mührü + zaman kristalleri
            q = prog(f, 4.8, 14.8)
            if 0 <= q <= 1:
                sc = min(1., q * 3.8) * min(1., (1 - q) * 4.5)
                cx = 1.95
                r = 2.05 * sc
                if sc > .04:
                    G.halka(V(cx, 0, .04), r * .92, r, "zaman2", True, n=48)
                    G.halka(V(cx, 0, .045), r * .66, r * .70, "altin2", True, n=44)
                    for k in range(12):
                        a = k * math.pi / 6 + f * .04
                        p0 = V(cx + math.cos(a) * r * .72, math.sin(a) * r * .72, .05)
                        p1 = V(cx + math.cos(a) * r * .92, math.sin(a) * r * .92, .05)
                        G.boru([p0, p1], .028 * sc + .004, "zaman1" if k % 3 == 0 else "zaman2", 4)
                    # dönen iki saat ibresi
                    for ang, ln, col in ((f * .55, r * .88, "zaman1"), (-f * .18, r * .62, "altin2")):
                        G.boru([V(cx, 0, .07), V(cx + math.cos(ang) * ln, math.sin(ang) * ln, .07)], .040 * sc + .005, col, 5)
                    # havada eğik zaman mührü ve 6 yörüngede zaman prizması
                    _yuzuk3d(G, V(cx, 0, 1.75), V(1, 0, .25), r * .46, r * .52, "zaman2", 36)
                    for k in range(6):
                        a = k * math.pi / 3 + f * .35
                        pc = V(cx + math.cos(a) * 1.45 * sc, math.sin(a) * 1.45 * sc, 1.1 + .65 * math.sin(f * .9 + k))
                        _prizma(G, pc, Rz(math.degrees(a) + f * 25), .09 * sc, .09 * sc, .26 * sc, "zaman1" if k % 2 else "zaman2", 4)
                _kivilcim3d(G, V(cx, 0, .35), q, 20, 2.2, ZAMAN, 108)

        if an == "ulti":
            # Kırılan Kadran: 360° arena saat kadranı + saat yönünde patlayan 12 zaman sütunu
            if 2.0 < f < 19.0:
                sc = min(1., (f - 2.) / 3.5) * min(1., (19. - f) / 2.2)
                r_a = 3.6 * sc
                G.halka(V(0, 0, .04), r_a * .93, r_a, "zaman2", True, n=56)
                G.halka(V(0, 0, .045), r_a * .64, r_a * .68, "altin2", True, n=48)
                for ang, ln, col in ((f * .45, r_a * .92, "zaman1"), (f * .14 + 2.1, r_a * .66, "altin2")):
                    G.boru([V(0, 0, .08), V(math.cos(ang) * ln, math.sin(ang) * ln, .08)], .065 * sc + .008, col, 6)
            if f < 10.5:
                for k in range(24):
                    q = (rastgele(k, 3) + f * .14) % 1.
                    a = k * 2.39 + f * .3
                    r = 3.2 * (1 - q * .6)
                    G.nokta(V(math.cos(a) * r, math.sin(a) * r, .3 + 3.4 * q), 3.6 * (1 - q) + 1., ZAMAN[k % 3], 0.)
            for k in range(12):
                a = k * math.pi / 6
                px, py = math.cos(a) * 3.15, math.sin(a) * 3.15
                t0 = 10.2 + k * .42
                qw = prog(f, t0 - 1.8, t0)
                if 0 <= qw < 1:
                    G.halka(V(px, py, .05), .36 * qw, .42 * qw + .04, "altin2", True, n=18)
                qk = prog(f, t0, t0 + 4.2)
                if 0 <= qk <= 1:
                    bk = math.sin(math.pi * min(1., qk * 1.05 + .10))
                    _sutun3d(G, V(px, py, .03), .30 * bk, 4.4 * bk, ZAMAN if k % 3 else ALTIN, 9)
                    G.halka(V(px, py, .05), .85 * qk * .72, .85 * qk + .05, "zaman2", True, n=22)
                    _kivilcim3d(G, V(px, py, .4), qk, 8, 1.4, ZAMAN, 120 + k)

    boss("sarkac", ad="Kırık Sarkaç", acik="Kırık saat kulesinin zayıf, ürkütücü bekçisi. Zamanı mühürler, sarkaç tırpanıyla biçer.",
         skill="Zaman Mührü", ulti="Kırılan Kadran", renk="#64e8ff", arena="saatkulesi",
         sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0], walk=[2], attack=[4, 7, 9], skill=[6, 10], ulti=[8, 14]),
         kumas=dict(pelerin=lambda H, r: Kumas(lambda f: [sk(H(f)).g(-.12 - .04 * abs(q), .225 * q, .02) for q in np.linspace(-1, 1, 11)],
                                               15, 3.0, V(-7 if r else -2.5, 0, 1.0), .14, govde_carp(sk, H, .18), yercekim=12)))
sarkac()

# ================= 5. UÇURUM YILANI (tapinak) =================
class YilanIskelet:
    """İnsansı olmayan dev deniz yılanı iskeleti: kıvrımlı gövde, açılan çene ve iki pençeli kol."""
    def __init__(s, P):
        s.P = P
        s.o = 1.0
        s.K = np.asarray(P["kalca"], float)
        sl = float(P["slither"])
        ksw = float(P["kuyruk_sal"])
        eg = float(P["govde_egim"])
        bpos = np.asarray(P["bas_pos"], float)
        baci = np.asarray(P["bas_aci"], float)

        # 1) 0..16 arası yerde dolanan ağır yılan kıvrımları (360 derece hacimli)
        pts = []
        N_coil = 17
        for i in range(N_coil):
            u = i / (N_coil - 1)
            ang = -2.0 + 2.0 * math.pi * 1.28 * u + .18 * math.sin(sl) * (1 - u)
            r = lerp(1.68, .54, u ** .88) + .14 * math.sin(u * 9.0 - sl) * (1 - .3 * u)
            whip = ksw * ((1 - u) ** 2.2)
            x = math.cos(ang) * r + whip * .35 - .15 * u
            y = math.sin(ang) * r + whip * .85
            z = .12 + .24 * u + 1.08 * (u ** 1.9) + .04 * math.sin(u * 7.0 - sl)
            pts.append(V(x, y, max(.10, z)))

        # 2) 17..27 arası yükselen kobra gövdesi ve başa uzanan boyun (C1 Bezier)
        p0 = pts[-1]
        t0 = norm(pts[-1] - pts[-2])
        p1 = s.K + V(-.25 + eg * .4, .10 * math.sin(sl), .35)
        # p0'dan p1'e yumuşak geçiş için teğet hizası
        p1 = p0 + norm(t0 * .65 + norm(p1 - p0)) * 1.35
        p2 = bpos + V(-1.15 + eg * .25, .14 * math.cos(sl), .42)
        p3 = bpos
        N_neck = 11
        for i in range(1, N_neck + 1):
            t = i / N_neck
            mt = 1. - t
            p = (mt ** 3) * p0 + 3 * (mt ** 2) * t * p1 + 3 * mt * (t ** 2) * p2 + (t ** 3) * p3
            pts.append(p)

        s.omurga = pts
        s.B = pts[-1]

        # 3) Dönme/bükülme yapmayan kararlı (T, R, U) omurga çerçeveleri
        s.T, s.R, s.U = [], [], []
        N = len(pts)
        for i in range(N):
            d = norm(pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)])
            if i < 15:
                uref = V(0, 0, 1)
            elif i < 23:
                w = (i - 15) / 8.
                uref = norm(lerp(V(0, 0, 1), V(-1, 0, .25), w))
            else:
                w = (i - 23) / max(1, N - 1 - 23)
                uref = norm(lerp(V(-1, 0, .25), V(-.35, 0, 1), w))
            u_ = norm(uref - d * np.dot(uref, d))
            r_ = norm(np.cross(d, u_))
            u_ = norm(np.cross(r_, d))
            s.T.append(d); s.R.append(r_); s.U.append(u_)

        # 4) Kafa ve açılan alt çene rotasyonları
        s.Rb = Rz(baci[1]) @ Ry(baci[0]) @ Rx(baci[2])
        s.Rcene = s.Rb @ Ry(float(P["cene"]))

        # 5) Göğüs omurgasına (i=20) bağlı iki kaslı pençeli kol (IK)
        gc = pts[20]
        s.G = gc
        r20, u20 = s.R[20], s.U[20]
        s.oR = gc + r20 * .44 - u20 * .14
        s.oL = gc - r20 * .44 - u20 * .14
        hr = s.K + np.asarray(P["er"], float)
        hl = s.K + np.asarray(P["el"], float)
        s.dR, s.hR = ik(s.oR, hr, .88, .88, u20 * .7 + r20 * .65 + V(0, 0, -.35))
        s.dL, s.hL = ik(s.oL, hl, .88, .88, u20 * .7 - r20 * .65 + V(0, 0, -.35))

def yilan():
    YT = dict(
        kalca=V(0, 0, 2.05), slither=0., bas_pos=V(.95, 0, 3.65), bas_aci=V(14., 0., 0.),
        cene=12., lure_sal=0., er=V(.95, -.78, -.15), el=V(.95, .78, -.15),
        kuyruk_sal=0., kabar=0., govde_egim=0.,
    )
    def yT(**k):
        return {**YT, **{a: (np.asarray(b, float) if hasattr(b, "__len__") else float(b)) for a, b in k.items()}}
    sk = lambda P: YilanIskelet(P)

    def y_idle(f):
        p = f / 8. * 2. * math.pi
        return yT(
            kalca=(0, .06 * math.sin(p), 2.05 + .07 * math.sin(p)),
            slither=.45 * math.sin(p),
            bas_pos=(.95 + .10 * math.cos(p), .14 * math.sin(p), 3.65 + .10 * math.sin(p)),
            bas_aci=(14. + 4. * math.sin(p), 10. * math.sin(p), 4. * math.cos(p)),
            cene=12. + 6. * (.5 + .5 * math.sin(p - .7)),
            lure_sal=p,
            er=(.95 + .06 * math.cos(p), -.78, -.15 + .08 * math.sin(p)),
            el=(.95 - .06 * math.cos(p), .78, -.15 - .08 * math.sin(p)),
            kuyruk_sal=.22 * math.sin(p),
        )

    def y_walk(f):
        p = f / 8. * 2. * math.pi
        return yT(
            kalca=(.18, .18 * math.sin(p), 1.98 + .08 * math.cos(2 * p)),
            slither=p,
            bas_pos=(1.35 + .14 * math.cos(p), .24 * math.sin(p), 3.40 + .12 * math.cos(2 * p)),
            bas_aci=(22. + 5. * math.sin(2 * p), 14. * math.sin(p), 6. * math.cos(p)),
            cene=18. + 7. * math.sin(p),
            lure_sal=p * 2.,
            er=(1.15 + .28 * math.cos(p), -.82, -.28 + .18 * max(0., math.sin(p))),
            el=(1.15 - .28 * math.cos(p), .82, -.28 + .18 * max(0., -math.sin(p))),
            kuyruk_sal=.42 * math.sin(p),
            kabar=.25, govde_egim=.25,
        )

    A = Hareket(YT, [
        (0, {}),
        (3.2, dict(kalca=(-.28, 0, 2.25), bas_pos=(.10, 0, 4.05), bas_aci=(-12, 0, 0), cene=50.,
                   er=(.45, -1.10, .35), el=(.45, 1.10, .35), kabar=.85, govde_egim=-.35, kuyruk_sal=-.45)),
        (5.0, dict(kalca=(-.34, 0, 2.30), bas_pos=(-.05, 0, 4.12), bas_aci=(-16, 0, 0), cene=56.,
                   er=(.38, -1.16, .42), el=(.38, 1.16, .42), kabar=1.0, govde_egim=-.42, kuyruk_sal=-.55)),
        (6.6, dict(kalca=(.45, 0, 1.85), bas_pos=(2.55, 0, 2.25), bas_aci=(26, 0, 0), cene=8.,
                   er=(1.55, -.42, -.15), el=(1.55, .42, -.15), kabar=.6, govde_egim=.55, kuyruk_sal=.60), "i"),
        (8.4, dict(kalca=(.38, 0, 1.88), bas_pos=(2.35, .28, 2.35), bas_aci=(22, 18, 8), cene=14.,
                   er=(1.30, -.95, -.35), el=(1.50, .15, -.05), kabar=.4, govde_egim=.42, kuyruk_sal=.35), "o"),
        (10.4, dict(kalca=(.20, 0, 1.98), bas_pos=(1.65, 0, 3.10), bas_aci=(16, 0, 0), cene=14.,
                    er=(1.05, -.82, -.20), el=(1.05, .82, -.20), kabar=.2)),
        (13.6, {}),
    ])
    S = Hareket(YT, [
        (0, {}),
        (3.6, dict(kalca=(-.20, 0, 2.30), bas_pos=(.25, 0, 4.15), bas_aci=(-14, 0, 0), cene=48.,
                   er=(.55, -1.15, .25), el=(.55, 1.15, .25), kabar=1.0, govde_egim=-.30, slither=.6)),
        (5.4, dict(kalca=(.12, 0, 2.12), bas_pos=(1.55, 0, 3.40), bas_aci=(14, 0, 0), cene=60.,
                   er=(1.15, -1.05, .10), el=(1.15, 1.05, .10), kabar=1.0, govde_egim=.25, slither=1.2), "i"),
        (11.6, dict(kalca=(.14, 0, 2.12), bas_pos=(1.60, .16, 3.38), bas_aci=(14, 8, 0), cene=58.,
                    er=(1.18, -1.05, .12), el=(1.18, 1.05, .12), kabar=1.0, govde_egim=.25, slither=2.8)),
        (15.6, {}),
    ])
    U = Hareket(YT, [
        (0, {}),
        (3.4, dict(kalca=(-.10, 0, 1.85), bas_pos=(.70, 0, 3.10), bas_aci=(24, 0, 0), cene=18.,
                   er=(.75, -.65, -.45), el=(.75, .65, -.45), kabar=.3, slither=1.2)),
        (6.4, dict(kalca=(-.06, 0, 2.48), bas_pos=(.45, 0, 4.25), bas_aci=(-32, 0, 0), cene=64.,
                   er=(.42, -1.30, .60), el=(.42, 1.30, .60), kabar=1.0, govde_egim=-.35, slither=2.6, kuyruk_sal=.5), "o"),
        (15.2, dict(kalca=(-.06, 0, 2.50), bas_pos=(.48, 0, 4.28), bas_aci=(-34, 0, 0), cene=62.,
                    er=(.40, -1.32, .64), el=(.40, 1.32, .64), kabar=1.0, govde_egim=-.35, slither=6.2, kuyruk_sal=-.5)),
        (19.6, {}),
    ])
    H = dict(idle=y_idle, walk=y_walk, attack=A, skill=S, ulti=U)

    def ciz(G, I, an, f, B):
        pts, T_, R_, U_ = I.omurga, I.T, I.R, I.U
        N = len(pts)
        kabar = float(I.P["kabar"])

        # 1) Dev kıvrımlı, kuyruğa doğru incelen ana gövde (loft)
        H_gov = []
        rr = []
        for i in range(N):
            u = i / (N - 1)
            r = .05 + .42 * math.sin(math.pi * (u ** .68)) + .19 * (u ** 1.5)
            rr.append(r)
            H_gov.append((pts[i], R_[i], U_[i], r * 1.06, r * .94))
        G.loft(H_gov, "abis", 14, True)

        # 2) Alt karın zırh plakaları (22 bindirmeli kemik-gri plaka)
        for i in range(3, 25):
            r = rr[i]
            Rm = np.column_stack([T_[i], R_[i], U_[i]])
            G.kure(pts[i] - U_[i] * (r * .74), V(r * .42, r * .88, r * .28), "karin", Rm, n=8, m=5)

        # 3) Sırt yüzgeçleri (dikenler + perdeli yarı-saydam yüzgeç zarı + yan biyolüminesans noktalar)
        ust_p, alt_p = [], []
        for i in range(3, 25):
            r = rr[i]
            u = (i - 3) / 21.
            h_f = (.16 + .34 * math.sin(math.pi * u) + .12 * kabar * (u > .6))
            kok = pts[i] + U_[i] * (r * .86)
            uc = kok + U_[i] * h_f - T_[i] * (.14 * h_f)
            G.boru([kok, lerp(kok, uc, .55), uc], [.028 * (r / .35 + .4), .018, .003], "kemik", 5)
            alt_p.append(kok)
            ust_p.append(lerp(kok, uc, .82))
            # gövde iki yanında parlayan abisal inciler
            if i % 2 == 0:
                for y in (-1, 1):
                    G.kure(pts[i] + R_[i] * (y * r * 1.03) + U_[i] * (r * .12), .038, "abis2", n=6, m=4)
        G.levha([alt_p, ust_p], "yuzgec")

        # 4) Kobra tipi abisal boyun yakası yüzgeçleri (+Y ve -Y'ye açılan)
        for y in (-1, 1):
            g_frill = []
            for k in range(5):
                idx = 22 + k
                r = rr[idx]
                s = k / 4.
                en_f = (.28 + .26 * kabar) * math.sin(math.pi * (.2 + .7 * s))
                kok = pts[idx] + R_[idx] * (y * r * .75) + U_[idx] * (r * .2)
                dis = kok + R_[idx] * (y * en_f) + U_[idx] * (.12 * en_f) - T_[idx] * (.08 * en_f)
                G.boru([kok, dis], [.024, .004], "kemik", 4)
                g_frill.append([kok, lerp(kok, dis, .55), dis])
            G.levha(g_frill, "yuzgec")

        # 5) İki kaslı pençeli ön kol
        for sgn, a, d, h in ((1, I.oR, I.dR, I.hR), (-1, I.oL, I.dL, I.hL)):
            G.kure(a, .19, "abis", n=9, m=6)
            G.uzuv(a, d, .165, .115, "abis", 1.18, 9)
            G.uzuv(d, h, .125, .095, "abis", 1.25, 9)
            # dirsek yüzgeç mahmuzu ve bilek zırhı
            u_k = norm(h - d)
            r_k, v_k = _dik(u_k)
            G.boru([d, d - u_k * .18 + v_k * .16, d - u_k * .34 + v_k * .24], [.045, .026, .004], "kemik", 5)
            G.boru([lerp(d, h, .55), lerp(d, h, .88)], [.115, .105], "karin", 8)
            G.kure(h, .11, "abis", n=8, m=5)
            # 4 uzun kıvrık kemik pençe
            for k in range(4):
                off = (k - 1.5) * .065
                p0 = h + r_k * off
                p1 = p0 + u_k * .22 + r_k * (off * .45)
                p2 = p1 + u_k * .18 - V(0, 0, .15)
                G.boru([p0, p1, p2], [.032, .022, .003], "kemik", 5)

        # 6) KAFATASI BAŞ + AÇILAN ÇENE + BOYNUZLAR + FENER BALIĞI FENERİ
        Rb = I.Rb
        bc = I.B
        q = lambda x, y, z: bc + Rb @ V(x, y, z)
        # üst kafatası ve uzun kemik burun
        G.kure(q(-.02, 0, .06), V(.36, .32, .26), "kemik", Rb, n=12, m=7)
        G.loft([(q(x, 0, z), Rb[:, 1], Rb[:, 2], ry, rz)
                for x, z, ry, rz in ((.08, .06, .30, .22), (.34, .03, .24, .18),
                                     (.64, .00, .17, .13), (.90, -.02, .11, .09), (.98, -.03, .04, .03))], "kemik", 10)
        # üst kafatası zırh sırtı
        G.boru([q(-.24, 0, .22), q(.12, 0, .26), q(.52, 0, .16), q(.88, 0, .06)], [.09, .11, .07, .02], "abis", 6)
        # kaş çıkıntıları, derin göz çukurları ve parlayan abisal gözler
        for y in (-1, 1):
            G.boru([q(-.06, y * .24, .22), q(.18, y * .28, .20), q(.36, y * .22, .14)], [.055, .065, .025], "kemik", 6)
            G.kure(q(.18, y * .22, .10), V(.09, .065, .075), "kara", Rb, n=8, m=5)
            G.kure(q(.21, y * .25, .10), V(.052, .045, .052), "abis2", Rb, n=8, m=5)
            G.kure(q(.24, y * .27, .10), .024, "abis1", Rb, n=6, m=4)
        # 8 keskin üst diş
        for k in range(4):
            for y in (-1, 1):
                fx_ = .26 + k * .17
                fy_ = y * (.21 - k * .035)
                L_d = .16 - .022 * k
                G.boru([q(fx_, fy_, -.04), q(fx_ + .02, fy_, -.04 - L_d)], [.028, .003], "kemik", 5)

        # AÇILAN ALT ÇENE (Rcene etrafında döner!)
        Rc = I.Rcene
        c_piv = q(-.05, 0, -.08)
        qc = lambda x, y, z: c_piv + Rc @ V(x, y, z)
        for y in (-1, 1):
            G.boru([qc(.0, y * .24, .0), qc(.32, y * .20, -.04), qc(.66, y * .11, -.04), qc(.88, 0, .01)],
                   [.085, .075, .055, .035], "kemik", 7)
        G.boru([qc(.76, 0, -.04), qc(.96, 0, -.14)], [.045, .004], "kemik", 5)  # sivri çene mahmuzu
        # ağız içi parlayan abisal boğaz/dil (çene açılınca görünür)
        G.kure(qc(.24, 0, .03), V(.26, .14, .08), "siyah", Rc, n=8, m=5)
        G.boru([qc(.08, 0, .04), qc(.42, 0, .04), qc(.68, 0, .08)], [.08, .06, .018], "abis2", 6)
        for k in range(3):
            for y in (-1, 1):
                fx_ = .26 + k * .18
                fy_ = y * (.18 - k * .035)
                G.boru([qc(fx_, fy_, -.01), qc(fx_ + .02, fy_, .11 - .015 * k)], [.024, .003], "kemik", 5)

        # iki büyük geriye kıvrılan deniz ejderhası boynuzu + yanak dikenleri
        for y in (-1, 1):
            P_b = [q(-.04, y * .22, .22), q(-.36, y * .44, .44), q(-.64, y * .64, .72),
                   q(-.58, y * .76, 1.02), q(-.32, y * .70, 1.24)]
            G.boru(P_b, [.095, .078, .058, .036, .005], "kemik", 7)
            G.boru([q(-.06, y * .28, -.02), q(-.34, y * .50, -.06), q(-.54, y * .60, -.12)], [.055, .034, .004], "kemik", 5)

        # FENER BALIĞI FENERİ (alından yay çizip başın önüne sarkan biyolüminesans fener)
        ls = float(I.P["lure_sal"]) + f * .45
        swy = .10 * math.sin(ls)
        swz = .06 * math.cos(ls * 1.3)
        P_lure = [q(.16, 0, .24), q(.12, swy * .2, .58), q(.36, swy * .5, .86 + swz * .4),
                  q(.74, swy * .8, .92 + swz * .7), q(1.06, swy, .70 + swz), q(1.16, swy * 1.1, .44 + swz)]
        G.boru(P_lure, [.038, .028, .022, .018, .014, .012], "abis", 6)
        lc = P_lure[-1]
        G.kure(lc, V(.10, .10, .14), "abis2", n=10, m=6)
        G.kure(lc, V(.058, .058, .085), "abis1", n=8, m=5)
        for k in range(5):
            a = k * 2 * math.pi / 5 + f * .25
            G.boru([lc, lc + V(math.cos(a) * .12, math.sin(a) * .12, -.16)], [.016, .003], "abis1", 4)

    def fx(G, an, f, H):
        if an == "attack":
            q = prog(f, 5.8, 10.6)
            if 0 <= q <= 1:
                c = V(2.75, 0, 1.85)
                _yuzuk3d(G, c, V(1, 0, .15), .95 * q * .70, .95 * q + .06, "abis2", 28)
                G.halka(V(2.75, 0, .05), 1.45 * q * .74, 1.45 * q + .05, "abis3", True, n=32)
                _kivilcim3d(G, c, q, 24, 2.0, ABIS, 201)

        if an == "skill":
            # Abisal Akıntı: çeneden fışkıran 3B sarmal su/ışık akıntısı ve yan dalgalar
            q = prog(f, 5.0, 14.5)
            if 0 <= q <= 1:
                b = math.sin(math.pi * min(1., q * 1.1 + .12))
                I = sk(H(f))
                agiz = I.B + I.Rb @ V(.85, 0, -.05)
                # 3 sarmal 3B akıntı kolu
                for kol in range(3):
                    pts_a = []
                    rr_a = []
                    for i in range(14):
                        s = i / 13.
                        ang = s * 10. - f * 1.6 + kol * 2.094
                        rad = (.12 + .65 * s) * b
                        px = agiz[0] + s * 4.2 * min(1., q * 2.2)
                        py = agiz[1] + math.cos(ang) * rad
                        pz = max(.15, lerp(agiz[2], 1.15, s) + math.sin(ang) * rad * .75)
                        pts_a.append(V(px, py, pz))
                        rr_a.append((.14 - .06 * s) * b + .01)
                    G.boru(pts_a, rr_a, ABIS[kol], 6)
                for k in range(5):
                    s = (k / 5. + f * .18) % 1.
                    rx = agiz[0] + s * 3.8
                    _yuzuk3d(G, V(rx, 0, lerp(agiz[2], 1.15, s)), V(1, 0, -.3),
                             (.30 + .55 * s) * b, (.38 + .58 * s) * b, "abis1" if k % 2 else "abis2", 24)
                _kivilcim3d(G, agiz + V(1.6, 0, -.7), q, 22, 2.2, ABIS, 210)

        if an == "ulti":
            # Uçurum Girdabı: 360° dev katmanlı girdap halkaları + 8 dönen su sütunu
            q = prog(f, 4.5, 19.2)
            if 0 <= q <= 1:
                sc = min(1., q * 3.5) * min(1., (1 - q) * 3.8)
                # yükselen 5 katlı girdap halkaları
                if sc > .04:
                    for k in range(5):
                        z = .06 + k * .72
                        r = (2.2 + .55 * k) * sc
                        _yuzuk3d(G, V(0, 0, z), V(.08 * math.sin(f + k), .08 * math.cos(f + k), 1),
                                 r * .86, r, ABIS[k % 3], 44)
                # 360° etrafta dönen 8 kıvrımlı abisal su sütunu / dalga kolu
                for k in range(8):
                    a0 = k * math.pi / 4 + f * .22
                    t0 = 6.2 + (k % 4) * .65
                    qk = prog(f, t0, t0 + 9.5)
                    if 0 <= qk <= 1:
                        bk = math.sin(math.pi * min(1., qk * 1.1 + .1))
                        px, py = math.cos(a0) * 3.25, math.sin(a0) * 3.25
                        _sutun3d(G, V(px, py, .03), .34 * bk, 4.1 * bk, ABIS, 9)
                        # kıvrılarak yükselen 3B su sarmalı
                        sp = [V(math.cos(a0 + s * 1.1) * (3.35 - .5 * s), math.sin(a0 + s * 1.1) * (3.35 - .5 * s), .1 + 3.8 * s * bk)
                              for s in np.linspace(0, 1, 9)]
                        G.boru(sp, [.16 * (1 - i / 10.) * bk + .01 for i in range(9)], "abis1" if k % 2 else "abis2", 5)
                _kivilcim3d(G, V(0, 0, 1.5), q, 30, 3.4, ABIS, 225)

    boss("yilan", ad="Uçurum Yılanı", acik="Tapınağın derinliklerinden yükselen dev deniz yılanı. Çenesi açılır, girdap çağırır.",
         skill="Abisal Akıntı", ulti="Uçurum Girdabı", renk="#4ef0c8", arena="tapinak",
         sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0], walk=[3], attack=[4, 7, 9], skill=[6, 10], ulti=[8, 14]),
         kumas={})
yilan()

# ================= 6. KIRIK SERAF (aynakatedrali) =================
def seraf():
    O = 2.15
    t = T(kalca=(-.04, 0, 1.10), egim=2, yaw=-24, er=(.24, -.30, .14), sr=(72, -10, 0),
          el=(.26, .28, .28), sl=(86, 10, 0), ar=(-.06, -.09, .24), al=(-.16, .09, .20), tr=48, tl=54, bas=(4, 0, 0))
    sk = lambda P: Iskelet(P, O, omuz=.195, kalcaE=.09, kol=(.34, .34), bacak=(.46, .46), govde=.54)

    def ucus(T0, a=.036):
        b0 = bosta(T0, 0, .012)
        def h(f):
            P = b0(f)
            s = math.sin(f / 8. * 2. * math.pi)
            P["kalca"] = P["kalca"] + V(0, 0, a * s)
            P["ar"] = P["ar"] + V(0, 0, a * s)
            P["al"] = P["al"] + V(0, 0, a * s)
            return P
        return h

    A = Hareket(t, [
        (0, {}),
        (3.0, dict(er=(-.26, -.34, .40), el=(.26, .24, .34), sr=(12, -16, 0), don=-42, egim=-4, kalca=(-.20, 0, 1.16))),
        (4.8, dict(er=(-.32, -.34, .44), el=(.28, .24, .36), sr=(8, -18, 0), don=-48, egim=-6, kalca=(-.22, 0, 1.18))),
        (6.4, dict(er=(.56, -.16, .26), el=(-.14, .36, .22), sr=(2, 4, 0), don=34, egim=18, kalca=(.22, 0, 1.04)), "i"),
        (8.6, dict(er=(.10, .10, .12), el=(-.22, .38, .24), sr=(160, 22, 0), don=52, egim=14, kalca=(.20, 0, 1.06)), "o"),
        (10.4, dict(er=(.12, .08, .12), el=(-.18, .36, .22), sr=(156, 20, 0), don=46, egim=12, kalca=(.16, 0, 1.08))),
        (13.6, {}),
    ])
    S = Hareket(t, [
        (0, {}),
        (3.4, dict(er=(.16, -.36, .48), el=(.16, .36, .48), sr=(92, -10, 0), egim=-10, kalca=(-.06, 0, 1.24), ar=(-.08, -.08, .38), al=(-.14, .08, .34), bas=(-12, 0, 0))),
        (5.4, dict(er=(.18, -.38, .56), el=(.18, .38, .56), sr=(92, -10, 0), egim=-14, kalca=(-.06, 0, 1.28), ar=(-.08, -.08, .42), al=(-.14, .08, .38), bas=(-16, 0, 0))),
        (7.2, dict(er=(.38, -.32, .34), el=(.50, .24, .44), sr=(56, -8, 0), egim=8, kalca=(.02, 0, 1.18), ar=(-.06, -.09, .32), al=(-.16, .09, .28), bas=(4, 0, 0)), "i"),
        (12.2, dict(er=(.38, -.32, .36), el=(.50, .24, .46), sr=(56, -8, 0), egim=6, kalca=(.02, 0, 1.19), ar=(-.06, -.09, .32), al=(-.16, .09, .28))),
        (15.6, {}),
    ])
    U = Hareket(t, [
        (0, {}),
        (4.0, dict(er=(.08, -.52, .44), el=(.08, .52, .44), sr=(92, -18, 0), egim=-10, kalca=(-.04, 0, 1.32), ar=(-.06, -.08, .46), al=(-.14, .08, .42), bas=(-16, 0, 0))),
        (7.6, dict(er=(.06, -.58, .56), el=(.06, .58, .56), sr=(90, -22, 0), egim=-16, kalca=(-.04, 0, 1.44), ar=(-.06, -.08, .58), al=(-.14, .08, .54), bas=(-22, 0, 0))),
        (15.6, dict(er=(.06, -.58, .58), el=(.06, .58, .58), sr=(90, -22, 0), egim=-16, kalca=(-.04, 0, 1.45), ar=(-.06, -.08, .58), al=(-.14, .08, .54), bas=(-22, 0, 0))),
        (19.6, {}),
    ])
    H = dict(
        idle=ucus(t),
        walk=ucus(dict(t, egim=15., bas=V(-6, 0, 0))),
        attack=A, skill=S, ulti=U,
    )

    def ciz(G, I, an, f, B):
        o = O
        vit_mats = ("vitray1", "vitray2", "vitray3", "vitray4")

        # ---- 1) ALTI KATMANLI VİTRAY TÜY KANAT (+Y VE -Y EKSENİNDE YAYILIR!) ----
        ac = np.clip((f - 2.5) / 4.5, 0., 1.) * np.clip((19.5 - f) / 3., 0., 1.) if an == "ulti" else (
             np.clip((f - 2.0) / 3.5, 0., 1.) * np.clip((15.5 - f) / 2.5, 0., 1.) if an == "skill" else 0.)
        faz = (f / 8. * 2. * math.pi) if an in ("idle", "walk") else f * .75
        R = I.Rg
        X_f, Y_l, Z_u = R[:, 0], R[:, 1], R[:, 2]

        # 3 çift kanat: üst (7 tüy), orta (6 tüy), alt (5 tüy)
        kanat_cfg = (
            (.02, 1.24 * o, 32., 7, .0),
            (-.10, 1.06 * o, 4., 6, .75),
            (-.22, .86 * o, -32., 5, 1.5),
        )
        for kat, (z_k, boy_k, aci_z, n_tuy, dfaz) in enumerate(kanat_cfg):
            cirp = math.sin(faz - dfaz)
            geri = .24 + .12 * (an == "walk") - .14 * ac + .09 * cirp
            eg_z = math.radians(aci_z + 9. * cirp + (10. if kat == 0 else -6. if kat == 2 else 2.) * ac)
            for yan in (-1, 1):
                kok = I.g(-.13, yan * .09, z_k)
                # kanat yayı +Y/-Y boyunca açılır, hafif geriye (-X) süpürülür
                ana_yon = norm(Y_l * (yan * math.cos(eg_z)) + Z_u * math.sin(eg_z) - X_f * geri)
                ic_dik = norm(np.cross(ana_yon, X_f * yan))
                if np.dot(ic_dik, Z_u) < 0:
                    ic_dik = -ic_dik
                # altın + obsidyen kanat kolu kemeri
                kol_pts = [kok + ana_yon * (boy_k * s) + ic_dik * (.16 * boy_k * math.sin(math.pi * s)) - X_f * (.08 * boy_k * s * s)
                           for s in np.linspace(0., 1., 6)]
                G.boru(kol_pts, [.036 * o * (1 - i / 7.) + .008 * o for i in range(6)], "altin", 6)
                G.kure(kol_pts[2], .038 * o, "obsidyen", R, n=7, m=5)
                # katmanlı 3B vitray kanat tüyleri
                for k in range(n_tuy):
                    s = .18 + .80 * (k / max(1, n_tuy - 1))
                    # yay üstünde bağlantı noktası
                    idx_f = s * 5.
                    i0 = min(4, int(idx_f))
                    p_t = lerp(kol_pts[i0], kol_pts[i0 + 1], idx_f - i0)
                    # tüyler dışa (+Y/-Y) ve aşağı-geriye doğru yelpazelenir
                    t_yon = norm(ana_yon * (.45 + .55 * s) - ic_dik * (.65 - .35 * s) - X_f * (.18 + .08 * s))
                    t_boy = boy_k * (.42 + .46 * math.sin(math.pi * (.22 + .72 * s))) * (1. + .12 * ac)
                    t_en = (.095 - .010 * kat) * o
                    mat_v = vit_mats[(kat * 2 + k) % 4]
                    _tuy3d(G, p_t, t_yon, ic_dik, t_boy, t_en, .016 * o, mat_v, 6, .08)
                    # altın kurşun vitray çerçeve damarı (ön ve arka net)
                    G.boru([p_t, p_t + t_yon * (t_boy * .94)], [.010 * o, .004 * o], "altin", 4)

        # ---- 2) ZIRHLI BACAKLAR + SİYAH-ALTIN KATEDRAL CÜBBESİ ----
        bacaklar(G, I, "obsidyen", "obsidyen", .92, "altin")
        etek(G, I, "obsidyen", .96, (.115, .145), (.30, .32), n=24, satir=9,
             sal=V(-.16 if an == "walk" else -.04, 0, 0),
             aciklik=lambda a, q: math.cos(a) > .84 and q > .22, dalga=.035)
        # ön ve arka altın kenarlı tabard panelleri (arka görünüm zengin)
        for yon_x, vmat in ((1, "vitray2"), (-1, "vitray1")):
            g_t = []
            for i in range(6):
                s = i / 5.
                w = (.08 + .05 * s) * o
                c_p = I.K + I.Rk @ V(yon_x * (.13 + .11 * s), 0, .02) * o + V(-.08 * s * (an == "walk"), 0, -.76 * s * o)
                g_t.append([c_p + I.Rk[:, 1] * (w * q) for q in (-1., 0., 1.)])
            G.levha(g_t, "obsidyen")
            G.boru([r[0] for r in g_t], .014 * o, "altin", 5)
            G.boru([r[-1] for r in g_t], .014 * o, "altin", 5)
            # tabard eteğinde vitray elmas kakması
            _prizma(G, g_t[4][1] + I.Rk[:, 0] * (yon_x * .018 * o), I.Rk, .014 * o, .052 * o, .095 * o, vmat, 4)

        # ---- 3) SİYAH-ALTIN ZIRHLI GÖVDE + ARKA KANAT MADALYONU ----
        govde(G, I, "obsidyen", .92, .94, "altin")
        G.loft([(lerp(I.K, I.G, q), R[:, 0], R[:, 1], a * o, b * o)
                for q, a, b in ((.16, .092, .118), (.44, .105, .135), (.74, .132, .168), (.94, .112, .158), (1.02, .072, .105))], "obsidyen", 14)
        # göğüs ve sırtta altın zırh kaburgaları
        for k in range(3):
            z = -.08 - .11 * k
            G.boru([I.g(-.12, -.13, z + .02), I.g(.0, -.16, z), I.g(.135, 0, z - .03), I.g(.0, .16, z), I.g(-.12, .13, z + .02)],
                   .014 * o, "altin", 5)
        # göğüs kristal kutsal çekirdeği
        _prizma(G, I.g(.14, 0, -.15), R, .034 * o, .055 * o, .095 * o, "prizma", 6)
        _prizma(G, I.g(.148, 0, -.15), R, .018 * o, .030 * o, .055 * o, "priz2", 6)
        # sırt kanat bağlantı altın gül madalyonu (yakın arka görünüm)
        mc = I.g(-.145, 0, -.10)
        _halka3d(G, mc, X_f, .125 * o, .018 * o, "altin", 16, m=5)
        G.kure(mc, .055 * o, "prizma", R, n=8, m=5)
        for k in range(6):
            a = k * math.pi / 3
            G.boru([mc, mc + (Y_l * math.cos(a) + Z_u * math.sin(a)) * (.12 * o)], .010 * o, "altin", 4)
        # akan sırt kurdeleleri (Kumas)
        G.levha(B["stolaL"], "obsidyen")
        G.levha(B["stolaR"], "obsidyen")
        for key in ("stolaL", "stolaR"):
            G.boru([p for p in B[key][:, 0]], .010 * o, "altin", 4)

        # ---- 4) KOLLAR VE GOTİK OMUZLUKLAR ----
        kollar(G, I, "obsidyen", "altin", "obsidyen", .90)
        for yan in ("R", "L"):
            omuzluk(G, I, yan, "obsidyen", 1.22, 3, "altin")
            y = -1 if yan == "R" else 1
            c = I.oR if yan == "R" else I.oL
            G.bicak(c + R @ V(0, y * .08, .08) * o, norm(R @ V(-.2, y * .65, .75)), R[:, 0], .26 * o, .048 * o, "altin", .35, .45)

        # ---- 5) YÜZSÜZ KRİSTAL PRİZMA BAŞ + HALKA HALE ----
        # yüksek altın boyun zırhı
        G.loft([(I.g(0, 0, z), R[:, 0], R[:, 1], rx * o, ry * o)
                for z, rx, ry in ((.02, .11, .13), (.11, .135, .155))], "obsidyen", 12, kapak=False)
        _halka3d(G, I.g(0, 0, .11), Z_u, .145 * o, .014 * o, "altin", 16, m=5)
        # yüzsüz keskin 6 yüzeyli kristal prizma baş
        Rb = I.Rb
        bc = I.b(0, 0, .06)
        _prizma(G, bc, Rb, .118 * o, .106 * o, .225 * o, "prizma", 6)
        _prizma(G, bc, Rb, .072 * o, .065 * o, .155 * o, "priz2", 6)
        # prizmayı saran 6 ince altın kafes kaburgası
        for k in range(6):
            a = k * math.pi / 3
            rad = Rb[:, 0] * math.cos(a) * .124 * o + Rb[:, 1] * math.sin(a) * .112 * o
            G.boru([bc - Rb[:, 2] * (.21 * o), bc + rad + Rb[:, 2] * (.03 * o), bc + Rb[:, 2] * (.22 * o)],
                   [.006 * o, .011 * o, .006 * o], "altin", 4)
        # başı çevreleyen dönen 3B altın halka hale + 8 kristal ışın
        hc = I.b(-.06, 0, .12)
        h_nrm = norm(Rb[:, 0] * .85 + Rb[:, 2] * .52)
        u_h, v_h = _dik(h_nrm)
        _halka3d(G, hc, h_nrm, .255 * o, .018 * o, "altin", 24, m=6, eksen=(u_h, v_h))
        _halka3d(G, hc, h_nrm, .205 * o, .009 * o, "priz1", 20, m=4, eksen=(u_h, v_h))
        h_don = math.radians(f * (16. if an == "ulti" else 5.))
        for k in range(8):
            a = k * math.pi / 4 + h_don
            rad = u_h * math.cos(a) + v_h * math.sin(a)
            tan = -u_h * math.sin(a) + v_h * math.cos(a)
            L_sp = (.14 if k % 2 == 0 else .085) * o
            G.bicak(hc + rad * (.255 * o), rad, tan, L_sp, .022 * o, "altin" if k % 2 == 0 else "prizma", .45, .55)

        # ---- 6) ÇİFT MIZRAK (DOUBLE LANCE) ----
        h, d = I.hR, I.wr
        u_w, v_w = _dik(d, R[:, 1])
        RL = np.column_stack([u_w, v_w, d])
        p_alt, p_ust = h - d * (.64 * o), h + d * (.68 * o)
        G.boru([p_alt, h, p_ust], [.020 * o, .024 * o, .020 * o], "obsidyen", 7)
        # iki uçtaki altın haç kabzaları
        for u_p, sgn in ((p_ust, 1), (p_alt, -1)):
            _halka3d(G, u_p, d, .062 * o, .016 * o, "altin", 12, m=5)
            G.boru([u_p - u_w * (.15 * o), u_p + d * (sgn * .04 * o), u_p + u_w * (.15 * o)],
                   [.012 * o, .030 * o, .012 * o], "altin", 5)
        # üst dev kristal mızrak ucu
        _prizma(G, p_ust + d * (.30 * o), RL, .078 * o, .052 * o, .34 * o, "prizma", 6)
        _prizma(G, p_ust + d * (.30 * o), RL, .040 * o, .028 * o, .24 * o, "priz1", 6)
        # alt keskin vitray karşı mızrak ucu
        _prizma(G, p_alt - d * (.24 * o), np.column_stack([u_w, -v_w, -d]), .060 * o, .042 * o, .26 * o, "vitray1", 6)
        G.bicak(p_alt, -d, u_w, .40 * o, .052 * o, "altin", .35, .5)

    def fx(G, an, f, H):
        if an == "attack":
            silah_iz(G, sk, H, f, 4.8, 7.6, .65, 1.38, PRIZ, 2.5, "R", 0.)
            silah_iz(G, sk, H, f, 7.4, 10.2, -.55, -1.18, VIT, 2.4, "R", 0.)
            for t0, x, col in ((6.2, 2.55, PRIZ), (8.6, 2.35, VIT)):
                q = prog(f, t0, t0 + 3.6)
                if 0 <= q <= 1:
                    c = V(x, 0, 1.65)
                    _yuzuk3d(G, c, V(1, 0, 0), .85 * q * .65, .85 * q + .05, col[1], 24)
                    _kivilcim3d(G, c, q, 16, 1.6, col, int(t0 * 10))

        if an == "skill":
            # Vitray Yağmuru: havada gül-pencere halesi ve 3B açıyla yağan 16 vitray kristal kırığı
            if 2.2 < f < 14.5:
                sc = min(1., (f - 2.2) / 2.5) * min(1., (14.5 - f) / 2.2)
                G.halka(V(1.85, 0, 3.85), 1.45 * sc, 1.58 * sc, "altin2", True, n=40)
                G.halka(V(1.85, 0, 3.85), .95 * sc, 1.03 * sc, "priz2", True, n=32)
            vit_isik = ("vit1", "vit2", "vit3", "priz2")
            for k in range(16):
                t0 = 6.2 + k * .32
                ang = k * 2.399
                rad = .35 + 1.35 * rastgele(k, 4)
                tx = 1.85 + math.cos(ang) * rad
                ty = math.sin(ang) * rad
                q = prog(f, t0, t0 + 1.8)
                if 0 <= q <= 1:
                    p = V(tx - .45 * (1 - q), ty, lerp(3.85, .15, q))
                    Rd = Ry(-14) @ Rz(k * 45 + f * 30)
                    _prizma(G, p, Rd, .10, .06, .34, vit_isik[k % 4], 4)
                    G.boru([p, p + V(-.18, 0, .55)], [.04, .005], "priz1", 4)
                q2 = prog(f, t0 + 1.7, t0 + 4.0)
                if 0 <= q2 <= 1:
                    G.halka(V(tx, ty, .04), .62 * q2 * .70, .62 * q2 + .04, vit_isik[k % 4], True, n=18)
                    _kivilcim3d(G, V(tx, ty, .12), q2, 6, 1.0, VIT if k % 2 else PRIZ, 300 + k)

        if an == "ulti":
            # Kıyamet Prizması: üstte dönen dev kristal prizma + 360° altıgen ışık sütunları ve kırılma ışınları
            if 2.2 < f < 19.0:
                sc = min(1., (f - 2.2) / 3.5) * min(1., (19.0 - f) / 2.2)
                if sc > .04:
                    muhur(G, V(0, 0, .04), 3.7 * sc, f * .09, PRIZ, True, 6)
                    G.halka(V(0, 0, .05), 3.82 * sc, 3.94 * sc, "altin2", True, n=54)
                    pc = V(0, 0, 4.95)
                    Rp = Rz(f * 20) @ Rx(12 * math.sin(f * .5))
                    _prizma(G, pc, Rp, .46 * sc, .46 * sc, .82 * sc, "priz2", 6)
                    _prizma(G, pc, Rp, .24 * sc, .24 * sc, .52 * sc, "priz1", 6)
                    _yuzuk3d(G, pc, Rz(f * 15) @ V(.4, .2, 1), 1.05 * sc, 1.15 * sc, "altin2", 36)
                    _yuzuk3d(G, pc, Rz(-f * 18) @ V(-.3, .5, 1), .78 * sc, .86 * sc, "vit2", 32)
            # 360° altıgen etrafında 6 kırılan gökkuşağı-vitray yargı sütunu
            paletler = (PRIZ, VIT, ALTIN, MOR, ZAMAN, ("vit1", "vit3", "priz3"))
            for k in range(6):
                a = k * math.pi / 3 + .25
                px, py = math.cos(a) * 3.15, math.sin(a) * 3.15
                t0 = 7.4 + k * .65
                qw = prog(f, t0 - 2.2, t0)
                if 0 <= qw < 1:
                    G.halka(V(px, py, .05), .55 * qw, .62 * qw + .04, paletler[k][1], True, n=22)
                qk = prog(f, t0, t0 + 7.2)
                if 0 <= qk <= 1:
                    bk = math.sin(math.pi * min(1., qk * 1.1 + .10))
                    # üst prizmadan sütun tabanına kırılan 3B lazer ışını
                    G.boru([V(0, 0, 4.75), V(px, py, .12)], [.09 * bk + .01, .06 * bk + .01], paletler[k][0], 6)
                    _sutun3d(G, V(px, py, .03), .38 * bk, 5.2 * bk, paletler[k], 10)
                    G.halka(V(px, py, .05), 1.15 * qk * .75, 1.15 * qk + .05, paletler[k][1], True, n=26)
                    _kivilcim3d(G, V(px, py, .45), qk, 9, 1.6, paletler[k], 340 + k)

    def stola(yan):
        def fn(H, r):
            def u(f):
                I = sk(H(f))
                return [I.g(-.14, yan * (.05 + .07 * q), -.14) for q in (0., .5, 1.)]
            return Kumas(u, 11, 2.2, V(-7 if r else -2.5, yan * .9, 1.5 if r else .4), .06, govde_carp(sk, H, .16), yercekim=10)
        return fn

    boss("seraf", ad="Kırık Seraf", acik="Ayna katedralinin yüzsüz meleği. Altı vitray kanadı ve çift mızrağıyla ışık yağdırır.",
         skill="Vitray Yağmuru", ulti="Kıyamet Prizması", renk="#c8ecff", arena="aynakatedrali",
         sk=sk, H=H, ciz=ciz, fx=fx, ornek=dict(idle=[0, 4], walk=[2], attack=[4, 7, 9], skill=[7, 11], ulti=[8, 13]),
         kumas=dict(stolaL=stola(1), stolaR=stola(-1)))
seraf()
