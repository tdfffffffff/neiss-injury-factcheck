"""Builds the 5-slide final deck BAC_Datathon_NEISS_Final.pptx from figures/ and outputs/metrics.json.
Each slide is split into two bands so every slide carries two pieces of evidence."""
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).parent
FIG = ROOT / "figures"
M = json.loads((ROOT / "outputs" / "metrics.json").read_text())

def rgb(h): return RGBColor.from_string(h.lstrip("#"))
RED, TEAL, AMBER, BLUE = "E63946", "2A9D8F", "D98324", "3A6EA5"
NAVY, SLATE, GREY, STEEL, BORDER, BG, WHITE = "14213D", "4A5568", "8A94A6", "A8B2C1", "E3E6EC", "F7F8FA", "FFFFFF"
FONT = "Calibri"
FOOTER = "BAC Datathon 2026 · NEISS US emergency-room injuries · all national figures are weighted estimates"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = 13.333, 7.5

def pct(v, d=0, sign=False): return f"{v * 100:+.{d}f}%" if sign else f"{v * 100:.{d}f}%"

def box(s, x, y, w, h, fill=WHITE, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    return sh

def text(s, x, y, w, h, runs, size=13, color=SLATE, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04); tf.margin_top = tf.margin_bottom = Inches(0.02)
    paras = [runs] if isinstance(runs, str) else runs
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        for t, o in ([(p, {})] if isinstance(p, str) else p):
            r = para.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = rgb(o.get("color", color)); f.italic = o.get("italic", False)
        if isinstance(p, list) and p and p[0][1].get("space"):
            para.space_before = Pt(p[0][1]["space"])
    return tb

def bullets(s, x, y, w, h, items, size=12.5, mcolor=RED, gap=4):
    paras = []
    for it in items:
        if isinstance(it, tuple):
            paras.append([("▪  ", {"color": mcolor, "space": gap}), (it[0], {"bold": True, "color": NAVY}), (it[1], {})])
        else:
            paras.append([("▪  ", {"color": mcolor, "space": gap}), (it, {})])
    return text(s, x, y, w, h, paras, size=size)

def image(s, name, x, y, w, h):
    p = FIG / f"{name}.png"
    iw, ih = Image.open(p).size
    sc = min(w / iw, h / ih); pw, ph = iw * sc, ih * sc
    s.shapes.add_picture(str(p), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))

def notes(s, t): s.notes_slide.notes_text_frame.text = t

def base(n, kicker, title):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, W, H, BG); box(s, 0, 0, 0.12, H, RED)
    text(s, 0.45, 0.22, 10, 0.3, kicker.upper(), size=11.5, color=RED, bold=True)
    text(s, 0.45, 0.48, 12.5, 0.6, title, size=24 if len(title) < 85 else 21, color=NAVY, bold=True)
    text(s, 0.45, 7.13, 10, 0.3, FOOTER, size=8.5, color=GREY)
    text(s, 12.3, 7.13, 0.6, 0.3, f"{n} / 5", size=8.5, color=GREY, align=PP_ALIGN.RIGHT)
    return s

BAND = [(1.2, 2.88), (4.18, 2.88)]   # (top, height) of the two halves

def band(s, i, tag, tag_color, head, fig, items, img_w=7.55, verdict=None):
    y, h = BAND[i]
    box(s, 0.45, y, 12.43, h, WHITE, BORDER)
    box(s, 0.45, y, 0.07, h, tag_color)
    image(s, fig, 0.6, y + 0.06, img_w, h - 0.12)
    x = 0.6 + img_w + 0.15; w = 12.88 - x - 0.15
    text(s, x, y + 0.1, w, 0.3, tag.upper(), size=10.5, color=tag_color, bold=True)
    if verdict:
        vb = box(s, x + w - 2.05, y + 0.08, 2.05, 0.32, verdict[1])
        text(s, x + w - 2.05, y + 0.08, 2.05, 0.32, verdict[0], size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x, y + 0.42, w, 0.6, head, size=14.5, color=NAVY, bold=True)
    bullets(s, x, y + 1.0, w, h - 1.05, items, size=11.5, mcolor=tag_color, gap=3)

