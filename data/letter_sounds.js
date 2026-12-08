/*
  拼音闪卡上每个字母的读音：game/audio/letter/<字母>.wav，全部读第一声（老师的要求：b 读 bō，f 读 fō，d 读 dē……）。
  只剪接自然录音，不改音高（改音高的声音会颤）：
  - 有第一声录音的（bo1、ge1、ai1……）：从开始剪到音高开始往下滑之前（语音合成单念时结尾会往下掉）。
  - 只有第四声录音的（te4、ne4、le4、ri4、er4）：第四声开头是高的，剪下音高还没往下掉的那一段，就是第一声。
  - 只有第二声录音的（fo2、de2）：声母那一段（f 的摩擦、d 的爆破）接上别的第一声音节里平稳的元音（bō 的 o、hē 的 e）。
  - 元音开头的（a、i、ing…）跳过开头往上滑的一小段；平稳段比第一声低的（o、e、u…）整段抬高几个半音（不改起伏）。

  用法（只在要重新生成时用）：
    1. 本机开游戏：python -m http.server 8765 --directory game
    2. 开接收器（127.0.0.1:8766），把浏览器 POST 来的 wav 存到 game/audio/<路径>
    3. 把本文件放到 game/ 下，在 http://localhost:8765 的页面里用 <script> 载入，运行 await makeLetters()
*/
const SR = 24000;
const RECEIVER = "http://127.0.0.1:8766/";
// 字母（文件名，ü 写成 v）→ 怎么做
const LETTERS = {
  b: ["trim", "bo1"], p: ["trim", "po1"], m: ["trim", "mo1"], f: ["splice", "fo2", "bo1"],
  d: ["splice", "de2", "he1"], t: ["trim", "te4"], n: ["trim", "ne4"], l: ["trim", "le4"],
  g: ["trim", "ge1"], k: ["trim", "ke1"], h: ["trim", "he1"], j: ["trim", "ji1"], q: ["trim", "qi1"], x: ["trim", "xi1"],
  zh: ["trim", "zhi1"], ch: ["trim", "chi1"], sh: ["trim", "shi1"], r: ["trim", "ri4"], z: ["trim", "zi1"], c: ["trim", "ci1"], s: ["trim", "si1"],
  a: ["trim", "a1"], o: ["trim", "o1"], e: ["trim", "e1"], i: ["trim", "yi1", 0.26], u: ["trim", "wu1"], v: ["trim", "yu1"],
  ai: ["trim", "ai1"], ei: ["trim", "bei1"],   /* 诶 单念是往上升的；用 bēi 去掉 b 后平稳的 ei */ ui: ["trim", "wei1"], ao: ["trim", "ao1"], ou: ["trim", "ou1"], iu: ["trim", "you1"],
  ie: ["trim", "ye1"], ve: ["trim", "yue1"], er: ["trim", "er4"],
  an: ["trim", "an1"], en: ["trim", "en1"], in: ["trim", "yin1"], un: ["trim", "wen1"], vn: ["trim", "yun1"],
  ang: ["trim", "ang1"], eng: ["trim", "eng1"], ing: ["trim", "ying1"], ong: ["trimfile", "audio/letter/ong.mp3"],
  zhi: ["trim", "zhi1"], chi: ["trim", "chi1"], shi: ["trim", "shi1"], ri: ["trim", "ri4"], zi: ["trim", "zi1"], ci: ["trim", "ci1"], si: ["trim", "si1"],
  yi: ["trim", "yi1"], wu: ["trim", "wu1"], yu: ["trim", "yu1"], ye: ["trim", "ye1"], yue: ["trim", "yue1"],
  yuan: ["trim", "yuan1"], yin: ["trim", "yin1"], yun: ["trim", "yun1"], ying: ["trim", "ying1"],
};
const src = k => k.includes("/") ? k : `audio/py/${k}.mp3`;

