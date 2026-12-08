"""
给游戏生成录音：game/audio/<文字>.mp3
用微软自然人声（edge-tts），比 Windows 自带语音读得准，第三声也自然。
游戏读字时会先找录音，找不到才用电脑语音。

用法：
    pip install edge-tts
    python data/make_audio.py           # 只生成还没有的录音
    python data/make_audio.py --force   # 全部重新生成（太棒了/再想想 不动）
音节录音的清单 data/syllables.json 由 data/build_dict.py 生成。
"""
import asyncio, json, sys
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "game" / "audio"
VOICE = "zh-CN-XiaoxiaoNeural"          # 标准、清楚的女声
KEEP = {"太棒了", "再想想"}               # 小女孩声音，另外做的

# 多音字：单独读一个字时，电脑可能读成另一个音。
# 这里换成同音同调、只有一个读音的字来录，录出来的声音完全一样。
SPEAK_AS = {
    "校": "笑",   # xiào，不要读成 jiào
    "还": "孩",   # hái，不要读成 huán
    "数": "树",   # shù，不要读成 shǔ
    "背": "被",   # bèi，不要读成 bēi
    "都": "兜",   # dōu，不要读成 dū
    "地": "弟",   # dì，不要读成 de
    "分": "芬",   # fēn，不要读成 fèn
    "中": "钟",   # zhōng，不要读成 zhòng
    "会": "惠",   # huì，不要读成 kuài
    "要": "药",   # yào，不要读成 yāo
    "几": "挤",   # jǐ，不要读成 jī
    "长": "常",   # cháng，不要读成 zhǎng
    "子": "紫",   # zǐ，不要读成轻声 zi
    "头": "投",   # tóu，不要读成轻声 tou
    "答": "达",   # dá，不要读成 dā
}


def texts():
    d = json.loads((ROOT / "data" / "wordlist.json").read_text(encoding="utf-8"))
    out = []
    for e in d["entries"]:
        out.append(e["word"])
    for w in d["words"]:
        out.append(w["word"])
    for s in d["sentences"]:
        out.append(s["sentence"])
    seen, res = set(), []
    for t in out:
        if t not in seen and t not in KEEP:
            seen.add(t); res.append(t)
    return res


async def make(text, sem, force):
    speak = SPEAK_AS.get(text, text)
    # 单字、词读慢一点，孩子听得清声调；句子正常一点
    rate = "-5%" if len(text) > 4 else "-20%"
    return await make_file(OUT / f"{text}.mp3", speak, rate, sem, force)


async def make_file(path, speak, rate, sem, force):
    if path.exists() and not force:
        return "skip"
    err = None
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(speak, VOICE, rate=rate).save(str(path))
                if path.stat().st_size > 1000:
                    return "ok"
            except Exception as ex:      # 网络偶尔出错，重试
                err = ex
            await asyncio.sleep(1 + attempt)
        print("失败:", path.name, err)
        return "fail"


async def main():
    force = "--force" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    ts = texts()
    sem = asyncio.Semaphore(6)
    res = await asyncio.gather(*(make(t, sem, force) for t in ts))
    print(f"字词句 {len(ts)} 条：新生成 {res.count('ok')}，已有 {res.count('skip')}，失败 {res.count('fail')}")
    # 音节录音：audio/py/hao3.mp3。课堂同步里加的新字，按拼音放这个录音
    # （data/syllables.json 由 build_dict.py 生成：每个音节用一个只有这个读音的字来录）
    plan = json.loads((ROOT / "data" / "syllables.json").read_text(encoding="utf-8"))
    (OUT / "py").mkdir(exist_ok=True)
    res = await asyncio.gather(*(make_file(OUT / "py" / f"{p['key']}.mp3", p["char"], "-20%", sem, force) for p in plan))
    print(f"音节 {len(plan)} 个：新生成 {res.count('ok')}，已有 {res.count('skip')}，失败 {res.count('fail')}")


if __name__ == "__main__":
    asyncio.run(main())
