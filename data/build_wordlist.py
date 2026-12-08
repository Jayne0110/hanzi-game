# -*- coding: utf-8 -*-
"""生成修正版字库：检查数据，输出 字库-修正版.xlsx 和 wordlist.json。

运行： python data/build_wordlist.py
改字只需改下面的 LEVELS / SENTENCES / 各种名单，再运行一次。
"""
import json, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from extra_data import WORDS, RADICALS, DECOMP, SENT_DISTRACT  # 组词、偏旁、句子干扰项

# ---------------------------------------------------------------------------
# 字库。每行： 字或词 | 拼音 | English | 类型(图=可配图, 词=抽象,用例词) | 例词 | 例词拼音 | 备注
# ---------------------------------------------------------------------------
LEVELS = {
1: [
("数字 Numbers", """
一|yī|one|图|一个|yí gè|变调：在第四声前读 yí，在其他声调前读 yì
二|èr|two (counting)|图|二十|èr shí|
三|sān|three|图|三天|sān tiān|
四|sì|four|图|四月|sì yuè|
五|wǔ|five|图|五个|wǔ gè|
六|liù|six|图|六月|liù yuè|
七|qī|seven|图|七天|qī tiān|
八|bā|eight|图|八个|bā gè|
九|jiǔ|nine|图|九月|jiǔ yuè|
十|shí|ten|图|十月|shí yuè|
"""),
("大小和方向 Size & Direction", """
大|dà|big|图|大山|dà shān|
小|xiǎo|small|图|小鸟|xiǎo niǎo|
上|shàng|up; on|图|上山|shàng shān|
下|xià|down; below|图|下雨|xià yǔ|
中|zhōng|middle|图|中间|zhōngjiān|
多|duō|many|图|多少|duōshao|
少|shǎo|few|图|多少|duōshao|
长|cháng|long|图|长发|cháng fà|多音字：也读 zhǎng（长大）
开|kāi|open|图|开门|kāi mén|
见|jiàn|see|词|看见|kànjiàn|
"""),
("自然 Nature", """
日|rì|sun|图|日出|rì chū|
月|yuè|moon|图|月亮|yuèliang|
山|shān|mountain|图|大山|dà shān|
水|shuǐ|water|图|喝水|hē shuǐ|
火|huǒ|fire|图|大火|dà huǒ|
木|mù|wood|图|木头|mùtou|英文由 tree 改为 wood，tree 留给 L3「树」
土|tǔ|soil; earth|图|土地|tǔdì|
天|tiān|sky; day|图|天上|tiānshang|
云|yún|cloud|图|白云|bái yún|
雨|yǔ|rain|图|下雨|xià yǔ|
"""),
("身体 Body", """
人|rén|person|图|大人|dàren|
口|kǒu|mouth|图|口水|kǒushuǐ|
目|mù|eye|图|目光|mùguāng|
耳|ěr|ear|图|耳朵|ěrduo|
头|tóu|head|图|头发|tóufa|
手|shǒu|hand|图|小手|xiǎo shǒu|
足|zú|foot|图|足球|zúqiú|老师决定保留「足」，不用「脚」
心|xīn|heart|图|开心|kāixīn|
牙|yá|tooth|图|刷牙|shuā yá|
毛|máo|hair; fur|图|毛衣|máoyī|
"""),
("动物和田野 Animals & Field", """
马|mǎ|horse|图|小马|xiǎo mǎ|
牛|niú|cow|图|牛奶|niúnǎi|
羊|yáng|sheep|图|小羊|xiǎo yáng|
鸟|niǎo|bird|图|小鸟|xiǎo niǎo|
鱼|yú|fish|图|大鱼|dà yú|
虫|chóng|bug|图|虫子|chóngzi|
米|mǐ|rice (uncooked)|图|米饭|mǐfàn|
田|tián|field|图|田地|tiándì|
鹿|lù|deer|图|小鹿|xiǎo lù|加拿大元素
果|guǒ|fruit|图|水果|shuǐguǒ|
"""),
("我和你 Me & You（读句子的钥匙）", """
我|wǒ|I; me|词|我们|wǒmen|
你|nǐ|you|词|你好|nǐ hǎo|
他|tā|he|词|他们|tāmen|与「她」同音，听一听里不同时出现
她|tā|she|词|她们|tāmen|与「他」同音，听一听里不同时出现
是|shì|is; am; are|词|我是|wǒ shì|
有|yǒu|have|词|有人|yǒu rén|
不|bù|not|词|不是|bú shì|变调：在第四声前读 bú
个|gè|(measure word)|词|一个|yí gè|常读轻声 ge
很|hěn|very|词|很好|hěn hǎo|
好|hǎo|good|图|你好|nǐ hǎo|
"""),
("人和动作 People & Actions", """
女|nǚ|girl; female|图|女生|nǚshēng|
男|nán|boy; male|图|男生|nánshēng|
子|zǐ|child|词|孩子|háizi|英文由 son 改为 child；常读轻声 zi（桌子、儿子）
老|lǎo|old (not young)|图|老人|lǎorén|
出|chū|go out|图|出口|chūkǒu|
来|lái|come|图|出来|chūlai|
去|qù|go|图|出去|chūqu|
吃|chī|eat|图|吃饭|chī fàn|
看|kàn|look|图|看书|kàn shū|
飞|fēi|fly|图|飞机|fēijī|
"""),
("位置 Position", """
左|zuǒ|left|图|左手|zuǒ shǒu|
右|yòu|right (side)|图|右手|yòu shǒu|
前|qián|front|图|前面|qiánmian|
后|hòu|back; after|图|后面|hòumian|
里|lǐ|inside|图|家里|jiā li|
外|wài|outside|图|外面|wàimian|
这|zhè|this|词|这个|zhège|
那|nà|that|词|那个|nàge|
在|zài|at; in|词|在家|zài jiā|
和|hé|and|词|你和我|nǐ hé wǒ|
"""),
("学习和东西 Learning & Things", """
书|shū|book|图|看书|kàn shū|
车|chē|car|图|开车|kāi chē|
力|lì|strength|图|大力|dàlì|
两|liǎng|two (a pair of)|词|两个|liǎng gè|
几|jǐ|how many|词|几个|jǐ gè|
瓜|guā|melon|图|西瓜|xīguā|
方|fāng|square|图|方形|fāngxíng|
半|bàn|half|图|一半|yíbàn|
全|quán|whole|词|全家|quán jiā|
用|yòng|use|词|有用|yǒuyòng|
"""),
("生活 Daily Life", """
吗|ma|(question word)|词|好吗|hǎo ma|
冰|bīng|ice|图|冰球|bīngqiú|加拿大元素：冰球 = hockey
地|dì|ground|图|地上|dìshang|多音字：也读 de（慢慢地）
光|guāng|light|图|月光|yuèguāng|
声|shēng|sound; voice|词|大声|dà shēng|
远|yuǎn|far|图|很远|hěn yuǎn|
近|jìn|near|图|很近|hěn jìn|
岁|suì|years old|词|几岁|jǐ suì|
洗|xǐ|wash|图|洗手|xǐ shǒu|
唱|chàng|sing|图|唱歌|chàng gē|
"""),
],
2: [
("家人 Family", """
爸|bà|dad|图|爸爸|bàba|
妈|mā|mom|图|妈妈|māma|
爷|yé|grandpa|图|爷爷|yéye|
奶|nǎi|grandma|图|奶奶|nǎinai|
哥|gē|older brother|图|哥哥|gēge|
姐|jiě|older sister|图|姐姐|jiějie|
弟|dì|younger brother|图|弟弟|dìdi|
妹|mèi|younger sister|图|妹妹|mèimei|
家|jiā|home; family|图|我家|wǒ jiā|
爱|ài|love|图|爱心|àixīn|
"""),
("朋友和学校 Friends & School", """
朋友|péngyou|friend|图|好朋友|hǎo péngyou|词卡：「朋」「友」单独时意思不清楚，合成一张卡
们|men|(more than one person)|词|我们|wǒmen|
谁|shéi|who|词|是谁|shì shéi|
学|xué|learn|词|上学|shàng xué|
校|xiào|school|图|学校|xuéxiào|
生|shēng|life; be born|词|学生|xuésheng|英文由 student 改为 life; be born（学生 = student）
师|shī|teacher|图|老师|lǎoshī|
字|zì|character|图|写字|xiě zì|
读|dú|read|图|读书|dú shū|
说|shuō|speak|图|说话|shuōhuà|
"""),
("想和做 Want & Do", """
写|xiě|write|图|写字|xiě zì|
画|huà|draw|图|画画|huà huà|
听|tīng|listen|图|听歌|tīng gē|
什么|shénme|what|词|是什么|shì shénme|词卡
喜欢|xǐhuan|like|词|我喜欢|wǒ xǐhuan|词卡
会|huì|can (know how to)|词|会说|huì shuō|
能|néng|can (be able to)|词|能来|néng lái|
要|yào|want|词|我要|wǒ yào|
给|gěi|give|图|给你|gěi nǐ|
回|huí|go back|图|回家|huí jiā|
"""),
("动物和植物 Animals & Plants", """
狗|gǒu|dog|图|小狗|xiǎo gǒu|
猫|māo|cat|图|小猫|xiǎo māo|
鸡|jī|chicken|图|小鸡|xiǎo jī|
鸭|yā|duck|图|小鸭|xiǎo yā|
蚂蚁|mǎyǐ|ant|图|小蚂蚁|xiǎo mǎyǐ|词卡：原来「蚂」「蚁」两个字都是 ant
花|huā|flower|图|红花|hóng huā|
草|cǎo|grass|图|小草|xiǎo cǎo|
叶|yè|leaf|图|树叶|shùyè|
林|lín|woods|图|树林|shùlín|
枫|fēng|maple|图|枫叶|fēngyè|加拿大元素
"""),
("颜色和季节 Colours & Seasons", """
红|hóng|red|图|红花|hóng huā|
黄|huáng|yellow|图|黄色|huángsè|
蓝|lán|blue|图|蓝天|lán tiān|
绿|lǜ|green|图|绿叶|lǜ yè|
白|bái|white|图|白云|bái yún|
黑|hēi|black|图|黑夜|hēiyè|
春|chūn|spring|图|春天|chūntiān|
夏|xià|summer|图|夏天|xiàtiān|
秋|qiū|autumn|图|秋天|qiūtiān|
冬|dōng|winter|图|冬天|dōngtiān|
"""),
("天气和时间 Weather & Time", """
晴|qíng|sunny|图|晴天|qíngtiān|
雪|xuě|snow|图|下雪|xià xuě|
风|fēng|wind|图|大风|dà fēng|
冷|lěng|cold|图|很冷|hěn lěng|
热|rè|hot|图|很热|hěn rè|
早|zǎo|morning; early|图|早上|zǎoshang|
晚|wǎn|evening; late|图|晚上|wǎnshang|
夜|yè|night|图|夜里|yèli|
星|xīng|star|图|星星|xīngxing|
亮|liàng|bright|图|亮光|liàngguāng|
"""),
("食物 Food", """
饭|fàn|meal; cooked rice|图|吃饭|chī fàn|
菜|cài|vegetable; dish|图|白菜|báicài|
苹果|píngguǒ|apple|图|大苹果|dà píngguǒ|词卡：「苹」单独不是 apple
梨|lí|pear|图|大梨|dà lí|
糖|táng|candy|图|吃糖|chī táng|
茶|chá|tea|图|喝茶|hē chá|
肉|ròu|meat|图|吃肉|chī ròu|
蛋|dàn|egg|图|鸡蛋|jīdàn|
面|miàn|noodles|图|面条|miàntiáo|
喝|hē|drink|图|喝水|hē shuǐ|
"""),
("身体动作 Body Actions", """
笑|xiào|smile; laugh|图|大笑|dà xiào|
哭|kū|cry|图|大哭|dà kū|
跑|pǎo|run|图|跑步|pǎobù|
跳|tiào|jump|图|跳高|tiàogāo|
睡|shuì|sleep|图|睡觉|shuìjiào|
起|qǐ|get up|图|起来|qǐlai|
坐|zuò|sit|图|坐下|zuòxia|
走|zǒu|walk|图|走路|zǒu lù|新增高频字
玩|wán|play|图|好玩|hǎowán|新增高频字
球|qiú|ball|图|打球|dǎ qiú|加拿大元素：冰球
"""),
("地方和东西 Places & Things", """
东西|dōngxi|thing|词|买东西|mǎi dōngxi|词卡：原来「东」「西」是 east/west，改为最常用的「东西」
房|fáng|house|图|房子|fángzi|
店|diàn|shop|图|书店|shūdiàn|
路|lù|road|图|马路|mǎlù|
桥|qiáo|bridge|图|大桥|dà qiáo|
船|chuán|boat|图|小船|xiǎo chuán|
灯|dēng|lamp|图|开灯|kāi dēng|
衣|yī|clothes|图|衣服|yīfu|
鞋|xié|shoes|图|鞋子|xiézi|
帽|mào|hat|图|帽子|màozi|
"""),
("常用字 Useful Words", """
的|de|('s, belongs to)|词|我的|wǒ de|从 L3 提前：读句子必须
也|yě|also|词|我也|wǒ yě|从 L3 提前：读句子必须
认|rèn|recognize|词|认字|rèn zì|
知|zhī|know|词|知道|zhīdao|
真|zhēn|real; really|词|真好|zhēn hǎo|
忙|máng|busy|图|很忙|hěn máng|
放|fàng|put|词|放下|fàngxia|
关|guān|close; turn off|图|关门|guān mén|
门|mén|door|图|大门|dà mén|
过|guò|pass; cross|词|过来|guòlai|
"""),
],
3: [
("自然 Nature", """
海|hǎi|sea|图|大海|dà hǎi|
河|hé|river|图|小河|xiǎo hé|
湖|hú|lake|图|湖水|húshuǐ|
树|shù|tree|图|大树|dà shù|
石|shí|stone|图|石头|shítou|
沙|shā|sand|图|沙子|shāzi|
岛|dǎo|island|图|小岛|xiǎo dǎo|
岸|àn|shore|图|河岸|hé'àn|
波|bō|wave|图|水波|shuǐbō|
池|chí|pond|图|水池|shuǐchí|
"""),
("天气 Weather", """
雷|léi|thunder|图|打雷|dǎ léi|
电|diàn|electricity|图|电灯|diàndēng|
雾|wù|fog|图|大雾|dà wù|
阴|yīn|cloudy|图|阴天|yīntiān|
暖|nuǎn|warm|图|暖和|nuǎnhuo|
凉|liáng|cool|图|凉快|liángkuai|
气|qì|air; weather|词|天气|tiānqì|新增：「天气」很常用
午|wǔ|noon|图|中午|zhōngwǔ|
季|jì|season|词|四季|sìjì|
度|dù|degree|词|十度|shí dù|加拿大元素：冬天零下二十度
"""),
("学校 School", """
课|kè|lesson|图|上课|shàng kè|
堂|táng|hall; class|词|课堂|kètáng|
习|xí|practice|词|学习|xuéxí|
题|tí|question (on a test)|词|题目|tímù|
答|dá|answer|词|回答|huídá|
考|kǎo|test|词|考试|kǎoshì|
数|shù|number|词|数学|shùxué|多音字：也读 shǔ（数一数）
文|wén|writing; language|词|中文|Zhōngwén|
诗|shī|poem|图|写诗|xiě shī|
歌|gē|song|图|唱歌|chàng gē|
"""),
("职业和人 Jobs & People", """
医|yī|doctor; medical|图|医生|yīshēng|
农|nóng|farming|图|农田|nóngtián|
工|gōng|work|词|工人|gōngrén|
军|jūn|army|图|军人|jūnrén|
警|jǐng|police|图|警车|jǐngchē|
邻|lín|neighbour|词|邻居|línjū|
客|kè|guest|图|客人|kèrén|
邮|yóu|mail|图|邮局|yóujú|
银|yín|silver|图|银色|yínsè|
加|jiā|add; Canada (加拿大)|词|加拿大|Jiānádà|加拿大元素；也可教「加油」
"""),
("身体和健康 Body & Health", """
脸|liǎn|face|图|洗脸|xǐ liǎn|
鼻|bí|nose|图|鼻子|bízi|
舌|shé|tongue|图|舌头|shétou|
肚|dù|belly|图|肚子|dùzi|
背|bèi|back|图|后背|hòubèi|多音字：也读 bēi（背书包）
腿|tuǐ|leg|图|大腿|dàtuǐ|
指|zhǐ|finger|图|手指|shǒuzhǐ|
病|bìng|sick|图|生病|shēngbìng|
药|yào|medicine|图|吃药|chī yào|
身|shēn|body|词|身体|shēntǐ|
"""),
("食物和家里 Food & Home", """
汤|tāng|soup|图|喝汤|hē tāng|
盐|yán|salt|图|盐水|yánshuǐ|
油|yóu|oil|图|加油|jiāyóu|
包|bāo|bun; bag|图|书包|shūbāo|
饼|bǐng|pancake|图|月饼|yuèbing|
饺|jiǎo|dumpling|图|饺子|jiǎozi|
粥|zhōu|porridge|图|喝粥|hē zhōu|
桌|zhuō|table|图|桌子|zhuōzi|
椅|yǐ|chair|图|椅子|yǐzi|
碗|wǎn|bowl|图|饭碗|fànwǎn|
"""),
("动作 Actions", """
帮|bāng|help|词|帮忙|bāngmáng|
送|sòng|give (as a gift)|词|送给|sònggěi|
借|jiè|borrow|词|借书|jiè shū|
还|hái|still; also|词|还有|hái yǒu|改读音：原来教 huán（还书），孩子更常遇到 hái
买|mǎi|buy|图|买菜|mǎi cài|与「卖」形近
卖|mài|sell|图|卖花|mài huā|与「买」形近
找|zhǎo|look for|词|找到|zhǎodào|
等|děng|wait|词|等一下|děng yíxià|
想|xiǎng|think; miss|词|想家|xiǎng jiā|
忘|wàng|forget|词|忘了|wàng le|
"""),
("形容 Describing Words", """
高|gāo|tall; high|图|高山|gāo shān|
矮|ǎi|short (height)|图|很矮|hěn ǎi|
胖|pàng|chubby|图|小胖|xiǎo pàng|
瘦|shòu|thin|图|很瘦|hěn shòu|
美|měi|beautiful|词|很美|hěn měi|
新|xīn|new|图|新书|xīn shū|
旧|jiù|old (not new)|图|旧书|jiù shū|
快|kuài|fast|图|快跑|kuài pǎo|
慢|màn|slow|图|很慢|hěn màn|
乐|lè|happy|词|快乐|kuàilè|多音字：也读 yuè（音乐）；替换「丑」
"""),
("时间和数字 Time & Numbers", """
百|bǎi|hundred|词|一百|yìbǎi|
千|qiān|thousand|词|一千|yìqiān|
万|wàn|ten thousand|词|一万|yíwàn|
时|shí|time; hour|词|小时|xiǎoshí|
分|fēn|minute|词|分开|fēnkāi|替换「秒」：分钟更常用
周|zhōu|week|词|一周|yì zhōu|
年|nián|year|图|新年|xīnnián|
今|jīn|today (今天)|词|今天|jīntiān|
明|míng|tomorrow (明天)|词|明天|míngtiān|
昨|zuó|yesterday (昨天)|词|昨天|zuótiān|
"""),
("句子常用字 Sentence Words", """
了|le|(done / changed)|词|好了|hǎo le|多音字：也读 liǎo
都|dōu|all; both|词|都是|dōu shì|
就|jiù|then; right away|词|就是|jiù shì|
没|méi|not (have)|词|没有|méiyǒu|
吧|ba|(let's ...)|词|走吧|zǒu ba|新增
呢|ne|(and ...?)|词|你呢|nǐ ne|新增
哪|nǎ|which|词|哪里|nǎli|新增
因为|yīnwèi|because|词|因为|yīnwèi|新增词卡
从|cóng|from|词|从前|cóngqián|新增
对|duì|correct|词|对不起|duìbuqǐ|新增：代替原来的「正」
"""),
],
}

