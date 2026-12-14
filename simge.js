// Menüdeki piksel simgeler: roller harf harf çizilmiş 14x14 resimlerdir, boss'ların gök cisimleri hesapla çizilir.
// Harfler: a rolün rengi, b koyu, w beyaz, m açık çelik, n koyu çelik, k tahta, . boş
const Simge = (() => {
  const ROL = {
    savasci: "............ww|...........wmw|..........wmw.|.........wmw..|........wmw...|.......wmw....|......wmw.....|.aa..wmw......|.aaawmw.......|..aaaw........|...aaa........|..kkaaa.......|.kk...aa......|kk............",
    tank: ".aaaaaaaaaaaa.|.ammmmaannnna.|.ammmmaannnna.|.ammmmaannnna.|.aaaaaaaaaaaa.|.aaaaaaaaaaaa.|.ammmmaannnna.|.ammmmaannnna.|..ammmaannna..|..ammmaannna..|...ammaanna...|....amaana....|.....aaaa.....|......aa......",
    suikastci: "w............w|ww..........ww|.mw........wm.|..mw......wm..|...mw....wm...|....mw..wm....|.....mwwm.....|......ww......|.a...wmmw...a.|..aawm..mwaa..|...aa....aa...|..kka....akk..|.kk.a....a.kk.|kk..........kk",
    nisanci: "...aa.........|....aaa.......|.....waa......|.....w.aa.....|.....w..aa....|.....w...a.w..|kkkkkkkkkkkwww|kkkkkkkkkkkwww|.....w...a.w..|.....w..aa....|.....w.aa.....|.....waa......|....aaa.......|...aa.........",
    buyucu: ".........aaa..|........awwaa.|........awaaa.|........aaaaa.|.a.......aaa..|aaa.....kk....|.a.....kk.....|......kk......|.....kk...a...|....kk...aaa..|...kk.....a...|..kk..........|.kk...........|kk............",
    sifaci: "....aaaaaa....|...a......a...|....aaaaaa....|..............|.....wwww.....|.....wwww.....|..wwwwwwwwww..|..wwwwwwwwww..|..wwwwwwwwww..|.....wwww.....|.....wwww.....|.....wwww.....|.....wwww.....|..............",
    cagirici: "..............|.....aaaa.....|...aaaaaaaa...|..aaaaaaaaaa..|..aabbaabbaa..|.aaabbaabbaaa.|.aaabbaabbaaa.|.aaaaaaaaaaaa.|.aaaaabbaaaaa.|.aaaaaaaaaaaa.|.aaaaaaaaaaaa.|.aa.aaaaa.aaa.|.a...aaa...aa.|......a.......",
    kesis: "..............|...wwwwwwww...|..wwbwwbwwbww.|..wwbwwbwwbww.|..wwbwwbwwbww.|.wwwwwwwwwwww.|.wwbbbbbwwwww.|.wwwwwwwbwwww.|..wwwwwwbwww..|...wwwwwwww...|...aaaaaaaa...|...aabaabaa...|...aaaaaaaa...|..............",
    simyaci: ".....kkkk.....|......ww......|......ww......|.....wwww.....|.....w..w.....|....w....w....|....w....w....|...waaaaaaw...|..waawaaaaaw..|..waaaaawaaw..|.waaaaaaaaaaw.|.waawaaaaaaaw.|.wwaaaaaaaaww.|..wwwwwwwwww..",
    ozan: "....aaaaaaaaa.|....aaaaaaaaa.|....aa.....aa.|....aa.....aa.|....aa.....aa.|....aa.....aa.|....aa.....aa.|....aa.....aa.|..aaaa...aaaa.|.aaaaa..aaaaa.|.aawaa..aawaa.|.aaaaa..aaaaa.|..aaa....aaa..|..............",
  };
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), kar = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k)), SABIT = { w: [246, 242, 255], m: [176, 190, 216], n: [98, 112, 146], k: [146, 94, 58] };
  // Gök cismi: 18x18 karede her noktanın rengi. u, v: -1..1, r: merkeze uzaklık, a: açı
  const GOK = {
    ay: (u, v, r) => [[-.35, -.3, .24], [.36, .2, .3], [.1, -.62, .14], [-.25, .52, .17]].some(([x, y, k]) => Math.hypot(u - x, v - y) < k) ? "k" : "c",
    kor: (u, v, r, a) => r > .68 ? (Math.cos(a * 8) > .1 ? "d" : "") : Math.hypot(u + .2, v - .1) < .2 ? "k" : "c",
    dal: (u, v, r, a) => r > .76 ? (Math.sin(a * 9) > -.2 ? "g" : "") : Math.hypot(u - .25, v + .2) < .22 ? "k" : "c",
    saat: (u, v, r) => r > .84 ? "k" : Math.abs(u) < .12 && v < .1 && v > -.62 || Math.abs(v) < .12 && u > -.1 && u < .45 ? "g" : "c",
    girdap: (u, v, r, a) => Math.sin(a * 3 + r * 7) > .25 ? "k" : "c",
    gul: (u, v, r, a) => r > .48 ? ["#ed7385", "#809ef2", "#f7cc6b", "#ad80ed"][Math.floor((a + Math.PI) / (Math.PI * 2) * 12) % 4] : r > .36 ? "g" : "c",
  };
  const hazir = {};
  function ciz(n, f) { const c = document.createElement("canvas"); c.width = c.height = n; const x = c.getContext("2d"), v = x.createImageData(n, n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const r = f(i, j); if (r) v.data.set([...r, 255], (j * n + i) * 4); } x.putImageData(v, 0, 0); return c.toDataURL(); }
  function rol(id, renk) { const L = (ROL[id] || "").split("|"), a = hex(renk); return hazir[id] ||= ciz(14, (i, j) => { const h = L[j]?.[i]; return !h || h === "." ? null : h === "a" ? (j > 8 ? kar(a, [0, 0, 0], .18) : a) : h === "b" ? kar(a, [10, 7, 20], .82) : SABIT[h]; }); }
  function boss(id, g) { // g: Sahne.gorunus(id)
    const bin = (c) => c.map((v) => Math.round(v * 255)), C = { c: bin(g.c), k: bin(g.krater), d: kar(bin(g.r), [0, 0, 0], .1), g: kar(bin(g.r), [8, 6, 16], .72) }, F = GOK[g.gok] || GOK.ay;
    return hazir[id] ||= ciz(18, (i, j) => { const u = (i - 8.5) / 9, v = (j - 8.5) / 9, r = Math.hypot(u, v); if (r > 1) return null; const h = F(u, v, r, Math.atan2(v, u)); return !h ? null : h[0] === "#" ? hex(h) : h === "c" && u + v > .75 ? kar(C.c, C.k, .5) : C[h]; });
  }
  return { rol, boss };
})();
