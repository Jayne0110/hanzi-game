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
    # 二年级：多音字的读法和字典里没有的
    ("蝌", "kē"): "(as in 蝌蚪: tadpole)", ("蚪", "dǒu"): "(as in 蝌蚪: tadpole)", ("教", "jiāo"): "to teach",
    ("没", "mò"): "to sink; to flood", ("行", "háng"): "row; line", ("桐", "tóng"): "tung tree (梧桐: parasol tree)",
    ("桦", "huà"): "birch tree", ("鹰", "yīng"): "eagle", ("深", "shēn"): "deep", ("蝴", "hú"): "(as in 蝴蝶: butterfly)",
    ("场", "cháng"): "threshing ground; (measure word for rain)", ("系", "jì"): "to tie", ("份", "fèn"): "share; portion",
    ("曲", "qǔ"): "song; tune", ("颗", "kē"): "(measure word for small round things)", ("转", "zhuàn"): "to spin; to turn around",
    ("弹", "tán"): "to play (piano); to bounce", ("倒", "dào"): "upside down; to pour", ("映", "yìng"): "to reflect",
    ("萄", "táo"): "(as in 葡萄: grape)", ("好", "hào"): "to like; to be fond of", ("钉", "dìng"): "to nail; to sew on",
    ("分", "fèn"): "part; share", ("铺", "pù"): "shop; bed (卧铺: sleeper berth)", ("铺", "pū"): "to spread out",
    ("号", "háo"): "to howl; to wail", ("当", "dàng"): "to treat as; proper", ("将", "jiāng"): "will; about to",
    ("重", "chóng"): "again; to repeat", ("葫", "hú"): "(as in 葫芦: gourd)", ("薄", "báo"): "thin",
    ("担", "dàn"): "load (扁担: carrying pole)", ("盛", "chéng"): "to fill (a bowl)", ("盛", "shèng"): "flourishing",
    ("似", "shì"): "(as in 似的: like)", ("似", "sì"): "to seem; like", ("笼", "lǒng"): "to cover; to envelop",
    ("累", "lèi"): "tired", ("哎", "āi"): "hey!; oh!", ("哇", "wa"): "(wow; particle)", ("猬", "wèi"): "(as in 刺猬: hedgehog)",
    ("扎", "zā"): "to tie; to bind", ("莓", "méi"): "berry (草莓: strawberry)", ("呜", "wū"): "(sound of crying: boo-hoo)",
    ("冲", "chòng"): "facing; toward", ("冲", "chōng"): "to rush; to dash", ("蚯", "qiū"): "(as in 蚯蚓: earthworm)",
    ("蚓", "yǐn"): "(as in 蚯蚓: earthworm)", ("莺", "yīng"): "oriole; warbler", ("懊", "ào"): "upset (懊丧: dejected)",
    ("啊", "à"): "oh! (realizing)", ("绚", "xuàn"): "bright (绚丽: gorgeous)", ("狸", "lí"): "(as in 狐狸: fox)",
    ("邓", "dèng"): "(family name Deng)", ("仍", "réng"): "still", ("茁", "zhuó"): "sturdy (茁壮: strong and healthy)",
    ("泞", "nìng"): "muddy (泥泞)", ("荆", "jīng"): "thorny shrub (荆棘: thorns)", ("莹", "yíng"): "sparkling (晶莹)",
    ("磨", "mò"): "millstone; to grind", ("的", "dí"): "really (的确: indeed)", ("应", "yīng"): "should (应该)",
    ("发", "fà"): "hair (理发: haircut)", ("漂", "piào"): "pretty (漂亮)", ("漂", "piāo"): "to float", ("炸", "zhá"): "to deep-fry",
    ("炸", "zhà"): "to explode; to burst", ("囱", "cōng"): "(as in 烟囱: chimney)", ("咛", "níng"): "(as in 叮咛: to urge again and again)",
    ("舍", "shě"): "to give up (舍不得: hate to part with)", ("圈", "juàn"): "pen (for animals)", ("叼", "diāo"): "to hold in the mouth",
    ("坊", "fáng"): "mill; workshop (磨坊)", ("唉", "ài"): "(sigh) alas", ("窿", "lóng"): "(as in 窟窿: hole)",
    ("蜘", "zhī"): "(as in 蜘蛛: spider)", ("蛛", "zhū"): "(as in 蜘蛛: spider)", ("哗", "huā"): "(sound of rushing water: whoosh)",
    ("盏", "zhǎn"): "(measure word for lamps)", ("咦", "yí"): "huh? (surprise)", ("扇", "shān"): "to fan",
    ("寞", "mò"): "lonely (寂寞)", ("寂", "jì"): "quiet; lonely (寂寞)", ("蜈", "wú"): "(as in 蜈蚣: centipede)",
    ("蚣", "gōng"): "(as in 蜈蚣: centipede)", ("喝", "hè"): "to shout (吆喝: to call out selling)", ("量", "liáng"): "to measure",
    ("量", "liàng"): "amount; capacity", ("尽", "jǐn"): "as much as possible", ("尽", "jìn"): "to the end; to use up",
    ("扫", "sào"): "(as in 扫帚: broom)", ("扫", "sǎo"): "to sweep", ("抹", "mā"): "to wipe (抹布: cloth)",
    ("簸", "bò"): "(as in 簸箕: dustpan)", ("垃", "lā"): "(as in 垃圾: garbage)", ("圾", "jī"): "(as in 垃圾: garbage)",
    ("待", "dāi"): "to stay", ("待", "dài"): "to wait; to treat", ("难", "nàn"): "disaster; trouble", ("龟", "guī"): "turtle",
    ("得", "dé"): "to get; to obtain", ("为", "wéi"): "to be; to become", ("种", "zhǒng"): "seed; kind", ("都", "dū"): "capital; big city",
    ("著", "zhù"): "famous (著名)", ("觉", "jué"): "to feel (觉得)", ("切", "qiè"): "(as in 一切: all)", ("散", "sàn"): "to scatter",
    ("宁", "níng"): "peaceful", ("朝", "cháo"): "toward; to face", ("便", "biàn"): "convenient; then", ("倒", "dǎo"): "to fall over (不倒翁)",
    ("模", "mó"): "model (模型)", ("实", "shí"): "real; solid", ("哩", "li"): "(particle, like 呢)", ("鸣", "míng"): "to chirp; to sing (birds)",
    ("泊", "bó"): "to moor (a boat)", ("重", "zhòng"): "heavy", ("挤", "jǐ"): "crowded; to squeeze", ("佛", "fú"): "(as in 仿佛: as if)",
    ("挣", "zhèng"): "to struggle free", ("创", "chuàng"): "to create", ("供", "gōng"): "to supply", ("传", "chuán"): "to pass on",
    ("与", "yǔ"): "and; with", ("华", "huá"): "China; splendid", ("调", "diào"): "tune", ("脏", "zāng"): "dirty",
    ("劲", "jìn"): "strength", ("曾", "céng"): "once; ever", ("蒙", "méng"): "to cover", ("末", "mò"): "end; tip",
    ("血", "xuè"): "blood", ("给", "gěi"): "to give; for", ("差", "chà"): "short of; bad", ("背", "bēi"): "to carry on the back",
    ("涨", "zhǎng"): "to rise (water, prices)", ("会", "huì"): "can; to be able to", ("喷", "pēn"): "to spray; to spurt",
    ("溜", "liū"): "to slide; to sneak", ("乎", "hū"): "(as in 热乎乎: nice and warm)", ("腻", "nì"): "greasy; too oily",
}


