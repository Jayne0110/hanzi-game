"""
从 CC-CEDICT 字典做两样东西：
  1. game/dict.js        —— 课堂同步加字时自动填拼音和英文意思（常用字 + 常用词）
  2. data/syllables.json —— 每个「音节+声调」找一个只有这一个读音的字，用来录音
     （game/audio/py/hao3.mp3），这样任何字只要有拼音，就能放出准确的读音。

CC-CEDICT: https://www.mdbg.net/chinese/dictionary?page=cc-cedict
许可：CC BY-SA 4.0（dict.js 里保留了出处）

用法：
    python data/build_dict.py 路径/cedict.txt
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
N_CHARS = 4000            # 收多少个常用字
MAX_WORD_LEN = 3

TONES = {"a": "āáǎà", "e": "ēéěè", "i": "īíǐì", "o": "ōóǒò", "u": "ūúǔù", "ü": "ǖǘǚǜ"}


def mark(syl):
    """hao3 → hǎo；lu:4 → lǜ；ma5 → ma"""
    m = re.fullmatch(r"([a-zü:]+)([1-5])", syl)
    if not m:
        return syl.replace("u:", "ü")
    s, t = m.group(1).replace("u:", "ü"), int(m.group(2))
    if t == 5:
        return s
    i = next((k for k, c in enumerate(s) if c in "ae"), -1)
    if i < 0:
        i = s.find("ou")
    if i < 0:
        i = max((k for k, c in enumerate(s) if c in "iouü"), default=-1)
    return s if i < 0 else s[:i] + TONES[s[i]][t - 1] + s[i + 1:]


def key(syl):              # 录音文件名：hao3、lv4（ü 写成 v）
    return syl.replace("u:", "v").replace("ü", "v")


SKIP = re.compile(r"^(surname |variant of|old variant|archaic variant|see |CL:|used in |abbr\. for |Japanese variant|erhua variant|\(old\)|\(archaic\)|\(Tw\)|\(dialect\)|also written|also pr\.)", re.I)


def english(defs):
    out = []
    for d in defs:
        d = re.sub(r"\[[^\]]*\]", "", d)                 # 去掉 [pin1 yin1]
        d = re.sub(r"\((CL|variant of|old variant|also written|also pr|abbr)[^)]*\)", "", d)
        d = re.sub(r"\((bound form|coll\.|literary|Tw|dialect|old)\)\s*", "", d)
        if re.search(r"as in|\bin\s*\"", d):              # 「as in 椅子 "chair"」这种说明不要
            continue
        d = re.sub(r"[㐀-鿿|]+", "", d)
        d = re.sub(r"\(\s*\)|\"\s*\"", "", d)
        d = re.sub(r"\s+", " ", d).strip(" ,;~")
        for piece in d.split(";"):          # 最多取 3 个意思，够孩子看懂就行
            piece = piece.strip(" ,~")
            if not piece or SKIP.search(piece) or re.search(r"Taiwan pr|used in|^see|^\(", piece) or len(piece) > 30:
                continue
            if piece not in out:
                out.append(piece)
            if len(out) == 3:
                return "; ".join(out)
    return "; ".join(out)


def main(path):
    entries = []                    # (简体, [音节], [释义])
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        m = re.match(r"\S+ (\S+) \[([^\]]+)\] /(.*)/$", line)
        if m:
            entries.append((m.group(1), m.group(2).split(), m.group(3).split("/")))

    # 常用程度：这个字出现在多少个词里
    freq = Counter()
    for w, py, _ in entries:
        if len(w) > 1:
            freq.update(set(w))
    # 每个字常见的读音：看它在词里怎么读
    reading_votes = defaultdict(Counter)
    for w, py, _ in entries:
        if len(w) > 1 and len(py) == len(w):
            for c, p in zip(w, py):
                if re.fullmatch(r"[a-z:]+[1-5]", p):
                    reading_votes[c][p] += 1
    single = defaultdict(list)      # 字 → [(读音, 释义)]
    for w, py, defs in entries:
        if len(w) == 1 and len(py) == 1:
            single[w].append((py[0], defs))

    def readings(c):                # 这个字所有的读音（小写，不算只做姓的读音）
        return {p.lower() for p, d in single[c] if not (p[0].isupper() and all(x.startswith("surname") for x in d))}

    top = [c for c, _ in freq.most_common() if re.fullmatch(r"[一-鿿]", c) and single.get(c)][:N_CHARS]
    topset = set(top)

    chars = {}
    for c in top:
        rs = [p for p, _ in single[c] if p[0].islower()] or [p for p, _ in single[c]]
        votes = reading_votes[c]
        best = max(rs, key=lambda p: (votes[p.lower()], -rs.index(p)))
        en = ""
        for p, d in single[c]:           # 先用这个读音的释义，没有再用别的
            if p == best:
                en = english(d)
        if not en:
            for p, d in single[c]:
                en = en or english(d)
        chars[c] = [mark(best.lower()), en]

    words = {}
    for w, py, defs in entries:
        if 2 <= len(w) <= MAX_WORD_LEN and w not in words and all(c in topset for c in w) \
                and py[0][0].islower() and len(py) == len(w):
            en = english(defs)
            if en:
                words[w] = ["".join(mark(p.lower()) for p in py), en]

    # 录音用的音节：常用字的所有读音
    syls = set()
    for c in top:
        syls |= {p for p in readings(c) if re.fullmatch(r"[a-z:]+[1-5]", p)}
    allchars = [c for c, _ in freq.most_common() if single.get(c)]
    R = {c: readings(c) for c in allchars}
    MAIN = {c: reading_votes[c].most_common(1)[0][0] for c in allchars if reading_votes[c]}
    plan = []
    for s in sorted(syls):
        # 最好：只有这一个读音的常用字
        rep = next((c for c in allchars if R[c] == {s}), None)
        how = "only"
        if not rep:                      # 退一步：这个读音是它最常见的读音
            rep = next((c for c in allchars if MAIN.get(c) == s), None)
            how = "main"
        if rep:
            plan.append({"key": key(s), "py": mark(s), "char": rep, "how": how})
        else:
            print("找不到代表字:", s)

    out = ROOT / "game" / "dict.js"
    out.write_text("// 来自 CC-CEDICT（https://www.mdbg.net/chinese/dictionary?page=cc-cedict），CC BY-SA 4.0\n"
                   "// 由 data/build_dict.py 生成，不要手改\n"
                   "window.ZHDICT = " + json.dumps({"c": chars, "w": words}, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    (ROOT / "data" / "syllables.json").write_text(json.dumps(plan, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"常用字 {len(chars)}，词 {len(words)}，dict.js {out.stat().st_size // 1024} KB")
    print(f"音节 {len(plan)}（只有一个读音的代表字 {sum(p['how'] == 'only' for p in plan)}）")


if __name__ == "__main__":
    main(sys.argv[1])