# 句子练习（句子补缺）。规则：句子里每个字都必须已经学过（包括本组）。
# (等级, 组号, 句子, 挖空, 拼音, English)
SENTENCES = [
(1, 6, "我很好。", "很", "wǒ hěn hǎo", "I am very well."),
(1, 6, "天上有云。", "有", "tiānshang yǒu yún", "There are clouds in the sky."),
(1, 6, "她不是大人。", "不", "tā bú shì dàren", "She is not a grown-up."),
(1, 7, "我去看山。", "看", "wǒ qù kàn shān", "I go to see the mountains."),
(1, 7, "我吃米。", "吃", "wǒ chī mǐ", "I eat rice."),
(1, 8, "鸟在天上飞。", "在", "niǎo zài tiānshang fēi", "Birds fly in the sky."),
(1, 8, "水里有鱼。", "里", "shuǐ li yǒu yú", "There are fish in the water."),
(1, 9, "我看书。", "书", "wǒ kàn shū", "I read a book."),
(1, 9, "这个瓜很大。", "瓜", "zhège guā hěn dà", "This melon is very big."),
(1, 10, "你好吗？", "吗", "nǐ hǎo ma", "How are you?"),
(1, 10, "你几岁？", "岁", "nǐ jǐ suì", "How old are you?"),
(2, 1, "我爱妈妈。", "爱", "wǒ ài māma", "I love Mom."),
(2, 1, "我有一个哥哥。", "哥", "wǒ yǒu yí gè gēge", "I have an older brother."),
(2, 2, "我们是好朋友。", "朋友", "wǒmen shì hǎo péngyou", "We are good friends."),
(2, 2, "他是谁？", "谁", "tā shì shéi", "Who is he?"),
(2, 3, "这是什么？", "什么", "zhè shì shénme", "What is this?"),
(2, 3, "我要回家。", "回", "wǒ yào huí jiā", "I want to go home."),
(2, 4, "我爱小狗。", "狗", "wǒ ài xiǎo gǒu", "I love puppies."),
(2, 4, "这是枫叶。", "枫", "zhè shì fēngyè", "This is a maple leaf."),
(2, 5, "天很蓝。", "蓝", "tiān hěn lán", "The sky is very blue."),
(2, 5, "我喜欢冬天。", "冬", "wǒ xǐhuan dōngtiān", "I like winter."),
(2, 6, "冬天很冷。", "冷", "dōngtiān hěn lěng", "Winter is very cold."),
(2, 6, "天上有星星。", "星", "tiānshang yǒu xīngxing", "There are stars in the sky."),
(2, 7, "我爱吃苹果。", "苹果", "wǒ ài chī píngguǒ", "I love eating apples."),
(2, 7, "妈妈喝茶。", "茶", "māma hē chá", "Mom drinks tea."),
(2, 8, "我喜欢玩冰球。", "球", "wǒ xǐhuan wán bīngqiú", "I like playing hockey."),
(2, 8, "小狗跑来跑去。", "跑", "xiǎo gǒu pǎo lái pǎo qù", "The puppy runs back and forth."),
(2, 9, "我去书店。", "店", "wǒ qù shūdiàn", "I go to the bookstore."),
(2, 9, "我有一个红帽子。", "帽", "wǒ yǒu yí gè hóng màozi", "I have a red hat."),
(2, 10, "这是我的书。", "的", "zhè shì wǒ de shū", "This is my book."),
(2, 10, "我也喜欢。", "也", "wǒ yě xǐhuan", "I like it too."),
(3, 1, "河里有鱼。", "河", "hé li yǒu yú", "There are fish in the river."),
(3, 1, "我喜欢大海。", "海", "wǒ xǐhuan dà hǎi", "I like the sea."),
(3, 2, "天气很冷。", "气", "tiānqì hěn lěng", "The weather is very cold."),
(3, 2, "春天很暖和。", "暖", "chūntiān hěn nuǎnhuo", "Spring is very warm."),
(3, 3, "我们上中文课。", "课", "wǒmen shàng Zhōngwén kè", "We have Chinese class."),
(3, 3, "我喜欢唱歌。", "歌", "wǒ xǐhuan chàng gē", "I like singing."),
(3, 4, "我爸爸是医生。", "医", "wǒ bàba shì yīshēng", "My dad is a doctor."),
(3, 4, "他是客人。", "客", "tā shì kèrén", "He is a guest."),
(3, 5, "我要吃药。", "药", "wǒ yào chī yào", "I need to take medicine."),
(3, 5, "我的手指很长。", "指", "wǒ de shǒuzhǐ hěn cháng", "My fingers are long."),
(3, 6, "我喜欢吃饺子。", "饺", "wǒ xǐhuan chī jiǎozi", "I like eating dumplings."),
(3, 6, "这是我的书包。", "包", "zhè shì wǒ de shūbāo", "This is my school bag."),
(3, 7, "我去书店买书。", "买", "wǒ qù shūdiàn mǎi shū", "I go to the bookstore to buy books."),
(3, 7, "我想妈妈。", "想", "wǒ xiǎng māma", "I miss Mom."),
(3, 8, "我有一个新朋友。", "新", "wǒ yǒu yí gè xīn péngyou", "I have a new friend."),
(3, 8, "小狗很胖。", "胖", "xiǎo gǒu hěn pàng", "The puppy is chubby."),
(3, 9, "今天很冷。", "今", "jīntiān hěn lěng", "It is very cold today."),
(3, 9, "一年有四季。", "年", "yì nián yǒu sìjì", "A year has four seasons."),
(3, 10, "今天下雪了，很冷。", "了", "jīntiān xià xuě le, hěn lěng", "It is snowing today. It's very cold."),
(3, 10, "妈妈买了三个苹果。", "买", "māma mǎi le sān gè píngguǒ", "Mom bought three apples."),
(3, 10, "我们都是好朋友。", "都", "wǒmen dōu shì hǎo péngyou", "We are all good friends."),
(3, 10, "我没有帽子。", "没", "wǒ méiyǒu màozi", "I don't have a hat."),
]

