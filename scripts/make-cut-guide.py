# Builds cut-guide.html: how to cut each delivered length of CLS (and the dowel)
# into the workbench's pieces, with a label for every piece.
# Run after changing projects/workbench.json:  python3 scripts/make-cut-guide.py
import json, os, html

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(os.path.join(ROOT, "projects", "workbench.json")))
STEP = {s["number"]: s["title"] for s in d["steps"]}
LEG = next(r for r in d["cutList"] if r["id"] == "C07")["length"]
LEG_CUT = LEG + 15          # cut legs 15 mm long; trim to final length in step 4
XR = next(r for r in d["cutList"] if r["id"] == "C10")["length"]
KERF, TRIM = 3, 10          # saw cut, and squaring cut at the start of each length

# Build-guide stage for each app step
STAGE = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 2, 8: 3, 9: 3, 10: 4, 11: 5, 12: 5, 13: 5,
         14: 6, 15: 6, 16: 7, 17: 7, 18: 8, 19: 9}

def piece(length, name, step, note=""):
    return {"len": length, "name": name, "step": step, "note": note}

leg = lambda: piece(LEG_CUT, "Leg", 4, f"Cut {LEG_CUT}, trim to {LEG} in step 4")
block = lambda: piece(120, "Foot-block piece", 3)
BOARDS = [
    ("A1", 3000, "Straightest 3.0 m", [piece(2400, "Bottom long rail – front", 1), piece(450, "Vice-jaw piece", 9, "Glued up in step 9, fitted in step 10")]),
    ("A2", 3000, "Second straightest 3.0 m", [piece(2400, "Bottom long rail – back", 1), piece(450, "Vice-jaw piece", 9, "Glued up in step 9, fitted in step 10")]),
    ("A3", 3000, "3.0 m", [piece(2400, "Top long rail – back", 6)] + [block() for _ in range(4)]),
    ("A4", 3000, "3.0 m", [leg(), leg(), leg()]),
    ("B1", 2400, "A straight 2.4 m", [leg(), leg()]),
    ("B2", 2400, "A straight 2.4 m", [leg(), leg()]),
    ("B3", 2400, "2.4 m", [leg(), block(), block(), piece(300, "Featherboard", 15), piece(300, "Featherboard", 15)]),
    ("B4", 2400, "A straight 2.4 m", [piece(1520, "Front top rail", 6), block(), block(), piece(150, "Drilling-guide block", 11), piece(150, "Drilling-guide block", 11)]),
    ("B5", 2400, "2.4 m", [piece(XR, "Bottom cross rail", 1), piece(XR, "Bottom cross rail", 1)]),
    ("B6", 2400, "2.4 m", [piece(XR, "Bottom cross rail", 1), piece(XR, "Bottom cross rail", 1)]),
    ("B7", 2400, "2.4 m", [piece(XR, "Top cross rail", 6), piece(XR, "Top cross rail", 6)]),
    ("B8", 2400, "2.4 m", [piece(XR, "Top cross rail", 6), piece(XR, "Top cross rail", 6)]),
    ("B9", 2400, "2.4 m", [piece(XR, "Router trimmer", 6), piece(XR, "Router trimmer", 6)]),
    ("B10", 2400, "2.4 m", [piece(XR, "Saw-shelf cleat", 16), piece(XR, "Saw-shelf cleat", 16)]),
    ("D1", 1000, "20 mm hardwood dowel, 1 m", [piece(100, "Bench dog", 11) for _ in range(6)]),
]

# Check every length fits, and work out the offcut
for bid, stock, _, ps in BOARDS:
    used = TRIM + sum(p["len"] for p in ps) + KERF * len(ps)
    assert used <= stock, (bid, used, stock)
    for i, p in enumerate(ps):
        p["code"] = f"{bid}-{chr(97 + i)}"

e = html.escape
def step_txt(p):
    return f"Step {p['step']} · {STEP[p['step']]}"

