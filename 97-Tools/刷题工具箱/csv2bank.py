# -*- coding: utf-8 -*-
"""CSV / Excel → 题库.json

用法:
    python csv2bank.py 我的题库.csv
    python csv2bank.py 我的题库.xlsx -o 题库.json

表头认下面这些写法（大小写、空格、中英文都行）:
    题目 / 题干 / question          必填
    A B C D E F G H                 选项列，至少两列非空
      （或者一个「选项」列，内容形如 "A. 苹果\nB. 香蕉"，会自动拆开）
    答案 / answer                   必填，形如 A / ABC / A,B / A、B
    解析 / analysis / 答案解析      选填
    标签 / tags / 考点              选填，多个用 ; | 、 分隔（注意不能用 /，
                                    因为标签本身可能带斜杠，如「共享带宽/流量包」）
    id / 编号                       选填，不填自动编号
    题型 / qtype                    选填，不填按答案长度自动判断单选/多选

会做的检查: 空题干、答案为空、答案字母不在选项里、选项不足两个、id 重复。
有问题的行会打印出来，能修的自动修（如 id 重复自动加后缀），不能修的跳过。
"""
import json, io, os, re, sys, csv

ENCODINGS = ["utf-8-sig", "utf-8", "gb18030", "gbk"]
LETTERS = "ABCDEFGH"

ALIAS = {
    "question": ["题目", "题干", "问题", "question", "试题", "题目内容"],
    "answer":   ["答案", "正确答案", "answer", "key", "参考答案"],
    "analysis": ["解析", "答案解析", "analysis", "解释", "说明", "详解"],
    "tags":     ["标签", "考点", "tags", "分类", "知识点", "章节"],
    "id":       ["id", "编号", "题号", "序号"],
    "qtype":    ["题型", "qtype", "类型", "题目类型"],
    "options":  ["选项", "options", "选项内容"],
}


def norm(s):
    """表头归一化：去空格/标点、转小写"""
    return re.sub(r"[\s\.\:：、，,\-_（）()]+", "", str(s or "")).lower()


def build_header_map(headers):
    """表头 → 字段名。返回 {列下标: 字段名}，选项列记作 'opt:A'"""
    m = {}
    alias_rev = {}
    for field, names in ALIAS.items():
        for n in names:
            alias_rev[norm(n)] = field
    for i, h in enumerate(headers):
        n = norm(h)
        if not n:
            continue
        if n in alias_rev:
            m[i] = alias_rev[n]
            continue
        # 选项列: A / 选项A / A选项 / optionA
        mo = re.fullmatch(r"(?:选项|option)?([a-h])(?:选项)?", n)
        if mo:
            m[i] = "opt:" + mo.group(1).upper()
    return m


def read_rows(path):
    """读 CSV 或 XLSX，返回 (表头, 数据行列表)"""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xlsm"):
        try:
            from openpyxl import load_workbook
        except ImportError:
            sys.exit("× 读 Excel 需要 openpyxl：pip install openpyxl（或先另存为 CSV）")
        ws = load_workbook(path, data_only=True).active
        rows = [["" if c is None else str(c).strip() for c in r]
                for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(r)]
        return rows[0], rows[1:]

    last_err = None
    for enc in ENCODINGS:
        try:
            with io.open(path, encoding=enc, newline="") as f:
                rows = [[(c or "").strip() for c in r] for r in csv.reader(f)]
            rows = [r for r in rows if any(r)]
            if not rows:
                sys.exit("× 文件是空的: " + path)
            print("  编码: %s" % enc)
            return rows[0], rows[1:]
        except UnicodeDecodeError as e:
            last_err = e
    sys.exit("× 认不出文件编码（试过 %s）: %s" % ("/".join(ENCODINGS), last_err))


def split_options_blob(blob):
    """把 'A. 苹果 B. 香蕉' 这种一整坨的选项拆成 {A:..., B:...}"""
    parts = re.split(r"[\s\r\n]*([A-Ha-h])\s*[\.、．)）:：]\s*", blob)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        letter, text = parts[i].upper(), parts[i + 1].strip()
        if text:
            out[letter] = text
    return out


def norm_answer(raw, valid):
    """'A,B' / 'A、B' / 'ab' → 'AB'（按选项顺序排好）"""
    letters = [c for c in re.sub(r"[^A-Za-z]", "", str(raw or "")).upper()]
    seen, out = set(), []
    for c in letters:
        if c not in seen:
            seen.add(c)
            out.append(c)
    out.sort(key=lambda c: valid.index(c) if c in valid else 99)
    return "".join(out)


