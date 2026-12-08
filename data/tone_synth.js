/*
  声调合成：用 PSOLA 改录音的音高曲线，存成 game/audio/py/<音节>.wav（游戏优先用 wav）。
  - 单独的 a o e、i u ü（yi wu yu）四个声调：语音合成读不准，用一个平稳的元音录音按标准曲线合成。
  - 所有第三声音节：语音合成单念第三声只是「低平+一点点上扬」，和第二声分不清。
    这里改成课本的 214 全调：先降到很低，再明显升上去，并拉长一点。

  用法（只在要重新生成时用）：
    1. 本机开游戏：python -m http.server 8765 --directory game
    2. 开一个接收器（127.0.0.1:8766），把浏览器 POST 来的 wav 存到 game/audio/<路径>
    3. 把本文件放到 game/ 下，在 http://localhost:8765 的页面里用 <script> 载入，运行 await makeAll()
    4. python data/build_pinyin.py   （pinyin.js 会记下这些 wav）
  声调曲线：以 250 Hz 为 0，单位半音，横轴是有声段从头到尾（0–1）。
*/
const SR = 24000;
const CURVES = {
  1: [[0, 3.5], [1, 3.2]],
  2: [[0, -0.5], [0.25, -1], [1, 4.5]],                       // 从中间直接往上升
  3: [[0, -2], [0.4, -7.5], [0.62, -7.5], [1, 1]],            // 214：降到底、停一下、再升（比第二声的终点低）
  4: [[0, 5], [0.15, 5.2], [1, -4.5]],
};
const VOWEL_LEN = { 1: 0.5, 2: 0.5, 3: 0.72, 4: 0.4 };       // 单独元音的长度（秒）
const VOWELS = {                                              // 元音 → [来源录音, 长度倍数]
  a: ["audio/py/a1.mp3", 1], o: ["audio/py/o1.mp3", 1], e: ["audio/py/e1.mp3", 1],
  yi: ["audio/py/yi3.mp3", 0.65], wu: ["audio/py/wu3.mp3", 0.85], yu: ["audio/py/yu3.mp3", 0.85],   // i 读短一点
};
const TONE3_STRETCH = 1.35;
const RECEIVER = "http://127.0.0.1:8766/";

