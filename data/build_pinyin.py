"""
拼音乐园用的音节清单：game/pinyin.js
  window.PINYIN = { syl: { "ba1": "八", ... } }
键是 game/audio/py/ 里已有的录音，值是录音时借用的字（没有录音文件时，电脑语音读这个字）。
声调抢答、拼一拼只从这些音节里出题，所以每道题都有录音。

用法：python data/build_pinyin.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / "game" / "audio" / "py"
EXTRA_CHARS = {"o1": "噢", "ei1": "诶", "ang1": "肮", "eng1": "鞥"}   # make_pinyin_audio.py 补录的

plan = {p["key"]: p["char"] for p in json.loads((ROOT / "data" / "syllables.json").read_text(encoding="utf-8"))}
plan.update(EXTRA_CHARS)
have = sorted({p.stem for p in PY.glob("*.mp3")} | {p.stem for p in PY.glob("*.wav")})
syl = {k: plan.get(k, "") for k in have if not k.endswith("5")}   # 轻声不用
# 单独的 a o e 的四个声调：语音合成读不准，用 data/tone_synth.js 按声调曲线合成的 wav，优先用
file = {k: f"py/{k}.wav" for k in have if (PY / f"{k}.wav").exists()}
VOWEL = {"a": "啊", "o": "噢", "e": "婀"}     # 没有录音时电脑语音读的字（只是备用）
# 第一声直接用剪好的自然录音（data/tone_synth.js 的 trimNatural）：a o e 单念时音高会往下滑，wu 会滑成 wo
for k, f in {"a1": "letter/a.wav", "o1": "letter/o.wav", "e1": "letter/e.wav", "wu1": "letter/u.wav"}.items():
    file[k] = f
for k in file:
    syl[k] = VOWEL.get(k[0], syl.get(k, "")) if k[0] in VOWEL and len(k) == 2 else syl.get(k, "")
out = "window.PINYIN = " + json.dumps({"syl": syl, "file": file}, ensure_ascii=False, separators=(",", ":")) + ";\n"
(ROOT / "game" / "pinyin.js").write_text(out, encoding="utf-8")
print(len(syl), "个音节")
