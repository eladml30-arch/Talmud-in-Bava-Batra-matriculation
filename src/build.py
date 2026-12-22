# -*- coding: utf-8 -*-
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sugyot import SUGYOT, TERMS
from flows import FLOWS
from q1 import Q1
from q2 import Q2
from more import EXT, NEW, NEW_FLOWS, NEW_TERMS, Q_AI

# ---- merge chapter-1 completions (src/more.py) into the main lists
for s in SUGYOT:
    e = EXT.get(s["id"])
    if not e: continue
    if "title" in e: s["title"] = e["title"]
    d1, j1, d2, j2 = e["range"]
    s["ranges"].append((d1, j1, d2, j2))
    s["ann"].update(e["ann"])
    FLOWS[s["id"]] = FLOWS[s["id"]] + e["flow"]
for n in NEW:
    n = dict(n); after = n.pop("after")
    pos = next(i for i, s in enumerate(SUGYOT) if s["id"] == after)
    n["flow"] = []
    SUGYOT.insert(pos + 1, n)
FLOWS.update(NEW_FLOWS)
TERMS = list(TERMS) + NEW_TERMS
Q2 = Q2 + Q_AI

ROOT = os.path.normpath(os.path.join(HERE, ".."))
BASE = os.path.join(HERE, "data")
bb = json.load(open(os.path.join(BASE, "bb.json")))["text"]  # Sefaria, William Davidson Edition (CC BY-NC)
links = open(os.path.join(BASE, "links.txt")).read().split()
def url(fn):
    for l in links:
        if l.endswith("/" + fn): return l.replace("http://", "https://")
    raise SystemExit("no link " + fn)

def idx(daf):  # "2a" -> index
    n, a = int(daf[:-1]), daf[-1]
    return (n - 1) * 2 + (0 if a == "a" else 1)
