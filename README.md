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

## 学拼音

首页有「认汉字」和「学拼音」两个入口（网址后面加 `#pinyin` 可以直接进学拼音）。
学拼音按统编版一年级上册的 13 课拼音分课，七种玩法：拼音闪卡、听音选拼音、声调抢答、拼一拼、找朋友、易混对比、四线格展示。
勾选这几天在学的课，游戏只用这几课和前面学过的字母。

- `game/pinyin.js`：有录音的音节清单，由 `python data/build_pinyin.py` 按 `game/audio/py/` 生成。
- 声母按呼读音读（b 读 bō），用的是音节录音；单独的 o、ei、ang、eng 和 ong 用 `data/make_pinyin_audio.py` 补录。
- 每个字母单念都读第一声（b 读 bō、f 读 fō、d 读 dē、t 读 tē），由 `data/letter_sounds.js` 从自然录音剪接成 `audio/letter/*.wav`。
- 拼音字体用 Andika（SIL 开源字体，从 Google Fonts 载入）：单层 ɑ、g，t 有小尾巴；没网时用 Comic Sans。
- 老师可以在拼音闪卡里点「录我的读音」，录音存在浏览器的 IndexedDB（hanzi-rec）里，所有游戏优先放老师的录音。
- 单独的 a o e 的二三四声，和所有第三声音节，用 `data/tone_synth.js` 按声调曲线重新调音高（第三声做成课本的「降了再升」），存成 `audio/py/*.wav`，游戏优先用 wav。

## 打印卡片

首页下方「🖨 打印卡片」打开 `game/print.html`（Letter 纸，打印时选 100%，沿虚线剪开）：

- **答题卡 A B C D**：一页一套，配合「举卡片」玩法，每个学生一套。
- **拼音卡**：选课（1–13 课），四线格 + Andika 字体，声母蓝、韵母红、整体认读绿；一页 6 张或 2 张。
- **汉字卡**：选 Level 和组，田字格楷体，可加拼音、英文；一页 6 张或 12 张。两个字的词每字一格。

做好的 PDF 在 `打印卡片/` 文件夹。网址也能直接带设置，例如 `print.html?t=py&l=3-4`、`print.html?t=hz&g=1-1,1-2&en=1`。
重新生成 PDF：`msedge --headless=new --no-pdf-header-footer --virtual-time-budget=20000 --print-to-pdf=out.pdf "file:///…/game/print.html?t=py&l=1-13"`（要联网下载 Andika 字体）。

## 字典

课堂同步加字时自动填的拼音和英文意思来自 [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict)（CC BY-SA 4.0）。
下载 `cedict_1_0_ts_utf-8_mdbg.txt` 后运行 `python data/build_dict.py 路径/cedict.txt`，会重新生成 `game/dict.js` 和音节清单 `data/syllables.json`。
想换成自己的录音，用同样的文件名（比如 `好.mp3`）替换即可。
