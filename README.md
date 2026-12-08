# 认汉字 · 课堂游戏

给英语母语小学生的汉字课堂游戏：闪卡、选一选、听一听、配对翻牌、组词、偏旁拼字、句子补缺字，支持分组抢答、全班一起喊、举卡片三种作答方式。

- 在线玩：https://jayne0110.github.io/hanzi-game/
- 离线玩：下载 `game` 文件夹，双击 `index.html`（用 Chrome 或 Edge）。

## 课堂同步（自己加字）

在「等级」里选「📒 课堂同步」，点「＋ 新建字表」，按上课进度加字。字库里有的字会自动填好拼音和意思；新字要自己填拼音（可以打 hao3）和英文意思。
填了例词可以玩组词，填了拆分可以玩偏旁拼字，加了句子可以玩句子补缺字。

字表存在这台电脑的浏览器里。换电脑或清理浏览器之前，点「导出字表备份」存一个文件，需要时再「导入字表」。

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

`game/audio/py/` 里是 1142 个「音节+声调」的录音（hao3.mp3、lv4.mp3……）。课堂同步里加的新字，游戏按它的拼音放对应的音节录音。

## 字典

课堂同步加字时自动填的拼音和英文意思来自 [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict)（CC BY-SA 4.0）。
下载 `cedict_1_0_ts_utf-8_mdbg.txt` 后运行 `python data/build_dict.py 路径/cedict.txt`，会重新生成 `game/dict.js` 和音节清单 `data/syllables.json`。
想换成自己的录音，用同样的文件名（比如 `好.mp3`）替换即可。
