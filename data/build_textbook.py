"""
把 data/textbook_g1.txt（统编版一年级上下册识字表）做成「课堂同步」可以直接导入的字表文件：
    game/lists/textbook_g1.js             （游戏里「📚 课本字表」勾选导入用）
    game/lists/统编版一年级上册识字表.json （「导入字表」也能直接打开）
    game/lists/统编版一年级下册识字表.json
每一课一个字表，按单元分组。拼音用课本上的读音（多音字按课文里的读法），
英文意思、图、例词、拆分优先用游戏字库里的，没有再用 CC-CEDICT 字典（game/dict.js）。

用法：python data/build_textbook.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CN = "一二三四五六七八"

# 多音字、助词和字典意思不合适的字：按课文里的读法给孩子看得懂的意思
OVERRIDE = {
    ("地", "de"): "(-ly; adverb marker)", ("的", "de"): "of; 's", ("了", "le"): "(done; already)",
    ("了", "liǎo"): "to finish; to understand", ("着", "zhe"): "(-ing)", ("着", "zháo"): "to touch; to reach",
    ("长", "cháng"): "long", ("长", "zhǎng"): "to grow", ("数", "shù"): "number", ("数", "shǔ"): "to count",
    ("空", "kōng"): "sky; empty", ("空", "kòng"): "free time; empty space", ("得", "de"): "(so that; complement marker)",
    ("得", "děi"): "must; have to", ("乐", "lè"): "happy", ("乐", "yuè"): "music", ("呀", "ya"): "(ah! particle)",
    ("呀", "yā"): "oh! (surprise)", ("哪", "nǎ"): "which", ("哪", "na"): "(ah! particle)", ("背", "bèi"): "the back",
    ("背", "bēi"): "to carry on the back", ("只", "zhī"): "(measure word for animals)", ("只", "zhǐ"): "only",
    ("结", "jié"): "to tie; knot", ("结", "jiē"): "to bear (fruit)", ("种", "zhòng"): "to plant", ("觉", "jiào"): "sleep",
    ("教", "jiào"): "to teach; teaching", ("当", "dāng"): "to be; when", ("还", "hái"): "still; also", ("朝", "zhāo"): "morning",
    ("藏", "cáng"): "to hide", ("相", "xiāng"): "each other", ("兴", "xìng"): "joy; interest", ("为", "wèi"): "for",
    ("干", "gàn"): "to do", ("转", "zhuǎn"): "to turn", ("降", "jiàng"): "to fall; to come down", ("落", "luò"): "to fall",
    ("露", "lù"): "dew", ("角", "jiǎo"): "corner; horn", ("扇", "shàn"): "fan", ("闷", "mēn"): "stuffy",
    ("斗", "dǒu"): "dipper (as in Big Dipper)", ("么", "me"): "(as in 什么: what)", ("们", "men"): "(plural: -s)",
    ("吗", "ma"): "(question particle)", ("吧", "ba"): "(let's; suggestion particle)", ("呢", "ne"): "(question particle)",
    ("啊", "a"): "ah!", ("啦", "la"): "(particle)", ("什", "shén"): "(as in 什么: what)", ("氏", "shì"): "family name",
    ("和", "hé"): "and", ("会", "huì"): "can; to be able to", ("把", "bǎ"): "(hold; measure word)", ("处", "chù"): "place",
    ("许", "xǔ"): "maybe; to allow", ("更", "gèng"): "more; even more", ("可", "kě"): "can; may", ("间", "jiān"): "between; room",
    ("没", "méi"): "not have; no", ("参", "cān"): "to join", ("就", "jiù"): "then; right away", ("是", "shì"): "is; am; are",
    ("在", "zài"): "at; in", ("里", "lǐ"): "inside", ("又", "yòu"): "again", ("才", "cái"): "only then; just",
    ("比", "bǐ"): "to compare", ("把", "bǎ"): "(hold; measure word)", ("最", "zuì"): "most", ("个", "gè"): "(measure word)",
    ("这", "zhè"): "this", ("那", "nà"): "that", ("也", "yě"): "also; too", ("从", "cóng"): "from", ("向", "xiàng"): "toward",
    ("每", "měi"): "every", ("些", "xiē"): "some", ("此", "cǐ"): "this", ("所", "suǒ"): "place; (so)", ("已", "yǐ"): "already",
    ("经", "jīng"): "(as in 已经: already)", ("因", "yīn"): "because", ("别", "bié"): "don't; other", ("过", "guò"): "to pass; to cross",
    ("像", "xiàng"): "like; to look like", ("给", "gěi"): "to give; for", ("要", "yào"): "to want; will", ("面", "miàn"): "face; side",
    ("自", "zì"): "self; from", ("行", "xíng"): "to go; OK", ("对", "duì"): "right; pair", ("起", "qǐ"): "to rise; to get up",
    ("作", "zuò"): "to do; to make", ("业", "yè"): "(as in 作业: homework)", ("贝", "bèi"): "shell", ("立", "lì"): "to stand",
    ("升", "shēng"): "to rise", ("众", "zhòng"): "crowd; many", ("清", "qīng"): "clear; clean", ("生", "shēng"): "to be born; student",
    ("卫", "wèi"): "to guard", ("本", "běn"): "book; (measure word)", ("级", "jí"): "grade; level", ("姓", "xìng"): "family name",
    ("积", "jī"): "to build up", ("句", "jù"): "sentence", ("期", "qī"): "period (as in 星期: week)", ("流", "liú"): "to flow",
    ("原", "yuán"): "plain (as in 草原: grassland)", ("色", "sè"): "color", ("气", "qì"): "air; weather", ("片", "piàn"): "piece; slice",
    ("采", "cǎi"): "to pick", ("戏", "xì"): "to play", ("步", "bù"): "step", ("加", "jiā"): "to add; to join", ("正", "zhèng"): "right; correct",
    ("反", "fǎn"): "opposite", ("关", "guān"): "to close", ("内", "nèi"): "inside", ("闪", "shǎn"): "to flash; to sparkle",
    ("常", "cháng"): "often", ("办", "bàn"): "to do; to handle", ("到", "dào"): "to arrive; to", ("能", "néng"): "can",
    ("件", "jiàn"): "(measure word for things)", ("尾", "wěi"): "tail", ("巴", "bā"): "(as in 尾巴: tail)", ("公", "gōng"): "male; public",
    ("法", "fǎ"): "way; method", ("进", "jìn"): "to enter", ("彩", "cǎi"): "color", ("问", "wèn"): "to ask", ("方", "fāng"): "square; direction",
    ("久", "jiǔ"): "long time", ("元", "yuán"): "first; dollar", ("拼", "pīn"): "to put together", ("音", "yīn"): "sound",
    ("爪", "zhuǎ"): "claw", ("入", "rù"): "to enter", ("游", "yóu"): "to swim; to travel", ("言", "yán"): "words; speech",
    ("保", "bǎo"): "to protect", ("护", "hù"): "to protect", ("事", "shì"): "thing; matter", ("情", "qíng"): "feeling",
    ("让", "ràng"): "to let", ("边", "biān"): "side", ("时", "shí"): "time", ("攻", "gōng"): "to attack", ("令", "lìng"): "to order; season (时令)",
    ("感", "gǎn"): "to feel", ("动", "dòng"): "to move", ("无", "wú"): "no; without", ("识", "shí"): "to know", ("组", "zǔ"): "group",
    ("计", "jì"): "to count", ("算", "suàn"): "to calculate", ("式", "shì"): "style; formula", ("形", "xíng"): "shape",
    ("合", "hé"): "to join; together", ("团", "tuán"): "group; round", ("共", "gòng"): "together", ("产", "chǎn"): "to produce",
    ("党", "dǎng"): "(political) party", ("怀", "huái"): "bosom; to hold", ("成", "chéng"): "to become", ("幸", "xìng"): "lucky",
    ("福", "fú"): "good fortune", ("主", "zhǔ"): "master; main", ("席", "xí"): "seat (as in 主席: chairman)", ("亲", "qīn"): "dear; relative",
    ("念", "niàn"): "to miss; to read aloud", ("告", "gào"): "to tell", ("诉", "sù"): "to tell", ("京", "jīng"): "capital (as in 北京)",
    ("座", "zuò"): "seat; (measure word)", ("安", "ān"): "safe; calm", ("场", "chǎng"): "open space; field", ("非", "fēi"): "not; very",
    ("宽", "kuān"): "wide", ("丽", "lì"): "beautiful", ("洁", "jié"): "clean", ("认", "rèn"): "to recognize", ("连", "lián"): "to connect",
    ("选", "xuǎn"): "to choose", ("圈", "quān"): "circle", ("涂", "tú"): "to paint; to color", ("填", "tián"): "to fill in",
    ("试", "shì"): "to try", ("练", "liàn"): "to practice", ("直", "zhí"): "straight", ("忽", "hū"): "suddenly", ("然", "rán"): "(as in 忽然: suddenly)",
    ("己", "jǐ"): "self", ("孤", "gū"): "lonely", ("单", "dān"): "single; alone", ("邻", "lín"): "neighbor", ("居", "jū"): "to live",
    ("招", "zhāo"): "to wave; to beckon", ("呼", "hū"): "to call", ("怎", "zěn"): "how", ("独", "dú"): "alone", ("劲", "jìn"): "strength",
    ("轮", "lún"): "turn; wheel", ("排", "pái"): "row; to line up", ("止", "zhǐ"): "to stop", ("斤", "jīn"): "half a kilogram",
    ("寸", "cùn"): "inch", ("丁", "dīng"): "small cube; nail", ("旦", "dàn"): "dawn", ("全", "quán"): "whole; all", ("思", "sī"): "to think",
    ("疑", "yí"): "to doubt", ("举", "jǔ"): "to lift", ("望", "wàng"): "to look; to hope", ("故", "gù"): "old; hometown (故乡)",
    ("胆", "dǎn"): "courage", ("敢", "gǎn"): "to dare", ("勇", "yǒng"): "brave", ("讲", "jiǎng"): "to speak; to tell", ("乱", "luàn"): "messy",
    ("样", "yàng"): "kind; look", ("再", "zài"): "again", ("端", "duān"): "to hold level", ("节", "jié"): "festival", ("总", "zǒng"): "always",
    ("盼", "pàn"): "to look forward to", ("鲜", "xiān"): "fresh", ("册", "cè"): "volume; book", ("支", "zhī"): "(measure word for pens)",
    ("台", "tái"): "(measure word for machines)", ("视", "shì"): "to look (as in 电视: TV)", ("部", "bù"): "part; (measure word)",
    ("机", "jī"): "machine", ("被", "bèi"): "quilt", ("首", "shǒu"): "(measure word for poems)", ("浮", "fú"): "to float",
    ("惜", "xī"): "to cherish", ("照", "zhào"): "to shine", ("柔", "róu"): "soft", ("浪", "làng"): "wave", ("迈", "mài"): "to step",
    ("悄", "qiāo"): "quietly", ("次", "cì"): "time (as in once, twice)", ("装", "zhuāng"): "to put in; to hold", ("淘", "táo"): "naughty (淘气)",
    ("展", "zhǎn"): "to spread out", ("透", "tòu"): "through", ("停", "tíng"): "to stop", ("坪", "píng"): "flat ground (as in 草坪)",
    ("晶", "jīng"): "crystal; sparkling", ("阴", "yīn"): "cloudy", ("沉", "chén"): "heavy; to sink", ("消", "xiāo"): "to disappear",
    ("息", "xī"): "news; rest", ("牵", "qiān"): "to lead by the hand", ("织", "zhī"): "to weave", ("具", "jù"): "tool",
    ("平", "píng"): "flat; even", ("仔", "zǐ"): "carefully (仔细)", ("检", "jiǎn"): "to check", ("查", "chá"): "to check",
    ("伙", "huǒ"): "partner", ("伴", "bàn"): "companion", ("迟", "chí"): "late", ("决", "jué"): "to decide", ("定", "dìng"): "to fix; sure",
    ("位", "wèi"): "place; (polite measure word)", ("表", "biǎo"): "watch; to show", ("通", "tōng"): "to pass through", ("注", "zhù"): "to pour; to pay attention",
    ("意", "yì"): "meaning; idea", ("遍", "biàn"): "time (once through)", ("理", "lǐ"): "to pay attention to", ("第", "dì"): "(ordinal: No.)",
    ("块", "kuài"): "piece; lump", ("掰", "bāi"): "to break off", ("扛", "káng"): "to carry on the shoulder", ("往", "wǎng"): "toward",
    ("满", "mǎn"): "full", ("扔", "rēng"): "to throw", ("摘", "zhāi"): "to pick", ("捧", "pěng"): "to hold in both hands", ("追", "zhuī"): "to chase",
    ("巾", "jīn"): "towel", ("皂", "zào"): "soap", ("澡", "zǎo"): "bath", ("姑", "gū"): "aunt; girl (姑娘)", ("娘", "niáng"): "girl (姑娘)",
    ("治", "zhì"): "to cure", ("害", "hài"): "harm; pest (害虫)", ("惊", "jīng"): "surprised", ("奇", "qí"): "strange; wonderful",
    ("咕", "gū"): "(as in 咕咚: plop!)", ("咚", "dōng"): "(as in 咕咚: plop!)", ("熟", "shú"): "ripe", ("掉", "diào"): "to fall; to drop",
    ("吓", "xià"): "to scare", ("象", "xiàng"): "elephant", ("野", "yě"): "wild", ("拦", "lán"): "to block", ("领", "lǐng"): "to lead",
    ("壁", "bì"): "wall (as in 壁虎: gecko)", ("难", "nán"): "difficult", ("拨", "bō"): "to move aside", ("赶", "gǎn"): "to chase; to hurry",
    ("摆", "bǎi"): "to swing", ("现", "xiàn"): "now; to appear", ("顶", "dǐng"): "top", ("票", "piào"): "ticket", ("户", "hù"): "household; door",
    ("交", "jiāo"): "to hand in; to make (friends)", ("父", "fù"): "father", ("物", "wù"): "thing", ("捉", "zhuō"): "to catch",
    ("迷", "mí"): "to be lost (as in 捉迷藏: hide-and-seek)", ("造", "zào"): "to build", ("运", "yùn"): "to carry", ("食", "shí"): "food",
    ("粮", "liáng"): "grain; food", ("严", "yán"): "severe", ("寒", "hán"): "cold", ("酷", "kù"): "extreme", ("暑", "shǔ"): "summer heat",
    ("细", "xì"): "thin; fine", ("霞", "xiá"): "rosy clouds", ("夕", "xī"): "evening", ("杨", "yáng"): "poplar tree", ("操", "cāo"): "exercise (as in 体操)",
    ("拔", "bá"): "to pull out", ("铃", "líng"): "bell", ("真", "zhēn"): "really; true", ("闹", "nào"): "noisy", ("丢", "diū"): "to lose",
    ("身", "shēn"): "body", ("之", "zhī"): "of (classical)", ("初", "chū"): "beginning", ("近", "jìn"): "near", ("习", "xí"): "to practice",
    ("道", "dào"): "road; way", ("专", "zhuān"): "focused; special", ("幼", "yòu"): "young", ("知", "zhī"): "to know", ("义", "yì"): "justice; meaning",
    ("袍", "páo"): "robe", ("鞭", "biān"): "whip (as in 鞭炮: firecracker)", ("炮", "pào"): "firecracker; cannon", ("泡", "pào"): "to soak; bubble",
    ("轻", "qīng"): "light; gentle", ("尖", "jiān"): "sharp; pointed", ("尘", "chén"): "dust", ("双", "shuāng"): "pair; both",
    ("森", "sēn"): "forest (as in 森林)", ("条", "tiáo"): "(measure word for long things)", ("尺", "chǐ"): "ruler", ("宝", "bǎo"): "treasure",
    ("旗", "qí"): "flag", ("厂", "chǎng"): "factory", ("院", "yuàn"): "yard; hospital (医院)", ("班", "bān"): "class", ("名", "míng"): "name",
    ("词", "cí"): "word", ("乌", "wū"): "black (as in 乌鸦: crow)", ("鸦", "yā"): "crow", ("午", "wǔ"): "noon", ("语", "yǔ"): "language",
    ("柳", "liǔ"): "willow", ("昨", "zuó"): "yesterday", ("莲", "lián"): "lotus", ("参", "cān"): "to join", ("蛙", "wā"): "frog",
    ("皮", "pí"): "skin; naughty (顽皮)", ("弯", "wān"): "curved", ("影", "yǐng"): "shadow", ("它", "tā"): "it", ("叔", "shū"): "uncle",
    ("短", "duǎn"): "short", ("伞", "sǎn"): "umbrella", ("兔", "tù"): "rabbit", ("点", "diǎn"): "dot; drop", ("答", "dá"): "to answer",
    ("霜", "shuāng"): "frost", ("飘", "piāo"): "to float (in the air)", ("池", "chí"): "pond", ("李", "lǐ"): "plum; (family name Li)",
    ("张", "zhāng"): "(family name Zhang); to open", ("弓", "gōng"): "bow", ("古", "gǔ"): "ancient", ("胡", "hú"): "(family name Hu)",
    ("吴", "wú"): "(family name Wu)", ("孙", "sūn"): "grandchild; (family name Sun)", ("苗", "miáo"): "sprout; seedling",
    ("猜", "cāi"): "to guess", ("凉", "liáng"): "cool", ("怕", "pà"): "to be afraid", ("万", "wàn"): "ten thousand", ("减", "jiǎn"): "to subtract",
    ("图", "tú"): "picture", ("卡", "kǎ"): "card", ("唱", "chàng"): "to sing", ("太", "tài"): "too; very", ("阳", "yáng"): "sun (太阳)",
    ("抱", "bào"): "to hug", ("井", "jǐng"): "well (for water)", ("城", "chéng"): "city", ("村", "cūn"): "village", ("住", "zhù"): "to live",
    ("乡", "xiāng"): "countryside", ("战", "zhàn"): "war; to fight", ("士", "shì"): "soldier", ("走", "zǒu"): "to walk",
    ("广", "guǎng"): "wide", ("急", "jí"): "anxious; in a hurry", ("跟", "gēn"): "to follow; with", ("喊", "hǎn"): "to shout",
    ("快", "kuài"): "fast", ("很", "hěn"): "very", ("叫", "jiào"): "to call; to be called", ("都", "dōu"): "all", ("绳", "shéng"): "rope",
    ("羽", "yǔ"): "feather (as in 羽毛球: badminton)", ("球", "qiú"): "ball", ("母", "mǔ"): "mother", ("页", "yè"): "page",
    ("千", "qiān"): "thousand", ("静", "jìng"): "quiet", ("床", "chuáng"): "bed", ("低", "dī"): "low", ("窗", "chuāng"): "window",
    ("拉", "lā"): "to pull", ("粽", "zòng"): "rice dumpling (粽子)", ("煮", "zhǔ"): "to boil", ("枣", "zǎo"): "red date",
    ("甜", "tián"): "sweet", ("分", "fēn"): "to divide; minute", ("电", "diàn"): "electricity", ("裤", "kù"): "pants",
    ("诗", "shī"): "poem", ("偷", "tōu"): "to steal; secretly", ("萍", "píng"): "duckweed", ("泉", "quán"): "spring (water)",
    ("荷", "hé"): "lotus", ("泪", "lèi"): "tear", ("壳", "ké"): "shell", ("虾", "xiā"): "shrimp", ("娃", "wá"): "baby; child",
    ("珠", "zhū"): "bead; pearl", ("摇", "yáo"): "to rock; to shake", ("篮", "lán"): "basket", ("翅", "chì"): "wing", ("膀", "bǎng"): "wing (翅膀)",
    ("朵", "duǒ"): "(measure word for flowers)", ("腰", "yāo"): "waist", ("忙", "máng"): "busy", ("棍", "gùn"): "stick", ("豆", "dòu"): "bean",
    ("汤", "tāng"): "soup", ("蚊", "wén"): "mosquito", ("椅", "yǐ"): "chair", ("铅", "qiān"): "lead (as in 铅笔: pencil)", ("新", "xīn"): "new",
    ("盒", "hé"): "box", ("钟", "zhōng"): "clock", ("灯", "dēng"): "lamp", ("等", "děng"): "to wait", ("虎", "hǔ"): "tiger",
    ("熊", "xióng"): "bear", ("百", "bǎi"): "hundred", ("舌", "shé"): "tongue", ("忘", "wàng"): "to forget", ("猴", "hóu"): "monkey",
    ("棵", "kē"): "(measure word for trees)", ("刷", "shuā"): "brush; to brush", ("梳", "shū"): "comb", ("洗", "xǐ"): "to wash",
    ("脸", "liǎn"): "face", ("盆", "pén"): "basin", ("棉", "mián"): "cotton", ("病", "bìng"): "sick", ("燕", "yàn"): "swallow (bird)",
    ("帮", "bāng"): "to help", ("湖", "hú"): "lake", ("鹿", "lù"): "deer", ("借", "jiè"): "to borrow", ("咬", "yǎo"): "to bite",
    ("爬", "pá"): "to climb; to crawl", ("您", "nín"): "you (polite)", ("孩", "hái"): "child", ("吵", "chǎo"): "noisy",
    ("胖", "pàng"): "fat; chubby", ("晴", "qíng"): "sunny", ("眼", "yǎn"): "eye", ("睛", "jīng"): "eye (眼睛)", ("请", "qǐng"): "please",
    ("喜", "xǐ"): "to like; happy", ("欢", "huān"): "happy (喜欢: to like)", ("圆", "yuán"): "round", ("暖", "nuǎn"): "warm",
    ("晨", "chén"): "morning", ("香", "xiāng"): "fragrant", ("拍", "pāi"): "to pat; to clap", ("跑", "pǎo"): "to run", ("踢", "tī"): "to kick",
    ("沙", "shā"): "sand", ("体", "tǐ"): "body", ("远", "yuǎn"): "far", ("玉", "yù"): "jade", ("饭", "fàn"): "meal; rice",
    ("饱", "bǎo"): "full (after eating)", ("茶", "chá"): "tea", ("穿", "chuān"): "to wear", ("热", "rè"): "hot", ("爱", "ài"): "to love",
    ("光", "guāng"): "light", ("毛", "máo"): "hair; fur", ("想", "xiǎng"): "to think; to miss", ("玩", "wán"): "to play", ("哭", "kū"): "to cry",
    ("听", "tīng"): "to listen", ("种", "zhòng"): "to plant", ("跳", "tiào"): "to jump", ("觉", "jiào"): "sleep", ("睡", "shuì"): "to sleep",
    ("笑", "xiào"): "to laugh; to smile", ("米", "mǐ"): "rice", ("肉", "ròu"): "meat", ("衣", "yī"): "clothes", ("首", "shǒu"): "(measure word for poems)",
    ("给", "gěi"): "to give; for", ("亮", "liàng"): "bright", ("呢", "ne"): "(question particle)", ("扇", "shàn"): "fan",
    ("些", "xiē"): "some", ("啊", "a"): "ah!", ("经", "jīng"): "(as in 已经: already)", ("兴", "xìng"): "joy; interest",
    ("结", "jiē"): "to bear (fruit)", ("她", "tā"): "she; her", ("别", "bié"): "don't; other", ("干", "gàn"): "to do",
    ("哪", "nǎ"): "which", ("那", "nà"): "that", ("过", "guò"): "to pass; to cross", ("转", "zhuǎn"): "to turn", ("禾", "hé"): "young rice plant",
    ("川", "chuān"): "river", ("站", "zhàn"): "to stand", ("坐", "zuò"): "to sit", ("金", "jīn"): "gold", ("林", "lín"): "woods",
    ("谁", "shuí"): "who", ("儿", "ér"): "child; son", ("蚂", "mǎ"): "(as in 蚂蚁: ant)",
    ("王", "wáng"): "king", ("打", "dǎ"): "to hit; to play", ("棋", "qí"): "chess", ("东", "dōng"): "east", ("竹", "zhú"): "bamboo",
    ("青", "qīng"): "green; blue", ("先", "xiān"): "first", ("笔", "bǐ"): "pen; brush", ("刀", "dāo"): "knife", ("国", "guó"): "country",
    ("做", "zuò"): "to do; to make", ("吹", "chuī"): "to blow",
}


def load_dict():
    t = (ROOT / "game" / "dict.js").read_text(encoding="utf-8")
    return json.loads(t[t.index("{"):t.rindex("}") + 1])


def main():
    data = json.loads((ROOT / "data" / "wordlist.json").read_text(encoding="utf-8"))
    builtin = {e["word"]: e for e in data["entries"]}
    words = data["words"]
    decomp = {d["char"]: d for d in data["decomp"]}
    zd = load_dict()

    # 课名（不确定的就不写，只写课号）
    TITLES = {
        ("上", "识字", "1"): "天地人", ("上", "识字", "2"): "金木水火土", ("上", "识字", "3"): "口耳目手足", ("上", "识字", "4"): "日月山川",
        ("上", "识字", "5"): "对韵歌", ("上", "识字", "6"): "日月明", ("上", "识字", "7"): "小书包", ("上", "识字", "8"): "升国旗",
        ("上", "汉语拼音", "3"): "b p m f", ("上", "汉语拼音", "4"): "d t n l", ("上", "汉语拼音", "5"): "g k h",
        ("上", "汉语拼音", "6"): "j q x", ("上", "汉语拼音", "7"): "z c s", ("上", "汉语拼音", "8"): "zh ch sh r",
        ("上", "汉语拼音", "9"): "y w", ("上", "汉语拼音", "10"): "ai ei ui", ("上", "汉语拼音", "11"): "ao ou iu",
        ("上", "汉语拼音", "12"): "ie üe er", ("上", "汉语拼音", "13"): "an en in un ün", ("上", "汉语拼音", "14"): "ang eng ing ong",
        ("上", "阅读", "1"): "秋天", ("上", "阅读", "2"): "江南", ("上", "阅读", "3"): "雪地里的小画家", ("上", "阅读", "4"): "四季",
        ("上", "阅读", "5"): "小小的船", ("上", "阅读", "6"): "影子", ("上", "阅读", "7"): "两件宝", ("上", "阅读", "8"): "比尾巴",
        ("上", "阅读", "9"): "乌鸦喝水", ("上", "阅读", "10"): "雨点儿",
        ("下", "识字", "1"): "春夏秋冬", ("下", "识字", "2"): "姓氏歌", ("下", "识字", "3"): "小青蛙", ("下", "识字", "4"): "猜字谜",
        ("下", "识字", "5"): "动物儿歌", ("下", "识字", "6"): "古对今", ("下", "识字", "7"): "操场上", ("下", "识字", "8"): "人之初",
        ("下", "阅读", "2"): "吃水不忘挖井人", ("下", "阅读", "3"): "我多想去看看", ("下", "阅读", "4"): "小公鸡和小鸭子",
        ("下", "阅读", "5"): "树和喜鹊", ("下", "阅读", "6"): "怎么都快乐", ("下", "阅读", "7"): "静夜思", ("下", "阅读", "8"): "夜色",
        ("下", "阅读", "9"): "端午粽", ("下", "阅读", "10"): "古诗二首", ("下", "阅读", "12"): "荷叶圆圆", ("下", "阅读", "13"): "要下雨了",
        ("下", "阅读", "14"): "文具的家", ("下", "阅读", "15"): "一分钟", ("下", "阅读", "16"): "动物王国开大会",
        ("下", "阅读", "17"): "小猴子下山", ("下", "阅读", "18"): "棉花姑娘", ("下", "阅读", "19"): "咕咚", ("下", "阅读", "20"): "小壁虎借尾巴",
    }
    books = {"上": {}, "下": {}}       # 册 → 单元 → {parts, lessons:[(课名, [(字, 拼音)])]}
    for line in (ROOT / "data" / "textbook_g1.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        book, unit, part, lesson, chars = line.split("|")
        u = books[book].setdefault(int(unit), {"parts": [], "lessons": []})
        if part not in u["parts"] and not part.startswith("语文园地"):
            u["parts"].append(part)
        short = {"汉语拼音": "拼音"}.get(part, part)
        name = f"一{book} {part}" if lesson == "-" else f"一{book} {short}{lesson}"
        if (book, part, lesson) in TITLES:
            name += " " + TITLES[(book, part, lesson)]
        u["lessons"].append((name, [re.fullmatch(r"(.)(.+)", t).groups() for t in chars.split()]))

    global DICT_USED
    DICT_USED = []
    missing, stats = [], {"builtin": 0, "override": 0, "dict": 0}

    def make_item(ch, py):
        it = {"word": ch, "pinyin": py, "english": "", "pic": "", "example": "", "example_pinyin": "", "parts": ""}
        b = builtin.get(ch)
        same = b and b["pinyin"] == py
        if (ch, py) in OVERRIDE:
            it["english"] = OVERRIDE[(ch, py)]; stats["override"] += 1
        elif same:
            it["english"] = b["english"]; stats["builtin"] += 1
        elif ch in zd["c"] and zd["c"][ch][0] == py and zd["c"][ch][1]:
            it["english"] = zd["c"][ch][1]; stats["dict"] += 1; DICT_USED.append(f"{ch}{py} {it['english']}")
        else:
            missing.append(f"{ch}{py}")
        if same:
            it["pic"] = b.get("pic") or ""
            if b.get("example") and b["example"] != ch:
                it["example"], it["example_pinyin"] = b["example"], b.get("example_pinyin", "")
        if not it["example"]:                  # 字库组词表里找一个含这个字的词
            w = next((w for w in words if ch in w["word"] and w["word"] != ch), None)
            if w:
                it["example"], it["example_pinyin"] = w["word"], w["pinyin"]
        if ch in decomp:
            it["parts"] = "+".join(decomp[ch]["parts"])
        return it

    SOURCE = "统编版小学语文一年级识字表（2024 修订版，人教社）；英文意思部分来自 CC-CEDICT（CC BY-SA 4.0）"
    out_dir = ROOT / "game" / "lists"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.json"):
        old.unlink()
    tb = {"source": SOURCE, "books": []}
    for book, units in books.items():
        bk = {"name": f"一年级{book}册", "units": []}
        for n in sorted(units):
            u = units[n]
            bk["units"].append({"name": f"第{CN[n - 1]}单元 {'·'.join(u['parts'])}",
                                "lessons": [{"name": nm, "items": [make_item(c, p) for c, p in chars], "sents": []}
                                            for nm, chars in u["lessons"]]})
        tb["books"].append(bk)
        lists = [l for u in bk["units"] for l in u["lessons"]]
        # 也存一份「导入字表」能直接打开的文件（每课一个字表）
        out = out_dir / f"统编版一年级{book}册识字表.json"
        out.write_text(json.dumps({"app": "hanzi-game", "version": 1, "source": SOURCE, "lists": lists},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{out.name}: {len(lists)} 课，{sum(len(l['items']) for l in lists)} 个字")
    # 游戏里「📚 课本字表」用这个（.js，双击打开 index.html 也能加载）
    (out_dir / "textbook_g1.js").write_text(
        "// 由 data/build_textbook.py 生成，不要手改\nwindow.TEXTBOOK = " +
        json.dumps(tb, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print("意思来源：", stats)
    print("没有英文意思：", " ".join(missing) or "无")
    print("字典给的意思：", " | ".join(DICT_USED))


if __name__ == "__main__":
    main()