def name(i): return str(i // 2 + 1) + "ab"[i % 2]
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

errors = []
out_s = []
for s in SUGYOT:
    segs = []
    for (d1, j1, d2, j2) in sorted(s["ranges"], key=lambda r: (idx(r[0]), r[1])):
        for i in range(idx(d1), idx(d2) + 1):
            arr = bb[i]
            a = j1 if i == idx(d1) else 0
            b = j2 if i == idx(d2) else len(arr) - 1
            for j in range(a, b + 1):
                segs.append([name(i) + ":" + str(j), clean(arr[j])])
    refs = {r for r, _ in segs}
    for r in s["ann"]:
        if r not in refs: errors.append(f"{s['id']} ann {r} not in range")
    ROLES = set("mqapdhskevc")
    fl = FLOWS.get(s["id"])
    if not fl: errors.append(s["id"] + " no flow")
    def chk(nodes):
        for n in nodes:
            if "branch" in n:
                if len(n["h"]) != len(n["branch"]): errors.append(s["id"] + " branch heads")
                for c in n["branch"]: chk(c)
            else:
                if n["r"] not in ROLES or not n["t"] or not n["q"]: errors.append(f"{s['id']} bad step {n}")
                if n["ref"] not in refs: errors.append(f"{s['id']} flow ref {n['ref']} not in range")
    chk(fl or [])
    d = dict(s); d["segs"] = segs; del d["ranges"]; d["flow"] = fl
    out_s.append(d)

SES = {
 "t18": dict(label="קיץ תשע\"ח", y=2018, code="6381", track="תלמוד", q="638178.pdf", a="17.6-d-006381-06-18.pdf", rule="פרק ראשון: 4 מתוך 5 שאלות; פרק שני: 3 מתוך 4 ושאלה 10 חובה. קטע שלא נלמד – לא כלול כאן."),
 "t19": dict(label="קיץ תשע\"ט", y=2019, code="6381", track="תלמוד", q="006381-06-19.pdf", a="d-006381-06-19.pdf", rule="פרק ראשון: 4 מתוך 5; פרק שני: 4 מתוך 5 (שאלה 10 – 3 מתוך 4 סעיפים)."),
 "t24": dict(label="קיץ תשפ\"ד", y=2024, code="6381", track="תלמוד", q="6381sh.pdf", a="ans6381.pdf", rule="7 מתוך 10 שאלות, 12 נקודות לשאלה. שלוש שעות."),
 "t25": dict(label="קיץ תשפ\"ה", y=2025, code="6381", track="תלמוד", q="6381que.pdf", a="6381an.pdf", rule="7 מתוך 10 שאלות, 12 נקודות לשאלה. שעתיים וחצי."),
 "o24w": dict(label="חורף תשפ\"ד", y=2024, code="5391", track="תושבע\"פ", q="5391win.pdf", a="5391tshuwin.pdf", rule="שאלה 1 חובה (2 מתוך 3 סעיפים) ועוד 6 שאלות."),
 "o24": dict(label="קיץ תשפ\"ד", y=2024, code="5391", track="תושבע\"פ", q="tor5391.pdf", a="tshu5391.pdf", rule="שאלה 1 חובה (2 מתוך 3 סעיפים) ועוד 6 מתוך 2–11."),
 "o25": dict(label="קיץ תשפ\"ה", y=2025, code="5391", track="תושבע\"פ", q="que5391.pdf", a="an5391.pdf", rule="6 מתוך 9 שאלות, 13 נקודות לשאלה."),
 "ai": dict(label="שאלת תרגול (AI)", y=0, code="", track="ai", q=None, a=None, rule="שאלות תרגול בסגנון בגרות, שנכתבו בעזרת AI לסוגיות שלא נשאלו במועדים."),
}
for k, v in SES.items():
    v["qurl"] = url(v["q"]) if v["q"] else ""; v["aurl"] = url(v["a"]) if v["a"] else ""; del v["q"]; del v["a"]

sids = {s["id"] for s in SUGYOT}
qs = []
for n, q in enumerate(Q1 + Q2, 1):
    if q["s"] not in sids: errors.append(f"q{n} bad sugya {q['s']}")
    for k in q["ses"]:
        if k not in SES: errors.append(f"q{n} bad ses {k}")
    for b in q["blocks"]:
        if b["t"] == "task" and (not b["ans"]["a"] or not b["ans"]["k"]): errors.append(f"q{n} empty ans")
    q = dict(q); q["id"] = n; qs.append(q)
for k in SES: SES[k]["ids"] = [q["id"] for q in qs if k in q["ses"]]
for t in TERMS:
    if t[3] and t[3] not in sids: errors.append("term sugya " + t[3])

# coverage: every segment of chapter 1 (2a:0 through the "hadran" line in 17a) must belong to some sugya
covered = {r for s in out_s for r, _ in s["segs"]}
missing = []
for i in range(idx("2a"), idx("17a") + 1):
    for j in range(len(bb[i])):
        r = name(i) + ":" + str(j)
        if r not in covered: missing.append(r)
        if i == idx("17a") and "הדרן" in re.sub(r"[\u0591-\u05C7]", "", bb[i][j]): break
if missing: errors.append("chapter 1 not covered: " + ", ".join(missing))
terms = [dict(w=w, k=k, d=d, s=s) for (w, k, d, s) in TERMS]
data = dict(sugyot=out_s, terms=terms, questions=qs, sessions=SES)
if errors:
    print("\n".join(errors)); sys.exit(1)
o = os.path.join(ROOT, "data.json")
json.dump(data, open(o, "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(out_s), "sugyot", sum(sum(len(c) for c in n["branch"]) if "branch" in n else 1 for s in out_s for n in s["flow"]), "flow steps", sum(len(s["segs"]) for s in out_s), "segs", len(qs), "questions",
      sum(1 for q in qs for b in q["blocks"] if b["t"] == "task"), "tasks", len(terms), "terms", os.path.getsize(o) // 1024, "KB")

# ---------------------------------------------------------------- PWA page
# src/app.html is the page as published on claude.ai (no doctype/head; the artifact host wraps it).
# For GitHub Pages we wrap it ourselves, load three.js locally, add the manifest, install button and service worker.
import hashlib
src = open(os.path.join(HERE, "app.html")).read()
CDN = 'sc.src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"'
assert src.count(CDN) == 1, "three.js loader line not found in app.html"
src = src.replace(CDN, 'sc.src="three.min.js"')
head_end = src.index("<style>")
headbits = src[:head_end].replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
body = src[head_end:]
style_end = body.index("</style>") + len("</style>")
style, rest = body[:style_end], body[style_end:]
STREAK = '<span class="streak" id="streak"></span>'
assert rest.count(STREAK) == 1
rest = rest.replace(STREAK, STREAK + '<button class="btn sm" id="inst" hidden>התקנה</button>')
rest = rest.replace("</script>", """
/* PWA */
{let dp=null;const ib=document.getElementById("inst");
 const standalone=matchMedia("(display-mode: standalone)").matches||navigator.standalone;
 const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
 addEventListener("beforeinstallprompt",e=>{e.preventDefault();dp=e;if(!standalone)ib.hidden=false});
 if(ios&&!standalone){ib.hidden=false}
 ib.onclick=async()=>{if(dp){dp.prompt();try{await dp.userChoice}catch(e){}dp=null;ib.hidden=true}
  else{const m=document.createElement("div");m.className="iosm";m.innerHTML='<div><b>התקנה באייפון</b><p>לחצו על כפתור השיתוף <span aria-hidden="true">⬆️</span> בדפדפן Safari, ואז על "הוסף למסך הבית".</p><button class="btn sm primary">הבנתי</button></div>';document.body.appendChild(m);m.querySelector("button").onclick=()=>m.remove()}};
 addEventListener("appinstalled",()=>{ib.hidden=true});
 if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}))}
</script>""", 1)
style = style.replace("</style>", """.iosm{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.5);display:grid;place-items:center;padding:16px}
.iosm>div{background:var(--paper);color:var(--ink);border-radius:14px;padding:18px;max-width:360px}
.iosm p{margin:.5em 0 1em}
</style>""")
page = f'''<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#141210">
<meta name="description" content="חזרה לבגרות בגמרא, מסכת בבא בתרא: סוגיות עם ביאור, מסע תלת־ממדי, שאלות בגרות עם המחוון הרשמי, מילון וסימולציית מועד.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="גמרא לבגרות">
{headbits.strip()}
<style>html{{padding-top:env(safe-area-inset-top,0px)}}body{{margin:0}}[hidden]{{display:none!important}}img{{max-width:100%}}</style>
{style}
</head><body>
{rest.strip()}
</body></html>
'''
open(os.path.join(ROOT, "index.html"), "w").write(page)
# bump the service-worker cache name from the content hash so installed copies pick up the update
hsh = hashlib.sha1((page + open(o).read()).encode()).hexdigest()[:10]
swp = os.path.join(ROOT, "sw.js"); sw = open(swp).read()
sw = re.sub(r'const CACHE = "[^"]*";', f'const CACHE = "gemara-{hsh}";', sw, count=1)
open(swp, "w").write(sw)
print("pwa ok  index.html", os.path.getsize(os.path.join(ROOT, "index.html")) // 1024, "KB  cache gemara-" + hsh)
