import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from cekirdek import *
from roller import ROLLER, FPS
from bosslar import BOSSLAR
import uc_rol, ek_roller, ek_bosslar, menzilli, alti_rol
kur(); ids = sys.argv[sys.argv.index("--")+1:]; S = []
for i in ids:
    c = ROLLER.get(i) or BOSSLAR[i]; b = i in BOSSLAR; W, H = (256,208) if b else (128,128); r = []
    for an, n, fs in (("idle",8,[0]),("attack",14 if b else 10,[7] if b else [5]),("skill",16 if b else 14,[9]),("ulti",20 if b else 18,[13])):
        KU = {k: y(c["H"][an], False).calistir(n, an == "idle", 12) for k, y in c["kumas"].items()}
        for f in fs: G = Geo(); c["ciz"](G, c["sk"](c["H"][an](f)), an, f, {k: v[f] for k, v in KU.items()}); c["fx"](G, an, f, c["H"][an]); r.append(cek(G, W, H)[0])
    S.append(np.hstack(r))
w = max(s.shape[1] for s in S); P = np.zeros((sum(s.shape[0] for s in S), w, 4)); P[...] = (.2,.19,.28,1); y = 0
for s in S: h, q, _ = s.shape; m = s[...,3:] > 0; P[y:y+h,:q] = np.where(m, s, P[y:y+h,:q]); y += h
yaz(np.kron(P, np.ones((2,2,1))), os.path.join(KLASOR, "onizleme.png"))
