"""
拼音乐园要用、但音节录音里还没有的几个音：
单独读的韵母 o、ei、ang、eng，和 o 的四个声调（声调抢答要用）。
每个音用一个只有这个读音的字来录，存成 game/audio/py/<音节>.mp3，和其他音节录音放在一起。

ong 不是独立的音节，没有字可以借，先用 嗡(wēng) 录一个最接近的音，存成 game/audio/letter/ong.mp3。

用法：python data/make_pinyin_audio.py [--force]
"""
import asyncio, sys
from pathlib import Path

from make_audio import make_file, OUT

EXTRA = {
    "py/o1.mp3": "噢",     # ō
    "py/o2.mp3": "哦",     # ó（哦 可能读 ó 或 ò，录完要听一下）
    "py/o4.mp3": "哦",     # ò
    "py/ei1.mp3": "诶",    # ēi
    "py/ang1.mp3": "肮",   # āng
    "py/eng1.mp3": "鞥",   # ēng
    "py/e3.mp3": "恶心",   # 不用：恶 ě 只在「恶心」里，单字会读成 è
    "letter/ong.mp3": "嗡",
}
SKIP = {"py/e3.mp3", "py/o2.mp3", "py/o4.mp3"}   # 读不准的不录：声调抢答会自动跳过缺声调的音节


async def main():
    force = "--force" in sys.argv
    (OUT / "letter").mkdir(exist_ok=True)
    sem = asyncio.Semaphore(4)
    todo = {k: v for k, v in EXTRA.items() if k not in SKIP}
    res = await asyncio.gather(*(make_file(OUT / k, v, "-20%", sem, force) for k, v in todo.items()))
    for k, r in zip(todo, res):
        print(k, r)


if __name__ == "__main__":
    asyncio.run(main())