async function decode(url) {
  const ab = await (await fetch(url)).arrayBuffer();
  return (await new OfflineAudioContext(1, 1, SR).decodeAudioData(ab)).getChannelData(0).slice();
}
function period(x, c, lo = SR / 450, hi = SR / 90) {
  const W = Math.round(SR * 0.03), s = Math.max(0, Math.min(x.length - W - hi - 1, c - W / 2 | 0));
  let best = 0, bl = 0, e0 = 0;
  for (let i = 0; i < W; i++) e0 += x[s + i] ** 2;
  for (let l = Math.floor(lo); l <= hi; l++) {
    let cc = 0, e1 = 0;
    for (let i = 0; i < W; i++) { cc += x[s + i] * x[s + i + l]; e1 += x[s + i + l] ** 2; }
    cc /= Math.sqrt(e0 * e1) || 1;
    if (cc > best) { best = cc; bl = l; }
  }
  return [bl, best];
}
// 有声段：能量够、而且有周期的最长一段（声母 b p f s sh… 不在里面，原样保留）
function voicedSpan(x) {
  const H = Math.round(SR * 0.01); let mx = 0; const fr = [];
  for (let s = 0; s + 2 * H < x.length; s += H) { let e = 0; for (let i = 0; i < 2 * H; i++) e += x[s + i] ** 2; fr.push(Math.sqrt(e / 2 / H)); mx = Math.max(mx, fr[fr.length - 1]); }
  const ok = fr.map((r, k) => r > mx * 0.1 && period(x, k * H + H)[1] > 0.6);
  let best = [0, 0], st = -1;
  ok.concat([false]).forEach((v, k) => { if (v && st < 0) st = k; if (!v && st >= 0) { if (k - st > best[1] - best[0]) best = [st, k]; st = -1; } });
  return [best[0] * H, best[1] * H + H];
}
function curveAt(C, p) {
  for (let i = 1; i < C.length; i++) if (p <= C[i][0]) { const [p0, v0] = C[i - 1], [p1, v1] = C[i]; return v0 + (v1 - v0) * (p - p0) / (p1 - p0); }
  return C[C.length - 1][1];
}
// 把 x 的有声段换成新的音高曲线、新的长度；前面的声母和后面的尾巴原样保留
function retune(x, tone, outLen) {
  const [s0, s1] = voicedSpan(x);
  const marks = []; let [T0] = period(x, s0 + SR * 0.02 | 0);
  let m = s0; { let best = -1; for (let i = s0; i < s0 + T0; i++) if (x[i] > best) { best = x[i]; m = i; } }
  while (m < s1) {
    marks.push(m);
    const [T, c] = period(x, m); const TT = c > 0.5 ? T : T0; T0 = TT;
    let best = -1, nm = m + TT;
    for (let i = m + Math.round(TT * 0.8); i <= m + Math.round(TT * 1.2) && i < x.length; i++) if (x[i] > best) { best = x[i]; nm = i; }
    m = nm;
  }
  const per = marks.map((v, i) => i + 1 < marks.length ? marks[i + 1] - v : marks[i] - marks[i - 1]);
  outLen = outLen || (s1 - s0);
  const tail = x.length - s1, y = new Float32Array(s0 + outLen + tail + 2000);
  const FO = Math.min(s0, per[0] || 1);
  for (let i = 0; i < s0; i++) y[i] = x[i] * (i < s0 - FO ? 1 : (s0 - i) / FO);      // 声母：最后一个周期淡出，交给第一个周期接上
  for (let t = 0; t < outLen;) {
    const p = t / outLen, Tout = SR / (250 * 2 ** (curveAt(CURVES[tone], p) / 12));
    const srcPos = s0 + p * (s1 - s0); let k = 0, bd = 1e9;
    for (let i = 0; i < marks.length; i++) { const d = Math.abs(marks[i] - srcPos); if (d < bd) { bd = d; k = i; } }
    const c = marks[k], Ts = Math.round(Math.min(per[k], Tout * 1.5));
    for (let i = -Ts; i <= Ts; i++) {
      const yi = s0 + Math.round(t) + i;
      if (yi >= 0 && c + i >= 0 && c + i < x.length) y[yi] += x[c + i] * (0.5 + 0.5 * Math.cos(Math.PI * i / Ts));
    }
    t += Tout;
  }
  const F = Math.round(SR * 0.03);
  for (let i = 0; i < F; i++) y[s0 + outLen - 1 - i] *= i / F;                   // 结尾淡出
  const out = y.subarray(0, s0 + outLen + Math.round(SR * 0.08));
  let pk = 0, spk = 0; for (const v of out) pk = Math.max(pk, Math.abs(v)); for (const v of x) spk = Math.max(spk, Math.abs(v));
  return wav(out, spk / pk * 0.95);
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
const post = (name, blob) => fetch(RECEIVER + name, { method: "POST", body: blob });
// 元音：去掉前后静音，只留有声段，再按目标长度合成
async function makeVowel(v, t) {
  const [src, k] = VOWELS[v];
  const x = await decode(src), [s0, s1] = voicedSpan(x);
  const pad = new Float32Array(Math.round(SR * 0.08));
  const core = new Float32Array(pad.length + (s1 - s0)); core.set(x.subarray(s0, s1), pad.length);
  return retune(core, t, Math.round(SR * VOWEL_LEN[t] * k));
}
async function makeTone3(key) {
  const x = await decode(`audio/py/${key}.mp3`), [s0, s1] = voicedSpan(x);
  return retune(x, 3, Math.round(Math.max(s1 - s0, SR * 0.4) * TONE3_STRETCH));
}
async function makeAll(tone3Keys) {
  for (const v of Object.keys(VOWELS)) for (const t of [1, 2, 3, 4]) await post(`py/${v}${t}.wav`, await makeVowel(v, t));
  for (const k of tone3Keys) if (!/^(a|o|e|yi|wu|yu)3$/.test(k)) await post(`py/${k}.wav`, await makeTone3(k));
  return "done";
}