# 图标：暂时用表情符号代替图片（数字用阿拉伯数字）。以后有了图片，可以换成图片文件名。
PICS = {
    "一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
    "六": "6", "七": "7", "八": "8", "九": "9", "十": "10",
    "上": "⬆️", "下": "⬇️", "见": "👀",
    "日": "☀️", "月": "🌙", "山": "⛰️", "水": "💧", "火": "🔥", "木": "🌳", "云": "☁️", "雨": "🌧️",
    "人": "🧍", "口": "👄", "目": "👁️", "耳": "👂", "手": "✋", "足": "🦶", "心": "❤️", "牙": "🦷",
    "马": "🐴", "牛": "🐮", "羊": "🐑", "鸟": "🐦", "鱼": "🐟", "虫": "🐛", "米": "🍚", "田": "🌾",
    "鹿": "🦌", "果": "🍓",
    "好": "👍",
    "女": "👧", "男": "👦", "子": "🧒", "老": "👴", "吃": "😋", "看": "🧐", "飞": "✈️",
    "左": "⬅️", "右": "➡️",
    "书": "📖", "车": "🚗", "力": "💪", "瓜": "🍈", "方": "🟦", "半": "🌓",
    "冰": "🧊", "光": "💡", "声": "🔊", "岁": "🎂", "洗": "🧼", "唱": "🎤",
}

