/*
  单独的 a o e 读四个声调（ā á ǎ à）：语音合成读不准，所以用一个平稳的元音录音，
  按标准声调曲线重新调音高（PSOLA），合成 game/audio/py/{a,o,e}{1-4}.wav。

  用法（只在要重新生成时用）：
    1. 本机开游戏：python -m http.server 8765 --directory game
    2. 开一个接收器，把浏览器 POST 来的 wav 存到 game/audio/<路径>（只接受 py/xx1.wav 这种名字）
    3. 在 http://localhost:8765 的浏览器控制台里粘贴本文件，再运行 makeAll()
    4. python data/build_pinyin.py   （pinyin.js 会记下这些 wav）
  声调曲线：以 250 Hz 为 0，单位半音。第三声用课本的 214 全调，并拉长一点，孩子听得清。
*/
const SR = 24000;
const CURVES = {
  1: [[0, 3.5], [1, 3.2]],
  2: [[0, -2], [0.3, -2.4], [0.55, -1], [0.8, 1.5], [1, 3.8]],
  3: [[0, -1], [0.3, -4], [0.55, -5.2], [0.8, -3], [1, 0.5]],
  4: [[0, 5], [0.15, 5.2], [1, -4.5]],
};
const LENGTH = { 1: 0.5, 2: 0.5, 3: 0.65, 4: 0.4 };     // 秒
const SOURCES = { a: "audio/py/a1.mp3", o: "audio/py/o1.mp3", e: "audio/py/e1.mp3" };   // 吖 噢 婀
const RECEIVER = "http://127.0.0.1:8766/";

async function decode(url) {
  const ab = await (await fetch(url)).arrayBuffer();
  const b = await new OfflineAudioContext(1, 1, SR).decodeAudioData(ab);
  return b.getChannelData(0).slice();
}
function period(x, c, lo = SR / 450, hi = SR / 120) {      // 自相关找一个周期的长度
  const W = Math.round(SR * 0.03), s = Math.max(0, c - W / 2 | 0);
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
async function psola(url, tone) {
  const x = await decode(url);
  // 有声段
  const W = Math.round(SR * 0.02); let mx = 0; const rms = [];
  for (let s = 0; s + W < x.length; s += W) { let e = 0; for (let i = 0; i < W; i++) e += x[s + i] ** 2; e = Math.sqrt(e / W); rms.push(e); mx = Math.max(mx, e); }
  const a = rms.findIndex(r => r > mx * 0.12), b = rms.length - 1 - [...rms].reverse().findIndex(r => r > mx * 0.12);
  const s0 = a * W, s1 = (b + 1) * W;
  // 基音标记：每个周期的波峰
  const marks = []; let [T0] = period(x, s0 + SR * 0.03 | 0);
  let m = s0; { let best = -1; for (let i = s0; i < s0 + T0; i++) if (x[i] > best) { best = x[i]; m = i; } }
  while (m < s1) {
    marks.push(m);
    const [T, c] = period(x, m); const TT = c > 0.5 ? T : T0; T0 = TT;
    let best = -1, nm = m + TT;
    for (let i = m + Math.round(TT * 0.8); i <= m + Math.round(TT * 1.2) && i < x.length; i++) if (x[i] > best) { best = x[i]; nm = i; }
    m = nm;
  }
  const per = marks.map((v, i) => i + 1 < marks.length ? marks[i + 1] - v : marks[i] - marks[i - 1]);
  const C = CURVES[tone];
  const st = p => { for (let i = 1; i < C.length; i++) if (p <= C[i][0]) { const [p0, v0] = C[i - 1], [p1, v1] = C[i]; return v0 + (v1 - v0) * (p - p0) / (p1 - p0); } return C[C.length - 1][1]; };
  const srcLen = s1 - s0, outLen = Math.round(SR * LENGTH[tone]);
  const pad = Math.round(SR * 0.08), y = new Float32Array(outLen + 2 * pad + 2000);
  // 按目标音高的间隔，一个周期一个周期地叠加（汉宁窗）
  for (let t = 0; t < outLen;) {
    const p = t / outLen, Tout = SR / (250 * 2 ** (st(p) / 12));
    const srcPos = s0 + p * srcLen; let k = 0, bd = 1e9;
    for (let i = 0; i < marks.length; i++) { const d = Math.abs(marks[i] - srcPos); if (d < bd) { bd = d; k = i; } }
    const c = marks[k], Ts = Math.round(Math.min(per[k], Tout * 1.5));
    for (let i = -Ts; i <= Ts; i++) {
      const w = 0.5 + 0.5 * Math.cos(Math.PI * i / Ts), yi = pad + Math.round(t) + i;
      if (yi >= 0 && yi < y.length && c + i >= 0 && c + i < x.length) y[yi] += x[c + i] * w;
    }
    t += Tout;
  }
  const F = Math.round(SR * 0.03);
  for (let i = 0; i < F; i++) { y[pad + i] *= i / F; y[pad + outLen - 1 - i] *= i / F; }
  for (let i = pad + outLen; i < y.length; i++) y[i] = 0;
  let pk = 0, spk = 0; for (const v of y) pk = Math.max(pk, Math.abs(v)); for (const v of x) spk = Math.max(spk, Math.abs(v));
  return wav(y, spk / pk * 0.95);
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
async function makeAll() {
  for (const [v, src] of Object.entries(SOURCES)) for (const t of [1, 2, 3, 4])
    await fetch(`${RECEIVER}py/${v}${t}.wav`, { method: "POST", body: await psola(src, t) });
  return "done";
}
