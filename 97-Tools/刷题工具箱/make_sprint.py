# -*- coding: utf-8 -*-
"""做题进度 + 题库 → 冲刺单 HTML（错题优先的复习页）

用法:
    python make_sprint.py                          # 自动用最新的 *_progress_*.json
    python make_sprint.py 我的进度.json
    python make_sprint.py 我的进度.json -b 题库.json -o 冲刺单.html

进度 JSON 是刷题 HTML 首页「导出进度」下载下来的那个文件。
生成的页面：默认只看错题，按考点权重（配置里的 weights）从高到低排，
点任意一行看完整题目+解析，弹窗里能连续翻，手机上是竖排自适应。
"""
import json, io, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)


def load_json(path, what):
    if not os.path.exists(path):
        sys.exit("× 找不到%s: %s" % (what, path))
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def newest_progress():
    cands = [f for f in os.listdir(HERE)
             if re.search(r"progress.*\.json$", f, re.I)]
    if not cands:
        sys.exit("× 目录里没有进度文件。先在刷题页点「导出进度」，把下载的 "
                 "*_progress_*.json 放到这个文件夹再跑一次。")
    return sorted(cands)[-1]


def brief(a):
    a = a.split("\n原解析：")[0].replace("\n", " ")
    a = re.sub(r"^答案\s*[A-H]+[。\.、:：]?\s*", "", a)
    return a[:120]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    prog_path = args[0] if args else P(newest_progress())
    bank_path = P("题库.json")
    if "-b" in sys.argv:
        bank_path = sys.argv[sys.argv.index("-b") + 1]

    cfg = {"title": "刷题工具", "weights": {}, "passScore": None, "examNote": ""}
    if os.path.exists(P("quiz.config.json")):
        cfg.update(load_json(P("quiz.config.json"), "配置文件"))

    bank = load_json(bank_path, "题库")
    prog = load_json(prog_path, "进度文件")
    for k in ("wrong", "done", "stats"):
        if k not in prog:
            sys.exit("× 进度文件里缺 %s 字段，确认是刷题页导出的那个 JSON" % k)

    wrong, done, stats = set(prog["wrong"]), set(prog["done"]), prog["stats"]
    W = cfg.get("weights") or {}
    counts = {}
    for q in bank:
        for t in (q.get("tags") or ["未分类"]):
            counts[t] = counts.get(t, 0) + 1
    weight_of = lambda t: W.get(t, 0)

    items = []
    for q in bank:
        tags = q.get("tags") or ["未分类"]
        prim = max(tags, key=lambda t: (weight_of(t), counts.get(t, 0)))
        a = (q.get("analysis") or "").strip()
        ans = q.get("answer", "")
        items.append({
            "id": q["id"], "q": q["question"], "o": q["options"], "a": ans,
            "x": a, "b": brief(a), "t": tags, "p": prim,
            "m": 1 if len(ans) > 1 else 0,
            "w": 1 if q["id"] in wrong else 0,
            "u": 0 if q["id"] in done else 1,
            "e": 1 if ("【勘误】" in a or "存疑" in a) else 0,
        })
    items.sort(key=lambda i: (-weight_of(i["p"]), -counts.get(i["p"], 0), i["p"],
                              -i["w"], -i["u"], -i["e"], -i["m"], str(i["id"])))

    n_wrong = sum(i["w"] for i in items)
    n_undone = sum(i["u"] for i in items)
    n_err = sum(i["e"] for i in items)
    n_mw = sum(1 for i in items if i["w"] and i["m"])
    total = len(bank)
    answered = stats.get("answered", total - n_undone)
    correct = stats.get("correct", 0)
    acc = correct * 100.0 / max(1, answered)

    seen, order = set(), []
    for i in items:
        if i["p"] not in seen:
            seen.add(i["p"]); order.append(i["p"])
    tag_meta = [{"n": t, "w": weight_of(t),
                 "c": sum(1 for i in items if i["p"] == t),
                 "x": sum(1 for i in items if i["p"] == t and i["w"])} for t in order]

    chips = ['<span class="chip red on" data-f="w">✗ 错题<b>%d</b></span>' % n_wrong]
    if n_mw:
        chips.append('<span class="chip" data-f="m">多选错题<b>%d</b></span>' % n_mw)
    if n_err:
        chips.append('<span class="chip" data-f="e">⚠ 勘误<b>%d</b></span>' % n_err)
    if n_undone:
        chips.append('<span class="chip" data-f="u">○ 未做<b>%d</b></span>' % n_undone)
    chips.append('<span class="chip" data-f="a">全部<b>%d</b></span>' % total)

    goal = ""
    if cfg.get("passScore"):
        gap = max(0, float(cfg["passScore"]) - acc)
        goal = ("目标 <b>%s 分</b>，当前正确率 <b>%.1f%%</b>，还差 %.1f 个点。"
                % (cfg["passScore"], acc, gap)) if gap else \
               ("目标 <b>%s 分</b>，当前正确率 <b>%.1f%%</b>，已经够了，保持手感。"
                % (cfg["passScore"], acc))

    html = TEMPLATE
    rep = {
        "__DATA__": json.dumps({"items": items, "tags": tag_meta},
                               ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
        "__TITLE__": cfg["title"], "__CHIPS__": "".join(chips),
        "__ANSW__": str(answered), "__TOTAL__": str(total), "__CORR__": str(correct),
        "__ACC__": "%.1f" % acc, "__NW__": str(n_wrong), "__NMW__": str(n_mw),
        "__NU__": str(n_undone), "__NE__": str(n_err), "__NOW__": time.strftime("%Y-%m-%d %H:%M"),
        "__PROG__": os.path.basename(prog_path), "__GOAL__": goal,
        "__NOTE__": cfg.get("examNote", ""),
        "__PCORR__": "%.2f" % (correct * 100.0 / total),
        "__PWRONG__": "%.2f" % (n_wrong * 100.0 / total),
        "__PUN__": "%.2f" % (n_undone * 100.0 / total),
    }
    for k, v in rep.items():
        html = html.replace(k, v)

    out = P("冲刺单.html")
    if "-o" in sys.argv:
        o = sys.argv[sys.argv.index("-o") + 1]
        out = o if os.path.isabs(o) else P(o)
    io.open(out, "w", encoding="utf-8").write(html)
    print("✓ %s" % out)
    print("  已做 %d/%d · 正确率 %.1f%% · 错题 %d（多选 %d） · 未做 %d"
          % (answered, total, acc, n_wrong, n_mw, n_undone))


TEMPLATE = u'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>冲刺单 · __TITLE__</title>
<style>
:root{--paper:#ECEDE8;--ink:#2E3138;--red:#C8493F;--green:#4A7C4F;--line:#D6D7CE;--ink2:#6A6E72;--gold:#B07D2B}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:#D8D9D1;color:var(--ink);
  font-family:"宋体","SimSun",serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{max-width:860px;margin:24px auto;background:var(--paper);padding:30px 36px 44px;
  box-shadow:0 2px 14px rgba(46,49,56,.18)}
header{border-bottom:2px solid var(--ink);padding-bottom:12px}
h1{margin:0;font-size:23px;letter-spacing:.06em}
h1 .sub{font-size:12.5px;color:var(--ink2);letter-spacing:.25em;margin-left:10px;font-weight:normal}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:11px}
.meta span{font-size:12px;border:1px solid var(--line);padding:3px 9px;background:#F4F5EF}
.meta .r{color:var(--red);border-color:var(--red)}
.meta .g{color:var(--green);border-color:var(--green)}
.bar{height:9px;background:#DEDFD7;border:1px solid var(--line);margin-top:11px;display:flex}
.bar i{display:block;height:100%}
.bar .ok{background:var(--green)}.bar .no{background:var(--red);opacity:.75}
.bar .un{background:#C9CAC2}
.barnote{font-size:11px;color:var(--ink2);margin-top:4px;font-family:"楷体","KaiTi",serif}
.tips{margin:13px 0 2px;font-family:"楷体","KaiTi",serif;font-size:13px;color:var(--ink2);
  border-left:3px solid var(--red);padding-left:10px;line-height:1.85}
.tips b{color:var(--red)}
.tools{position:sticky;top:0;z-index:20;background:var(--paper);padding:9px 0 8px;
  border-bottom:1px solid var(--line);margin-top:6px;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.chip{font-size:12.5px;border:1px solid var(--line);background:#F4F5EF;padding:4px 11px;
  cursor:pointer;user-select:none;border-radius:2px;line-height:1.4}
.chip.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.chip.red.on{background:var(--red);border-color:var(--red)}
.chip b{font-weight:normal;opacity:.65;margin-left:3px;font-size:11px}
.spacer{flex:1}
#hits{font-size:11.5px;color:var(--ink2);font-family:"楷体","KaiTi",serif}
section{margin-top:20px}
.tag{display:flex;align-items:baseline;gap:9px;border-bottom:1px dashed var(--line);
  padding-bottom:5px;margin-bottom:6px;flex-wrap:wrap}
.tag .name{font-size:17px;font-weight:bold;letter-spacing:.05em}
.tag .wt{font-size:11px;color:var(--red);border:1px solid var(--red);padding:0 6px;border-radius:8px}
.tag .cnt{font-size:11px;color:var(--ink2)}
.row{display:flex;gap:9px;align-items:baseline;padding:6px 6px;font-size:13.5px;
  border-bottom:1px dotted #E0E1D9;line-height:1.55;break-inside:avoid;cursor:pointer}
.row:hover{background:#F2F3EC}
.row.wrong{background:#F7EAE7;box-shadow:inset 3px 0 0 var(--red)}
.row.undone{background:#F3F1E6;box-shadow:inset 3px 0 0 var(--gold)}
.ans{flex:0 0 42px;text-align:center;font-weight:bold;border:1.5px solid var(--ink);
  padding:1px 0;border-radius:3px;font-size:12.5px;background:#F7F8F2}
.ans.multi{border-color:var(--red);color:var(--red);background:#F9EEE9}
.q{flex:0 0 41%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.b{flex:1;font-family:"楷体","KaiTi",serif;color:var(--ink2);font-size:12.5px;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row.err .b{color:var(--red)}
.flags{flex:0 0 auto;font-size:10.5px}
.f{display:inline-block;padding:0 4px;margin-right:3px;border-radius:2px;border:1px solid}
.f.w{color:#fff;background:var(--red);border-color:var(--red)}
.f.u{color:#fff;background:var(--gold);border-color:var(--gold)}
.f.e{color:var(--red);border-color:var(--red);background:#F9EEE9}
footer{margin-top:24px;font-size:11.5px;color:var(--ink2);text-align:right;
  font-family:"楷体","KaiTi",serif;line-height:1.9}
.empty{font-family:"楷体","KaiTi",serif;color:var(--ink2);font-size:13px;padding:20px 4px}
.modal{position:fixed;inset:0;background:rgba(30,32,36,.5);display:flex;
  align-items:flex-start;justify-content:center;padding:30px 14px;z-index:99}
.modal[hidden]{display:none}
.m-card{background:var(--paper);max-width:660px;width:100%;padding:20px 24px 16px;
  box-shadow:0 6px 30px rgba(0,0,0,.35);max-height:88vh;overflow:auto}
.m-head{display:flex;align-items:center;gap:8px;font-size:11.5px;color:var(--ink2);
  border-bottom:1px solid var(--line);padding-bottom:8px;flex-wrap:wrap}
.m-ans{color:var(--red);border:1px solid var(--red);padding:0 7px;border-radius:8px;font-weight:bold;font-size:12.5px}
#m-close{margin-left:auto;border:none;background:none;font-size:20px;color:var(--ink2);cursor:pointer;padding:0 4px}
.m-q{font-size:15.5px;line-height:1.7;margin:12px 0}
.m-opt{display:flex;gap:8px;align-items:baseline;padding:6px 8px;margin:4px 0;
  border:1px solid var(--line);border-radius:3px;font-size:13.5px;line-height:1.55}
.m-opt.ok{border-color:var(--green);background:#EEF3EA;color:#2F5D38}
.m-let{flex:0 0 18px;text-align:center;background:var(--ink);color:var(--paper);
  border-radius:2px;font-size:12px;font-weight:bold}
.m-opt.ok .m-let{background:var(--green);color:#fff}
.m-a{font-family:"楷体","KaiTi",serif;font-size:13.5px;color:var(--ink2);white-space:pre-wrap;
  line-height:1.85;border-top:1px dashed var(--line);margin-top:10px;padding-top:10px}
.m-a.warn{color:var(--red)}
.m-nav{display:flex;gap:8px;border-top:1px solid var(--line);margin-top:12px;padding-top:10px;align-items:center}
.m-nav button{font-family:inherit;font-size:13px;border:1px solid var(--line);background:#F4F5EF;
  color:var(--ink);padding:6px 14px;cursor:pointer;border-radius:2px}
.m-nav button:disabled{opacity:.4}
.m-nav .pos{margin-left:auto;font-size:11.5px;color:var(--ink2)}
@media (max-width:640px){
  body{background:var(--paper)}
  .sheet{margin:0;padding:14px 13px 30px;box-shadow:none;max-width:none}
  h1{font-size:19px}h1 .sub{display:block;margin:4px 0 0;letter-spacing:.15em}
  .row{flex-wrap:wrap;gap:6px;padding:9px 4px}
  .ans{flex:0 0 40px;order:1}.flags{order:2}
  .q{flex:1 1 100%;order:3;white-space:normal;font-size:14px;line-height:1.5}
  .b{flex:1 1 100%;order:4;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;
     -webkit-box-orient:vertical;font-size:12.5px}
  .modal{padding:0}.m-card{max-height:100vh;height:100%;padding:16px 15px 20px}
  .tools{padding:8px 0;gap:5px}.chip{font-size:12px;padding:4px 9px}
}
@media print{body{background:#fff}
  .sheet{margin:0;box-shadow:none;max-width:none;padding:12px 16px}
  .tools{display:none}.row{break-inside:avoid}.modal{display:none!important}}
</style></head><body><div class="sheet">
<header>
  <h1>冲刺单<span class="sub">__TITLE__</span></h1>
  <div class="meta">
    <span>已做 __ANSW__/__TOTAL__</span><span class="g">答对 __CORR__</span>
    <span class="g">正确率 __ACC__%</span><span class="r">错题 __NW__</span>
    <span class="r">其中多选 __NMW__</span><span>未做 __NU__</span><span>生成 __NOW__</span>
  </div>
  <div class="bar"><i class="ok" style="width:__PCORR__%"></i><i class="no" style="width:__PWRONG__%"></i><i class="un" style="width:__PUN__%"></i></div>
  <div class="barnote">绿=答对 __CORR__ · 红=答错 __NW__ · 灰=未做 __NU__（共 __TOTAL__ 题）</div>
  <div class="tips">__NOTE__ __GOAL__
    红条是你做错的，按考点权重从高到低排——从上往下刷。多选是最容易整题丢分的，先啃
    <b>多选错题 __NMW__ 道</b>。点任意一行看完整题目+解析，弹窗里可用「上一条/下一条」连续刷。</div>
</header>
<div class="tools">__CHIPS__<span class="spacer"></span><span id="hits"></span></div>
<div id="list"></div>
<footer>✗ = 做错过 · ○ = 从未做过 · ⚠ = 解析里标了勘误/存疑<br>数据: __PROG__ + 题库.json</footer>
</div>
<div class="modal" id="modal" hidden><div class="m-card">
  <div class="m-head"><span class="m-ans" id="m-ans"></span><span id="m-tag"></span>
    <span id="m-flag"></span><button id="m-close">✕</button></div>
  <div class="m-q" id="m-q"></div><div id="m-opts"></div>
  <div class="m-a" id="m-a"></div>
  <div class="m-nav"><button id="m-prev">← 上一条</button><button id="m-next">下一条 →</button>
    <span class="pos" id="m-pos"></span></div>
</div></div>
<script>
const D = __DATA__;
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let filter = 'w', view = [];
function match(i){
  if (filter === 'a') return true;
  if (filter === 'm') return i.w && i.m;
  return i[filter] === 1;
}
function render(){
  view = D.items.filter(match);
  const byTag = {};
  view.forEach(i => (byTag[i.p] = byTag[i.p] || []).push(i));
  let h = '';
  D.tags.forEach(t => {
    const arr = byTag[t.n]; if (!arr || !arr.length) return;
    h += '<section><div class="tag"><span class="name">' + esc(t.n) + '</span>' +
         (t.w ? '<span class="wt">' + t.w + '%</span>' : '') +
         '<span class="cnt">' + arr.length + ' 条' + (t.x ? ' · 错 ' + t.x : '') + '</span></div>';
    arr.forEach(i => {
      const cls = 'row' + (i.w ? ' wrong' : i.u ? ' undone' : '') + (i.e ? ' err' : '');
      let f = '';
      if (i.w) f += '<span class="f w">✗错</span>';
      if (i.u) f += '<span class="f u">○新</span>';
      if (i.e) f += '<span class="f e">⚠</span>';
      h += '<div class="' + cls + '" data-id="' + esc(i.id) + '" title="' + esc(i.q) + '">' +
           '<span class="ans' + (i.m ? ' multi' : '') + '">' + esc(i.a) + '</span>' +
           '<span class="flags">' + f + '</span>' +
           '<span class="q">' + esc(i.q) + '</span>' +
           '<span class="b">' + esc(i.b) + '</span></div>';
    });
    h += '</section>';
  });
  document.getElementById('list').innerHTML = h || '<div class="empty">该筛选下没有题目。</div>';
  document.getElementById('hits').textContent = '共 ' + view.length + ' 条';
}
document.querySelectorAll('.chip').forEach(c => c.onclick = () => {
  document.querySelectorAll('.chip').forEach(x => x.classList.remove('on'));
  c.classList.add('on'); filter = c.dataset.f; render(); scrollTo(0, 0);
});
let cur = -1;
function open(idx){
  cur = idx; const i = view[idx]; if (!i) return;
  document.getElementById('m-ans').textContent = i.a;
  document.getElementById('m-tag').textContent = i.t.join(' / ') + ' · ' + (i.m ? '多选' : '单选');
  document.getElementById('m-flag').innerHTML =
    (i.w ? '<span class="f w">✗ 你做错过</span>' : '') +
    (i.u ? '<span class="f u">○ 未做过</span>' : '') +
    (i.e ? '<span class="f e">⚠ 解析有勘误</span>' : '');
  document.getElementById('m-q').textContent = i.q;
  document.getElementById('m-opts').innerHTML = Object.keys(i.o).map(k =>
    '<div class="m-opt' + (i.a.indexOf(k) >= 0 ? ' ok' : '') + '"><span class="m-let">' + k +
    '</span><span>' + esc(i.o[k]) + '</span></div>').join('');
  const a = document.getElementById('m-a');
  a.textContent = i.x || '（这道题没写解析）'; a.className = 'm-a' + (i.e ? ' warn' : '');
  document.getElementById('m-pos').textContent = (idx + 1) + ' / ' + view.length;
  document.getElementById('m-prev').disabled = idx <= 0;
  document.getElementById('m-next').disabled = idx >= view.length - 1;
  document.getElementById('modal').hidden = false;
  document.querySelector('.m-card').scrollTop = 0;
}
document.getElementById('list').onclick = e => {
  const r = e.target.closest('.row'); if (!r) return;
  open(view.findIndex(i => String(i.id) === r.dataset.id));
};
const close = () => { document.getElementById('modal').hidden = true; };
document.getElementById('m-close').onclick = close;
document.getElementById('modal').onclick = e => { if (e.target.id === 'modal') close(); };
document.getElementById('m-prev').onclick = () => open(cur - 1);
document.getElementById('m-next').onclick = () => open(cur + 1);
document.onkeydown = e => {
  if (document.getElementById('modal').hidden) return;
  if (e.key === 'Escape') close();
  if (e.key === 'ArrowLeft' && cur > 0) open(cur - 1);
  if (e.key === 'ArrowRight' && cur < view.length - 1) open(cur + 1);
};
render();
</script></body></html>'''

if __name__ == "__main__":
    main()