# ---------------------------------------------------------------- numbers
su, eb, fc = M["ps_surge"], M["ps_ebike"], M["ps_forecast"]
lg, tg, mods = M["ps_logit"], M["ps_targets"], M["ps_models"]
f_eb, f_fa = fc["E-bikes (narrative)"], fc["Falls, adults 65+"]
code23, code24 = eb["code"]["2023"], eb["code"]["2024"]
txt23, txt24 = eb["text"]["2023"], eb["text"]["2024"]
or_e = lg["or"]["E-bike"]; pred = lg["pred"]
t_f65, t_eb = tg["Falls, adults 65+"], tg["E-bikes"]
ratio = t_f65["expected_severe_k"] / t_eb["expected_severe_k"]
mm = {m["model"]: m for m in mods}
best = M["ps_best_model"]
imp = M["impact"]; sc = {r["label"]: r for r in imp["scenarios"]}

# ================================================================ SLIDE 1: storyline + verdicts
s = base(1, "Fact-check and $10M recommendation", "A viral headline wants an e-bike ban. The data points the $10M somewhere else.")
y, h = BAND[0]
box(s, 0.45, y, 12.43, h, WHITE, BORDER); box(s, 0.45, y, 0.07, h, NAVY)
text(s, 0.7, y + 0.12, 6.0, 0.3, "THE BRIEF", size=10.5, color=NAVY, bold=True)
text(s, 0.7, y + 0.42, 5.9, 1.3, [[("“Product injuries surged 18% in 2024, and e-bikes are the deadly new threat. E-bike injuries nearly quadrupled in a year.”", {"italic": True, "color": NAVY, "size": 15})]])
bullets(s, 0.7, y + 1.55, 5.9, 1.3, [
    "We are the regulator's analysts: $10M for one national campaign in 2026.",
    "A city council wants to cite this headline to ban e-bikes.",
    "So before spending, we ask: is the threat real, and where will severe injuries actually be in 2026?"], size=11.5, mcolor=NAVY)
text(s, 6.95, y + 0.12, 5.8, 0.3, "HOW WE ANSWERED IT", size=10.5, color=NAVY, bold=True)
steps = [("1  Clean", "5 data traps: weights, baby ages,\ncode splits, blanks, Not recorded", STEEL),
         ("2  Fact-check", "each claim like-for-like,\nwith bootstrap 95% CIs", AMBER),
         ("3  Model", "time series, logistic regression,\n4-model severity classifier", BLUE),
         ("4  Allocate", "rank hazards by predicted\nsevere cases in 2026", TEAL)]