# 意思相近：出「选一选」英文选项时，同一组的不放在一起
SIMILAR_MEANING = [
    ["二", "两"], ["会", "能"], ["全", "都"], ["老", "旧"], ["看", "见"],
    ["光", "亮"], ["喜欢", "爱"], ["米", "饭"], ["日", "天"], ["题", "吗"],
    ["木", "树", "林"], ["冷", "凉"], ["暖", "热"], ["美", "好"], ["学", "习"],
    ["高", "长"], ["今", "天"], ["早", "晚", "午", "夜"],
]

# 形近字：可以故意拿来做错误选项，练孩子看清字形
LOOKALIKE = [
    ["日", "目"], ["日", "白"], ["白", "百"], ["午", "牛"], ["千", "十"],
    ["八", "人"], ["上", "土"], ["土", "工"], ["米", "来"], ["大", "天"],
    ["买", "卖"], ["鸟", "马"], ["我", "找"], ["冰", "水"], ["木", "林"],
    ["万", "方"], ["门", "们"], ["吗", "妈", "马"], ["鸡", "鸭", "鸟"],
    ["几", "九"], ["左", "右"], ["今", "冷"], ["晴", "睛"],
]

# 原 PDF 字库，用来自动标出每个字的改动
ORIGINAL = {
1: "一二三四五六七八九十日月山水火木土云雨风人口目耳头手足心牙毛马牛羊鸟鱼虫米田禾果"
   "大小上下中长少多开见儿子女男老不出飞车力东西左右前里外半全用本平自正两几瓜巾尺方"
   "洗扫认知真忙放收关合远近空声唱节岁古地光",
2: "爸妈爷奶哥姐弟妹父母我你他她们朋友家亲好学校生师字读写画听说狗猫鸡鸭蚂蚁花草叶林"
   "红黄蓝绿白黑春夏秋冬晴雪冷热亮早晚午夜星饭菜苹梨桃糖茶肉蛋面笑哭跑跳吃喝睡起坐站"
   "房店路桥船灯衣鞋帽伞看会去来回过给要能在",
3: "海河湖森树石沙岛岸波霜露雾雷电阳阴暖凉寒课堂习题答考数文诗歌医农工军警邻客邮银厨"
   "脸鼻舌肚背腿脚指病药汤盐油包饼饺粥桌椅碗帮送借还买卖找等想忘高矮胖瘦美丑新旧快慢"
   "百千万秒时周年今明昨的了和是有没也都就后",
}

