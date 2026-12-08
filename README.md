# 认汉字 · 课堂游戏

给英语母语小学生的汉字课堂游戏：闪卡、选一选、听一听、配对翻牌、组词、偏旁拼字、句子补缺字，支持分组抢答、全班一起喊、举卡片三种作答方式。

- 在线玩：https://jayne0110.github.io/hanzi-game/
- 离线玩：下载 `game` 文件夹，双击 `index.html`（用 Chrome 或 Edge）。

## 改字库

字库和玩法数据在 `data/build_wordlist.py` 和 `data/extra_data.py`。改完运行：

```
python data/build_wordlist.py
```

脚本会检查数据，并重新生成 `game/wordlist.js` 和 `data/字库-修正版.xlsx`。推送到 GitHub 后网站会自动更新。

## 录音

`game/audio/` 里是每个字、词、句子的录音（微软自然人声「晓晓」），游戏先放录音，没有录音才用电脑语音。
加了新字或句子后，给新内容补录音：

```
pip install edge-tts
python data/make_audio.py
```

多音字单独读容易读错，在 `data/make_audio.py` 的 `SPEAK_AS` 里指定用哪个同音字来录。
想换成自己的录音，用同样的文件名（比如 `好.mp3`）替换即可。