FIX = {"丧": "dejected (懊丧)", "眉": "eyebrow", "蹄": "hoof", "窄": "narrow", "骄": "proud", "傲": "proud", "披": "to drape over the shoulders", "壮": "strong", "漏": "to leak", "养": "to raise (animals)", "乞": "to beg (乞巧: a festival custom)", "肃": "solemn (严肃: serious)", "粗": 'thick; rough', "帆": 'sail', "榕": 'banyan tree', "梧": '(as in 梧桐: parasol tree)', "杉": 'fir tree', "葡": '(as in 葡萄: grape)', "德": 'virtue (朱德: a name)', "刘": '(family name Liu)', "汉": 'Chinese; man', "唐": 'Tang dynasty', "察": 'to look into (考察)', "梁": 'beam; bridge', "筝": 'kite (风筝)', "咱": 'we (咱们)', "赞": 'to praise', "暗": 'dark', "戴": 'to wear (a hat)', "假": 'fake; false', "烟": 'smoke', "斗": 'to fight; to struggle', "号": 'bugle (铜号); number', "晒": 'to dry in the sun', "苹": '(as in 苹果: apple)', "铜": 'copper', "雄": 'male; mighty', "孔": 'hole (孔雀: peacock)', "阵": 'a burst (of wind or rain)', "夹": 'to squeeze between', "塘": 'pond', "园": 'garden', "稻": 'rice plant', "队": 'team; line', "掌": 'palm (of the hand)', "松": 'pine tree', "柏": 'cypress', "化": 'to change; to melt', "桂": 'osmanthus', "世": 'world (世界)', "界": 'boundary (世界: world)', "灵": 'clever; quick', "嫩": 'tender; young', "谷": 'valley; grain', "虚": 'false; empty', "漠": 'desert (沙漠)', "荡": 'to swing', "浇": 'to water (plants)', "壶": 'pot; kettle', "挑": 'to carry on a pole; to choose', "留": 'to stay; to keep', "扑": 'to pounce', "珍": 'precious (珍珠: pearl)', "碧": 'jade green', "靠": 'to lean on', "距": 'distance', "勺": 'spoon', "绕": 'to go around', "楚": 'clear (清楚)', "刻": 'moment; to carve', "研": 'to study (研究)', "琴": 'musical instrument (钢琴: piano)', "捏": 'to pinch; to mold', "滚": 'to roll', "铁": 'iron', "环": 'ring; hoop', "层": 'layer; floor', "布": 'cloth', "依": 'to rely on; along', "欲": 'to want', "穷": 'poor; to the end', "登": 'to climb', "闻": 'to hear; to smell', "景": 'scenery', "省": 'province; to save', "秀": 'beautiful; elegant', "仙": 'fairy', "盘": 'plate; tray', "抢": 'to grab', "状": 'shape', "潭": 'deep pool', "茂": 'lush', "央": 'center (中央)', "隐": 'hidden', "约": 'about; to make a date', "整": 'whole', "吸": 'to attract; to breathe in', "引": 'to lead; to attract', "沟": 'ditch; gully', "淡": 'light (color); mild', "族": 'ethnic group', "够": 'enough', "干": 'dry', "颜": 'color (颜色)', "味": 'taste', "订": 'to book', "效": 'effect', "丰": 'plentiful', "昌": 'prosperous', "付": 'to pay', "卧": 'to lie down', "改": 'to change', "签": 'to sign; label', "退": 'to give back; to go back', "更": 'to change (更改)', "维": 'to maintain', "码": 'code; number', "沿": 'along', "话": 'words; speech', "弄": 'to make; to mess with', "际": 'edge', "枯": 'withered', "死": 'to die; dead', "且": 'and; also', "复": 'again; to repeat', "唤": 'to call out', "芦": '(as in 葫芦: gourd)', "盯": 'to stare at', "赛": 'race; contest', "摩": 'to rub (摩托车: motorcycle)', "托": 'to hold up (摩托车: motorcycle)', "防": 'to guard against', "渔": 'fishing', "货": 'goods', "科": 'subject (科学: science)', "楼": 'building; floor', "代": 'generation; to replace', "临": 'to face; near', "腊": '(as in 腊月: 12th lunar month)', "章": 'chapter; badge', "凝": 'to freeze; to concentrate', "辉": 'shine', "革": 'leather; to change (革命: revolution)', "命": 'life', "利": 'sharp; benefit', "朱": 'red; (family name Zhu)', "扁": 'flat (扁担: carrying pole)', "同": 'same; together', "志": 'will (同志: comrade)', "伍": 'troops (队伍)', "敌": 'enemy', "根": 'root', "据": 'according to', "抽": 'to take out', "疼": 'to hurt; to love dearly', "泼": 'to splash', "民": 'people', "特": 'special', "恩": 'kindness', "龙": 'dragon', "串": 'string of (beads)', "容": 'to hold; face', "祝": 'to wish', "寿": 'long life; birthday', "兰": 'orchid (刘胡兰: a name)', "派": 'to send', "由": 'from; by', "于": 'at; in', "员": 'member', "踏": 'to step on', "烈": 'strong; brave', "锋": 'sharp edge (雷锋: a name)', "峰": 'mountain peak', "蜂": 'bee', "争": 'to argue; to compete', "抄": 'to copy', "幕": 'curtain', "墓": 'tomb', "慕": 'to admire', "绝": 'to cut off; none at all', "径": 'path', "灭": 'to go out; to vanish', "钓": 'to fish (with a rod)', "盖": 'to cover; lid', "苍": 'dark green; gray-blue', "茫": 'vast', "论": 'to discuss', "甚": 'even (甚至)', "至": 'to; until', "悠": 'leisurely', "闲": 'free; idle', "旁": 'side', "终": 'end; finally', "浑": 'muddy; whole (浑身)', "淋": 'to get wet (in rain)', "漱": 'to rinse (the mouth)', "饿": 'hungry', "沼": 'swamp (沼泽)', "泽": 'marsh', "杠": 'bar (单杠: horizontal bar)', "杆": 'pole', "栋": '(measure word for buildings)', "库": 'storehouse', "闸": 'floodgate', "羔": 'lamb', "蝗": 'locust', "称": 'to call (称赞: to praise)', "板": 'board', "凳": 'stool', "极": 'extremely', "傍": 'near (傍晚: dusk)', "泄": 'to let out (泄气: to lose heart)', "接": 'to receive; to connect', "除": 'except; to remove', "疲": 'tired', "劳": 'work; tired', "折": 'to fold', "乘": 'to ride', "俩": 'two (people)', "架": 'frame; (measure word for planes)', "受": 'to receive; to suffer', "愿": 'to wish; willing', "取": 'to take', "推": 'to push', "驶": 'to drive; to sail', "坚": 'hard; firm', "驼": 'camel (骆驼)', "骆": 'camel (骆驼)', "咏": 'to chant (咏柳: Ode to the Willow)', "妆": 'makeup; to dress up', "丝": 'silk; thread', "裁": 'to cut (cloth)', "剪": 'scissors; to cut', "拂": 'to brush gently', "醉": 'intoxicated; charmed', "趁": 'while; to take advantage of', "发": 'to send out; to grow', "庄": 'village (庄稼: crops)', "稼": 'crops (庄稼)', "管": 'to manage; tube', "如": 'as; like', "脚": 'foot', "纷": 'one after another (纷纷)', "挂": 'to hang', "挺": 'very; straight', "钻": 'to drill; to squeeze into', "离": 'to leave; away from', "朗": 'bright; clear', "暴": 'violent (暴雨: rainstorm)', "冻": 'to freeze', "垂": 'to hang down', "溪": 'stream', "丛": 'cluster; bush', "翠": 'emerald green', "守": 'to guard', "雀": 'sparrow; small bird', "锦": 'brocade (锦鸡: golden pheasant)', "肥": 'fat; fertile', "丑": 'ugly', "诚": 'honest', "婆": 'grandma; old woman', "候": 'time (时候)', "趣": 'fun; interest', "或": 'or; maybe', "者": 'person who (-er)', "服": 'clothes', "仰": 'to look up', "祖": 'grandfather; ancestor', "围": 'to surround', "滑": 'slippery; to slide', "梯": 'ladder; stairs (滑梯: slide)', "炉": 'incense burner (香炉); stove', "遥": 'far away', "神": 'god; spirit', "岩": 'rock; cliff', "胜": 'to win; wonderful (名胜)', "观": 'to look at', "抬": 'to lift; to raise', "信": 'letter; to believe', "鹊": 'magpie', "狂": 'wild; crazy', "以": 'with; by', "轿": 'sedan chair (轿车: car)', "救": 'to save; to rescue', "敲": 'to knock', "始": 'to begin', "失": 'to lose', "柴": 'firewood', "旺": 'burning strongly; flourishing', "刺": 'thorn; spine (刺猬: hedgehog)', "怨": 'to blame', "慈": 'kind; loving', "祥": 'kind (慈祥); lucky', "摔": 'to fall; to throw down', "擦": 'to wipe; to rub', "猩": 'ape (猩猩: orangutan)', "遮": 'to cover; to block', "吐": 'to spit out; to put forth', "符": 'symbol; to match', "解": 'to untie; to solve', "杜": '(as in 杜鹃: azalea; cuckoo)', "鹃": '(as in 杜鹃: azalea; cuckoo)', "寄": 'to mail; to send', "巧": 'clever; skillful', "礼": 'gift; manners', "坛": 'flower bed (花坛)', "格": 'pattern (格外: especially)', "致": '(as in 一致: same)', "勃": 'vigorous (生机勃勃: full of life)', "额": 'forehead', "肯": 'willing', "剧": 'play; drama', "厅": 'hall; room', "冒": 'to come out; to brave (the rain)', "顺": 'along; smooth', "嘛": '(particle: obviously)', "粉": 'powder; flour', "料": 'material', "甘": 'sweet (甘蔗: sugar cane)', "熬": 'to boil for a long time', "销": 'to sell (销售)', "确": 'true; really (的确)', "亚": 'second; Asia', "簇": 'cluster', "拥": 'to hug; to crowd around (簇拥)', "突": 'sudden (突然)', "递": 'to hand over', "显": 'to show', "娇": 'delicate; tender', "掀": 'to lift (a cover)', "程": 'journey; process', "魔": 'magic (魔术)', "术": 'skill; art', "演": 'to act; to perform', "营": 'camp', "务": 'work; task', "判": 'to judge', "饲": 'to feed (animals)', "州": 'region (神州: China)', "谣": 'ballad; rhyme', "耸": 'to tower', "陆": 'land', "谊": 'friendship', "奋": 'to strive', "繁": 'many; busy', "统": 'to unite (传统: tradition)', "宵": 'night (元宵: Lantern Festival)', "潮": 'tide; damp', "祭": 'to honor (ancestors)', "艾": 'mugwort (a plant)', "郎": 'young man (牛郎)', "赏": 'to enjoy; to admire', "甲": 'shell (甲骨文: oracle bone writing)', "易": 'easy; to trade', "损": 'to damage', "赔": 'to lose money; to pay for damage', "腐": '(as in 豆腐: tofu)', "蒸": 'to steam', "酱": 'sauce; paste', "津": '(as in 津津有味: with great relish)', "绵": 'soft (软绵绵)', "脆": 'crispy', "邦": 'country', "聊": 'to chat', "郁": 'lush (葱郁)', "精": 'fine; spirit', "境": 'place; area', "叮": '(as in 叮咛: to urge again and again)', "匹": '(measure word for horses)', "泛": 'to spread (泛起: to rise)', "恋": 'to be attached to', "株": '(measure word for plants)', "拾": 'to pick up', "骑": 'to ride', "阿": '(as in 阿姨: auntie)', "冈": 'hill; ridge', "案": 'case (答案: answer)', "翁": 'old man (不倒翁: roly-poly toy)', "橡": 'rubber; oak (橡皮: eraser)', "枪": 'gun', "控": 'to control', "坦": 'flat (坦克: tank)', "克": '(as in 坦克: tank); gram', "航": 'to sail; to fly (航模: model plane)', "型": 'model; type', "寓": '(as in 寓言: fable)', "则": 'rule; (measure word for fables)', "亡": 'to lose; to die', "牢": 'pen (for animals)', "修": 'to repair', "堵": 'to block up', "焦": 'anxious (焦急); burnt', "筋": '(as in 筋疲力尽: exhausted)', "室": 'room', "幅": '(measure word for paintings)', "哈": 'ha (laughing)', "审": 'to examine', "晌": '(as in 半晌: a long while)', "嘻": 'hee hee (laughing)', "诲": 'to teach (教诲)', "驮": 'to carry on the back', "挡": 'to block', "伯": 'uncle (伯伯)', "刚": 'just; a moment ago', "叹": 'to sigh', "既": 'already; since', "厢": 'carriage (车厢)', "商": 'trade; shop', "厦": 'tall building', "窖": 'cellar', "甫": "(杜甫: a poet's name)", "含": 'to hold in the mouth', "晓": 'dawn; to know', "净": 'clean', "寺": 'temple', "宋": 'Song dynasty; (family name Song)', "毕": 'to finish (毕竟: after all)', "竟": '(as in 毕竟: after all)', "压": 'to press', "响": 'loud; sound', "慌": 'panicky', "辨": 'to tell apart', "忠": 'loyal', "导": 'to guide', "闯": 'to rush; to dash', "碰": 'to bump; to meet', "稠": 'thick; dense', "渠": 'ditch; canal', "宇": 'universe (宇宙)', "宙": 'universe (宇宙)', "稳": 'steady', "须": 'must (必须)', "固": 'firm (固定: fixed)', "杯": 'cup', "态": 'state; attitude', "即": 'even if (即使)', "使": 'to make; to use', "浴": 'bath', "简": 'simple', "博": 'rich; broad (博物馆: museum)', "馆": 'building; hall', "览": 'to view (展览: exhibition)', "技": 'skill', "育": 'to raise; to educate (体育: P.E.)', "究": '(as in 研究: to study)', "哨": 'whistle', "诊": 'to examine (a patient)', "律": 'law; rule', "耷": 'to droop (耷拉)', "竖": 'upright', "竿": 'pole; rod', "舞": 'to dance', "痛": 'pain', "烦": 'annoyed; worried', "罩": 'cover; to cover', "牌": 'sign; board', "编": 'to weave; to knit', "顾": 'customer (顾客); to look after', "夫": 'man; husband', "趴": "to lie on one's stomach", "匆": 'in a hurry', "烂": 'rotten; worn out', "搬": 'to move (things)', "坑": 'pit; hole', "舒": 'comfortable (舒服)', "播": 'to broadcast; to sow', "茵": '(as in 绿草如茵: like a green carpet)', "缺": 'to lack', "愣": 'to be stunned', "昆": '(as in 昆虫: insect)', "怜": 'to pity (可怜)', "仿": '(as in 仿佛: as if)', "并": 'and; actually', "任": 'any (任何)', "何": 'what; any (任何)', "纺": 'to spin (thread)', "竭": 'to use up', "规": 'rule', "愉": 'happy (愉快)', "帚": '(as in 扫帚: broom)', "拖": 'to drag; to mop', "箕": '(as in 簸箕: dustpan)', "玻": '(as in 玻璃: glass)', "璃": '(as in 玻璃: glass)', "射": 'to shoot', "值": 'value; worth', "熔": 'to melt', "类": 'kind; type', "搭": 'to build; to put up', "窜": 'to dart', "炎": 'hot; scorching', "滋": 'to nourish (滋润)', "润": 'moist', "腾": 'to rise; to soar', "帝": 'emperor', "启": 'to open; to start', "召": 'to call together', "按": 'to press', "设": 'to set up', "材": 'material', "替": 'to replace; for', "其": 'his; her; its; that', "段": 'section; part', "互": 'each other', "善": 'kind; good', "洪": 'flood', "滥": 'to overflow (泛滥: to flood)', "毁": 'to destroy', "毒": 'poison', "伤": 'to hurt; injury', "败": 'to lose; to fail', "训": 'to train; to teach', "疏": 'to dredge; to clear', "努": 'to try hard (努力)', "驱": 'to drive away', "恢": 'to restore (恢复)', "功": 'merit; achievement', "绩": 'achievement', "钩": 'hook', "源": 'source', "炬": 'torch', "灿": 'bright; brilliant', "垮": 'to collapse', "坟": 'grave'}