for i, (a, b, c) in enumerate(steps):
    xx = 6.95 + (i % 2) * 2.95; yy = y + 0.5 + (i // 2) * 1.15
    box(s, xx, yy, 2.8, 1.02, BG, BORDER); box(s, xx, yy, 2.8, 0.06, c)
    text(s, xx + 0.12, yy + 0.1, 2.6, 0.3, a, size=13, color=NAVY, bold=True)
    text(s, xx + 0.12, yy + 0.42, 2.6, 0.6, b, size=10.5)
y, h = BAND[1]
cards = [("“Surged 18%”", "TRUE BUT MISLEADING", AMBER,
          f"Weighted total did rise {pct(su['change'],1,True)}, but patient records rose only {pct(su['rows_change'],1,True)}. {pct(su['share_from_weights'])} of the jump is bigger weights; 2023 was a dip."),
         ("“Quadrupled in a year”", "FALSE", RED,
          f"Like-for-like growth is {pct(eb['growth_code'],0,True)} to {pct(eb['growth_text'],0,True)}. The 4x comes from CPSC splitting the e-bike code in 2024."),
         ("“The deadly new threat”", "NOT SUPPORTED", RED,
          f"0 e-bike deaths in the 2024 sample. Older adults' falls cause {ratio:.0f}x more predicted severe injuries.")]
for i, (claim, verdict, c, body) in enumerate(cards):
    xx = 0.45 + i * 4.18
    box(s, xx, y, 4.07, h - 0.62, WHITE, BORDER); box(s, xx, y, 4.07, 0.07, c)
    text(s, xx + 0.18, y + 0.15, 3.8, 0.4, claim, size=15, color=NAVY, bold=True)
    box(s, xx + 0.18, y + 0.6, 2.3, 0.32, c)
    text(s, xx + 0.18, y + 0.6, 2.3, 0.32, verdict, size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, xx + 0.18, y + 1.02, 3.75, 1.2, body, size=12)
box(s, 0.45, y + h - 0.5, 12.43, 0.5, NAVY)
text(s, 0.65, y + h - 0.5, 12.1, 0.5, [[("Our answer:  ", {"bold": True, "color": "F4A3AA"}),
     ("don't ban e-bikes on this evidence. Spend the $10M on preventing falls at home among adults 65+.", {"color": WHITE, "bold": True})]],
     size=15, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "30 seconds. Read the headline. We are the regulator's analysts with 10 million dollars and a council that wants a ban. "
         "Our approach: clean the five data traps, fact-check each claim like-for-like, build models, then allocate. "
         "Verdicts: the 18 percent is true but misleading, quadrupled is false, deadly is not supported. Our answer: no ban, put the money into falls among older adults.")

# ================================================================ SLIDE 2: claims 1 and 2
s = base(2, "Fact-check · claims 1 and 2", "Both headline numbers are artefacts of how the data was collected")
band(s, 0, "Claim 1 · “surged 18%”", AMBER,
     f"Real, but most of it is a weighting change, not more patients",
     "ps1_surge",
     [f"National estimate {su['est23_M']:.2f}M to {su['est24_M']:.2f}M = {pct(su['change'],1,True)} (95% CI {pct(su['ci'][0],1,True)} to {pct(su['ci'][1],1,True)}).",
      f"Records at sampled ERs: only {pct(su['rows_change'],1,True)}. Weight per record: {pct(su['wpr_change'],1,True)}, so {pct(su['share_from_weights'])} of the rise.",
      f"Hospital-type weights shifted sharply in 2024 (sample redesign). At 2023 weights, growth is {pct(su['like_for_like'],1,True)}.",
      f"2023 was a dip ({pct(su['dip23_vs14'],0,True)} vs 2014). Against 2014, 2024 is only {pct(su['vs2014'],1,True)}."],
     verdict=("TRUE BUT MISLEADING", AMBER))
band(s, 1, "Claim 2 · “quadrupled in a year”", RED,
     "A product-code split, not a 4x surge",
     "ps2_ebike",
     [f"2023 had one code (mopeds or power-assisted cycles, {code23['est_k']:.0f}k). In 2024 CPSC split it in two ({code24['est_k']:.0f}k combined).",
      f"Same codes: {pct(eb['growth_code'],0,True)} (CI {pct(eb['ci_code'][0],0,True)} to {pct(eb['ci_code'][1],0,True)}). E-bike named in the nurse's note: {pct(eb['growth_text'],0,True)} (CI {pct(eb['ci_text'][0],0,True)} to {pct(eb['ci_text'][1],0,True)}).",
      "Searching only the new 2024 code finds nothing in 2023, which is how a 4x gets made.",
      f"E-bikes are rising fast (about {eb['x_2014_2024_code']:.0f}x since 2014 on codes incl. mopeds): monitor, don't panic."],
     verdict=("FALSE", RED))
notes(s, "60 seconds. Claim one: the weighted total did rise 18 percent, but the number of patient records only rose 7. Sixty percent of the rise is each record carrying more weight after the 2024 sample change, and 2023 was a dip. "
         "Claim two: CPSC split the e-bike code in 2024. Compared like for like, growth is 23 percent on codes or 62 percent on nurse notes, with confidence intervals nowhere near 300.")

# ================================================================ SLIDE 3: claim 3 + time-series model
s = base(3, "Claim 3 and Models 1 to 2", "E-bikes are not the deadly threat, and the models show why")
band(s, 0, "Model 2 · logistic regression", RED,
     "Age, not the e-bike, drives how badly people are hurt",
     "ps5_oddsratio",
     [f"0 e-bike deaths in the 2024 sample; median patient age about {txt24['median_age']:.0f}.",
      f"Same age, sex and year: e-bike odds of hospitalisation are {or_e['OR']:.2f}x a pedal bike's (CI {or_e['lo']:.2f} to {or_e['hi']:.2f}): modestly higher, similar to e-scooters.",
      f"Predicted severe risk: e-bike crash at 25 to 44 = {pct(pred['E-bike']['25-44'])}; a fall on the floor at 75 to 84 = {pct(pred['Fall: floors/stairs']['75-84'])}.",
      f"Logistic regression chosen for clear odds ratios with CIs (n = {lg['n']:,})."],
     img_w=7.2, verdict=("NOT SUPPORTED", RED))
band(s, 1, "Model 1 · time series · the 2026 campaign year", BLUE,
     f"Forecast: e-bikes {f_eb['f2026_k']:.0f}k visits in 2026 vs {f_fa['f2026_k'] / 1000:.1f}M older-adult falls",
     "ps3_forecast",
     [f"Tried ARIMA: impossible on 4 snapshot years; SARIMA's 2026 range ({M['ps_forecast']['sarima_ebike_2026_ci_k'][0]:.0f}k to {M['ps_forecast']['sarima_ebike_2026_ci_k'][1]:,.0f}k) was useless.",
      "Final: Poisson regression on monthly counts, trend + seasonality, bootstrap CIs.",
      f"E-bikes {pct(f_eb['growth'],0,True)} a year (CI {pct(f_eb['growth_ci'][0],0,True)} to {pct(f_eb['growth_ci'][1],0,True)}): far below +300%.",
      f"Even at that pace, 2026 e-bikes ({f_eb['f2026_k']:.0f}k) stay about {f_fa['f2026_k'] / f_eb['f2026_k']:.0f}x below older-adult falls. Both inherit the 2024 weight change, so levels are upper bounds; the ranking is robust."],
     img_w=7.55)
notes(s, "60 seconds. Is it deadly? No deaths in the sample. A logistic regression controlling for age and sex shows e-bike injuries are only modestly more severe than pedal-bike ones. The big driver is age: a 30-year-old e-biker has about 15 percent risk of admission, an 80-year-old who falls at home about 43. "
         "To be proactive we forecast 2026. Annual ARIMA was impossible and SARIMA too uncertain, so we used a Poisson count model with seasonality. E-bikes grow about 60 percent a year, nowhere near 300, and remain a small fraction of older adults' falls.")

# ================================================================ SLIDE 4: severity classifier + targets
s = base(4, "Model 3 · where severe injuries will be", f"Older adults' falls carry {ratio:.0f}x the predicted severe burden of e-bikes")
y, h = BAND[0]
box(s, 0.45, y, 12.43, h, WHITE, BORDER); box(s, 0.45, y, 0.07, h, TEAL)
text(s, 0.65, y + 0.1, 7.5, 0.3, "ITERATIVE MODEL SELECTION · OUT-OF-TIME TEST ON UNSEEN 2024 VISITS", size=10.5, color=TEAL, bold=True)
rows = [["Iteration", "Model", "Params", "ROC-AUC", "PR-AUC", "Top-10% capture"]]
for i, name in enumerate(["Logistic regression", "Random forest", "Neural network (MLP 64-32)", "LightGBM"]):
    r = mm[name]
    rows.append([str(i + 1), name + ("  (final)" if name == best else ""), f"{r['params']:,}", f"{r['ROC_AUC']:.3f}", f"{r['PR_AUC']:.3f}", pct(r["top10_capture"])])
shp = s.shapes.add_table(len(rows), 6, Inches(0.65), Inches(y + 0.45), Inches(7.6), Inches(0.4 * len(rows)))
t = shp.table
for j, cw in enumerate([0.85, 2.65, 1.0, 0.95, 0.95, 1.2]): t.columns[j].width = Inches(cw)
for i, rr in enumerate(rows):
    for j, v in enumerate(rr):
        c = t.cell(i, j); c.text = ""
        fin = i > 0 and rows[i][1].endswith("(final)")
        c.fill.solid(); c.fill.fore_color.rgb = rgb(NAVY if i == 0 else ("E3F4F2" if fin else (WHITE if i % 2 else "F1F3F6")))
        p = c.text_frame.paragraphs[0]; run = p.add_run(); run.text = v
        run.font.name = FONT; run.font.size = Pt(11); run.font.bold = i == 0 or fin
        run.font.color.rgb = rgb(WHITE if i == 0 else NAVY)
        c.margin_left = c.margin_right = Inches(0.05)
text(s, 0.65, y + 2.5, 7.6, 0.35, "Features known at arrival only: age, sex, product, location, mechanism from the nurse's note, month, hospital type. Trained on 2005, 2014, 2023.", size=10, color=GREY)
lr_, bm = mm["Logistic regression"], mm[best]
bullets(s, 8.45, y + 0.4, 4.3, 2.4, [
    ("Why iterate: ", "start simple, add flexibility, and keep it only if it beats the baseline on unseen data."),
    ("Result: ", f"{best} wins on PR-AUC ({bm['PR_AUC']:.3f} vs {lr_['PR_AUC']:.3f} baseline; no-skill = {M['prevalence_2024']:.3f})."),
    ("Use: ", f"its top 10% of risk holds {pct(bm['top10_capture'])} of severe cases; we score every hazard × age group to see where 2026's severe injuries are."),
], size=11.5, mcolor=TEAL)
band(s, 1, "Model 3 output · predicted severe ER cases (2024)", TEAL,
     f"Falls among 65+: {t_f65['expected_severe_k']:,.0f}k predicted severe cases vs {t_eb['expected_severe_k']:.0f}k for e-bikes",
     "ps4_targets",
     [f"Observed 2024 values (ticks) confirm the ranking: {t_f65['observed_severe_k']:,.0f}k vs {t_eb['observed_severe_k']:.0f}k.",
      f"Falls by adults 65+ are about half of all severe ER cases, growing {pct(f_fa['growth'],0,True)} a year in the 2023 to 2024 data.",
      "E-bikes sit next to e-scooters at the bottom of the list."],
     img_w=7.55)
notes(s, "60 seconds. To decide where the money goes we predicted which injuries end in hospital. We iterated: logistic regression baseline, random forest, a neural network, and LightGBM, all tested on 2024 data they never saw. "
         "LightGBM was best. Scoring every candidate target, falls among adults 65 and over carry about 60 times the predicted severe burden of e-bikes, and the observed 2024 numbers confirm it.")

# ================================================================ SLIDE 5: recommendation + limitations
s = base(5, "Recommendation and limitations", "Put the $10M into fall prevention for adults 65+; keep e-bikes on watch, not on trial")
y, h = BAND[0]
box(s, 0.45, y, 12.43, h, WHITE, BORDER); box(s, 0.45, y, 0.07, h, TEAL)
text(s, 0.65, y + 0.1, 6, 0.3, "WHERE THE $10M GOES", size=10.5, color=TEAL, bold=True)
recs = [("Hazard", "Falls at home: floors, stairs, beds, chairs, bathrooms"),
        ("Population", "Adults 65+, especially 75+, plus the adult children and caregivers around them"),
        ("Message", "“Clear the floor, grip the rail, get up slowly; see a doctor after a dizzy spell.”"),
        ("Channels", "Pharmacies, primary care, Medicare mailings, senior centres; TV and social media for caregivers"),
        ("Payoff", f"Programmes cut falls 19 to 23% (Cochrane): ~{sc['Home modification (19%)']['severe_avoided_k']:.0f}k to {sc['Exercise programme (23%)']['severe_avoided_k']:.0f}k severe cases/yr at full reach"),
        ("KPI", "Fall ER visits and admissions per 1,000 adults 65+ in 2026 vs our forecast")]
for i, (k, v) in enumerate(recs):
    yy = y + 0.42 + i * 0.4
    text(s, 0.65, yy, 1.3, 0.38, k, size=12, color=NAVY, bold=True)
    text(s, 1.95, yy, 6.3, 0.4, v, size=11.5)
box(s, 8.45, y + 0.15, 4.3, h - 0.3, BG, BORDER); box(s, 8.45, y + 0.15, 0.06, h - 0.3, AMBER)
text(s, 8.65, y + 0.25, 4.0, 0.3, "TO THE CITY COUNCIL", size=10.5, color=AMBER, bold=True)
bullets(s, 8.65, y + 0.55, 4.0, 2.2, [
    ("No ban on this evidence: ", "growth is real but not 4x, no deaths in sample, only modestly more severe than bikes."),
    ("Instead: ", "helmet and speed messages at point of sale, and collect ridership data to measure real risk."),
    ("Revisit ", "if 2025 data or ridership-adjusted rates show a sharp rise."),
], size=11.5, mcolor=AMBER)
y, h = BAND[1]
box(s, 0.45, y, 12.43, h, WHITE, BORDER); box(s, 0.45, y, 0.07, h, NAVY)
text(s, 0.65, y + 0.1, 8, 0.3, "WHAT THIS DATA CANNOT TELL US, AND THE DATA THAT WOULD CHANGE OUR ANSWER", size=10.5, color=NAVY, bold=True)
lims = [["What we can't conclude", "Why", "Extra data that would change it"],
        ["Risk per rider", "We see injury counts, not exposure; e-bike use may be growing faster than injuries", "E-bike sales, ridership and trip data"],
        ["Deaths", "ER data misses riders killed at the scene", "FARS traffic deaths, death certificates"],
        ["True 2024 growth", "Sample and weights changed in 2024", "CPSC design docs, hospital IDs and strata"],
        ["Precise uncertainty", "1-in-5 sample without strata: our CIs are lower bounds", "Full NEISS file with strata"],
        ["Long-run trend", "Only 2 consecutive years; codes split and renamed", "2019 to 2025 files and a code crosswalk"]]
shp = s.shapes.add_table(len(lims), 3, Inches(0.65), Inches(y + 0.42), Inches(12.05), Inches(0.38 * len(lims)))
t = shp.table
for j, cw in enumerate([2.35, 5.6, 4.1]): t.columns[j].width = Inches(cw)
for i, rr in enumerate(lims):
    for j, v in enumerate(rr):
        c = t.cell(i, j); c.text = ""
        c.fill.solid(); c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (WHITE if i % 2 else "F1F3F6"))
        p = c.text_frame.paragraphs[0]; run = p.add_run(); run.text = v
        run.font.name = FONT; run.font.size = Pt(11); run.font.bold = i == 0 or j == 0
        run.font.color.rgb = rgb(WHITE if i == 0 else (NAVY if j == 0 else SLATE))
        c.margin_left = c.margin_right = Inches(0.05); c.margin_top = c.margin_bottom = Inches(0.02)
notes(s, "60 seconds. The 10 million should go to fall prevention at home for adults 65 and over and their caregivers, with a simple message: clear the floor, grip the rail, get up slowly, and see a doctor after a dizzy spell. "
         "To the council: the evidence does not justify a ban; use point-of-sale safety messages and collect ridership data. "
         "Limits: no exposure data, ER data misses deaths at the scene, the 2024 sample changed, our intervals are lower bounds, and we only have two consecutive years. Each has a named data source that would change our answer.")

out = ROOT / "BAC_Datathon_NEISS_Final.pptx"
prs.save(out)
print("saved", out, len(prs.slides), "slides")