# 删掉的字及原因
REMOVED_REASON = {
    "禾": "单独很少用，换成加拿大孩子熟悉的「鹿」",
    "儿": "单独少见，多用在「儿子、女儿」里，和「子」意思重复",
    "本": "英文 book 不准确，换成真正的「书」",
    "平": "抽象，不好配图", "自": "抽象，不好配图", "合": "抽象，不好配图",
    "古": "抽象，不好配图", "空": "和「天」都可以译成 sky，容易混",
    "节": "抽象，不好配图",
    "正": "和「右」都译成 right，选不出唯一答案；改学 L3 的「对」(correct)",
    "巾": "生活中少用，让位给高频字", "尺": "生活中少用，让位给高频字",
    "扫": "生活中少用，让位给高频字", "收": "生活中少用，让位给高频字",
    "父": "和「爸」意思重复，孩子日常说「爸爸」",
    "母": "和「妈」意思重复，孩子日常说「妈妈」",
    "亲": "抽象，单独少用",
    "桃": "让位给更高频的字（谁、爱、什么、喜欢）",
    "伞": "让位给更高频的字（谁、爱、什么、喜欢）",
    "站": "让位给更常用的「走」",
    "森": "和「林」都是 forest",
    "霜": "孩子生活中少见", "露": "孩子生活中少见",
    "阳": "和「晴」都是 sunny",
    "寒": "和「冷」都是 cold",
    "厨": "换成「加」（加拿大、加油）",
    "脚": "和 L1「足」都是 foot，老师决定保留「足」",
    "丑": "形容外貌的负面词，课堂上容易被拿来取笑同学，换成「乐」",
    "秒": "换成更常用的「分」",
    "东": "改成词卡「东西」(thing)，见 L2", "西": "改成词卡「东西」(thing)，见 L2",
    "朋": "合成词卡「朋友」", "友": "合成词卡「朋友」",
    "蚂": "合成词卡「蚂蚁」", "蚁": "合成词卡「蚂蚁」",
    "苹": "合成词卡「苹果」",
}