BAD = re.compile(r"cuckold|prostitut|brothel|sex|penis|vagina|kill|corpse|opium|drunk|bastard|slut|whore|fuck|genital|testicle|pubic|excrement|feces", re.I)


def kid_english(en):
    """字典意思给孩子看：去掉不合适的意思，最多留两个"""
    parts = [p.strip() for p in en.split(";") if p.strip() and not BAD.search(p)]
    return "; ".join(parts[:2])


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
        ("一上", "识字", "1"): "天地人", ("一上", "识字", "2"): "金木水火土", ("一上", "识字", "3"): "口耳目手足", ("一上", "识字", "4"): "日月山川",
        ("一上", "识字", "5"): "对韵歌", ("一上", "识字", "6"): "日月明", ("一上", "识字", "7"): "小书包", ("一上", "识字", "8"): "升国旗",
        ("一上", "汉语拼音", "3"): "b p m f", ("一上", "汉语拼音", "4"): "d t n l", ("一上", "汉语拼音", "5"): "g k h",
        ("一上", "汉语拼音", "6"): "j q x", ("一上", "汉语拼音", "7"): "z c s", ("一上", "汉语拼音", "8"): "zh ch sh r",
        ("一上", "汉语拼音", "9"): "y w", ("一上", "汉语拼音", "10"): "ai ei ui", ("一上", "汉语拼音", "11"): "ao ou iu",
        ("一上", "汉语拼音", "12"): "ie üe er", ("一上", "汉语拼音", "13"): "an en in un ün", ("一上", "汉语拼音", "14"): "ang eng ing ong",
        ("一上", "阅读", "1"): "秋天", ("一上", "阅读", "2"): "江南", ("一上", "阅读", "3"): "雪地里的小画家", ("一上", "阅读", "4"): "四季",
        ("一上", "阅读", "5"): "小小的船", ("一上", "阅读", "6"): "影子", ("一上", "阅读", "7"): "两件宝", ("一上", "阅读", "8"): "比尾巴",
        ("一上", "阅读", "9"): "乌鸦喝水", ("一上", "阅读", "10"): "雨点儿",
        ("一下", "识字", "1"): "春夏秋冬", ("一下", "识字", "2"): "姓氏歌", ("一下", "识字", "3"): "小青蛙", ("一下", "识字", "4"): "猜字谜",
        ("一下", "识字", "5"): "动物儿歌", ("一下", "识字", "6"): "古对今", ("一下", "识字", "7"): "操场上", ("一下", "识字", "8"): "人之初",
        ("一下", "阅读", "2"): "吃水不忘挖井人", ("一下", "阅读", "3"): "我多想去看看", ("一下", "阅读", "4"): "小公鸡和小鸭子",
        ("一下", "阅读", "5"): "树和喜鹊", ("一下", "阅读", "6"): "怎么都快乐", ("一下", "阅读", "7"): "静夜思", ("一下", "阅读", "8"): "夜色",
        ("一下", "阅读", "9"): "端午粽", ("一下", "阅读", "10"): "古诗二首", ("一下", "阅读", "12"): "荷叶圆圆", ("一下", "阅读", "13"): "要下雨了",
        ("一下", "阅读", "14"): "文具的家", ("一下", "阅读", "15"): "一分钟", ("一下", "阅读", "16"): "动物王国开大会",
        ("一下", "阅读", "17"): "小猴子下山", ("一下", "阅读", "18"): "棉花姑娘", ("一下", "阅读", "19"): "咕咚", ("一下", "阅读", "20"): "小壁虎借尾巴",
        ("二上", "阅读", "1"): "小蝌蚪找妈妈", ("二上", "阅读", "2"): "我是什么", ("二上", "阅读", "3"): "植物妈妈有办法",
        ("二上", "识字", "1"): "场景歌", ("二上", "识字", "2"): "树之歌", ("二上", "识字", "3"): "拍手歌", ("二上", "识字", "4"): "田家四季歌",
        ("二上", "阅读", "4"): "彩虹", ("二上", "阅读", "6"): "数星星的孩子", ("二上", "阅读", "7"): "古诗二首",
        ("二上", "阅读", "8"): "黄山奇石", ("二上", "阅读", "9"): "日月潭", ("二上", "阅读", "10"): "葡萄沟",
        ("二上", "阅读", "11"): "坐井观天", ("二上", "阅读", "12"): "寒号鸟", ("二上", "阅读", "13"): "我要的是葫芦",
        ("二上", "阅读", "14"): "八角楼上", ("二上", "阅读", "15"): "朱德的扁担", ("二上", "阅读", "16"): "难忘的泼水节",
        ("二上", "阅读", "17"): "刘胡兰", ("二上", "阅读", "18"): "古诗二首", ("二上", "阅读", "19"): "雾在哪里",
        ("二上", "阅读", "20"): "雪孩子", ("二上", "阅读", "21"): "称赞", ("二上", "阅读", "22"): "纸船和风筝",
        ("二下", "阅读", "1"): "古诗二首", ("二下", "阅读", "2"): "找春天", ("二下", "阅读", "3"): "开满鲜花的小路",
        ("二下", "阅读", "4"): "邓小平爷爷植树", ("二下", "阅读", "5"): "雷锋叔叔，你在哪里", ("二下", "阅读", "6"): "千人糕",
        ("二下", "识字", "1"): "神州谣", ("二下", "识字", "2"): "传统节日", ("二下", "识字", "3"): "“贝”的故事", ("二下", "识字", "4"): "中国美食",
        ("二下", "阅读", "8"): "彩色的梦", ("二下", "阅读", "9"): "一匹出色的马", ("二下", "阅读", "11"): "寓言二则",
        ("二下", "阅读", "12"): "画杨桃", ("二下", "阅读", "13"): "小马过河", ("二下", "阅读", "14"): "古诗二首",
        ("二下", "阅读", "15"): "雷雨", ("二下", "阅读", "16"): "要是你在野外迷了路", ("二下", "阅读", "17"): "太空生活趣事多",
        ("二下", "阅读", "18"): "大象的耳朵", ("二下", "阅读", "19"): "蜘蛛开店", ("二下", "阅读", "20"): "青蛙卖泥塘",
        ("二下", "阅读", "21"): "小毛虫", ("二下", "阅读", "22"): "羿射九日", ("二下", "阅读", "24"): "大禹治水",
    }
    books = {}       # 册 → 单元 → {parts, lessons:[(课名, [(字, 拼音)])]}
    lines = []
    for f in ("textbook_g1.txt", "textbook_g2.txt"):
        lines += (ROOT / "data" / f).read_text(encoding="utf-8").splitlines()
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        book, unit, part, lesson, chars = line.split("|")
        u = books.setdefault(book, {}).setdefault(int(unit), {"parts": [], "lessons": []})
        if part not in u["parts"] and not part.startswith("语文园地"):
            u["parts"].append(part)
        short = {"汉语拼音": "拼音"}.get(part, part)
        name = f"{book} {part}" if lesson == "-" else f"{book} {short}{lesson}"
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
        elif ch in FIX:
            it["english"] = FIX[ch]; stats["override"] += 1
        elif same:
            it["english"] = b["english"]; stats["builtin"] += 1
        elif ch in zd["c"] and zd["c"][ch][0] == py and zd["c"][ch][1]:
            it["english"] = kid_english(zd["c"][ch][1]); stats["dict"] += 1; DICT_USED.append(f"{ch}{py} {it['english']}")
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

    SOURCE = "统编版小学语文一、二年级识字表（修订版，人教社）；英文意思部分来自 CC-CEDICT（CC BY-SA 4.0）"
    out_dir = ROOT / "game" / "lists"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.json"):
        old.unlink()
    tb = {"source": SOURCE, "books": []}
    for book, units in books.items():
        bk = {"name": f"{book[0]}年级{book[1]}册", "units": []}
        for n in sorted(units):
            u = units[n]
            bk["units"].append({"name": f"第{CN[n - 1]}单元 {'·'.join(u['parts'])}",
                                "lessons": [{"name": nm, "items": [make_item(c, p) for c, p in chars], "sents": []}
                                            for nm, chars in u["lessons"]]})
        tb["books"].append(bk)
        lists = [l for u in bk["units"] for l in u["lessons"]]
        # 也存一份「导入字表」能直接打开的文件（每课一个字表）
        out = out_dir / f"统编版{bk['name']}识字表.json"
        out.write_text(json.dumps({"app": "hanzi-game", "version": 1, "source": SOURCE, "lists": lists},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{out.name}: {len(lists)} 课，{sum(len(l['items']) for l in lists)} 个字")
    # 游戏里「📚 课本字表」用这个（.js，双击打开 index.html 也能加载）
    for old in out_dir.glob("textbook*.js"):
        old.unlink()
    (out_dir / "textbook.js").write_text(
        "// 由 data/build_textbook.py 生成，不要手改\nwindow.TEXTBOOK = " +
        json.dumps(tb, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print("意思来源：", stats)
    print("没有英文意思：", " ".join(missing) or "无")
    print("字典给的意思：", " | ".join(DICT_USED))


if __name__ == "__main__":
    main()