def bar(stock, ps):
    segs, pos = [], TRIM
    segs.append(f'<i class="w" style="width:{TRIM/stock*100:.2f}%"></i>')
    for p in ps:
        segs.append(f'<b style="width:{p["len"]/stock*100:.2f}%" title="{e(p["code"])}"><span>{e(p["code"][-1])}</span></b>')
        segs.append(f'<i class="k" style="width:{KERF/stock*100:.2f}%"></i>')
        pos += p["len"] + KERF
    segs.append(f'<i class="o" style="width:{(stock-pos)/stock*100:.2f}%"></i>')
    return "".join(segs), stock - pos

cards, labels, total = [], [], 0
for bid, stock, pick, ps in BOARDS:
    b, off = bar(stock, ps)
    rows, mark = [], 0
    for p in ps:
        total += 1
        rows.append(f'''<li><label><input type="checkbox" id="c-{e(p["code"])}"><span class="code">{e(p["code"])}</span>
<span class="what"><strong>{p["len"]:,} mm</strong> {e(p["name"])}<small>{e(step_txt(p))}{(" – " + e(p["note"])) if p["note"] else ""}</small></span></label></li>''')
        labels.append(f'''<div class="lab"><span class="lc">{e(p["code"])}</span><strong>{e(p["name"])}</strong><span>{p["len"]:,} × 89 × 38 mm</span><span>{e(step_txt(p))}</span><span class="stg">Build guide stage {STAGE[p["step"]]}</span></div>'''
                      if bid != "D1" else
                      f'''<div class="lab"><span class="lc">{e(p["code"])}</span><strong>{e(p["name"])}</strong><span>100 mm × Ø20 mm</span><span>{e(step_txt(p))}</span><span class="stg">Build guide stage {STAGE[p["step"]]}</span></div>''')
    stock_txt = "1 m dowel" if bid == "D1" else f"{stock/1000:.1f} m CLS"
    cards.append(f'''<article class="board" id="{bid}">
<header><h3>{bid}</h3><p>{e(stock_txt)} · <em>{e(pick)}</em></p></header>
<div class="bar" role="img" aria-label="Cutting layout for {bid}">{b}</div>
<ol>{"".join(rows)}</ol>
<p class="off">Offcut about {off:,} mm – keep it for packers and test cuts.</p>
</article>''')

