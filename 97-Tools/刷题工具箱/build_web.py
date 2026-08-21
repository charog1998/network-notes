# -*- coding: utf-8 -*-
"""题库.json + quiz.config.json → 单文件刷题 HTML

用法:
    python build_web.py                       # 用同目录的 题库.json + quiz.config.json
    python build_web.py 别的题库.json
    python build_web.py 题库.json -o 输出.html

生成的 HTML 是自包含的：双击就能用，不联网，进度存在浏览器 localStorage 里，
可以拷到手机上打开（导出/导入进度按钮用来在两台设备之间搬进度）。
"""
import json, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)

DEFAULT_CFG = {
    "title": "刷题工具",
    "subtitle": "单文件题库应用",
    "storageKey": "quiz",
    "out": "刷题工具.html",
    "weights": {},
}


def load_json(path, what):
    if not os.path.exists(path):
        sys.exit("× 找不到%s: %s" % (what, path))
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        sys.exit("× %s 不是合法的 JSON（第 %d 行）: %s" % (what, e.lineno, e.msg))


def check_bank(bank):
    """题库体检：结构不对就直接说清楚哪一题不对"""
    if not isinstance(bank, list) or not bank:
        sys.exit("× 题库应该是一个非空的 JSON 数组")
    ids = set()
    for i, q in enumerate(bank):
        where = "第 %d 题（id=%s）" % (i + 1, q.get("id", "?") if isinstance(q, dict) else "?")
        if not isinstance(q, dict):
            sys.exit("× %s 不是对象" % where)
        for k in ("id", "question", "options", "answer"):
            if not q.get(k):
                sys.exit("× %s 缺少字段 %s" % (where, k))
        if not isinstance(q["options"], dict) or len(q["options"]) < 2:
            sys.exit("× %s 的 options 需要是至少两项的对象，如 {\"A\":\"...\",\"B\":\"...\"}" % where)
        miss = [c for c in q["answer"] if c not in q["options"]]
        if miss:
            sys.exit("× %s 的答案 %s 里的 %s 没有对应选项" % (where, q["answer"], "".join(miss)))
        if q["id"] in ids:
            sys.exit("× id 重复: %s（id 必须唯一，进度是按 id 记的）" % q["id"])
        ids.add(q["id"])
        if not isinstance(q.get("tags"), list) or not q["tags"]:
            q["tags"] = ["未分类"]
        q.setdefault("analysis", "")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    bank_path = args[0] if args else P("题库.json")
    cfg_path = P("quiz.config.json")
    if "-c" in sys.argv:
        cfg_path = sys.argv[sys.argv.index("-c") + 1]

    cfg = dict(DEFAULT_CFG)
    if os.path.exists(cfg_path):
        cfg.update(load_json(cfg_path, "配置文件"))
    else:
        print("· 没有 quiz.config.json，用默认配置")

    if not re.fullmatch(r"[A-Za-z0-9_\-]+", str(cfg["storageKey"])):
        sys.exit("× storageKey 只能用英文字母/数字/下划线/减号（它同时是 localStorage 前缀和导出文件名前缀）")

    bank = load_json(bank_path, "题库")
    check_bank(bank)

    tmpl = io.open(P("web_template.html"), encoding="utf-8").read()

    # 考点顺序：配置里写了 weights 就按权重从高到低，否则按题量从多到少
    counts = {}
    for q in bank:
        for t in q["tags"]:
            counts[t] = counts.get(t, 0) + 1
    w = cfg.get("weights") or {}
    tags = sorted(counts, key=lambda t: (-w.get(t, 0), -counts[t], t)) if w \
        else sorted(counts, key=lambda t: (-counts[t], t))

    data = json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    rep = {
        "__BANK_JSON__": data,
        "__TAGS_JSON__": json.dumps(tags, ensure_ascii=False),
        "__TITLE__": cfg["title"],
        "__SUBTITLE__": cfg["subtitle"],
        "__STORE__": cfg["storageKey"],
        "__NQ__": str(len(bank)),
        "__NTAGS__": str(len(tags)),
    }
    for k, v in rep.items():
        if k not in tmpl:
            sys.exit("× 模板里少了占位符 " + k)
        tmpl = tmpl.replace(k, v)

    out = cfg["out"]
    if "-o" in sys.argv:
        out = sys.argv[sys.argv.index("-o") + 1]
    out = out if os.path.isabs(out) else P(out)
    io.open(out, "w", encoding="utf-8").write(tmpl)

    single = sum(1 for q in bank if len(q["answer"]) == 1)
    print("✓ %s" % out)
    print("  %d 题（单选 %d · 多选 %d） · %d 个考点 · %.0f KB · 双击即可打开"
          % (len(bank), single, len(bank) - single, len(tags), os.path.getsize(out) / 1024))
    print("  存储命名空间: %s（换题库记得换 storageKey，否则两套题库的进度会串）" % cfg["storageKey"])

    if "--open" in sys.argv and hasattr(os, "startfile"):
        os.startfile(out)


if __name__ == "__main__":
    main()