EXTRA = {}

def is_han(ch):
    return "一" <= ch <= "鿿"

def strip_tone(p):
    return "".join(c for c in unicodedata.normalize("NFD", p) if not unicodedata.combining(c))

def parse():
    entries = []
    for level, groups in LEVELS.items():
        for gi, (gname, block) in enumerate(groups, 1):
            for line in block.strip().splitlines():
                parts = [x.strip() for x in line.split("|")]
                if len(parts) != 7:
                    sys.exit(f"格式错误（应有 7 栏）：{line}")
                word, py, en, kind, ex, expy, note = parts
                entries.append(dict(level=level, group=gi, group_name=gname, word=word,
                                    pinyin=py, english=en, kind=kind, example=ex,
                                    example_pinyin=expy, note=note))
    return entries

def main():
    errors, warnings = [], []
    entries = parse()

    # ---- 基本检查 ----
    if len(entries) != 300:
        errors.append(f"总数是 {len(entries)}，应为 300")
    for level, groups in LEVELS.items():
        if len(groups) != 10:
            errors.append(f"Level {level} 有 {len(groups)} 组，应为 10")
    from collections import Counter
    for (lv, g), n in Counter((e["level"], e["group"]) for e in entries).items():
        if n != 10:
            errors.append(f"L{lv} 第{g}组有 {n} 个，应为 10")
    for w, n in Counter(e["word"] for e in entries).items():
        if n > 1:
            errors.append(f"重复：{w}")
    for e in entries:
        if e["kind"] not in ("图", "词"):
            errors.append(f"{e['word']} 类型应为 图/词")
        if e["word"] not in e["example"]:
            errors.append(f"{e['word']} 的例词「{e['example']}」里没有这个字")

    # ---- 学习顺序：每组学完后认识哪些字 ----
    order = sorted({(e["level"], e["group"]) for e in entries})
    known_after = {}
    known = set()
    for key in order:
        for e in entries:
            if (e["level"], e["group"]) == key:
                known.update(c for c in e["word"] if is_han(c))
        known_after[key] = set(known)
    all_chars = known

    # 例词里没学过的字（游戏里给这些字加拼音）
    for e in entries:
        k = known_after[(e["level"], e["group"])]
        e["example_unknown"] = "".join(dict.fromkeys(c for c in e["example"] if is_han(c) and c not in k))

    # ---- 例句检查（严格）----
    sent_rows = []
    word_set = {e["word"]: e for e in entries}
    for lv, g, s, blank, py, en in SENTENCES:
        k = known_after[(lv, g)]
        unknown = "".join(dict.fromkeys(c for c in s if is_han(c) and c not in k))
        problems = []
        if unknown:
            problems.append(f"用了还没学的字：{unknown}")
        if blank not in s:
            problems.append(f"句子里没有挖空的「{blank}」")
        if blank not in word_set:
            problems.append(f"挖空的「{blank}」不在字库里")
        elif (word_set[blank]["level"], word_set[blank]["group"]) > (lv, g):
            problems.append(f"挖空的「{blank}」还没学到")
        if problems:
            errors.append(f"例句「{s}」：" + "；".join(problems))
        sent_rows.append(dict(level=lv, group=g, sentence=s, blank=blank, pinyin=py,
                              english=en, display=s.replace(blank, "___"),
                              check="通过" if not problems else "；".join(problems)))

    for w in PICS:
        if w not in word_set:
            errors.append(f"图标名单里的「{w}」不在字库里")
    if len(set(PICS.values())) != len(PICS):
        errors.append("图标有重复，看图题会选不出唯一答案")

    # 名单里的字必须在字库里（「睛」除外：形近干扰字可以是字库外的字）
    for grp in SIMILAR_MEANING:
        for w in grp:
            if w not in word_set:
                errors.append(f"意思相近名单里的「{w}」不在字库里")

    # ---- 组词、偏旁、句子干扰项 ----
    singles = {e["word"]: e for e in entries if len(e["word"]) == 1}
    pos_of = lambda c: (singles[c]["level"], singles[c]["group"])
    words = []
    for line in WORDS.strip().splitlines():
        parts = [x.strip() for x in line.split("|")]
        if len(parts) != 4:
            errors.append(f"组词格式错误：{line}"); continue
        w, py, en, pic = parts
        miss = [c for c in w if c not in singles]
        if miss:
            errors.append(f"组词「{w}」里的「{''.join(miss)}」不是字库里的单字"); continue
        if any(x["word"] == w for x in words):
            errors.append(f"组词重复：{w}")
        lv, g = max(pos_of(c) for c in w)
        words.append(dict(word=w, pinyin=py, english=en, pic=pic, level=lv, group=g))
    decomp = []
    for ch, (a, b, ri) in DECOMP.items():
        if ch not in singles:
            errors.append(f"偏旁拆分的「{ch}」不在字库里"); continue
        rad = (a, b)[ri]
        if rad not in RADICALS:
            errors.append(f"「{ch}」的偏旁「{rad}」没有写名称")
        decomp.append(dict(char=ch, parts=[a, b], rad=ri, level=singles[ch]["level"], group=singles[ch]["group"]))
    for row in sent_rows:
        ds = SENT_DISTRACT.get(row["sentence"], "").split()
        if len(ds) != 3:
            errors.append(f"例句「{row['sentence']}」要有 3 个干扰项"); continue
        k = known_after[(row["level"], row["group"])]
        for d in ds:
            if d == row["blank"] or any(not is_han(c) or c not in k for c in d):
                errors.append(f"例句「{row['sentence']}」的干扰项「{d}」还没学过或等于答案")
        row["distractors"] = ds
    for s in SENT_DISTRACT:
        if not any(r["sentence"] == s for r in sent_rows):
            errors.append(f"干扰项名单里的句子「{s}」不在例句里")
    EXTRA.update(words=words, decomp=decomp)

    # ---- 同音字（自动找）：听一听里不能同时出现 ----
    by_sound = {}
    for e in entries:
        if len(e["word"]) == 1:
            by_sound.setdefault(e["pinyin"], []).append(e["word"])
    homophones = [ws for ws in by_sound.values() if len(ws) > 1]

    # ---- 每个条目的改动 ----
    orig_level = {c: lv for lv, s in ORIGINAL.items() for c in s}
    for lv, s in ORIGINAL.items():
        if len(s) != 300 // 3:
            warnings.append(f"原字库 L{lv} 录入了 {len(s)} 个（应为 100），请核对 ORIGINAL")
    for e in entries:
        w = e["word"]
        if len(w) > 1:
            e["change"] = "词卡" if all(c in orig_level for c in w) else "新增词卡"
        elif w not in orig_level:
            e["change"] = "新增"
        elif orig_level[w] != e["level"]:
            e["change"] = f"从 L{orig_level[w]} 调来"
        else:
            e["change"] = "保留"
    new_chars = {c for e in entries for c in e["word"]}
    removed = [(c, lv, REMOVED_REASON.get(c, "")) for lv, s in ORIGINAL.items()
               for c in s if not any(e["word"] == c for e in entries)]
    for c, lv, r in removed:
        if not r:
            errors.append(f"删掉的「{c}」没写原因")

    # 对照第 11 页三个示范句
    for s in ["我有一个新朋友。", "今天下雪了，很冷。", "妈妈买了三个苹果。"]:
        miss = [c for c in s if is_han(c) and c not in all_chars]
        if miss:
            errors.append(f"PDF 示范句「{s}」缺字：{''.join(miss)}")

    # ---- 报告 ----
    print(f"条目 {len(entries)}，不同汉字 {len(all_chars)}，例句 {len(sent_rows)}，"
          f"组词 {len(EXTRA.get('words', []))}，偏旁拆分 {len(EXTRA.get('decomp', []))}")
    print("同音字组：", "  ".join("/".join(g) for g in homophones))
    print(f"删掉 {len(removed)} 个原字（含合成词卡的字）")
    print("改动统计：", dict(Counter(e["change"].split(" ")[0] for e in entries)))
    for w in warnings:
        print("注意：", w)
    if errors:
        print("\n发现问题：")
        for x in errors:
            print("  -", x)
        sys.exit(1)
    print("检查全部通过")

    write_json(entries, sent_rows, homophones)
    write_xlsx(entries, sent_rows, homophones, removed)