page = f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workbench timber cut guide</title>
<meta name="claude:search" content="A workshop cut guide for a workbench build: each delivered length of CLS timber and the dowel has a cutting diagram, the pieces to cut from it in order, and a checkbox per piece. A sheet of printable labels names every piece, its size and the build step it is used in. Also called a cutting list, cut sheet or board layout.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#171512);--ink:light-dark(#1c1a17,#efe9df);--muted:light-dark(#6b645a,#a89f92);--line:light-dark(#e4ddd1,#38332c);--band:#23201c;--wood:#e2c08d;--wood2:#c99c5c;--hi:#f5c400;--panel:light-dark(#f6f2ea,#211e1a)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html,body{{margin:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:"Barlow Condensed",Inter,sans-serif;line-height:1.05;margin:0}}
.band{{padding-block:clamp(24px,4vw,56px);padding-inline:max(5vw,16px)}}
.top{{background:var(--band);color:#f4efe6}}
.top h1{{font-size:clamp(34px,6vw,52px)}}
.top p{{max-width:68ch;color:#d9d1c4;margin:.6em 0 0}}
.facts{{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:20px}}
.facts div{{font-family:"Barlow Condensed",sans-serif;font-size:30px;line-height:1}}
.facts small{{display:block;font:13px Inter,sans-serif;color:#bdb3a4;margin-top:4px}}
.prog{{margin-top:22px;height:12px;background:#3a352e;border-radius:6px;overflow:hidden}}
.prog i{{display:block;height:100%;width:0;background:var(--hi);transition:width .3s}}
#progtxt{{font-size:14px;color:#d9d1c4;margin-top:6px}}
nav{{display:flex;gap:8px;overflow-x:auto;padding:12px max(5vw,16px);border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:2}}
nav a{{flex:none;color:var(--ink);text-decoration:none;padding:8px 12px;border:1px solid var(--line);border-radius:8px;font-weight:600;font-size:14px;min-height:40px;display:flex;align-items:center}}
nav a:hover,nav a:focus-visible{{border-color:var(--wood2)}}
h2{{font-size:clamp(28px,4vw,40px);margin-bottom:14px}}
.rules{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px 28px;margin:0;padding:0;list-style:none}}
.rules li{{border-top:3px solid var(--wood);padding-top:10px}}
.rules strong{{display:block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr));gap:20px}}
.board{{background:var(--panel);border-radius:14px;padding:16px 18px;break-inside:avoid}}
.board header{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}}
.board h3{{font-size:40px}}
.board header p{{margin:0;color:var(--muted)}}
.bar{{display:flex;height:34px;margin:12px 0 6px;border-radius:4px;overflow:hidden;background:var(--line)}}
.bar b{{background:linear-gradient(180deg,var(--wood),var(--wood2));display:flex;align-items:center;justify-content:center;color:#2b2116;font:700 15px "Barlow Condensed",sans-serif;border-inline:1px solid #8a6a3c}}
.bar i.w{{background:#b8a58a}}.bar i.k{{background:#1c1a17}}.bar i.o{{background:repeating-linear-gradient(45deg,transparent 0 6px,rgba(0,0,0,.12) 6px 8px)}}
ol{{list-style:none;margin:8px 0 0;padding:0}}
ol li{{border-top:1px solid var(--line)}}
ol label{{display:flex;gap:12px;align-items:flex-start;padding:10px 0;cursor:pointer;min-height:44px}}
input[type=checkbox]{{width:22px;height:22px;flex:none;margin-top:2px;accent-color:#b07a2e}}
.code{{font:700 20px "Barlow Condensed",sans-serif;background:var(--hi);color:#1c1a17;border-radius:4px;padding:0 6px;flex:none}}
.what small{{display:block;color:var(--muted);font-size:13px}}
li:has(input:checked) .what{{opacity:.5;text-decoration:line-through}}
.off{{color:var(--muted);font-size:14px;margin:8px 0 0}}
.sheets{{background:var(--panel)}}
.sheets ul{{margin:0;padding-left:20px;max-width:80ch}}
.labs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:8px}}
.lab{{border:2px dashed var(--wood2);border-radius:8px;padding:10px 12px;display:flex;flex-direction:column;gap:1px;font-size:14px;break-inside:avoid}}
.lab .lc{{font:700 28px "Barlow Condensed",sans-serif;line-height:1}}
.lab strong{{font-size:15px}}
.lab .stg{{color:var(--muted);font-size:13px}}
@media print{{nav,.prog,#progtxt,input{{display:none}}.top{{background:none;color:#000}}.top p,.facts small{{color:#333}}.board{{background:none;border:1px solid #999}}body{{background:#fff;color:#000}}.labs{{grid-template-columns:repeat(3,1fr)}}#labels{{break-before:page}}}}
@media (prefers-reduced-motion:reduce){{.prog i{{transition:none}}}}
</style>
</head>
<body>
<section class="band top">
<h1>Workbench timber cut guide</h1>
<p>Cut every delivered length into its pieces, write the code and step on each piece as you go, and stack them by step. Tick each piece once it's cut and labelled.</p>
<div class="facts">
<div>4<small>3.0 m CLS lengths (A1–A4)</small></div>
<div>10<small>2.4 m CLS lengths (B1–B10), plus any spares left whole</small></div>
<div>1<small>1 m dowel (D1)</small></div>
<div>{total}<small>pieces to cut and label</small></div>
</div>
<div class="prog"><i id="bar"></i></div><div id="progtxt">0 of {total} pieces cut</div>
</section>
<nav aria-label="Sections"><a href="#before">Before you cut</a><a href="#A1">3.0 m lengths</a><a href="#B1">2.4 m lengths</a><a href="#D1">Dowel</a><a href="#sheets">Sheets</a><a href="#labels">Labels</a></nav>
<section class="band" id="before">
<h2>Before you cut</h2>
<ul class="rules">
<li><strong>Pick lengths for the long pieces</strong>Sight along every length. Use the straightest 3.0 m lengths for A1 and A2 (bottom long rails) and the straightest 2.4 m lengths for B1, B2 and B4 (legs and front top rail). Twisted or bowed ones become cross rails or the spare.</li>
<li><strong>Square first, then measure</strong>Take about {TRIM} mm off one end of each length to square it, then measure every piece from a freshly squared end. Each saw cut takes about {KERF} mm, already allowed for.</li>
<li><strong>Legs are cut 15 mm long</strong>Cut them at {LEG_CUT} mm and trim all eight together to {LEG} mm in step 4, once you've mocked up the 1150 mm height. If the height is settled, cut them at {LEG} mm now.</li>
<li><strong>Check the cross-rail length</strong>{XR} mm is 1000 mm minus two 38 mm rails. Measure the thickness of two of your lengths first: if they're not 38 mm, cut cross rails and cleats to 1000 minus both thicknesses.</li>
<li><strong>Label on the face that will be hidden</strong>Write the code and step in pencil on an inside face or end, so the marks don't show. Use the labels at the bottom if you'd rather print and tape them on.</li>
<li><strong>Store by step</strong>Bundle and tape the pieces for each step together. Small pieces (foot blocks, featherboards, guide blocks, bench dogs) go in one labelled box.</li>
</ul>
</section>
<section class="band"><h2>3.0 m lengths</h2><div class="grid">{"".join(cards[:4])}</div></section>
<section class="band"><h2>2.4 m lengths</h2><div class="grid">{"".join(cards[4:14])}</div>
<p class="off">If you bought more than ten 2.4 m lengths, leave the rest whole as spares for a split or twisted piece.</p></section>
<section class="band"><h2>Dowel</h2><div class="grid">{cards[14]}</div></section>
<section class="band sheets" id="sheets">
<h2>Sheets: leave them whole for now</h2>
<ul>
<li>MDF: if the merchant has already cut both sheets to 2400 × 1018 mm, they're final. Store them flat on battens. Their saw and router openings are cut in step 8.</li>
<li>OSB: keep both sheets whole until the frame is built. The back panel's height is your leg length, and the shelves are notched round the legs where they actually end up. Cut them in steps 2 and 5.</li>
<li>Store sheets flat on at least three level battens. Leaning them against a wall makes them bow.</li>
</ul>
</section>
<section class="band" id="labels">
<h2>Labels</h2>
<p class="off" style="margin:-6px 0 14px">One per piece: print this section (it starts on a new page), cut along the dashed lines and tape each label on, or copy the code and step onto the wood in pencil.</p>
<div class="labs">{"".join(labels)}</div>
</section>
<script>
{{
const boxes = [...document.querySelectorAll('input[type=checkbox]')];
const KEY = 'workbench-cut-guide';
let saved = {{}};
try {{ saved = JSON.parse(localStorage.getItem(KEY) || '{{}}'); }} catch (e) {{ saved = {{}}; }}
const show = () => {{
  const n = boxes.filter((b) => b.checked).length;
  document.getElementById('bar').style.width = (n / boxes.length * 100) + '%';
  document.getElementById('progtxt').textContent = n + ' of ' + boxes.length + ' pieces cut';
}};
boxes.forEach((b) => {{
  if (saved[b.id]) b.checked = true;
  b.addEventListener('change', () => {{
    saved[b.id] = b.checked;
    try {{ localStorage.setItem(KEY, JSON.stringify(saved)); }} catch (e) {{ /* not available */ }}
    show();
  }});
}});
show();
}}
</script>
<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={{}},t={{}},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{{t[e.target.id]=1;h?.snapshot(()=>({{_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}}))}},true);h?.ready(async d=>{{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{{bubbles:true}}))}})}})</script>
</body>
</html>
'''
out = os.path.join(ROOT, "cut-guide.html")
open(out, "w").write(page)
print("Wrote cut-guide.html:", total, "pieces")
for bid, stock, _, ps in BOARDS:
    used = TRIM + sum(p["len"] for p in ps) + KERF * len(ps)
    print(f"  {bid:4} {stock:5}  used {used:5}  offcut {stock-used}")