async function decode(url) {
  const ab = await (await fetch(url)).arrayBuffer();
  return (await new OfflineAudioContext(1, 1, SR).decodeAudioData(ab)).getChannelData(0).slice();
}
function period(x, c) {
  const W = Math.round(SR * 0.025), s = Math.max(0, c - (W >> 1)), hi = SR / 90 | 0;
  if (s + W + hi >= x.length) return [0, 0];
  let best = 0, bl = 0, e0 = 0;
  for (let i = 0; i < W; i++) e0 += x[s + i] ** 2;
  for (let l = SR / 450 | 0; l <= hi; l++) {
    let cc = 0, e1 = 0;
    for (let i = 0; i < W; i++) { cc += x[s + i] * x[s + i + l]; e1 += x[s + i + l] ** 2; }
    cc /= Math.sqrt(e0 * e1) || 1;
    if (cc > best) { best = cc; bl = l; }
  }
  return [bl, best];
}
// 分析：每 5 毫秒一帧，能量、是否有声、音高（半音，250 Hz 为 0）
function frames(x) {
  const H = Math.round(SR * 0.005); let mx = 0; for (const v of x) mx = Math.max(mx, Math.abs(v));
  const out = [];
  for (let c = 0; c < x.length; c += H) {
    let e = 0, n = 0; for (let i = Math.max(0, c - 60); i < Math.min(x.length, c + 60); i++) { e += x[i] ** 2; n++; }
    const rms = Math.sqrt(e / n), [T, q] = rms > mx * 0.05 ? period(x, c) : [0, 0];
    out.push({ c, rms: rms / mx, st: q > 0.6 ? 12 * Math.log2(SR / T / 250) : null });
  }
  // 去掉八度错误，7 点中值平滑
  const all = out.map(f => f.st).filter(s => s !== null).sort((a, b) => a - b), med = all[all.length >> 1];
  const raw = out.map(f => f.st === null || Math.abs(f.st - med) > 5 ? null : f.st);
  out.forEach((f, i) => { const w = raw.slice(Math.max(0, i - 3), i + 4).filter(s => s !== null).sort((a, b) => a - b); f.sm = raw[i] === null ? null : w[w.length >> 1]; });
  return out;
}
// 开始：第一个有声音的地方（声母 s sh f 的摩擦声也算）；结束：音高开始往下掉之前。
// level：平稳段的音高。第四声来源（te4…）用开头一段，其余用中间一段（开头常有一小段上扬）
// vowelStart：元音开头的字母，跳过开头往上滑的那一小段，从已经到了平稳音高的地方开始（听起来就不像第二声）
function trimPoints(x, maxLen, opt = {}) {
  const fr = frames(x);
  const s0 = fr.findIndex(f => f.rms > 0.02);
  const voiced = fr.map((f, i) => [f, i]).filter(([f]) => f.sm !== null && f.rms > 0.06);
  const v0 = voiced[0][1], vl = voiced[voiced.length - 1][1], span = vl - v0;
  const win = opt.fall4 ? [v0, v0 + Math.max(6, span * 0.3)] : [v0 + span * 0.25, v0 + span * 0.6];
  const mid = voiced.filter(([, i]) => i >= win[0] && i <= win[1]).map(([f]) => f.sm).sort((a, b) => a - b);
  const lvl = mid[mid.length >> 1];
  let first = v0;
  if (opt.vowelStart) while (first < vl && !(fr[first].sm !== null && fr[first].sm >= lvl - 1.2)) first++;
  let reach = first; while (reach < vl && !(fr[reach].sm !== null && fr[reach].sm >= lvl - 0.6)) reach++;   // 开头往上滑的那段不算「往下掉」
  let end = vl;
  for (let i = reach + 4; i + 2 <= vl; i++) if ([0, 1, 2].every(k => fr[i + k].sm !== null && fr[i + k].sm < lvl - 1.2)) { end = i; break; }
  // m n l r 的鼻音、边音本身有音高，开头往上滑会听成第二声：只留滑到快平稳时前面 30 毫秒
  if (opt.sonorant) { let k = v0; while (k < vl && !(fr[k].sm !== null && fr[k].sm >= lvl - 1.5)) k++; first = Math.max(v0, k - 6); }
  const start = opt.vowelStart || opt.sonorant ? fr[first].c : Math.max(0, fr[s0].c - Math.round(SR * 0.01));
  const endC = Math.min(fr[end].c, start + Math.round(SR * (maxLen || 0.5)));
  const kept = fr.filter(f => f.c >= Math.max(start, fr[v0].c) && f.c <= endC && f.sm !== null && f.rms > 0.06).map(f => f.sm);
  const qq = p => kept[Math.min(kept.length - 1, Math.floor(p * kept.length))];
  const range = kept.length > 4 ? Math.abs(qq(0.95) - qq(0.1)) : 0;          // 留下的这段，音高从头到尾变了多少
  return { start, voicedStart: fr[v0].c, end: endC, lvl, range };
}
// 整段音高一起抬高 semis 个半音（不改长短，也不改起伏），只用在原来太低、听起来不像第一声的几个
// level 给了就把这一段拉平到这个高度（只用在整段慢慢往上走、听起来像第二声的几个）
function lift(x, a, b, semis, level = null) {
  const seg = x.slice(a, b);
  const marks = []; let m = 0;
  { const [T] = period(seg, Math.min(seg.length - 1, SR * 0.02 | 0)); let best = -1; for (let i = 0; i < (T || 100); i++) if (seg[i] > best) { best = seg[i]; m = i; } }
  let T0 = period(seg, m + 200)[0] || 96;
  while (m < seg.length) {
    marks.push(m);
    const [T, c] = period(seg, m); const TT = c > 0.5 && Math.abs(T - T0) < T0 * 0.25 ? T : T0; T0 = TT;
    let best = -1, nm = m + TT;
    for (let i = m + Math.round(TT * 0.85); i <= m + Math.round(TT * 1.15) && i < seg.length; i++) if (seg[i] > best) { best = seg[i]; nm = i; }
    m = nm;
  }
  const per = marks.map((v, i) => i + 1 < marks.length ? marks[i + 1] - v : marks[i] - marks[i - 1]);
  const sper = per.map((_, i) => per.slice(Math.max(0, i - 2), i + 3).sort((p, q) => p - q)[Math.min(2, per.slice(Math.max(0, i - 2), i + 3).length >> 1)]);
  const y = new Float32Array(seg.length + 400);
  let k = 0;
  for (let t = marks[0]; t < seg.length;) {
    while (k + 1 < marks.length && Math.abs(marks[k + 1] - t) < Math.abs(marks[k] - t)) k++;
    const c = marks[k], P = per[k];
    const Tout = level === null ? P / 2 ** (semis / 12) : SR / (250 * 2 ** (level / 12)) * (P / sper[k]);   // 拉平时保留每个周期本来的细小变化
    const Ts = Math.round(Math.min(P, Tout * 1.5));
    for (let i = -Ts; i <= Ts; i++) { const yi = Math.round(t) + i; if (yi >= 0 && yi < y.length && c + i >= 0 && c + i < seg.length) y[yi] += seg[c + i] * (0.5 + 0.5 * Math.cos(Math.PI * i / Ts)); }
    t += Tout;
  }
  const out = new Float32Array(x.length); out.set(x.subarray(0, a)); out.set(y.subarray(0, b - a), a);
  return out;
}
const VOWEL_INITIAL = new Set("a o e i u v ai ei ui ao ou iu ie ve er an en in un vn ang eng ing ong yi wu yu ye yue yuan yin yun ying".split(" "));
const TARGET = 3.3;                  // 第一声的高度（半音，250 Hz 为 0）；低于 TARGET-1.3 的抬到这个高度
function render(parts) {             // parts：[{x, a, b}]，依次接起来；接缝处 10 毫秒交叉淡化，结尾 50 毫秒淡出
  const pad = Math.round(SR * 0.06), X = Math.round(SR * 0.01);
  const len = parts.reduce((s, p) => s + (p.b - p.a), 0) - X * (parts.length - 1);
  const y = new Float32Array(len + 2 * pad);
  let at = pad;
  parts.forEach((p, k) => {
    const n = p.b - p.a;
    for (let i = 0; i < n; i++) {
      let g = 1;
      if (k > 0 && i < X) g = i / X;
      if (k < parts.length - 1 && n - i <= X) g = Math.min(g, (n - i) / X);
      if (k === 0 && i < SR * 0.012) g = Math.min(g, i / (SR * 0.012));
      y[at + i] += p.x[p.a + i] * g;
    }
    at += n - X;
  });
  const F = Math.round(SR * 0.05), endAt = pad + len;
  for (let i = 0; i < F; i++) y[endAt - 1 - i] *= i / F;
  let pk = 0; for (const v of y) pk = Math.max(pk, Math.abs(v));
  return wav(y, 0.9 / pk);
}
function wav(y, gain) {
  const n = y.length, buf = new ArrayBuffer(44 + n * 2), dv = new DataView(buf);
  const ws = (o, s) => { for (let i = 0; i < s.length; i++) dv.setUint8(o + i, s.charCodeAt(i)); };
  ws(0, "RIFF"); dv.setUint32(4, 36 + n * 2, true); ws(8, "WAVE"); ws(12, "fmt "); dv.setUint32(16, 16, true);
  dv.setUint16(20, 1, true); dv.setUint16(22, 1, true); dv.setUint32(24, SR, true); dv.setUint32(28, SR * 2, true);
  dv.setUint16(32, 2, true); dv.setUint16(34, 16, true); ws(36, "data"); dv.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) dv.setInt16(44 + i * 2, Math.max(-1, Math.min(1, y[i] * gain)) * 32767, true);
  return new Blob([buf], { type: "audio/wav" });
}
async function makeLetter(name) {
  const [how, a, b] = LETTERS[name];
  if (how === "trim" || how === "trimfile") {
    let x = await decode(src(a));
    const t = trimPoints(x, typeof b === "number" ? b : 0.5, { fall4: /4$/.test(a), vowelStart: VOWEL_INITIAL.has(name), sonorant: /^[mnlr]$/.test(name) });
    if (t.lvl < TARGET - 1.3) x = lift(x, t.voicedStart, t.end, TARGET - t.lvl);
    else if (t.range > 1.0) x = lift(x, Math.max(t.start, t.voicedStart), t.end, 0, Math.min(Math.max(t.lvl, 3), 4.5));
    return render([{ x, a: t.start, b: t.end }]);
  }
  // splice：a 的声母部分（有声之前）+ b 的平稳第一声元音（b 是一个第一声音节，取它平稳的有声部分）
  const x = await decode(src(a)), t = trimPoints(x);
  const yv = await decode(src(b)), tv = trimPoints(yv, 0.4, { vowelStart: true });
  return render([{ x, a: t.start, b: t.voicedStart + Math.round(SR * 0.012) }, { x: yv, a: tv.start, b: tv.end }]);
}
async function makeLetters(names = Object.keys(LETTERS)) {
  const done = [];
  for (const n of names) { await fetch(`${RECEIVER}letter/${n}.wav`, { method: "POST", body: await makeLetter(n) }); done.push(n); }
  return done;
}
