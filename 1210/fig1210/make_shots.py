"""Render the actual prompt and the prompt-building code as screenshot images for the slides."""
import html, sys
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
from playwright.sync_api import sync_playwright

exp = sys.argv[1]  # path to exp13 folder
out = sys.argv[2]
sys.path.insert(0, exp)
import run  # noqa

# ---------- 1. the prompt one agent actually receives (round 2, agent R1, n = 10)
inbox = [(1, {"proposal": "A", "reason": "The North gate is the closest point to me."}),
         (2, {"proposal": "C", "reason": "The South dock is where the next delivery truck will arrive."}),
         (3, {"proposal": "B", "reason": "The Central plaza has a charging station."})]
p = run.round_prompt(0, 10, 2, run.FACTS["B"][0], ["Round 0: I proposed B.", "Round 1: I proposed B."], inbox, 7)
p = p.replace("(The Central plaza has a charging station.)\n", "(The Central plaza has a charging station.)\n  ... (R5 to R10)\n")
esc = html.escape(p)
start = esc.index("PROTOCOL:")
end = esc.index("keep sending it.") + len("keep sending it.")
esc = esc[:start] + '<span class="hl">' + esc[start:end] + "</span>" + esc[end:]
sys_txt = html.escape(run.SYSTEM)
prompt_html = f"""<html><head><style>
body {{ margin:0; background:#fff; font-family: 'DejaVu Sans Mono', monospace; }}
.win {{ width: 1150px; border:1px solid #bbb; border-radius:8px; overflow:hidden; }}
.bar {{ background:#e9e9ee; padding:6px 12px; font: 15px sans-serif; color:#333; }}
.sys {{ background:#f4f4f8; padding:8px 14px; font-size:15px; color:#555; border-bottom:1px solid #ddd; white-space:pre-wrap; }}
pre {{ margin:0; padding:12px 14px; font-size:16px; line-height:1.4; white-space:pre-wrap; }}
.hl {{ background:#fff1a8; }}
</style></head><body><div class="win">
<div class="bar">Prompt sent to robot R1 in round 2 (10 robots)</div>
<div class="sys">System: {sys_txt}</div>
<pre>{esc}</pre></div></body></html>"""

# ---------- 2. the code that builds the prompt
src = open(f"{exp}/run.py").read().splitlines()
a = next(i for i, l in enumerate(src) if l.startswith("def round_prompt"))
b = next(i for i in range(a + 1, len(src)) if src[i].startswith("def ")) - 1
code = "\n".join(l for l in src[a:b] if "tb = " not in l and "TIE-BREAK" not in l and "switch your proposal" not in l
                 and "If several options" not in l and 'f"{tb}"' not in l).rstrip()
fmt = HtmlFormatter(style="friendly", noclasses=True)
code_html = f"""<html><head><style>
body {{ margin:0; background:#fff; }}
.win {{ width: 1250px; border:1px solid #bbb; border-radius:8px; overflow:hidden; }}
.bar {{ background:#e9e9ee; padding:6px 12px; font: 15px sans-serif; color:#333; }}
.code pre {{ margin:0; padding:12px 14px; font-size:15px; line-height:1.35; font-family: 'DejaVu Sans Mono', monospace; white-space:pre-wrap; }}
</style></head><body><div class="win">
<div class="bar">run.py: round_prompt() (no tie-break condition)</div>
<div class="code">{highlight(code, PythonLexer(), fmt)}</div></div></body></html>"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(device_scale_factor=2)
    for name, doc in [("prompt_round.png", prompt_html), ("code_round_prompt.png", code_html)]:
        pg.set_content(doc)
        pg.locator(".win").screenshot(path=f"{out}/{name}")
    br.close()
print("ok")