def convert(src, out_path):
    headers, rows = read_rows(src)
    hmap = build_header_map(headers)
    fields = set(hmap.values())
    if "question" not in fields:
        sys.exit("× 表头里找不到题目列。当前表头: %s\n  需要一列叫「题目」或「question」" % headers)
    if "answer" not in fields:
        sys.exit("× 表头里找不到答案列。当前表头: %s" % headers)
    has_opt_cols = any(v.startswith("opt:") for v in hmap.values())
    if not has_opt_cols and "options" not in fields:
        sys.exit("× 表头里找不到选项列（需要 A/B/C/D 各一列，或一个「选项」列）")

    bank, bad, warn, used_ids = [], [], [], set()
    for n, row in enumerate(rows, start=2):          # 2 = 表格里的真实行号
        get = lambda f: next((row[i] for i, v in hmap.items()
                              if v == f and i < len(row)), "")
        q = get("question").strip()
        if not q:
            if any(c.strip() for c in row):      # 整行空白属正常，有内容却没题干才提醒
                bad.append("第%d行 没有题干，已跳过" % n)
            continue
        opts = {}
        for i, v in hmap.items():
            if v.startswith("opt:") and i < len(row) and row[i].strip():
                opts[v[4:]] = row[i].strip()
        if not opts and get("options"):
            opts = split_options_blob(get("options"))
        opts = {k: opts[k] for k in sorted(opts, key=lambda c: LETTERS.index(c))}

        ans = norm_answer(get("answer"), list(opts))
        if not opts or len(opts) < 2:
            bad.append("第%d行 选项不足两个，已跳过：%s" % (n, q[:28]))
            continue
        if not ans:
            bad.append("第%d行 答案为空，已跳过：%s" % (n, q[:28]))
            continue
        miss = [c for c in ans if c not in opts]
        if miss:
            bad.append("第%d行 答案 %s 里的 %s 没有对应选项，已跳过：%s"
                       % (n, ans, "".join(miss), q[:28]))
            continue

        qid = get("id").strip() or "Q%04d" % (len(bank) + 1)
        if qid in used_ids:
            base, k = qid, 2
            while qid in used_ids:
                qid, k = "%s-%d" % (base, k), k + 1
            warn.append("第%d行 id「%s」重复，已改为「%s」" % (n, base, qid))
        used_ids.add(qid)

        tags = [t.strip() for t in re.split(r"[;|、；]", get("tags")) if t.strip()]
        analysis = get("analysis").strip()
        if not analysis:
            warn.append("第%d行 没有解析（能用，但背题模式会比较干）：%s" % (n, q[:24]))

        bank.append({
            "id": qid,
            "qtype": get("qtype").strip() or ("多选题" if len(ans) > 1 else "单选题"),
            "question": q,
            "options": opts,
            "answer": ans,
            "analysis": analysis,
            "tags": tags or ["未分类"],
        })

    if not bank:
        sys.exit("× 一道有效题目都没解析出来，检查下表头和内容")

    with io.open(out_path, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)

    single = sum(1 for q in bank if len(q["answer"]) == 1)
    tagset = {}
    for q in bank:
        for t in q["tags"]:
            tagset[t] = tagset.get(t, 0) + 1
    print("\n✓ 写出 %s" % out_path)
    print("  共 %d 题（单选 %d · 多选 %d） · %d 个考点"
          % (len(bank), single, len(bank) - single, len(tagset)))
    print("  考点分布: " + " · ".join("%s %d" % (k, v) for k, v in
                                       sorted(tagset.items(), key=lambda x: -x[1])[:10]))
    if warn:
        print("\n提醒 %d 条:" % len(warn))
        for w in warn[:15]:
            print("  · " + w)
        if len(warn) > 15:
            print("  · ...还有 %d 条" % (len(warn) - 15))
    if bad:
        print("\n跳过 %d 行:" % len(bad))
        for b in bad[:15]:
            print("  × " + b)
        if len(bad) > 15:
            print("  × ...还有 %d 行" % (len(bad) - 15))
    print("\n下一步: python build_web.py")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        sys.exit(__doc__)
    src = args[0]
    out = args[1] if len(args) > 1 else None
    if "-o" in sys.argv:
        out = sys.argv[sys.argv.index("-o") + 1]
    here = os.path.dirname(os.path.abspath(__file__))
    convert(src, out or os.path.join(here, "题库.json"))