def write_json(entries, sents, homophones):
    out = dict(
        version=1,
        entries=[{k: e[k] for k in ("level", "group", "group_name", "word", "pinyin", "english",
                                     "kind", "example", "example_pinyin", "example_unknown", "note")}
                 for e in entries],
        sentences=[{k: s[k] for k in ("level", "group", "sentence", "blank", "pinyin", "english", "distractors")}
                   for s in sents],
        words=EXTRA["words"], decomp=EXTRA["decomp"],
        radicals={k: {"name": n, "english": en} for k, (n, en) in RADICALS.items()},
        homophones=homophones, similar_meaning=SIMILAR_MEANING, lookalike=LOOKALIKE,
    )
    for e in out["entries"]:
        e["pic"] = PICS.get(e["word"], "")
    text = json.dumps(out, ensure_ascii=False, indent=1)
    (HERE / "wordlist.json").write_text(text, encoding="utf-8")
    # 游戏直接双击打开（file://）时读不了 json，所以另存一份 js
    game = HERE.parent / "game"
    game.mkdir(exist_ok=True)
    (game / "wordlist.js").write_text("// 由 data/build_wordlist.py 自动生成，请勿手改\nwindow.WORDLIST = "
                                      + text + ";\n", encoding="utf-8")

def write_xlsx(entries, sents, homophones, removed):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    FONT = "Microsoft YaHei"
    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="1F5C45")
    head_font = Font(name=FONT, bold=True, color="FFFFFF")
    lv_fill = {1: "EAF4EE", 2: "FFF6E6", 3: "FCEDEC"}
    change_fill = {"新增": "FFE08A", "新增词卡": "FFE08A", "词卡": "CFE3FF", "从": "E3D7FF"}
    thin = Side(style="thin", color="D9D9D9")

    def sheet(ws, headers, rows, widths, fill_of=None):
        ws.append(headers)
        for c in ws[1]:
            c.fill, c.font = head_fill, head_font
            c.alignment = Alignment(vertical="center", wrap_text=True)
        for r in rows:
            ws.append(r)
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name=FONT)
                c.alignment = Alignment(vertical="center", wrap_text=True)
                c.border = Border(bottom=thin)
            if fill_of:
                f = fill_of(row)
                if f:
                    for c in row:
                        c.fill = PatternFill("solid", fgColor=f)
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    # 说明
    ws = wb.active
    ws.title = "说明"
    lines = [
        ("修正版字库", True),
        ("3 个等级 × 10 组 × 10 个 = 300 个条目（含 7 张词卡）。所有数据已用脚本自动检查。", False),
        ("", False),
        ("各页内容", True),
        ("字库：300 个条目。「改动」一栏标出新增、从别的等级调来、合成词卡的条目（彩色行）。", False),
        ("句子练习：句子补缺字用的例句。每句只用已经学过的字，脚本已逐句检查。", False),
        ("删掉的字：原 PDF 里有、修正版去掉的字和原因。", False),
        ("同音字：读音完全一样的字，「听一听」里不能放在同一题。", False),
        ("出题规则：意思相近的字不同时出现；形近字可以故意拿来做干扰项。", False),
        ("", False),
        ("栏目说明（字库页）", True),
        ("类型：图 = 可以配图，用看图玩法；词 = 抽象字，不配图，用例词或例句。", False),
        ("例词生字：例词里学到这一组时还没学过的字，游戏里会给这些字加注拼音。", False),
        ("备注：多音字、变调、加拿大元素等说明。", False),
        ("", False),
        ("想改字怎么办", True),
        ("可以直接在这份表里标出想改的地方告诉我，我改脚本 data/build_wordlist.py 后重新生成，"
         "检查会自动再跑一遍。", False),
    ]
    for t, bold in lines:
        ws.append([t])
        ws.cell(ws.max_row, 1).font = Font(name=FONT, bold=bold, size=14 if bold else 11,
                                           color="1F5C45" if bold else "000000")
    ws.column_dimensions["A"].width = 110

    # 字库
    ws = wb.create_sheet("字库")
    rows = [[f"Level {e['level']}", e["group"], e["group_name"], e["word"], e["pinyin"], e["english"],
             e["kind"], e["example"], e["example_pinyin"], e["example_unknown"], e["change"], e["note"]]
            for e in entries]
    def fill_entry(row):
        ch = row[10].value
        for k, v in change_fill.items():
            if ch.startswith(k):
                return v
        return None
    sheet(ws, ["等级", "组", "组名", "字/词", "拼音", "English", "类型", "例词", "例词拼音",
               "例词生字", "改动", "备注"], rows, [9, 5, 26, 8, 12, 24, 6, 10, 16, 10, 12, 50], fill_entry)
    for row in ws.iter_rows(min_row=2):
        row[3].font = Font(name=FONT, size=16, bold=True)
        row[3].alignment = Alignment(horizontal="center", vertical="center")
        row[4].font = Font(name=FONT, color="C0392B")

    # 句子
    ws = wb.create_sheet("句子练习")
    sheet(ws, ["等级", "组", "句子", "挖空字", "题目显示", "干扰项", "拼音", "English", "检查"],
          [[f"Level {s['level']}", s["group"], s["sentence"], s["blank"], s["display"],
            " / ".join(s.get("distractors", [])), s["pinyin"], s["english"], s["check"]] for s in sents],
          [9, 5, 22, 8, 22, 16, 34, 38, 8], lambda r: lv_fill[int(r[0].value[-1])])

    ws = wb.create_sheet("组词")
    sheet(ws, ["学到第几组可以玩", "词", "拼音", "English", "图标"],
          [[f"L{w['level']} 第{w['group']}组", w["word"], w["pinyin"], w["english"], w["pic"]] for w in EXTRA["words"]],
          [16, 8, 16, 26, 8], lambda r: lv_fill[int(r[0].value[1])])

    ws = wb.create_sheet("偏旁拆分")
    sheet(ws, ["等级", "组", "字", "拆分", "偏旁", "偏旁名称", "偏旁意思"],
          [[f"Level {d['level']}", d["group"], d["char"], " + ".join(d["parts"]), d["parts"][d["rad"]],
            RADICALS[d["parts"][d["rad"]]][0], RADICALS[d["parts"][d["rad"]]][1]] for d in EXTRA["decomp"]],
          [9, 5, 6, 10, 6, 12, 12], lambda r: lv_fill[int(r[0].value[-1])])

    ws = wb.create_sheet("删掉的字")
    sheet(ws, ["字", "原来的等级", "原因"], [[c, f"Level {lv}", r] for c, lv, r in removed], [6, 12, 70])

    ws = wb.create_sheet("同音字")
    py = {e["word"]: e["pinyin"] for e in entries}
    sheet(ws, ["读音", "同音的字", "怎么处理"],
          [[py[g[0]], " / ".join(g), "听一听里不同时出现；题目里配图片或例词来区分"] for g in homophones],
          [10, 16, 60])

    ws = wb.create_sheet("出题规则")
    sheet(ws, ["规则", "字组", "说明"],
          [["意思相近", " / ".join(g), "选一选的英文选项里不同时出现"] for g in SIMILAR_MEANING] +
          [["形近字", " / ".join(g), "可以故意拿来做干扰项，练孩子看清字形"] for g in LOOKALIKE],
          [12, 20, 50])

    wb.save(HERE / "字库-修正版.xlsx")

if __name__ == "__main__":
    main()
