"""Build the 90-minute MBA lecture deck: Inventory Planning & Control Models."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import *  # noqa: F401,F403

D = Deck()
CR = {
    "stockout": "Photo: Maksym Kozlenko, CC BY-SA 4.0, via Wikimedia Commons",
    "warehouse": "Photo: Shixart1985, CC BY 2.0, via Wikimedia Commons",
    "dc": "Photo: Wikideas1, CC0, via Wikimedia Commons",
    "port": "Photo: Cullen328, CC BY-SA 4.0, via Wikimedia Commons",
}


def divider(num, title, question, timing, key, photo=None, photo_credit=None, notes=""):
    s = D.new(notes, key=key, bg=NAVY)
    if photo:
        picture_fill(s, asset(photo), 7.6, 0, 5.733, 7.5)
        ov = box(s, 7.6, 0, 5.733, 7.5, fill=NAVY)
        # semi-transparent overlay
        from lxml import etree as _et
        sf = ov.fill._xPr.find(qn("a:solidFill"))
        clr = sf.find(qn("a:srgbClr"))
        a = _et.SubElement(clr, qn("a:alpha")); a.set("val", "35000")
        if photo_credit:
            credit(s, 7.75, 7.12, 5.4, photo_credit, color="CBD5E1", align="r")
    text(s, 0.8, 1.55, 3, 1.2, f"{num:02d}", size=88, color=TEAL_M, bold=True)
    text(s, 0.8, 3.05, 6.6, 1.4, title, size=40, color=WHITE, bold=True, line=0.95)
    box(s, 0.8, 4.55, 1.1, 0.06, fill=AMBER)
    text(s, 0.8, 4.8, 6.4, 1.3, question, size=19, color="CBD5E1", italic=True)
    text(s, 0.8, 6.5, 6, 0.4, timing, size=13, color=TEAL_M, bold=True)
    a = text(s, 0.8, 7.0, 2, 0.3, "◂ Agenda", size=10, color=TEAL_M, bold=True)
    D.link(a, "agenda")
    return s


# =====================================================================
# 1 TITLE
# =====================================================================
s = D.new("""
TIMING: 0:00–0:01 (1 min). Slides on screen as students arrive.

PURPOSE: Set the frame. Inventory is not a back-office topic. It is a capital-allocation decision that sets customer experience and how exposed the firm is to disruption.

SAY: "For the next 90 minutes we treat inventory as an executive decision with three currencies: cost, service, and risk. You will leave with a toolkit (classification, EOQ, reorder points, safety stock, pooling) and, more importantly, with judgement about when each tool misleads."

LOGISTICS: Ask students to have a calculator or phone ready, and to sit in teams of 4–5 for the mini-case later in the session.

NAVIGATION: The agenda slide has clickable section links. Every content slide has a "◂ Agenda" link in its footer to return there.
""", key="title", bg=NAVY)
picture_fill(s, asset("warehouse.jpg"), 8.2, 0, 5.133, 7.5)
credit(s, 8.3, 7.15, 4.9, CR["warehouse"], color="E2E8F0", align="r")
text(s, 0.8, 0.9, 7, 0.4, "MBA OPERATIONS MANAGEMENT  ·  90-MINUTE SESSION", size=13, color=TEAL_M, bold=True)
text(s, 0.8, 1.75, 7.1, 2.6, "Inventory Planning & Control Models", size=50, color=WHITE, bold=True, line=0.92)
box(s, 0.8, 4.2, 1.3, 0.07, fill=AMBER)
text(s, 0.8, 4.45, 7.1, 0.9, "Balancing cost, service, and risk", size=26, color="E2E8F0")
text(s, 0.8, 5.55, 7.1, 1.0, ["Classification  ·  Lot sizing  ·  Reorder points  ·  Safety stock",
                              "Service levels  ·  Multi-echelon risk pooling  ·  Policy design"],
     size=15, color="CBD5E1", spacing=3)

# =====================================================================
# 2 OPENING DILEMMA (POLL)
# =====================================================================
s = D.new("""
TIMING: 0:01–0:05 (4 min). Poll 1 min, two or three voices 2 min, bridge 1 min.

SET-UP: Read the scenario aloud. Stress three facts. There is a single buying decision, no in-season reorders, and the forecast is uncertain (±3,000 is one standard deviation).

POLL: Show of hands, or any polling tool. Ask for a vote first, then ask one person from each camp to justify their choice in a single sentence.

WHAT TO LISTEN FOR:
• Camp A (7,000) talks about cash, markdown risk, and "being disciplined".
• Camp B (10,000) treats the forecast as the answer. Probe this: "Is the forecast the right quantity, or just the most likely demand?"
• Camp C (13,000) talks about lost margin and customer loyalty.

DO NOT REVEAL THE ANSWER YET. The economics are revisited on the slide "The CEO wants 99.9%..." (Part 4), once service levels and the cost of stockouts have been covered. Teaser: "By the end of Part 4 you will be able to compute the answer in about 30 seconds."

ANSWER (for the instructor): Underage cost Cu = price − cost = $150 − $60 = $90 of lost margin per unit short. Overage cost Co = cost − salvage = $60 − $40 = $20 per unit left over. Critical ratio = 90/110 = 0.818, so z ≈ 0.91 and Q* ≈ 10,000 + 0.91 × 3,000 ≈ 12,700 units. Option C is closest. The asymmetry between a $90 loss and a $20 loss justifies buying above forecast.

MISCONCEPTION: "Buying the forecast is neutral." It is only optimal when the cost of being short equals the cost of being long.

PHOTO: Empty shelves at a supermarket during the March 2020 panic-buying surge. Use it to make stockouts visceral, not as a data point.
""", key="opening")
picture_fill(s, asset("stockout.jpg"), 0, 0, 4.9, 7.5)
credit(s, 0.1, 7.15, 4.7, CR["stockout"], color="F1F5F9")
text(s, 5.35, 0.38, 5, 0.3, "OPENING DILEMMA", size=12, color=TEAL, bold=True)
badge_activity(s, "AUDIENCE POLL  ·  4 MIN")
text(s, 5.35, 0.7, 7.4, 1.3, "Would you rather hold more inventory, or risk a stockout?", size=30, color=NAVY,
     bold=True, line=0.95)
box(s, 5.35, 2.05, 7.38, 2.05, fill=BG, line=LINE)
text(s, 5.55, 2.13, 7.0, 0.35, "**Northline Outdoor** (illustrative retailer)", size=15, color=NAVY)
text(s, 5.55, 2.48, 7.0, 0.7, "Must commit to its winter order for a best-selling heated jacket 16 weeks before the season. "
     "The factory cannot reorder in season.", size=14, color=INK)
facts = [("10,000", "forecast units\n(σ ≈ 3,000)"), ("$60", "unit cost"), ("$150", "selling price"), ("$40", "clearance price\nafter season")]
for i, (v, l) in enumerate(facts):
    x = 5.55 + i * 1.78
    text(s, x, 3.15, 1.7, 0.45, v, size=22, color=TEAL, bold=True)
    text(s, x, 3.55, 1.7, 0.55, l, size=11.5, color=SLATE, line=0.9)
text(s, 5.35, 4.25, 7.4, 0.4, "How many jackets should Northline buy?", size=17, color=NAVY, bold=True)
opts = [("A", "7,000", "Protect cash and avoid markdowns", RED),
        ("B", "10,000", "Buy the forecast", SLATE),
        ("C", "13,000", "Protect the season's sales", TEAL)]
for i, (k, q, why, col) in enumerate(opts):
    x = 5.35 + i * 2.5
    box(s, x, 4.75, 2.38, 1.35, fill=WHITE, line=col, lw=1.5)
    t = box(s, x + 0.15, 4.9, 0.48, 0.48, fill=col, shape=MSO_SHAPE.OVAL)
    shape_text(t, k, size=16, color=WHITE, bold=True, margin=0)
    text(s, x + 0.75, 4.87, 1.6, 0.5, q, size=22, color=NAVY, bold=True)
    text(s, x + 0.15, 5.47, 2.1, 0.6, why, size=13, color=INK)
text(s, 5.35, 6.3, 7.4, 0.6, "Vote, then defend your choice in one sentence. What would change your mind?",
     size=14, color=SLATE, italic=True)

# =====================================================================
# 3 LEARNING OBJECTIVES
# =====================================================================
s = D.new("""
TIMING: 0:05–0:06 (1.5 min).

SAY: "Notice the verbs: explain, select, calculate and critique, distinguish, recommend. The formulas are the easy part. The skill being assessed is choosing the right model for an item and knowing where it breaks."

LINK TO ASSESSMENT: Objective 7 is the integrative one. The mini-case near the end of the session tests it directly.
""")
header(s, "Learning objectives", "By the end of this session you should be able to…")
objs = [("Explain", "the functions of inventory and the cost trade-offs they create"),
        ("Select & interpret", "ABC, VED, and FSN classifications, and know where each misleads"),
        ("Calculate & critique", "EOQ, and compare it with other lot-sizing approaches"),
        ("Calculate", "reorder points and safety stock under demand and lead-time uncertainty"),
        ("Distinguish", "cycle-service level from fill rate, and explain the cost of higher service"),
        ("Explain", "multi-echelon inventory and when risk pooling creates value"),
        ("Recommend", "a policy that fits an item's economics, uncertainty, and strategic importance")]
for i, (v, d) in enumerate(objs):
    col, row = (0, i) if i < 4 else (1, i - 4)
    x = 0.6 + col * 6.2; y = 1.65 + row * 1.08
    if i == 6:
        box(s, x, y, 5.95, 0.95, fill=TEAL_L)
    else:
        box(s, x, y, 5.95, 0.95, fill=BG)
    c = box(s, x + 0.15, y + 0.2, 0.55, 0.55, fill=TEAL if i < 6 else NAVY, shape=MSO_SHAPE.OVAL)
    shape_text(c, str(i + 1), size=17, color=WHITE, bold=True, margin=0)
    text(s, x + 0.88, y + 0.1, 4.95, 0.8, [f"**{v}** {d}"], size=15.5, color=INK, anchor="m")
text(s, 6.8, 5.05, 5.95, 0.9, "Objective 7 is integrative. The mini-case tests it directly.", size=14, color=SLATE,
     italic=True, anchor="m")
footer(s, D, "Opening")

# =====================================================================
# 4 AGENDA
# =====================================================================
s = D.new("""
TIMING: 0:06–0:07 (1 min).

SAY: "Five questions structure the session: why hold inventory, what deserves control, how much to order, when to reorder and how much buffer, and where to hold it. Then we apply everything in a mini-case."

TIME PLAN (minutes, cumulative):
• Opening: 0:00–0:07
• Part 1, Why hold inventory: 0:07–0:16
• Part 2, What deserves control: 0:16–0:26 (discussion at about 0:23)
• Part 3, How much to order: 0:26–0:43 (think-pair-share at about 0:31)
• Part 4, When to reorder and how much buffer: 0:43–0:57 (discussion at about 0:54)
• Part 5, Where to hold it: 0:57–1:03
• Part 6, Apply and manage: 1:03–1:28 (mini-case 1:03–1:17)
• Buffer for transitions and questions: 2 min

IF RUNNING LATE, compress in this order:
(1) Show the price-break reveal slide without working through it.
(2) Skip the checkpoint slide.
(3) Cut the case debrief to two SKUs (H-100 and CB-500 generate the richest debate).
(4) Assign the closing discussion questions as a written reflection.

NAVIGATION: Each block on this slide is a clickable link to its section.
""", key="agenda")
header(s, "Roadmap", "Five managerial questions, one integrated decision")
parts = [("Opening", "The stockout dilemma", "0:00–0:07", "opening"),
         ("01", "Why hold inventory?", "0:07–0:16", "p1"),
         ("02", "What deserves control?", "0:16–0:26", "p2"),
         ("03", "How much to order?", "0:26–0:43", "p3"),
         ("04", "When to reorder, and how much buffer?", "0:43–0:57", "p4"),
         ("05", "Where should it sit?", "0:57–1:03", "p5"),
         ("06", "Apply and manage", "1:03–1:28", "p6")]
w = 1.66; gap = 0.085
for i, (n, t, tm, k) in enumerate(parts):
    x = 0.6 + i * (w + gap)
    b = box(s, x, 1.7, w, 2.6, fill=NAVY if i else SLATE)
    D.link(b, k)
    text(s, x + 0.15, 1.85, w - 0.3, 0.6, n, size=30 if i else 20, color=TEAL_M if i else WHITE, bold=True)
    text(s, x + 0.15, 2.55, w - 0.3, 1.2, t, size=15.5, color=WHITE, bold=True, line=0.95)
    text(s, x + 0.15, 3.8, w - 0.3, 0.35, tm, size=12, color="CBD5E1")
text(s, 0.6, 4.55, 6, 0.35, "AUDIENCE MOMENTS", size=12, color=AMBER, bold=True)
acts = [("Poll", "Stock up or stock out?", "0:01"), ("Discussion", "Which items get the tightest control?", "0:23"),
        ("Think-pair-share", "EOQ sensitivity calculations", "0:31"), ("Discussion", "“99.9% service on every SKU”", "0:54"),
        ("Mini-case", "Meridian Pumps policy design", "1:03"), ("Closing debate", "Cash, customers, resilience", "1:24")]
for i, (a, d, t) in enumerate(acts):
    col, row = i % 3, i // 3
    x = 0.6 + col * 4.08; y = 4.95 + row * 0.85
    box(s, x, y, 3.95, 0.72, fill=AMBER_L)
    text(s, x + 0.15, y + 0.06, 0.7, 0.6, t, size=14, color=AMBER, bold=True, anchor="m")
    text(s, x + 0.85, y + 0.06, 3.0, 0.6, [f"**{a}**", (d, {"size": 12.5, "color": SLATE})], size=14, color=NAVY,
         spacing=0, anchor="m")
text(s, 0.6, 6.68, 12, 0.3, "Click any section to jump to it.", size=11, color=MUTED, italic=True)
footer(s, D, "Opening")

# =====================================================================
# PART 1 DIVIDER
# =====================================================================
divider(1, "Why hold inventory?", "Inventory is where a firm chooses to absorb uncertainty, and every unit has a cost and a purpose.",
        "0:07–0:16  ·  9 minutes", "p1", "port.jpg", CR["port"], notes="""
TIMING: Transition, about 15 seconds.

SAY: "Before optimising inventory we need to know what it is for. Each type of stock solves a different problem, and each has a different lever for reducing it."

PHOTO: Container port. It is a reminder that a large share of inventory is in motion: pipeline stock that the balance sheet carries while it sits on a ship.
""")

# =====================================================================
# 6 INVENTORY ALONG THE SUPPLY CHAIN
# =====================================================================
s = D.new("""
TIMING: 0:07–0:10 (2.5 min).

WALK THE DIAGRAM left to right. Inventory appears at every stage, and the four functions recur.

• CYCLE STOCK exists because we order in lots. With lot size Q and steady demand, average cycle stock is about Q/2. Lever: cut the fixed cost per order (setup reduction, e-procurement), which makes smaller lots economic.
• SAFETY STOCK protects against forecast error and lead-time variability. Lever: better forecasts, shorter and more reliable lead times.
• ANTICIPATION STOCK is built ahead of predictable peaks such as seasons, promotions, planned shutdowns, or expected price rises. Lever: flexible capacity and demand shaping.
• PIPELINE STOCK is inventory in transit or in process. Little's Law gives average pipeline = demand rate × flow time. Example: 40 units/day × 56 days ocean transit = 2,240 units on the water. Lever: shorter transit times through mode or nearshoring. DECOUPLING STOCK sits between stages so that each can run at its own pace, as in WIP buffers before a bottleneck.

ASK (quick, 20 seconds): "Which of these types would a lean programme attack first, and which should it leave alone?" Good answer: attack cycle and pipeline stock through setup and lead-time reduction. Do not cut safety stock before the uncertainty that drives it has been reduced.

MISCONCEPTION: "Inventory is waste." Excess inventory is waste. Inventory that is sized to its function is a deliberate investment.
""")
header(s, "The role of inventory", "Inventory sits at every stage, and each unit serves a function")
nodes = [("Supplier", "Raw materials"), ("In transit", "Ocean · road · rail"), ("Plant", "Components · WIP"),
         ("Distribution centre", "Finished goods"), ("Store / channel", "Shelf · online"), ("Customer", "Demand")]
tags = [["Cycle", "Safety"], ["Pipeline"], ["Decoupling", "Cycle", "Safety"], ["Cycle", "Safety", "Anticipation"],
        ["Safety", "Anticipation"], []]
tcol = {"Cycle": TEAL, "Safety": NAVY, "Anticipation": AMBER, "Pipeline": SLATE, "Decoupling": SLATE}
nw = 1.78; ng = 0.29
for i, (n, sub) in enumerate(nodes):
    x = 0.6 + i * (nw + ng)
    fill = NAVY_L if i < 5 else AMBER_L
    b = box(s, x, 1.65, nw, 1.0, fill=fill, radius=0.12)
    shape_text(b, [n, (sub, {"size": 11.5, "color": SLATE, "bold": False})], size=15, color=NAVY, bold=True)
    if i < 5:
        line(s, x + nw + 0.03, 2.15, x + nw + ng - 0.03, 2.15, color=SLATE, width=1.75, arrow=True)
    for j, t in enumerate(tags[i]):
        pill(s, x + 0.12, 2.8 + j * 0.37, t, fill=tcol[t], size=10.5, w=nw - 0.24, h=0.3)
line(s, 0.6, 4.08, 12.73, 4.08, color=LINE)
types = [("Cycle stock", TEAL, "Exists because we order in lots", "Average ≈ Q / 2", "Lower setup / order cost"),
         ("Safety stock", NAVY, "Buffers forecast error and lead-time variability", "Grows with σ and service target",
          "Better forecasts, reliable suppliers"),
         ("Anticipation stock", AMBER, "Built ahead of predictable peaks or price rises", "Large, temporary, markdown risk",
          "Flexible capacity, demand shaping"),
         ("Pipeline & decoupling", SLATE, "In transit or WIP; lets stages run at different rates",
          "Pipeline = demand rate × transit time", "Shorter transit, faster flow")]
for i, (t, c, why, size, lever) in enumerate(types):
    x = 0.6 + i * 3.08
    box(s, x, 4.25, 2.95, 1.9, fill=WHITE, line=LINE)
    box(s, x, 4.25, 0.07, 1.9, fill=c)
    text(s, x + 0.2, 4.3, 2.7, 0.4, t, size=16, color=NAVY, bold=True)
    text(s, x + 0.2, 4.68, 2.7, 1.45, [why, (f"**Size:** {size}", {"size": 12.5, "color": SLATE}),
                                         (f"**Lever:** {lever}", {"size": 12.5, "color": TEAL})], size=13, spacing=4)
takeaway(s, "Every unit should have a reason. Name its function before you try to reduce it.", y=6.3, h=0.55)
footer(s, D, "Part 1 · Why hold inventory")

# =====================================================================
# 7 FUNCTIONS × OUTCOMES MATRIX
# =====================================================================
s = D.new("""
TIMING: 0:10–0:12 (2 min).

SAY: "This is the managerial translation. Each function buys a different outcome and ties up working capital in a different way. When the CFO asks to cut inventory 20%, the first question back should be: which function?"

READ ACROSS THE SAFETY STOCK ROW: it is the main driver of availability, and its cost rises non-linearly with the service target (shown in Part 4). It protects against routine variability, but not against a long disruption such as a supplier fire or port closure. Those need strategic buffers or alternative sources.

READ DOWN THE DISRUPTION COLUMN: only deliberate strategic buffers protect against major disruptions. Long pipelines increase exposure, because more value sits in a lane that can be cut.

ASK (optional, 30 seconds): "A firm moves sourcing from Asia to Mexico. Which rows change?" Pipeline falls sharply. Safety stock falls if lead time and its variability fall. Cycle stock may rise if order costs or minimum order quantities rise with a new supplier.

RATINGS: the shading is qualitative and illustrative. It does not come from empirical data.
""")
header(s, "The role of inventory", "Each function buys a different outcome, at a different price")
data = [["Function", "Availability", "Working capital", "Responsiveness", "Disruption protection"],
        ["Cycle", "Indirect: enables economical batches", "Grows with lot size (≈ Q/2)", "Low", "Minimal"],
        ["Safety", "Primary purpose: covers forecast & lead-time error", "Rises non-linearly with service target",
         "High for unforeseen demand", "Short, routine shocks only"],
        ["Anticipation", "Meets predictable peaks", "Large, temporary; markdown & obsolescence risk", "Allows level production",
         "Partial, if built early"],
        ["Pipeline / decoupling", "Required to keep flow moving", "= demand rate × flow time (Little's Law)",
         "Decoupling lets stages run independently", "Long pipelines increase exposure"]]
hi, mid, lo = "CDEBEE", TEAL_L, WHITE
fills = {(1, 1): mid, (1, 2): mid, (1, 3): lo, (1, 4): lo,
         (2, 1): hi, (2, 2): hi, (2, 3): hi, (2, 4): mid,
         (3, 1): mid, (3, 2): hi, (3, 3): mid, (3, 4): mid,
         (4, 1): mid, (4, 2): hi, (4, 3): mid, (4, 4): RED_L}
for r in range(1, 5):
    fills[(r, 0)] = BG
table(s, 0.6, 1.65, 12.13, data, [2.0, 2.6, 2.6, 2.4, 2.53], row_h=0.88, fills=fills, size=13.5, header_size=14)
for i, (c, l) in enumerate([(hi, "Strong effect"), (mid, "Moderate"), (RED_L, "Raises exposure")]):
    box(s, 0.6 + i * 2.2, 6.15, 0.3, 0.22, fill=c, line=LINE)
    text(s, 0.98 + i * 2.2, 6.08, 1.8, 0.35, l, size=12, color=SLATE)
text(s, 7.2, 6.08, 5.5, 0.35, "Qualitative ratings for teaching purposes", size=12, color=MUTED, italic=True, align="r")
takeaway(s, "“Cut inventory 20%” is not a policy. Ask which function to cut, and what availability or protection is lost.",
         y=6.45, h=0.5)
footer(s, D, "Part 1 · Why hold inventory")

# =====================================================================
# 8 COST CATEGORIES
# =====================================================================
s = D.new("""
TIMING: 0:12–0:14 (2 min).

KEY IDEA: only RELEVANT costs, those that change with the decision, belong in the model. Rent on a warehouse you own and cannot sublet does not vary with Q in the short run.

ORDERING / SETUP (S): a fixed cost per order or production run. It covers purchase order processing, receiving, inspection, freight minimums, and machine changeover with its lost capacity. Annual cost = (D/Q) × S.

HOLDING / CARRYING (H): cost per unit per year, often H = i × C, where i is the annual carrying rate and C the unit cost. Components are the opportunity cost of capital (usually the largest), storage and handling, insurance and taxes, shrinkage, and obsolescence. The carrying rate is firm-specific. Estimate it from your own cost of capital and loss data, not from a rule of thumb. Annual cost = (Q/2) × H for cycle stock.

SHORTAGE / STOCKOUT: lost margin, backorder handling, expediting premiums, contractual penalties, production downtime, and lost goodwill. It is the hardest to measure and is often left out of models. Leaving it out does not make it zero. It quietly biases decisions toward too little stock.

PURCHASE & TRANSPORT: unit price × D. It becomes relevant whenever price or freight depends on Q (quantity discounts, full-truckload versus less-than-truckload rates, container minimums).

MISCONCEPTION: "Holding cost is just warehouse rent." Capital cost and obsolescence usually matter more, and obsolescence is item-specific. Fashion and electronics carry far higher rates than commodities.
""")
header(s, "Inventory economics", "Only the costs that change with the decision are relevant")
cards = [("Ordering / setup", "S  ($ per order)", TEAL,
          ["PO processing, receiving, inspection", "Machine changeover and lost capacity", "**Scales with:** orders per year = D/Q"]),
         ("Holding / carrying", "H = i × C  ($ per unit-year)", NAVY,
          ["Cost of capital (often the largest part)", "Storage, insurance, shrinkage", "Obsolescence and markdowns",
           "**Scales with:** average inventory"]),
         ("Shortage / stockout", "$ per unit short or per event", RED,
          ["Lost margin, lost customers", "Expediting, penalties, downtime", "Hard to measure, often omitted, never zero"]),
         ("Purchase & transport", "C × D  ($ per year)", AMBER,
          ["Unit price, freight rates", "Relevant when price or freight depends on Q",
           "Quantity discounts, truckload and container minimums"])]
for i, (t, unit, c, body) in enumerate(cards):
    x = 0.6 + i * 3.08
    box(s, x, 1.65, 2.95, 4.35, fill=WHITE, line=LINE)
    box(s, x, 1.65, 2.95, 0.08, fill=c)
    text(s, x + 0.2, 1.88, 2.6, 0.45, t, size=19, color=NAVY, bold=True)
    text(s, x + 0.2, 2.33, 2.6, 0.4, unit, size=13.5, color=c, bold=True)
    line(s, x + 0.2, 2.8, x + 2.75, 2.8, color=LINE)
    text(s, x + 0.2, 2.95, 2.6, 3.0, [(b, {"bullet": True, "bcolor": c}) for b in body], size=14, spacing=8)
takeaway(s, "Omitting a cost does not set it to zero. Unmeasured stockout costs quietly bias firms toward understocking.",
         y=6.25, h=0.6)
footer(s, D, "Part 1 · Inventory economics")

# =====================================================================
# 9 TRADE-OFF VISUAL
# =====================================================================
s = D.new("""
TIMING: 0:14–0:16 (2.5 min).

READ THE CHART: As inventory investment rises, holding cost rises roughly linearly. Shortage, expediting, and lost-sales costs fall, quickly at first and then slowly. Total relevant cost is U-shaped. The chart is stylised. There are no real data and the axis is an index.

SAY: "Each function in a firm tends to own one curve. Procurement owns unit price, finance owns holding cost, sales owns stockouts, and logistics owns freight. Each optimising its own curve produces a system that sits away from the minimum."

EXAMPLES ON THE RIGHT (prompt the class for one of their own):
• Procurement chases unit price and buys big lots. Holding cost and obsolescence rise.
• Finance imposes inventory caps. Stockouts, expediting, and lost sales rise.
• Logistics insists on full containers. Larger and less frequent shipments raise cycle stock and lengthen the effective lead time.

ASK (20 seconds): "Who in your organisation owns total relevant cost?" Often nobody. That is the argument for S&OP and for cross-functional inventory targets.

TRANSITION: "If the optimum depends on the item, we first need to decide which items deserve analysis at all. That is classification."
""")
header(s, "Inventory economics", "Minimising one cost alone usually raises total system cost")
picture(s, img("tradeoff.png"), 0.55, 1.55, h=4.6)
text(s, 8.0, 1.6, 4.7, 0.4, "LOCAL OPTIMISATION, SYSTEM COST", size=12, color=AMBER, bold=True)
rows = [("Procurement", "chases the lowest unit price", "large lots → holding cost and obsolescence ↑"),
        ("Finance", "caps inventory value", "stockouts, expediting, lost sales ↑"),
        ("Logistics", "fills every container", "bigger, less frequent shipments → cycle stock ↑"),
        ("Sales", "demands “never out of stock”", "safety stock grows non-linearly → cash ↓")]
for i, (who, does, eff) in enumerate(rows):
    y = 2.0 + i * 1.02
    box(s, 8.0, y, 4.73, 0.9, fill=BG)
    box(s, 8.0, y, 0.07, 0.9, fill=AMBER)
    text(s, 8.2, y + 0.05, 4.45, 0.82, [f"**{who}** {does}", (eff, {"color": RED, "size": 13.5})], size=14.5,
         color=NAVY, spacing=2, anchor="m")
takeaway(s, "Optimise total relevant cost, not the cost a single function owns. That needs a shared metric and owner.",
         y=6.28, h=0.6)
footer(s, D, "Part 1 · Inventory economics")

# =====================================================================
# PART 2 DIVIDER
# =====================================================================
divider(2, "What deserves control?", "A firm with 20,000 SKUs cannot manage each one carefully. Classification decides where attention and service go.",
        "0:16–0:26  ·  10 minutes", "p2", notes="""
TIMING: Transition, about 15 seconds.

SAY: "Management attention is scarce. Classification is a triage system. We will use three lenses: money (ABC), consequence (VED), and movement (FSN). Then we will see why no single lens is enough."
""")

# =====================================================================
# 11 ABC PARETO
# =====================================================================
s = D.new("""
TIMING: 0:16–0:19 (2.5 min).

METHOD:
(1) For each SKU compute annual usage value = annual demand × unit cost.
(2) Rank from highest to lowest.
(3) Compute cumulative share.
(4) Cut into classes. Common cut-offs are around 80% (A) and 95% (B), but they are conventions, not laws.

READ THE CHART (illustrative 30-SKU data): 6 SKUs (20%) carry about 78% of value, 13 SKUs (43%) carry about 17%, and 11 SKUs (37%) carry about 5%. Real portfolios differ. Run the analysis on your own data before assuming any 80/20 split.

POLICY IMPLICATIONS:
• A items: forecast at SKU level, review frequently, clean master data, collaborate with suppliers, negotiate hard. Small percentage reductions free real cash.
• C items: simple rules such as two-bin systems, larger lots, automation, or vendor-managed inventory. Manual effort spent here is wasted.

WHERE ABC MISLEADS:
1. It ranks by spend, not by consequence. A $0.40 seal that stops a production line ends up as a C item.
2. It uses cost, not margin. A low-cost, high-margin item may matter more commercially.
3. It ignores volatility, lead time, and life-cycle stage.
4. The class boundaries are arbitrary, so items near a cut-off flip between classes from year to year.

MISCONCEPTION: "A items should get the highest service level." Not necessarily. Because A items are expensive to buffer, they often get tighter control with moderate service. Cheap C items can get very high service at low cost. The matrix two slides on makes this explicit.
""")
header(s, "Inventory classification · ABC", "ABC ranks items by money: where is working capital concentrated?")
badge_illustrative(s)
picture(s, img("pareto.png"), 0.5, 1.5, w=7.35)
text(s, 8.15, 1.6, 4.6, 0.35, "BASIS", size=12, color=TEAL, bold=True)
text(s, 8.15, 1.9, 4.6, 0.6, "Annual usage value = annual demand × unit cost, ranked by cumulative share", size=14.5,
     color=INK)
text(s, 8.15, 2.65, 4.6, 0.35, "HOW TO USE IT", size=12, color=TEAL, bold=True)
text(s, 8.15, 2.95, 4.6, 1.6, [("**A:** tight control, frequent review, SKU-level forecasts", {"bullet": True}),
                                ("**B:** standard policies, periodic review", {"bullet": True}),
                                ("**C:** simple rules, two-bin, VMI, automate", {"bullet": True})], size=14.5, spacing=5)
text(s, 8.15, 4.3, 4.6, 0.35, "WHERE IT MISLEADS", size=12, color=RED, bold=True)
text(s, 8.15, 4.6, 4.6, 1.6, [("Ranks spend, not consequence", {"bullet": True, "bcolor": RED}),
                               ("Uses cost, not margin or volatility", {"bullet": True, "bcolor": RED}),
                               ("Cut-offs are conventions, not laws", {"bullet": True, "bcolor": RED})], size=14.5, spacing=5)
takeaway(s, "ABC tells you where the money is. It does not tell you where the risk is.", y=6.28, h=0.6)
footer(s, D, "Part 2 · Classification")

# =====================================================================
# 12 VED & FSN
# =====================================================================
s = D.new("""
TIMING: 0:19–0:22 (3 min).

VED: classification by consequence of shortage. It is widely used for spare parts, maintenance, repair and operations (MRO) supplies, hospital supplies, and critical components.
• Vital: a stockout stops operations or creates safety or regulatory risk, and there is no substitute.
• Essential: a stockout causes significant disruption, but a workaround exists (a substitute, an alternate source, a delay).
• Desirable: minor impact, easily substituted.
VED is set by judgement, so calibrate it cross-functionally (operations, maintenance, quality, sales). Expect "criticality inflation", where every requester rates their item Vital. A useful discipline is to require a stated consequence and time-to-impact for every Vital rating.

FSN: classification by movement, typically issue frequency or turnover over a recent window (for example, months with demand in the last 12, or days since last issue).
• Fast-moving: frequent issues. Automate replenishment and place close to the pick face or customer.
• Slow-moving: intermittent demand. Normal-distribution safety-stock formulas fit poorly. Consider centralising.
• Non-moving: no recent demand. Review for disposal, write-down, return to supplier, or redeployment.

WHERE FSN MISLEADS: it is backward-looking. It flags new products and seasonal items as slow, and it misses life-cycle decline until too late. Above all, "slow" is not "unimportant". A critical spare that moves once a year can be Vital.

ASK (30 seconds): "Give an example of an item that is C, Vital, and Slow." Examples: a specialised motor spare for a bottleneck machine, an antivenom in a regional hospital, or a firmware-specific controller for an installed base.
""")
header(s, "Inventory classification · VED and FSN", "VED ranks consequence. FSN ranks movement.")
for k, (title, basis, cats, use, mis, c) in enumerate([
    ("VED: Vital · Essential · Desirable", "Consequence of a shortage",
     [("V", "Vital", "Stops operations or creates safety risk; no substitute", RED),
      ("E", "Essential", "Significant disruption; a workaround exists", AMBER),
      ("D", "Desirable", "Minor impact; easily substituted", SLATE)],
     "Spare parts, MRO, hospitals, critical components",
     "Subjective; “criticality inflation”; ignores cost", NAVY),
    ("FSN: Fast · Slow · Non-moving", "Movement rate (issue frequency, turnover)",
     [("F", "Fast", "Frequent issues; automate, place forward", TEAL),
      ("S", "Slow", "Intermittent; normal formulas fit poorly", AMBER),
      ("N", "Non-moving", "No recent demand; review for disposal", RED)],
     "Warehouse layout, stocking location, obsolescence review",
     "Backward-looking; “slow” ≠ “unimportant”", TEAL)]):
    x = 0.6 + k * 6.17
    box(s, x, 1.6, 5.96, 4.5, fill=WHITE, line=LINE)
    box(s, x, 1.6, 5.96, 0.08, fill=c)
    text(s, x + 0.25, 1.8, 5.5, 0.45, title, size=19, color=NAVY, bold=True)
    text(s, x + 0.25, 2.25, 5.5, 0.35, f"**Basis:** {basis}", size=14, color=SLATE)
    for j, (L, nm, d, cc) in enumerate(cats):
        y = 2.72 + j * 0.72
        b = box(s, x + 0.25, y, 0.55, 0.55, fill=cc, radius=0.15)
        shape_text(b, L, size=18, color=WHITE, bold=True, margin=0)
        text(s, x + 0.95, y - 0.02, 4.8, 0.62, [f"**{nm}**", (d, {"size": 13, "color": SLATE})], size=14.5,
             color=NAVY, spacing=0, anchor="m")
    text(s, x + 0.25, 4.95, 5.5, 0.5, f"**Useful for:** {use}", size=13.5, color=TEAL)
    text(s, x + 0.25, 5.45, 5.5, 0.5, f"**Misleads when:** {mis}", size=13.5, color=RED)
takeaway(s, "Each lens answers a different question. Use them together, because one lens alone misallocates attention.",
         y=6.28, h=0.6)
footer(s, D, "Part 2 · Classification")

# =====================================================================
# 13 ABC × VED MATRIX
# =====================================================================
s = D.new("""
TIMING: 0:22–0:23 (1.5 min).

HOW TO READ IT: Rows are money (ABC). Columns are consequence (VED). Each cell suggests a control intensity (how much management attention) and an indicative cycle-service-level range. The ranges are illustrative starting points for discussion, not industry benchmarks. Set real targets with the economics in Part 4 (critical ratio, cost of shortage).

THE KEY CELL is C-Vital. It is cheap to protect and costly to miss, so give it generous safety stock and very high service with minimal management effort. Protection there is close to free insurance.

A-Desirable: expensive and non-critical. Run lean and accept lower service. Also challenge the classification: why is the firm spending so much on something non-critical?

FSN OVERLAY (right panel):
• Non-moving items go to disposal review whatever their cell.
• Slow + Vital items: hold centrally and pool (Part 5).
• Fast items: automate replenishment.

TRANSITION: "Let's test this with four items."
""")
header(s, "Inventory classification · combined view", "Control intensity and service level are different decisions")
cells = {("A", "V"): ("Tightest control", "Weekly review · dual source", "CSL 97–99%", "0B2545", WHITE),
         ("A", "E"): ("Tight control", "Frequent review", "CSL 95–97%", "1F4E79", WHITE),
         ("A", "D"): ("Run lean", "Challenge the spend", "CSL 90–95%", "4A6FA5", WHITE),
         ("B", "V"): ("Close monitoring", "Supplier risk plan", "CSL 97–99%", "0E7C86", WHITE),
         ("B", "E"): ("Standard policy", "Periodic review", "CSL 93–95%", "5BA4A9", WHITE),
         ("B", "D"): ("Standard policy", "Larger lots", "CSL ≈ 90%", "A9CFD2", NAVY),
         ("C", "V"): ("Cheap insurance", "Generous safety stock", "CSL 99%+", AMBER, WHITE),
         ("C", "E"): ("Simple rules", "Two-bin / min-max", "CSL 95–97%", "F2C27B", NAVY),
         ("C", "D"): ("Minimal effort", "VMI · bulk buys", "CSL 90–95%", "E2E8F0", NAVY)}
gx, gy, cw, ch = 1.45, 2.05, 2.25, 1.22
for j, v in enumerate(["Vital", "Essential", "Desirable"]):
    text(s, gx + j * cw, 1.62, cw, 0.4, v, size=15, color=NAVY, bold=True, align="c")
for i, a in enumerate(["A", "B", "C"]):
    text(s, 0.6, gy + i * ch, 0.8, ch, a, size=26, color=NAVY, bold=True, align="c", anchor="m")
    for j, v in enumerate(["V", "E", "D"]):
        t1, t2, t3, f, tc = cells[(a, v)]
        b = box(s, gx + j * cw + 0.04, gy + i * ch + 0.04, cw - 0.08, ch - 0.08, fill=f)
        shape_text(b, [t1, (t2, {"size": 12, "bold": False}), (t3, {"size": 13})], size=15, color=tc, bold=True)
text(s, 0.6, 5.75, 8.4, 0.35, "Rows: ABC (money).  Columns: VED (consequence).  Service ranges are illustrative starting points, not benchmarks.",
     size=11.5, color=MUTED, italic=True)
box(s, 8.5, 1.65, 4.23, 4.4, fill=BG)
text(s, 8.7, 1.75, 3.9, 0.35, "OVERLAY FSN", size=12, color=TEAL, bold=True)
text(s, 8.7, 2.1, 3.9, 3.9, [("**Non-moving →** disposal review, whatever the cell", {"bullet": True}),
                             ("**Slow + Vital →** hold centrally; pool across sites", {"bullet": True}),
                             ("**Fast →** automate replenishment; place forward", {"bullet": True}),
                             ("", {}),
                             ("**C-Vital is the surprise.** It is cheap to protect and costly to miss, so buy high service with little management effort.",
                              {"color": AMBER})], size=14.5, spacing=8)
takeaway(s, "Control intensity follows money. Service level follows consequence and the cost of protection.", y=6.28, h=0.6)
footer(s, D, "Part 2 · Classification")

# =====================================================================
# 14 DISCUSSION: TIGHTEST CONTROL
# =====================================================================
s = D.new("""
TIMING: 0:23–0:26 (3 min). Think-pair 1 min, share 2 min.

ASK: "Rank these four items twice. First by how much management control they deserve, then by the service target they deserve. Are the two rankings the same?"

SUGGESTED ANSWER:
Control intensity (management attention, forecast effort, review frequency): 1 > 2 > 3 > 4.
• (1) The engine control module ties up the most cash. Small percentage improvements matter, so review it weekly.
• (2) The robot spare needs a deliberate stocking decision (how many to hold, where, and supplier repair lead time), then little ongoing effort.
• (3) The O-ring needs almost no attention once its policy is set.
• (4) The tote bags need one decision: dispose of them.

Service target: (3) and (2) highest, then (1), then (4) with none.
• (3) The O-ring is C-Vital. Holding an extra month of stock costs pennies, and a missing O-ring stops a line. Target 99%+.
• (2) The robot spare is Vital and slow. The service target is set by the cost of downtime. One unit (or a pooled unit across plants) is usually justified.
• (1) The ECM is A-Essential. Its high value makes each point of service expensive, so aim for a moderate-to-high target backed by tight forecasting.
• (4) The tote bags are non-moving and desirable. Set no replenishment, write them down or repurpose them, and free the space.

LIKELY STUDENT ERROR: ranking (1) first on both lists. Push back: "Is the most expensive item the one we can least afford to run out of?" The point is that control effort and service level are separate decisions.

TRANSITION: "We know which items matter. Now: how much to order each time?"
""")
header(s, "Discussion", "Which items deserve the tightest control, and why?")
badge_activity(s, "THINK-PAIR-SHARE  ·  3 MIN")
items = [("1", "Engine control module", "A · Essential · Fast", "$1.4M annual spend; alternate supplier needs 4 weeks", NAVY),
         ("2", "Robot servo spare", "B · Vital · Slow", "Used about twice a year; bottleneck line stops without it", TEAL),
         ("3", "O-ring seal, $0.40", "C · Vital · Fast", "Every unit assembled needs one; line stops without it", AMBER),
         ("4", "Branded tote bags", "C · Desirable · Non-moving", "No issues in 14 months; old campaign logo", SLATE)]
for i, (n, nm, cls, d, c) in enumerate(items):
    x = 0.6 + i * 3.08
    box(s, x, 1.65, 2.95, 2.75, fill=WHITE, line=LINE)
    b = box(s, x + 0.2, 1.85, 0.6, 0.6, fill=c, shape=MSO_SHAPE.OVAL)
    shape_text(b, n, size=20, color=WHITE, bold=True, margin=0)
    text(s, x + 0.2, 2.6, 2.6, 0.45, nm, size=17, color=NAVY, bold=True)
    pill(s, x + 0.2, 3.07, cls, fill=c, size=10.5, w=2.55, h=0.3)
    text(s, x + 0.2, 3.5, 2.6, 0.85, d, size=13.5, color=SLATE)
badge_illustrative(s, x=0.6, y=4.5, label="ILLUSTRATIVE ITEMS")
box(s, 0.6, 4.95, 12.13, 1.85, fill=AMBER_L)
text(s, 0.85, 5.05, 11.7, 1.7, [("**Rank 1:** Order the items by how much management control they deserve.", {"size": 18}),
                                ("**Rank 2:** Order them by the service level they deserve.", {"size": 18}),
                                ("Are the two rankings the same? What explains the difference?",
                                 {"size": 16, "color": AMBER, "bold": True})], size=18, color=NAVY, spacing=8, anchor="m")
footer(s, D, "Part 2 · Classification")

# =====================================================================
# PART 3 DIVIDER
# =====================================================================
divider(3, "How much to order?", "Every order trades a fixed cost per order against the cost of holding what you bought.",
        "0:26–0:43  ·  17 minutes", "p3", notes="""
TIMING: Transition, about 15 seconds.

SAY: "The oldest model in operations, the economic order quantity, dates to Ford Harris in 1913. It is still useful, not because its assumptions hold, but because its logic and its robustness carry over to messier settings."
""")

# =====================================================================
# 16 EOQ MODEL
# =====================================================================
s = D.new("""
TIMING: 0:26–0:28 (2 min).

DERIVATION (keep it brief):
Total relevant cost TRC(Q) = annual ordering cost + annual holding cost = (D/Q)·S + (Q/2)·H.
Set the derivative to zero: −DS/Q² + H/2 = 0, which gives Q* = √(2DS/H).
At Q*, the ordering and holding costs are equal, which is a useful sanity check.
Purchase cost C·D is excluded because it does not depend on Q in the basic model.

SYMBOLS:
• Q* = optimal order quantity (units per order)
• D = annual demand (units per year)
• S = fixed cost per order or setup ($ per order)
• H = annual holding cost per unit ($ per unit per year), often H = i·C, where i is the annual carrying rate and C the unit cost
Keep time units consistent. If D is annual, H must be annual.

ASSUMPTIONS, AND WHAT TO DO WHEN THEY FAIL:
• Constant, known demand → add safety stock and a reorder point (Part 4).
• S independent of Q, and no quantity discounts → quantity-discount model (next slides).
• Instantaneous replenishment → economic production quantity (EPQ): Q* = √(2DS / (H(1 − d/p))), where p is the production rate.
• No shortages allowed → planned-backorder variants.
• Unlimited capacity and space, single item → capacity-constrained or joint-replenishment models.

MISCONCEPTION: "EOQ is obsolete in an MRP/ERP world." The square-root logic still shows up in lot-sizing rules, in safety stock (√L), and in pooling (√N).

SOURCE: Harris, F. W. (1913), "How many parts to make at once", Factory, The Magazine of Management, 10(2), 135–136.
""")
header(s, "Economic order quantity (EOQ)", "Balance the cost of ordering against the cost of holding")
box(s, 0.6, 1.6, 5.7, 4.5, fill=BG)
formula(s, "f_eoq.png", 1.0, 1.85, h=1.35)
formula(s, "f_trc.png", 1.0, 3.35, h=0.55)
defs = [("Q*", "Optimal order quantity", "units per order"), ("D", "Annual demand", "units per year"),
        ("S", "Fixed cost per order / setup", "$ per order"),
        ("H", "Annual holding cost per unit (H = i × C)", "$ per unit per year")]
for i, (sym, d, u) in enumerate(defs):
    y = 4.1 + i * 0.47
    text(s, 0.85, y, 0.7, 0.45, sym, size=17, color=TEAL, bold=True)
    text(s, 1.55, y, 4.6, 0.45, [f"{d}  ", ], size=14.5, color=INK)
    text(s, 1.55, y + 0.22, 4.6, 0.3, u, size=11.5, color=MUTED)
text(s, 6.65, 1.6, 6, 0.35, "ASSUMPTIONS  →  IF VIOLATED, USE…", size=12, color=TEAL, bold=True)
ass = [("Demand constant and known", "Safety stock + reorder point"),
       ("Fixed S; price independent of Q", "Quantity-discount model"),
       ("Whole lot arrives at once", "Economic production quantity (EPQ)"),
       ("No shortages", "Planned-backorder variants"),
       ("No capacity, space, or MOQ limits", "Capacity-constrained lot sizing"),
       ("Single, independent item", "Joint replenishment / MRP lot sizing")]
for i, (a, f) in enumerate(ass):
    y = 2.0 + i * 0.68
    box(s, 6.65, y, 3.3, 0.58, fill=WHITE, line=LINE)
    text(s, 6.78, y, 3.1, 0.58, a, size=13.5, color=INK, anchor="m")
    line(s, 10.0, y + 0.29, 10.35, y + 0.29, color=TEAL, width=1.5, arrow=True)
    box(s, 10.4, y, 2.33, 0.58, fill=TEAL_L)
    text(s, 10.5, y, 2.2, 0.58, f, size=13, color=NAVY, bold=True, anchor="m")
takeaway(s, "EOQ is a reasoning tool. Its assumptions rarely hold, but its logic and its robustness do.", y=6.28, h=0.6)
footer(s, D, "Part 3 · Economic order quantity")

# =====================================================================
# 17 EOQ CURVE
# =====================================================================
s = D.new("""
TIMING: 0:28–0:29 (1.5 min).

READ THE CHART (same illustrative data as the worked example on the next slide):
• The red curve, ordering cost (D/Q)·S, falls as Q rises because there are fewer orders.
• The teal line, holding cost (Q/2)·H, rises linearly.
• The navy curve, total relevant cost, is minimised at Q* = 600, where the ordering and holding costs both equal $6,000.

THE MANAGERIAL POINT is the flat bottom. Within ±20% of Q* (480 to 720 units), total cost is within +2.5%: $12,300 at 480 and $12,200 at 720, against $12,000 at the optimum. So:
(1) Rough estimates of S and H are good enough. An error in S or H affects Q* only through a square root.
(2) Practical constraints such as pallet sizes, truckloads, and calendar cycles can override the exact EOQ at little cost.
(3) The curve is steeper to the left. Ordering too little costs more than ordering the same proportion too much.

ASK (15 seconds): "If your estimate of S is 50% too high, how wrong is Q*?" Q* changes by √1.5 ≈ 1.22, or 22%, and the cost penalty is under 2.5%.
""")
header(s, "Economic order quantity (EOQ)", "Total cost is minimised where ordering and holding costs are equal")
badge_illustrative(s)
picture(s, img("eoq.png"), 0.55, 1.5, h=4.75)
box(s, 8.85, 1.65, 3.88, 4.45, fill=BG)
text(s, 9.05, 1.75, 3.5, 0.35, "READING THE CURVE", size=12, color=TEAL, bold=True)
text(s, 9.05, 2.1, 3.55, 4.0, [("Ordering cost falls as Q rises: fewer orders", {"bullet": True, "bcolor": RED}),
                              ("Holding cost rises linearly with average stock Q/2", {"bullet": True}),
                              ("**The bottom is flat:** ±20% from Q* raises cost by at most 2.5%", {"bullet": True, "bcolor": AMBER}),
                              ("The curve is steeper to the left: ordering too little costs more than ordering too much",
                               {"bullet": True, "bcolor": NAVY})], size=14.5, spacing=9)
takeaway(s, "Precision in S and H matters less than people think. Round to practical lot sizes with confidence.", y=6.28,
         h=0.6)
footer(s, D, "Part 3 · Economic order quantity")

# =====================================================================
# 18 EOQ WORKED EXAMPLE
# =====================================================================
s = D.new("""
TIMING: 0:29–0:31 (2 min). Work it live on the board, or reveal one step at a time.

DATA (illustrative): D = 24,000 units/year, S = $150/order, H = $20/unit/year. The firm operates 300 days per year, an assumption used again for reorder points in Part 4.

STEPS:
1. Q* = √(2 × 24,000 × 150 / 20)
2. 2 × 24,000 × 150 = 7,200,000. Divided by 20, that is 360,000. √360,000 = 600 units.
3. Orders per year = D/Q* = 24,000/600 = 40 orders.
4. Time between orders = 300 operating days / 40 = 7.5 operating days, or about 1.5 working weeks (365/40 ≈ 9.1 calendar days).

CHECK:
• Annual ordering cost = 40 × $150 = $6,000.
• Annual holding cost = (600/2) × $20 = $6,000.
• Total relevant cost = $12,000. The two components are equal, as they must be at the EOQ.

NOTE: Purchase cost is not in TRC. If the unit cost is $80 (implying a 25% carrying rate, since 0.25 × 80 = $20), annual purchase cost is $1.92M. That is two orders of magnitude larger than TRC, which is why price breaks (next slides) can dominate the decision.

MISCONCEPTION: average inventory is Q/2 = 300 units, not Q. Students often compute holding cost on Q.
""")
header(s, "EOQ worked example", "Step by step: D = 24,000 · S = $150 · H = $20 per unit-yr")
badge_illustrative(s)
steps = [("1", "Set up", "f_eoq_num.png", None),
         ("2", "Orders per year", None, ["D / Q* = 24,000 / 600", "**= 40 orders per year**"]),
         ("3", "Time between orders", None, ["300 operating days / 40", "**= 7.5 operating days**", ("≈ 9.1 calendar days (365 / 40)", {"size": 13, "color": SLATE})])]
box(s, 0.6, 1.65, 12.13, 1.45, fill=BG)
b = box(s, 0.8, 1.95, 0.6, 0.6, fill=TEAL, shape=MSO_SHAPE.OVAL); shape_text(b, "1", size=18, color=WHITE, bold=True, margin=0)
text(s, 1.6, 1.75, 3, 0.4, "Compute EOQ", size=16, color=NAVY, bold=True)
formula(s, "f_eoq_num.png", 1.6, 2.15, h=0.8)
text(s, 9.5, 1.7, 3.1, 1.35, [("Q* = 600 units", {"size": 26, "bold": True, "color": TEAL}),
                              ("2 × 24,000 × 150 = 7,200,000;  ÷ 20 = 360,000", {"size": 11.5, "color": SLATE})],
     anchor="m", align="r")
for i, (n, t, f, body) in enumerate(steps[1:]):
    x = 0.6 + i * 6.12
    box(s, x, 3.3, 6.0, 1.45, fill=BG)
    b = box(s, x + 0.2, 3.6, 0.6, 0.6, fill=TEAL, shape=MSO_SHAPE.OVAL); shape_text(b, n, size=18, color=WHITE, bold=True, margin=0)
    text(s, x + 1.0, 3.4, 4.8, 0.4, t, size=16, color=NAVY, bold=True)
    text(s, x + 1.0, 3.8, 4.8, 0.95, body, size=16, color=INK, spacing=2)
box(s, 0.6, 4.95, 12.13, 1.15, fill=TEAL_L)
text(s, 0.8, 5.0, 2.2, 1.05, "Check", size=18, color=TEAL, bold=True, anchor="m")
for i, (lab, calc, val) in enumerate([("Annual ordering cost", "40 × $150", "$6,000"),
                                      ("Annual holding cost", "(600 / 2) × $20", "$6,000"),
                                      ("Total relevant cost", "ordering + holding", "$12,000")]):
    x = 2.3 + i * 3.5
    text(s, x, 5.0, 3.3, 1.05, [(lab, {"size": 13, "color": SLATE}), (f"**{val}**", {"size": 22, "color": NAVY}),
                               (calc, {"size": 12, "color": SLATE})], spacing=0, anchor="m")
takeaway(s, "At the optimum, ordering cost equals holding cost. Purchase cost (about $1.9M at $80/unit) is outside TRC.",
         y=6.28, h=0.6)
footer(s, D, "Part 3 · Economic order quantity")

# =====================================================================
# 19 THINK-PAIR-SHARE
# =====================================================================
s = D.new("""
TIMING: 0:31–0:34 (3 min). Pairs work 2 min, then 1 min to collect answers. Answers are on the next slide.

FACILITATION: Ask pairs to estimate the answer before calculating, to build intuition about square roots. Walk the room. Most pairs finish Q1 and Q2 quickly. Q3 separates students who understand total cost from those who only know the formula.

ANSWERS (for the instructor):
Q1. Q* = √(2 × 48,000 × 150 / 20) = √720,000 ≈ 849 units. That is +41%, a factor of √2, not double. Cycle stock grows more slowly than the business, which is an economy of scale in inventory.
Q2. Q* = √(2 × 24,000 × 37.5 / 20) = √90,000 = 300 units. It halves, because the setup cost fell to a quarter and √(1/4) = 1/2. This is the lean logic: cut setup cost and small lots become economic. It is the SMED (single-minute exchange of dies) argument in one line.
Q3. Q = 800: ordering cost = (24,000/800) × 150 = 30 × 150 = $4,500. Holding cost = (800/2) × 20 = $8,000. TRC = $12,500, which is +$500 or +4.2% versus $12,000. Accept the pallet constraint if handling savings exceed about $500 a year.
""")
header(s, "Quick calculation", "Test your intuition before you calculate")
badge_activity(s, "THINK-PAIR-SHARE  ·  3 MIN")
text(s, 0.6, 1.5, 12, 0.4, "Baseline: D = 24,000 units/yr, S = $150, H = $20, so EOQ = 600 units and TRC = $12,000",
     size=15, color=SLATE)
qs = [("Q1", "Growth", "Demand doubles to 48,000 units per year.", "What is the new EOQ? Does cycle stock double?"),
      ("Q2", "Lean setup", "A changeover project cuts setup cost by 75% (S = $37.50).", "What is the new EOQ?"),
      ("Q3", "Pallet rule", "The supplier ships only in pallets of 800 units.", "What is the annual cost penalty versus EOQ? Accept it?")]
for i, (q, t, d, a) in enumerate(qs):
    x = 0.6 + i * 4.08
    box(s, x, 2.05, 3.95, 3.6, fill=AMBER_L)
    text(s, x + 0.25, 2.2, 3.5, 0.6, q, size=34, color=AMBER, bold=True)
    text(s, x + 0.25, 2.95, 3.5, 0.4, t, size=18, color=NAVY, bold=True)
    text(s, x + 0.25, 3.45, 3.5, 1.0, d, size=16, color=INK)
    text(s, x + 0.25, 4.45, 3.5, 1.1, a, size=16, color=NAVY, bold=True)
box(s, 0.6, 5.85, 12.13, 0.95, fill=BG)
text(s, 0.85, 5.85, 11.7, 0.95, "**Tip:** estimate first, then calculate.  √2 ≈ 1.41  ·  √0.25 = 0.5  ·  TRC(Q) = (D/Q)·S + (Q/2)·H",
     size=16, color=NAVY, anchor="m")
footer(s, D, "Part 3 · Economic order quantity")

# =====================================================================
# 20 REVEAL QUICK CALC
# =====================================================================
s = D.new("""
TIMING: 0:34–0:35 (1.5 min).

DEBRIEF: Emphasise three managerial lessons. The arithmetic is shown on the slide.
1. Square-root economies of scale. A firm that doubles in size needs about 41% more cycle stock, not 100%. Consolidating demand (for example, through mergers or SKU rationalisation) reduces inventory per unit of sales.
2. Setup reduction is the most powerful lever on lot size. Negotiating a lower carrying rate moves Q* only through a square root and does nothing to the underlying cost. Cutting S is the lean argument for small lots.
3. Robustness. A 33% deviation from EOQ costs only 4.2%. Practical constraints can usually be accepted.

ASK (if time): "Why might Q2 be worth more than its arithmetic suggests?" Smaller lots also shorten flow time, expose quality problems sooner, and reduce obsolescence. None of these is in the EOQ model.
""")
header(s, "Quick calculation · answers", "Square roots tame the effect of every input")
badge_reveal(s)
ans = [("Q1", "≈ 849 units", "√(2 × 48,000 × 150 / 20) = √720,000",
        "+41%, not +100%. Cycle stock grows with √D, so inventory has economies of scale."),
       ("Q2", "300 units", "√(2 × 24,000 × 37.5 / 20) = √90,000",
        "S falls to ¼, so Q* halves. Setup reduction is the lean route to small lots."),
       ("Q3", "+$500 / yr (+4.2%)", "30 × $150 + 400 × $20 = $4,500 + $8,000 = $12,500",
        "Accept the pallet if it saves more than $500/yr in handling. The flat bottom at work.")]
for i, (q, v, calc, msg) in enumerate(ans):
    x = 0.6 + i * 4.08
    box(s, x, 1.65, 3.95, 4.4, fill=WHITE, line=LINE)
    box(s, x, 1.65, 3.95, 0.08, fill=NAVY)
    text(s, x + 0.25, 1.85, 3.5, 0.45, q, size=18, color=AMBER, bold=True)
    text(s, x + 0.25, 2.3, 3.5, 0.6, v, size=28, color=NAVY, bold=True)
    text(s, x + 0.25, 3.0, 3.5, 0.75, calc, size=13, color=SLATE)
    line(s, x + 0.25, 3.85, x + 3.7, 3.85, color=LINE)
    text(s, x + 0.25, 3.95, 3.5, 2.0, msg, size=15, color=INK)
takeaway(s, "Cutting setup cost changes the economics. Haggling over the carrying rate only moves Q* along a square root.",
         y=6.28, h=0.6)
footer(s, D, "Part 3 · Economic order quantity")

# =====================================================================
# 21 LOT-SIZING DECISION TABLE
# =====================================================================
s = D.new("""
TIMING: 0:35–0:38 (2.5 min).

SAY: "EOQ is one member of a family. The right lot-sizing rule depends on the demand pattern, on whether price or capacity depends on Q, and on what you are trying to protect."

NOTES BY ROW:
• EOQ / fixed order quantity: best for stable, independent demand. Often paired with a reorder point, as the (s, Q) policy in Part 4.
• Quantity discounts: the objective now includes purchase cost. Evaluate EOQ at each price and the break quantities (next two slides).
• Periodic order quantity (POQ): converts EOQ into a time interval, ordering every N periods to cover the net requirements of those N periods, where N ≈ EOQ ÷ average demand per period (rounded). It suits MRP environments and regular truck or delivery schedules. Example: EOQ 600, average weekly demand 480 (24,000 over 50 weeks), so N = 1.25, rounded to 1 week. Order each week's requirement.
• Lot-for-lot (L4L): orders exactly the net requirement of each period. It minimises inventory and suits lumpy, expensive, perishable, or make-to-order items, or cases where setup cost is near zero. It generates many orders and "nervous" schedules.
• Capacity-constrained / EPQ: when lots compete for a shared machine, a warehouse, or a supplier minimum order quantity (MOQ), you must plan items jointly (for example, a common cycle for all items on a line). You may need anticipation stock to cover peaks.

OTHER RULES worth naming briefly if asked: Wagner–Whitin (optimal dynamic lot sizing) and Silver–Meal (a heuristic). Don't go deep.

ASK (bridge to the next slide): "What changes when the supplier offers price breaks?"
""")
header(s, "Lot sizing beyond basic EOQ", "Choose the lot-sizing rule to fit demand, prices, and capacity")
data = [["Approach", "Fits when…", "What it optimises", "Limitations"],
        ["EOQ / fixed quantity", "Stable, independent demand; price does not depend on Q", "Ordering + holding cost",
         "Ignores price breaks, capacity, variability"],
        ["Quantity-discount model", "Supplier price breaks or freight tiers (truckload, container)",
         "Total annual cost incl. purchase", "Larger lots: more cash, space, obsolescence risk"],
        ["Periodic order quantity (POQ)", "Time-phased (MRP) demand; regular delivery cycles",
         "Approximates EOQ in time: cover N periods", "Fixed interval; poor fit for very lumpy demand"],
        ["Lot-for-lot (L4L)", "Lumpy, expensive, perishable or made-to-order items; near-zero setup",
         "Minimum inventory", "Many orders and setups; nervous schedules"],
        ["Capacity-constrained / EPQ", "Shared machines, finite production rate, space limits, MOQs",
         "Lowest cost within feasible capacity", "Must plan items jointly; may need anticipation stock"]]
table(s, 0.6, 1.6, 12.13, data, [2.6, 3.55, 2.9, 3.08], row_h=0.74, size=13.5, header_size=14,
      fills={(r, 0): TEAL_L for r in range(1, 6)})
takeaway(s, "Pick the rule that matches the constraint that actually binds: price, time-phasing, perishability, or capacity.",
         y=6.28, h=0.6)
footer(s, D, "Part 3 · Lot sizing")

# =====================================================================
# 22 PRICE BREAKS PROMPT
# =====================================================================
s = D.new("""
TIMING: 0:38–0:40 (2 min). Discuss in pairs for 1 minute, then take 2–3 answers.

ASK: "What changes when suppliers offer price breaks?" Expected points:
(1) Purchase cost becomes a relevant cost, so the objective is now total annual cost including C × D.
(2) The EOQ may not be feasible at the discounted price.
(3) Holding cost per unit changes, because H = i × C.
(4) Larger lots shift risk: obsolescence, cash tied up, storage space, and quality exposure (a whole lot from one batch).

PROCEDURE (standard all-units discount):
For each price tier, compute EOQ at that price. If it is infeasible for the tier, move it to the nearest feasible quantity, usually the break point. Compute total annual cost = C·D + (D/Q)·S + (Q/2)·i·C for each candidate. Choose the lowest.

THE NUMBERS are on the next slide (reveal). Ask students to guess which option wins before revealing.

NOTE: The baseline is consistent with the earlier example. At C = $80 and i = 25%, H = $20, so EOQ = 600.
""")
header(s, "Discussion · price breaks", "Your supplier offers price breaks. What changes?")
badge_activity(s, "PAIR DISCUSSION  ·  2 MIN")
badge_illustrative(s, x=0.6, y=1.5, label="ILLUSTRATIVE QUOTE")
data = [["Order quantity", "Unit price", "Discount"], ["1 – 999", "$80.00", "—"], ["1,000 – 2,999", "$78.00", "2.5%"],
        ["3,000 +", "$77.50", "3.1%"]]
table(s, 0.6, 1.95, 5.6, data, [2.2, 1.7, 1.7], row_h=0.58, size=16, header_size=15,
      aligns=["l", "r", "r"])
text(s, 0.6, 4.4, 5.6, 1.5, [("**Same item as before:** D = 24,000 units/yr, S = $150 per order", {"bullet": True}),
                             ("**Holding cost** = 25% of unit price per year (H = $20 at $80)", {"bullet": True}),
                             ("All-units discount: the price applies to the whole order", {"bullet": True})],
     size=14.5, spacing=6)
box(s, 6.6, 1.95, 6.13, 4.05, fill=AMBER_L)
text(s, 6.85, 2.05, 5.7, 3.9, [("Discuss", {"size": 13, "color": AMBER, "bold": True}),
                               ("1.  Which order quantity minimises total annual cost?", {}),
                               ("2.  Why is the EOQ formula alone no longer enough?", {}),
                               ("3.  What risks does the discount quietly transfer to you?", {}),
                               ("4.  When would you decline the cheapest price?", {})],
     size=17, color=NAVY, spacing=12)
takeaway(s, "Once price depends on Q, purchase cost becomes a relevant cost. The objective changes, not just the inputs.",
         y=6.28, h=0.6)
footer(s, D, "Part 3 · Lot sizing")

# =====================================================================
# 23 PRICE BREAK REVEAL
# =====================================================================
s = D.new("""
TIMING: 0:40–0:42 (1.5 min).

WORKING (illustrative):
• Tier $80: H = 0.25 × 80 = $20. EOQ = √(2 × 24,000 × 150 / 20) = 600, feasible. Purchase = 24,000 × 80 = $1,920,000. Ordering = 40 × 150 = $6,000. Holding = 300 × 20 = $6,000. Total = $1,932,000.
• Tier $78: H = $19.50. EOQ = √(7,200,000 / 19.5) ≈ 608, infeasible (below 1,000), so evaluate at Q = 1,000. Purchase = $1,872,000. Ordering = 24 × 150 = $3,600. Holding = 500 × 19.5 = $9,750. Total = $1,885,350.
• Tier $77.50: H = $19.375. EOQ ≈ 610, infeasible, so evaluate at Q = 3,000. Purchase = $1,860,000. Ordering = 8 × 150 = $1,200. Holding = 1,500 × 19.375 = $29,062.50. Total = $1,890,262.50.

DECISION: Order 1,000 at $78. It saves $46,650 a year against EOQ at $80, and $4,912.50 against the deepest discount.

KEY TEACHING POINTS:
1. Price effects ($48,000 on a 2.5% discount) dwarf the ordering and holding trade-off, which is why procurement often wins the argument.
2. But the deepest discount loses. The extra $12,000 of purchase savings is outweighed by about $19,300 of extra holding cost.
3. The model omits risks: obsolescence (37.5 operating days of supply per order at Q = 3,000), cash, storage space, and quality exposure. A 25% carrying rate may understate these for fashion or technology items. Ask: "At what carrying rate would the 3,000-unit option become clearly worse?" It is already worse here. A higher rate widens the gap.

DAYS OF SUPPLY: Q = 1,000 at 80 units/day is 12.5 operating days. Q = 3,000 is 37.5 days per order.
""")
header(s, "Price breaks · evaluation", "The middle break wins. The deepest discount does not.")
badge_reveal(s)
data = [["Option", "Q", "Purchase", "Ordering", "Holding", "Total annual cost"],
        ["EOQ at $80.00", "600", "$1,920,000", "$6,000", "$6,000", "$1,932,000"],
        ["Break 1 at $78.00", "1,000", "$1,872,000", "$3,600", "$9,750", "$1,885,350"],
        ["Break 2 at $77.50", "3,000", "$1,860,000", "$1,200", "$29,063", "$1,890,263"]]
table(s, 0.6, 1.65, 12.13, data, [2.8, 1.2, 2.1, 1.7, 1.7, 2.63], row_h=0.6, size=16, header_size=14.5,
      aligns=["l", "r", "r", "r", "r", "r"], fills={(2, None): TEAL_L},
      colors={(2, 5): TEAL, (2, 0): TEAL})
text(s, 0.6, 4.18, 12, 0.35, "Method: compute EOQ at each price (≈ 600–610 units). Only $80 is feasible, so the other tiers are evaluated at their break quantity. Choose the lowest total.",
     size=12.5, color=SLATE, italic=True)
for i, (v, l, c) in enumerate([("−$46,650", "per year vs. EOQ at $80", TEAL),
                               ("+$4,913", "per year if you chase the deepest discount", RED),
                               ("37.5 days", "of supply per order at Q = 3,000: obsolescence & space risk", AMBER)]):
    x = 0.6 + i * 4.08
    box(s, x, 4.7, 3.95, 1.35, fill=BG)
    text(s, x + 0.25, 4.75, 3.5, 1.25, [(v, {"size": 26, "bold": True, "color": c}), (l, {"size": 13.5, "color": SLATE})],
         spacing=0, anchor="m")
takeaway(s, "Price breaks change the objective. Discounts usually pay, but not without limit, and the model omits obsolescence.",
         y=6.28, h=0.6)
footer(s, D, "Part 3 · Lot sizing")

# =====================================================================
# 24 CHECKPOINT
# =====================================================================
s = D.new("""
TIMING: 0:42–0:43 (1 min).

RECAP in 30 seconds, then pose the self-test question. There is no need to collect answers.

SELF-TEST ANSWER: Q* depends on √(S/H). Halving H raises Q* by about 41% but does not reduce the costs that drive the trade-off. Cutting S (setup reduction) makes small lots economic, which lowers cycle stock, shortens flow time, and exposes quality problems sooner. Holding cost is largely set by the cost of capital and obsolescence, which managers rarely control directly.

BRIDGE: "So far demand has been perfectly predictable. In reality it is not, and neither are lead times. That is where reorder points and safety stock come in."
""")
header(s, "Checkpoint", "What we have established so far")
pts = [("1", "Inventory has distinct functions", "Cycle, safety, anticipation, pipeline. Each has a different lever."),
       ("2", "Classification allocates attention", "ABC = money · VED = consequence · FSN = movement."),
       ("3", "EOQ balances ordering and holding", "Robust (flat bottom), but rests on strong assumptions."),
       ("4", "Lot sizing must fit the binding constraint", "Price breaks, time-phasing, capacity, perishability.")]
for i, (n, t, d) in enumerate(pts):
    y = 1.65 + i * 0.95
    b = box(s, 0.6, y + 0.1, 0.6, 0.6, fill=TEAL, shape=MSO_SHAPE.OVAL); shape_text(b, n, size=18, color=WHITE, bold=True, margin=0)
    text(s, 1.4, y, 7, 0.85, [f"**{t}**", (d, {"size": 14.5, "color": SLATE})], size=18, color=NAVY, spacing=1, anchor="m")
box(s, 8.6, 1.65, 4.13, 3.75, fill=NAVY)
text(s, 8.85, 1.8, 3.7, 0.35, "TEST YOURSELF", size=12, color=TEAL_M, bold=True)
text(s, 8.85, 2.2, 3.7, 3.1, "Why can cutting setup cost be worth more than negotiating a lower holding-cost rate?",
     size=20, color=WHITE, bold=True)
box(s, 0.6, 5.6, 12.13, 0.95, fill=AMBER_L)
text(s, 0.85, 5.6, 11.7, 0.95, "**Next:** demand and lead times are uncertain. When should we reorder, and how much buffer do we need?",
     size=17, color=NAVY, anchor="m")
footer(s, D, "Part 3 · Recap")

# =====================================================================
# PART 4 DIVIDER
# =====================================================================
divider(4, "When to reorder, and how much buffer?", "Safety stock is the price of uncertainty. Service level is how much of that price you choose to pay.",
        "0:43–0:57  ·  14 minutes", "p4", notes="""
TIMING: Transition, about 15 seconds.

SAY: "EOQ answers 'how much'. The reorder point answers 'when'. Safety stock answers 'how much protection'. These are separate decisions, and mixing them up is one of the most common errors in practice."
""")

# =====================================================================
# 26 SAWTOOTH
# =====================================================================
s = D.new("""
TIMING: 0:43–0:45 (1.5 min).

WALK THE DIAGRAM (simulated, illustrative): continuous review (s, Q) policy with Q = 600, mean daily demand 80, σd = 20/day, L = 5 days, ROP = 474, SS = 74 at a 95% cycle-service level.
• On-hand inventory (navy) falls with daily demand. The slope varies because demand is random.
• When inventory position reaches the ROP, an order of Q = 600 is placed. The inventory-position line (amber, dashed) jumps by 600 immediately. On-hand does not move until the replenishment arrives L = 5 days later.
• During the lead time, expected demand is d × L = 400 units. The ROP covers that, plus a buffer of 74.
• Safety stock is the inventory you expect to have left when the order arrives. In some cycles the trough dips into it (faster demand). In others it doesn't.

KEY INSIGHT: risk exists only during the lead time. Before the order is placed, the firm can still react. After it is placed, it is committed. So safety stock must cover uncertainty over the lead time (plus the review period, under periodic review).

MISCONCEPTION: "Safety stock sits untouched in a corner." It is not a separate pile. It is the expected level of the trough.
""")
header(s, "Reorder point and inventory position", "The reorder point covers expected lead-time demand plus a buffer")
badge_illustrative(s, label="ILLUSTRATIVE SIMULATION")
picture(s, img("sawtooth.png"), 0.65, 1.5, w=8.6)
box(s, 9.55, 1.6, 3.18, 4.5, fill=BG)
text(s, 9.75, 1.7, 2.85, 4.4, [("WHAT TO NOTICE", {"size": 12, "color": TEAL, "bold": True}),
                               ("Orders trigger on **inventory position**, not on-hand", {"bullet": True}),
                               ("Risk exists only **during the lead time**", {"bullet": True}),
                               ("Troughs vary: some cycles dip into safety stock", {"bullet": True}),
                               ("ROP = expected lead-time demand (400) + SS (74) = 474", {"bullet": True, "bcolor": RED})],
     size=14, spacing=9)
takeaway(s, "Safety stock is what you expect to have left when the replenishment arrives. It is not a separate pile.",
         y=6.28, h=0.6)
footer(s, D, "Part 4 · Reorder point")

# =====================================================================
# 27 INVENTORY POSITION & DETERMINISTIC ROP
# =====================================================================
s = D.new("""
TIMING: 0:45–0:47 (2 min).

DEFINITIONS:
• On-hand inventory: physically available stock.
• Inventory position (IP) = on-hand + on-order (scheduled receipts) − backorders.
• Decision rule: place an order of Q whenever IP ≤ ROP.

WORKED EXAMPLE (illustrative, same item as before):
d = 24,000 / 300 operating days = 80 units/day. L = 5 days, so the deterministic ROP = 80 × 5 = 400 units. Order 600 whenever IP falls to 400.

THE TWIST (ask the class before revealing): "The supplier moves production offshore and lead time rises to 10 days. What is the ROP? What goes wrong if the planner watches the shelf?"
Answer: ROP = 80 × 10 = 800 units, which exceeds Q = 600. On-hand stock never reaches 800 (it peaks around 600), so a shelf-watching rule would order continuously or be ignored. With IP, the order already in transit is counted. The rule works whenever L × d > Q, which means more than one order is outstanding at a time. That is normal for long ocean lead times. The mini-case item H-100 has exactly this feature.

MISCONCEPTION: "Backorders don't matter for reordering." They are demand already promised, so they must be subtracted from IP.
""")
header(s, "Reorder point and inventory position", "Trigger orders on inventory position, not on what is on the shelf")
box(s, 0.6, 1.6, 5.9, 2.25, fill=NAVY)
text(s, 0.85, 1.72, 5.5, 0.35, "INVENTORY POSITION", size=12, color=TEAL_M, bold=True)
text(s, 0.85, 2.1, 5.5, 0.6, "IP = on-hand + on-order − backorders", size=22, color=WHITE, bold=True)
text(s, 0.85, 2.8, 5.5, 1.0, ["**Rule:** order Q whenever IP ≤ ROP",
                              ("Counts stock already in the pipeline and demand already promised", {"size": 13.5, "color": "CBD5E1"})],
     size=16, color=WHITE, spacing=3)
box(s, 0.6, 4.05, 5.9, 2.05, fill=BG)
text(s, 0.85, 4.15, 5.5, 0.35, "DETERMINISTIC REORDER POINT", size=12, color=TEAL, bold=True)
formula(s, "f_rop.png", 0.85, 4.55, h=0.55)
text(s, 0.85, 5.2, 5.5, 0.85, ["d = average demand per day  ·  L = lead time in days",
                               ("Same units for d and L", {"size": 12.5, "color": SLATE})], size=14, spacing=2)
box(s, 6.85, 1.6, 5.88, 2.25, fill=WHITE, line=LINE)
badge_illustrative(s, x=10.85, y=1.72, label="WORKED EXAMPLE")
text(s, 7.1, 1.72, 3.7, 0.35, "BASE CASE", size=12, color=TEAL, bold=True)
text(s, 7.1, 2.1, 5.4, 1.7, ["d = 24,000 / 300 days = **80 units/day**", "L = **5 days**",
                             ("ROP = 80 × 5 = **400 units**  →  order 600 when IP hits 400", {"color": TEAL})],
     size=16, spacing=6)
box(s, 6.85, 4.05, 5.88, 2.05, fill=AMBER_L)
text(s, 7.1, 4.15, 5.4, 0.35, "TWIST: LEAD TIME RISES TO 10 DAYS", size=12, color=AMBER, bold=True)
text(s, 7.1, 4.5, 5.4, 1.55, ["ROP = 80 × 10 = **800 units > Q = 600**",
                              "On-hand never reaches 800. A shelf-based trigger fails.",
                              ("With IP, the order in transit is counted, so the rule still works.", {"bold": True, "color": NAVY})],
     size=15, spacing=5)
takeaway(s, "When lead-time demand exceeds Q, several orders are in the pipeline. Only inventory position sees them.",
         y=6.28, h=0.6)
footer(s, D, "Part 4 · Reorder point")

# =====================================================================
# 28 SAFETY STOCK FORMULAS
# =====================================================================
s = D.new("""
TIMING: 0:47–0:49 (2 min).

THE LOGIC: The ROP must cover demand during the lead time, which is a random variable. If lead-time demand is approximately normal with mean d̄·L and standard deviation σDL, then ROP = d̄·L + z·σDL, where z is the standard normal value whose cumulative probability equals the target cycle-service level (CSL).

SYMBOLS:
• d̄ = mean demand per period (for example, per day)
• σd = standard deviation of demand per period
• L = mean lead time, in the same period units
• σL = standard deviation of lead time, in periods
• σDL = standard deviation of demand during the lead time
• z = standard normal value for the target CSL. Common values: 90% → 1.282, 95% → 1.645, 98% → 2.054, 99% → 2.326, 99.9% → 3.090. In Excel, z = NORM.S.INV(CSL).

THE THREE CASES:
1. Demand variable, lead time constant: σDL = σd·√L. Variance adds over L independent periods, so σ grows with √L.
2. Demand constant, lead time variable: σDL = d̄·σL.
3. Both variable and independent: σDL = √(L·σd² + d̄²·σL²).

ASSUMPTIONS TO STATE: per-period demands are independent and identically distributed and approximately normal; demand and lead time are independent; continuous review. Under periodic review with period R, replace L by (R + L).

WHERE IT BREAKS: intermittent or lumpy demand (normal approximation poor, so use Poisson or empirical distributions), autocorrelated or trending demand, and forecast-error σ versus demand σ. In practice, use the standard deviation of forecast error, not of raw demand, when a forecast exists.

MISCONCEPTION: "Doubling lead time doubles safety stock." Under case 1 it raises safety stock by √2 ≈ 41%.
""")
header(s, "Safety stock", "Safety stock scales with uncertainty over the lead time")
cases = [("Case 1", "Variable demand · constant lead time", "f_c1.png", "Uncertainty grows with √L, not L"),
         ("Case 2", "Constant demand · variable lead time", "f_c2.png", "Late deliveries hit in proportion to demand"),
         ("Case 3", "Both variable (independent)", "f_c3.png", "Use this when suppliers are unreliable")]
for i, (c, t, f, m) in enumerate(cases):
    x = 0.6 + i * 4.08
    box(s, x, 1.6, 3.95, 2.35, fill=WHITE, line=LINE)
    box(s, x, 1.6, 3.95, 0.07, fill=[TEAL, AMBER, NAVY][i])
    text(s, x + 0.2, 1.75, 3.6, 0.6, [(c, {"size": 12, "color": SLATE, "bold": True}), (t, {"size": 15, "bold": True})],
         color=NAVY, spacing=0)
    formula(s, f, x + 0.25, 2.55, h=0.62 if i == 2 else 0.5)
    text(s, x + 0.2, 3.35, 3.6, 0.55, m, size=13, color=SLATE, italic=True)
box(s, 0.6, 4.1, 5.0, 2.0, fill=NAVY)
text(s, 0.85, 4.2, 4.6, 0.35, "THEN", size=12, color=TEAL_M, bold=True)
formula(s, "f_ss_w.png", 0.85, 4.62, w=4.4)
text(s, 0.85, 5.3, 4.6, 0.75, "z is the standard normal value for the target cycle-service level: 95% → 1.645, 99% → 2.326",
     size=13.5, color="E2E8F0")
symbols = [("d̄, σd", "mean and std. dev. of demand per period"), ("L, σL", "mean and std. dev. of lead time (periods)"),
           ("σDL", "std. dev. of demand during the lead time"), ("z", "service factor: NORM.S.INV(CSL)")]
box(s, 5.8, 4.1, 6.93, 2.0, fill=BG)
text(s, 6.0, 4.18, 6.5, 0.35, "SYMBOLS & ASSUMPTIONS", size=12, color=TEAL, bold=True)
for i, (sym, d) in enumerate(symbols):
    text(s, 6.0, 4.5 + i * 0.32, 1.1, 0.32, sym, size=14, color=NAVY, bold=True)
    text(s, 7.1, 4.5 + i * 0.32, 5.5, 0.32, d, size=13.5, color=INK)
text(s, 6.0, 5.8, 6.6, 0.3, "Assumes i.i.d., roughly normal demand, independent of lead time; continuous review",
     size=11.5, color=SLATE, italic=True)
takeaway(s, "Reducing lead-time variability can cut safety stock as much as better forecasting does.", y=6.28, h=0.6)
footer(s, D, "Part 4 · Safety stock")

# =====================================================================
# 29 SAFETY STOCK WORKED EXAMPLE
# =====================================================================
s = D.new("""
TIMING: 0:49–0:50 (1.5 min).

DATA (illustrative): d̄ = 80 units/day, σd = 20 units/day, L = 5 days, target CSL = 95%, so z = 1.645. H = $20/unit/yr.

CASE 1 (constant lead time):
σDL = 20 × √5 = 20 × 2.236 = 44.7 units.
SS = 1.645 × 44.7 = 73.6, so 74 units.
ROP = 400 + 74 = 474 units. These are the numbers in the sawtooth chart.

CASE 3 (lead time also varies, σL = 1 day):
σDL = √(5 × 20² + 80² × 1²) = √(2,000 + 6,400) = √8,400 = 91.7 units.
SS = 1.645 × 91.7 = 150.8, so 151 units.
ROP = 400 + 151 = 551 units.

ANNUAL HOLDING COST OF SAFETY STOCK: 74 × $20 = $1,480 versus 151 × $20 = $3,020.

INSIGHT: Lead-time variance (6,400) is more than three times demand variance over the lead time (2,000). A supplier that is unreliable by just ±1 day doubles the buffer. This is why supplier reliability, not only price, belongs in sourcing decisions. Across thousands of SKUs, the working-capital effect is material.

ASK (15 seconds): "Which is cheaper to fix: forecast error or supplier reliability?" It depends. Here, eliminating lead-time variability would cut SS by about half. Eliminating all demand variability would remove only the smaller term.
""")
header(s, "Safety stock · worked example", "One day of lead-time variability doubles the buffer")
badge_illustrative(s)
text(s, 0.6, 1.5, 12, 0.4, "d̄ = 80 units/day  ·  σd = 20 units/day  ·  L = 5 days  ·  CSL = 95% (z = 1.645)  ·  H = $20/unit/yr",
     size=15, color=SLATE)
for i, (t, sub, lines, ss, rop, cost, c) in enumerate([
    ("Case 1", "Lead time constant", ["σDL = 20 × √5 = 44.7", "SS = 1.645 × 44.7 = 73.6"], "74", "474", "$1,480", TEAL),
    ("Case 3", "Lead time varies, σL = 1 day", ["σDL = √(5 × 20² + 80² × 1²)", "= √(2,000 + 6,400) = √8,400 = 91.7",
                                                "SS = 1.645 × 91.7 = 150.8"], "151", "551", "$3,020", AMBER)]):
    x = 0.6 + i * 4.3
    box(s, x, 2.0, 4.15, 4.1, fill=WHITE, line=LINE)
    box(s, x, 2.0, 4.15, 0.07, fill=c)
    text(s, x + 0.25, 2.15, 3.7, 0.65, [(t, {"size": 12, "color": SLATE, "bold": True}), (sub, {"size": 17, "bold": True})],
         color=NAVY, spacing=0)
    text(s, x + 0.25, 2.9, 3.7, 1.2, lines, size=14.5, color=INK, spacing=3)
    line(s, x + 0.25, 4.15, x + 3.9, 4.15, color=LINE)
    for j, (lab, v) in enumerate([("Safety stock", ss), ("Reorder point", rop), ("SS holding cost / yr", cost)]):
        text(s, x + 0.25 + j * 1.27, 4.3, 1.25, 1.7, [(v, {"size": 24, "bold": True, "color": c}),
                                                     (lab, {"size": 11.5, "color": SLATE})], spacing=0)
# comparison bars
box(s, 9.3, 2.0, 3.43, 4.1, fill=BG)
text(s, 9.5, 2.1, 3.1, 0.35, "SAFETY STOCK (UNITS)", size=12, color=TEAL, bold=True)
base_y = 5.55; scale = 2.1 / 151
for j, (v, c, lab) in enumerate([(74, TEAL, "Case 1"), (151, AMBER, "Case 3")]):
    hgt = v * scale
    bx = 9.75 + j * 1.45
    box(s, bx, base_y - hgt, 1.0, hgt, fill=c)
    text(s, bx - 0.2, base_y - hgt - 0.42, 1.4, 0.4, str(v), size=18, color=NAVY, bold=True, align="c")
    text(s, bx - 0.2, base_y + 0.05, 1.4, 0.35, lab, size=12.5, color=SLATE, align="c")
text(s, 9.5, 2.45, 3.1, 0.4, "+104%", size=22, color=RED, bold=True, align="l")
takeaway(s, "Supplier reliability is a working-capital lever. Price it into sourcing decisions, not just unit cost.",
         y=6.28, h=0.6)
footer(s, D, "Part 4 · Safety stock")

# =====================================================================
# 30 CSL vs FILL RATE
# =====================================================================
s = D.new("""
TIMING: 0:50–0:53 (2.5 min). This slide carries the most important conceptual distinction in Part 4.

DEFINITIONS:
• Cycle-service level (CSL): the probability of no stockout during a replenishment cycle, P(lead-time demand ≤ ROP). It counts events: did a stockout happen at all?
• Fill rate (FR, or item fill rate): the fraction of demand met immediately from stock. It counts volume: how many units were short?

FORMULA (continuous review, normal lead-time demand, backorders):
Expected shortage per cycle ESC = σDL × G(z), where G(z) = φ(z) − z·[1 − Φ(z)] is the standard normal loss function. In Excel: NORM.S.DIST(z,FALSE) − z*(1 − NORM.S.DIST(z,TRUE)).
FR = 1 − ESC / Q.

NUMBERS (σDL = 44.7, from case 1):
• CSL 95%: z = 1.645, G(z) = 0.0209, ESC = 44.7 × 0.0209 = 0.93 units per cycle.
  With Q = 600: FR = 1 − 0.93/600 = 99.84%.
  With Q = 100: FR = 1 − 0.93/100 = 99.07%.
• CSL 50% (no safety stock): G(0) = 0.399, ESC = 17.8. FR = 97.0% at Q = 600, but only 82.2% at Q = 100.

LESSONS:
1. The same safety stock produces very different headline numbers. "95% service" might mean 95% of cycles without a stockout, or 95% of units filled. These differ.
2. Fill rate depends on Q. Large lots mean fewer exposures per year, so fill rate is higher for the same safety stock. Lot-size and safety-stock decisions interact.
3. Customers experience fill rate (and order or line fill rate). Planners often set CSL. Make sure everyone means the same thing.

MISCONCEPTION: "95% service means 5% of demand goes unmet." Under CSL it means stockouts in 5% of cycles. The unmet fraction of demand may be well under 1%.
""")
header(s, "Service levels", "Cycle-service level and fill rate measure different things")
for i, (t, q, d, c) in enumerate([("Cycle-service level (CSL)", "“Did we run out at all this cycle?”",
                                   "Probability of no stockout during a replenishment cycle. Counts events.", TEAL),
                                  ("Fill rate (FR)", "“How much demand did we serve from stock?”",
                                   "Fraction of demand met immediately from stock. Counts units, lines, or orders.", NAVY)]):
    x = 0.6 + i * 3.25
    box(s, x, 1.6, 3.1, 2.75, fill=WHITE, line=LINE)
    box(s, x, 1.6, 3.1, 0.07, fill=c)
    text(s, x + 0.2, 1.75, 2.8, 2.55, [(t, {"size": 17, "bold": True, "color": NAVY}), (q, {"size": 14, "italic": True, "color": c}),
                                      (d, {"size": 13.5})], spacing=7)
box(s, 0.6, 4.5, 6.35, 1.6, fill=BG)
text(s, 0.8, 4.57, 3, 0.3, "LINKING THEM", size=12, color=TEAL, bold=True)
formula(s, "f_fr.png", 0.85, 4.95, h=0.75)
text(s, 3.55, 4.9, 3.3, 1.15, ["G(z) = standard normal loss function", "Q = order quantity",
                               ("Fill rate rises with Q for the same SS", {"color": AMBER, "bold": True})], size=12.5, spacing=2)
data = [["CSL target", "z", "Safety stock", "Fill rate\nQ = 600", "Fill rate\nQ = 100"],
        ["50%", "0.000", "0", "97.0%", "82.2%"], ["90%", "1.282", "57", "99.6%", "97.9%"],
        ["95%", "1.645", "74", "99.8%", "99.1%"], ["99%", "2.326", "104", "99.97%", "99.85%"]]
table(s, 7.25, 1.6, 5.48, data, [1.15, 0.9, 1.15, 1.14, 1.14], row_h=0.62, size=14.5, header_size=12.5,
      aligns=["l", "r", "r", "r", "r"], fills={(3, None): TEAL_L})
text(s, 7.25, 4.75, 5.48, 1.35, ["σDL = 44.7 units (case 1). Backorders assumed. Illustrative.",
                                 ("**Same buffer, different number:** a 95% CSL fills about 99.8% of units when Q = 600.",
                                  {"size": 14, "color": NAVY, "italic": False})], size=12, color=SLATE, italic=True, spacing=6)
takeaway(s, "Always ask which service metric, and measured per what: cycle, unit, order line, or order.", y=6.28, h=0.6)
footer(s, D, "Part 4 · Service levels")

# =====================================================================
# 31 SERVICE vs INVENTORY CURVE
# =====================================================================
s = D.new("""
TIMING: 0:53–0:54 (1.5 min).

READ THE CHART: Safety stock = z × σDL, with σDL = 44.7 units. As CSL rises, z rises faster and faster because the normal distribution's tail thins.
• 90% → 57 units ($1,146/yr)
• 95% → 74 units ($1,471/yr)
• 99% → 104 units ($2,081/yr)
• 99.9% → 138 units ($2,764/yr)
Moving from 95% to 99% (+4 points) needs +41% safety stock (104/73.6 = 1.41). The next 0.9 points (99% → 99.9%) need another +33% (138.2/104.0 = 1.33). As CSL approaches 100%, z grows without bound, so a 100% CSL is impossible under a normal model.

WHY IT MATTERS AT SCALE: For one SKU the dollars are small. Across 20,000 SKUs, or for expensive A items, the convexity is a large working-capital decision.

DISPROPORTIONATE COST: The marginal unit of safety stock buys less and less service. The right target is where the marginal holding cost equals the marginal benefit of avoided stockouts. That leads directly to the critical-ratio logic on the next slide.

CAVEAT: This assumes normal demand. With heavier tails (real demand is often skewed), the curve can be even steeper at high service levels.
""")
header(s, "Service levels", "The last few points of service are the most expensive")
badge_illustrative(s)
picture(s, img("service_curve.png"), 0.55, 1.5, h=4.7)
box(s, 8.75, 1.6, 3.98, 4.5, fill=BG)
text(s, 8.95, 1.7, 3.6, 4.4, [("WHY THE CURVE BENDS", {"size": 12, "color": TEAL, "bold": True}),
                              ("z grows faster as the normal tail thins", {"bullet": True}),
                              ("**95% → 99%:** +41% safety stock", {"bullet": True, "bcolor": RED}),
                              ("**99% → 99.9%:** another +33%", {"bullet": True, "bcolor": RED}),
                              ("100% CSL needs unbounded stock", {"bullet": True}),
                              ("Heavy-tailed demand makes it steeper still", {"bullet": True})], size=14.5, spacing=9)
takeaway(s, "Set service targets where the marginal cost of stock equals the marginal value of avoided stockouts.",
         y=6.28, h=0.6)
footer(s, D, "Part 4 · Service levels")

# =====================================================================
# 32 DISCUSSION 99.9% + OPENING CALLBACK
# =====================================================================
s = D.new("""
TIMING: 0:54–0:57 (3 min). Discussion 2 min, poll callback 1 min.

ASK: "The CEO announces 99.9% service on every SKU. You are the VP of supply chain. What do you say?"

STRONG ANSWERS SHOULD:
1. Clarify the metric. A 99.9% fill rate is very different from a 99.9% CSL, and it may already be close for large-Q items.
2. Quantify the cost. Moving from 95% to 99.9% CSL nearly doubles safety stock (138 vs 74 units, +88%) in the illustration, and the cost scales across the catalogue.
3. Differentiate. Use the classification matrix: very high service for C-Vital items (cheap insurance), moderate for A-Desirable items (expensive buffers).
4. Anchor on economics. The optimal service level comes from shortage versus excess cost.

THE CRITICAL RATIO (single period or newsvendor; also a guide for repeated settings):
CSL* = Cu / (Cu + Co)
Cu = underage cost, the cost per unit of being short (for example, lost margin).
Co = overage cost, the cost per unit of holding too much (for example, cost minus salvage).

OPENING POLL REVISITED, Northline jackets:
Cu = $150 − $60 = $90. Co = $60 − $40 = $20.
CSL* = 90/110 = 0.818, so z = NORM.S.INV(0.818) ≈ 0.91.
Q* = 10,000 + 0.91 × 3,000 ≈ 12,700 units. The economics favour buying above forecast, so option C was closest.

WHAT WOULD CHANGE IT:
• Lower clearance price → Co rises → buy less.
• Lost-goodwill costs → Cu rises → buy more.
• Tight cash or a capital constraint → an effective Co premium.
• A risk-averse buyer or forecast bias (forecasts often run optimistic for hot products) → check the forecast before trusting σ.

MISCONCEPTION: "High service is always better for customers." Past the optimum, the cost of excess stock shows up as markdowns, higher prices, or under-investment elsewhere.
""", key="callback")
header(s, "Discussion", "“The CEO wants 99.9% service on every SKU.” What do you say?")
badge_activity(s, "DISCUSSION  ·  3 MIN")
box(s, 0.6, 1.6, 5.9, 4.5, fill=AMBER_L)
text(s, 0.85, 1.7, 5.4, 4.3, [("Consider", {"size": 12, "color": AMBER, "bold": True}),
                              ("1.  Which metric? CSL or fill rate, per unit, line, or order?", {}),
                              ("2.  What would it cost, and for which items?", {}),
                              ("3.  Which items deserve 99.9%, and which do not?", {}),
                              ("4.  What service level do the economics justify?", {})], size=17, color=NAVY, spacing=12)
box(s, 6.85, 1.6, 5.88, 4.5, fill=NAVY)
text(s, 7.1, 1.7, 5.4, 0.35, "OPENING POLL REVISITED · NORTHLINE JACKETS", size=12, color=TEAL_M, bold=True)
formula(s, "f_cr_w.png", 7.1, 2.12, h=0.8)
text(s, 10.0, 2.12, 2.6, 0.95, ["Cu = short cost per unit", "Co = excess cost per unit"], size=13, color="CBD5E1", spacing=2,
     anchor="m")
text(s, 7.1, 3.15, 5.4, 2.95, ["Cu = $150 − $60 = **$90** lost margin",
                               "Co = $60 − $40 = **$20** markdown loss",
                               "CSL* = 90 / 110 = **0.818**  →  z ≈ 0.91",
                               ("Q* ≈ 10,000 + 0.91 × 3,000 ≈ **12,700 units**", {"size": 18, "color": TEAL_M}),
                               ("Buy above the forecast: option C was closest.", {"size": 14, "color": "E2E8F0", "italic": True})],
     size=15.5, color=WHITE, spacing=6)
badge_illustrative(s, x=7.1, y=5.65)
takeaway(s, "The right service level is an economic choice: compare the cost of being short with the cost of being long.",
         y=6.28, h=0.6)
footer(s, D, "Part 4 · Service levels")

# =====================================================================
# PART 5 DIVIDER
# =====================================================================
divider(5, "Where should inventory sit?", "Holding stock centrally can pool risk, but it moves inventory further from the customer and concentrates exposure.",
        "0:57–1:03  ·  6 minutes", "p5", "dc_aerial.jpg", CR["dc"], notes="""
TIMING: Transition, about 15 seconds.

SAY: "So far we have planned one item at one location. Real networks have several echelons (supplier, central DC, regional DCs, stores), and the same unit of stock can sit in any of them. Location changes how much total stock you need."

PHOTO: A large regional distribution centre. It is a physical reminder that centralisation is a capital decision about buildings, not only stock.
""")

# =====================================================================
# 34 NETWORK DIAGRAM
# =====================================================================
s = D.new("""
TIMING: 0:57–0:59 (1.5 min).

COMPARE THE TWO NETWORKS:
• Decentralised: each regional warehouse holds its own cycle and safety stock, sized to its own demand uncertainty. Customers are served quickly from nearby stock.
• Centralised: one DC holds the safety stock for all regions. Regional demand fluctuations partly cancel out, since a high week in the North often coincides with a low week in the South. The pooled buffer is therefore smaller. The cost is an extra transport leg, a longer customer lead time, and a single point of failure.

MULTI-ECHELON THINKING: In a multi-echelon system, stock at each echelon should be planned jointly, not by each site in isolation. A key concept is echelon inventory position: the stock at a location plus everything downstream of it. Planning each echelon independently typically double-buffers, with safety stock at the central DC and again at every store for the same uncertainty.

SOURCE for the classic result on echelon-based policies: Clark, A. J., & Scarf, H. (1960). Optimal policies for a multi-echelon inventory problem. Management Science, 6(4), 475–490.
""")
header(s, "Multi-echelon inventory", "Decentralised versus centralised: same demand, different buffers")
for k, (title, sub, c) in enumerate([("Decentralised", "Each region buffers its own uncertainty", SLATE),
                                     ("Centralised", "One pooled buffer absorbs combined uncertainty", TEAL)]):
    x0 = 0.6 + k * 6.17
    box(s, x0, 1.6, 5.96, 4.5, fill=BG)
    text(s, x0 + 0.25, 1.7, 5.5, 0.4, title, size=19, color=NAVY, bold=True)
    text(s, x0 + 0.25, 2.08, 5.5, 0.35, sub, size=13.5, color=SLATE)
    sup = box(s, x0 + 2.18, 2.55, 1.6, 0.55, fill=NAVY, radius=0.15)
    shape_text(sup, "Supplier", size=13, color=WHITE, bold=True)
    regions = ["North", "East", "South", "West"]
    if k == 0:
        for j, r in enumerate(regions):
            rx = x0 + 0.25 + j * 1.43
            line(s, x0 + 2.98, 3.1, rx + 0.62, 3.75, color=SLATE, width=1.25, arrow=True)
            b = box(s, rx, 3.75, 1.25, 0.75, fill=WHITE, line=SLATE, radius=0.12)
            shape_text(b, [f"{r} WH", ("SS", {"size": 11, "color": RED, "bold": True})], size=12.5, color=NAVY, bold=True)
            line(s, rx + 0.62, 4.5, rx + 0.62, 4.85, color=MUTED, width=1, arrow=True)
            cu = box(s, rx + 0.32, 4.88, 0.6, 0.38, fill=AMBER_L, radius=0.3)
            shape_text(cu, "Cust.", size=10, color=AMBER, bold=True, margin=0)
        text(s, x0 + 0.25, 5.4, 5.5, 0.65, ["**4 safety stocks.** Fast response. Each site buffers its own peaks."],
             size=13.5, color=INK)
    else:
        line(s, x0 + 2.98, 3.1, x0 + 2.98, 3.35, color=SLATE, width=1.25, arrow=True)
        dc = box(s, x0 + 1.98, 3.35, 2.0, 0.65, fill=TEAL, radius=0.12)
        shape_text(dc, ["Central DC", ("pooled SS", {"size": 11, "color": "FDE68A", "bold": True})], size=13, color=WHITE, bold=True)
        for j, r in enumerate(regions):
            rx = x0 + 0.25 + j * 1.43
            line(s, x0 + 2.98, 4.0, rx + 0.62, 4.3, color=TEAL, width=1.25, arrow=True)
            b = box(s, rx, 4.3, 1.25, 0.5, fill=WHITE, line=TEAL, radius=0.12)
            shape_text(b, r, size=12.5, color=NAVY, bold=True)
            line(s, rx + 0.62, 4.8, rx + 0.62, 4.98, color=MUTED, width=1, arrow=True)
            cu = box(s, rx + 0.32, 4.98, 0.6, 0.32, fill=AMBER_L, radius=0.3)
            shape_text(cu, "Cust.", size=10, color=AMBER, bold=True, margin=0)
        text(s, x0 + 0.25, 5.4, 5.5, 0.65, ["**1 safety stock.** Extra transport leg, longer response, single point of failure."],
             size=13.5, color=INK)
takeaway(s, "Plan echelons jointly. Buffering the same uncertainty at every level is a common and costly default.",
         y=6.28, h=0.6)
footer(s, D, "Part 5 · Multi-echelon inventory")

# =====================================================================
# 35 RISK POOLING MATH
# =====================================================================
s = D.new("""
TIMING: 0:59–1:01 (2.5 min).

SET-UP (illustrative): 4 regions. Each has mean demand 80/day, σ = 20/day, lead time L = 5 days, target CSL 95% (z = 1.645).

DECENTRALISED: SS per region = 1.645 × 20 × √5 = 73.6. Total = 4 × 73.6 = 294 units.

CENTRALISED, independent demand (ρ = 0): the pooled σ = 20 × √4 = 40/day. SS = 1.645 × 40 × √5 = 147 units, a 50% reduction. More generally, with N identical, independent locations, pooled SS falls by a factor of 1/√N (the "square-root law").

CENTRALISED, correlated demand: σ_central = σ × √(N + N(N − 1)ρ).
• At ρ = 0.5: σ_central = 20 × √(4 + 12 × 0.5) = 20 × √10 = 63.2/day. SS = 1.645 × 63.2 × √5 = 233 units, a saving of only 21%.
• At ρ = 1: no saving at all. Regions rise and fall together, so nothing cancels.

ASSUMPTIONS (state them explicitly): identical regions; normal demand; the same supplier lead time to the central DC as to the regions; the same CSL; transport cost, customer response time, and disruption risk ignored. Only safety stock is pooled. Cycle stock depends on the ordering pattern.

SOURCE: Eppen, G. D. (1979). Effects of centralization on expected costs in a multi-location newsboy problem. Management Science, 25(5), 498–501. Eppen shows that the benefit depends on the correlation of demands.

MISCONCEPTION: "The square-root law always applies." It only holds for independent, identically sized locations. National promotions, weather, and macro shocks create positive correlation, which erodes the benefit.
""")
header(s, "Risk pooling", "Pooling cuts safety stock unless demand moves together")
badge_illustrative(s)
box(s, 0.6, 1.6, 5.3, 4.5, fill=BG)
text(s, 0.85, 1.7, 4.9, 0.35, "SET-UP", size=12, color=TEAL, bold=True)
text(s, 0.85, 2.0, 4.9, 0.6, "4 regions · d̄ = 80/day · σ = 20/day each · L = 5 days · CSL 95% (z = 1.645)", size=13.5,
     color=INK)
formula(s, "f_pool.png", 0.85, 2.65, h=0.5)
rows = [("Decentralised", "4 × 1.645 × 20 × √5", "294", SLATE),
        ("Central, ρ = 0", "1.645 × 40 × √5", "147  (−50%)", TEAL),
        ("Central, ρ = 0.5", "1.645 × 63.2 × √5", "233  (−21%)", AMBER),
        ("Central, ρ = 1", "no cancellation", "294  (0%)", RED)]
for i, (a, b, c, col) in enumerate(rows):
    y = 3.35 + i * 0.62
    box(s, 0.85, y, 0.07, 0.5, fill=col)
    text(s, 1.02, y - 0.02, 2.1, 0.55, [f"**{a}**", (b, {"size": 11.5, "color": SLATE})], size=13.5, color=NAVY, spacing=0)
    text(s, 3.2, y, 2.55, 0.5, c, size=17, color=col, bold=True, align="r", anchor="m")
text(s, 0.85, 5.82, 4.9, 0.3, "Safety stock in units. Identical regions; transport ignored.", size=11, color=SLATE, italic=True)
picture(s, img("pooling.png"), 6.2, 1.55, h=4.6)
takeaway(s, "The square-root law is a best case. Correlated demand shrinks the pooling benefit, and ρ = 1 eliminates it.",
         y=6.28, h=0.6)
credit(s, 6.25, 6.0, 6.4, "Eppen (1979), Management Science 25(5): pooling benefit depends on demand correlation.", color=SLATE,
       size=10, align="r")
footer(s, D, "Part 5 · Risk pooling")

# =====================================================================
# 36 POOLING TRADE-OFFS
# =====================================================================
s = D.new("""
TIMING: 1:01–1:03 (2 min).

SAY: "Risk pooling is a tool, not a principle. The safety-stock saving is real but often modest compared with what centralisation can cost elsewhere."

WHEN IT CREATES VALUE:
• Low or negative demand correlation.
• High coefficient of variation, slow-moving and expensive items (spare parts, high-end electronics, luxury goods). The variance saving is large relative to transport cost.
• Customers tolerate an extra day of delivery.
• Freight is cheap relative to item value.

WHEN IT DESTROYS VALUE:
• Highly correlated demand.
• Customers need immediate availability. The longer response time causes lost sales that the model does not see.
• Outbound freight and handling exceed the holding-cost saving (bulky, low-value goods).
• Concentration risk. One DC is a single point of failure for fire, labour action, a cyber incident, or weather.
• The extra echelon adds lead time and pipeline stock.

HYBRID DESIGNS (the practical answer):
• Segment: fast movers forward, slow, critical, expensive items central. This is the FSN link.
• Virtual pooling: share visibility and transship between sites, so stock stays local but is pooled on paper.
• Postponement: hold generic stock centrally and customise late (the classic example is country-specific power supplies or labels).
• Two or more DCs for resilience, accepting some loss of pooling benefit.

ASK (if time, 30 seconds): "An e-grocer is deciding whether to centralise stock. Should it?" Probably not for perishables with next-hour delivery promises. Possibly yes for long-tail, non-perishable items.
""")
header(s, "Risk pooling · trade-offs", "Pooling is not universally beneficial")
for k, (t, c, fill, items) in enumerate([
    ("Pooling tends to create value when…", TEAL, TEAL_L,
     ["Demand across locations is weakly or negatively correlated",
      "Items are slow-moving, volatile, and expensive (spares, high-end SKUs)",
      "Customers tolerate a slightly longer delivery time",
      "Transport is cheap relative to item value"]),
    ("Pooling can destroy value when…", RED, RED_L,
     ["Demand is highly correlated (national promotions, weather, macro shocks)",
      "Customers need immediate availability, so slower response loses sales",
      "Outbound freight and handling exceed the holding saving",
      "One site becomes a single point of failure (fire, strike, cyber, weather)"])]):
    x = 0.6 + k * 4.2
    box(s, x, 1.6, 4.05, 4.5, fill=fill)
    text(s, x + 0.25, 1.72, 3.6, 0.7, t, size=17, color=c, bold=True)
    text(s, x + 0.25, 2.45, 3.6, 3.6, [(i, {"bullet": True, "bcolor": c}) for i in items], size=14.5, spacing=10)
box(s, 9.0, 1.6, 3.73, 4.5, fill=NAVY)
text(s, 9.2, 1.72, 3.35, 0.35, "HYBRID DESIGNS", size=12, color=TEAL_M, bold=True)
text(s, 9.2, 2.1, 3.35, 3.95, [("**Segment:** fast movers forward; slow, critical items central", {"bullet": True, "bcolor": TEAL_M}),
                               ("**Virtual pooling:** shared visibility and transshipment", {"bullet": True, "bcolor": TEAL_M}),
                               ("**Postponement:** hold generic stock, customise late", {"bullet": True, "bcolor": TEAL_M}),
                               ("**Two DCs:** give up some pooling to gain resilience", {"bullet": True, "bcolor": TEAL_M})],
     size=14.5, color=WHITE, spacing=10)
takeaway(s, "Centralise the variability, not necessarily the inventory. Match location to item velocity and criticality.",
         y=6.28, h=0.6)
footer(s, D, "Part 5 · Risk pooling")

# =====================================================================
# PART 6 DIVIDER
# =====================================================================
divider(6, "Apply and manage", "Turn the toolkit into a policy, then govern it with metrics that pull in opposite directions.",
        "1:03–1:28  ·  25 minutes", "p6", "warehouse.jpg", CR["warehouse"], notes="""
TIMING: Transition, about 15 seconds. Ask teams of 4–5 to form now if they haven't already.
""")

# =====================================================================
# 38 CASE BRIEF
# =====================================================================
s = D.new("""
TIMING: 1:03–1:17 (14 min total). Brief 1.5 min, team work 8 min, debrief 4.5 min (on the reveal slides).

BRIEF THE CASE (1.5 min):
Meridian Pumps is an illustrative mid-size maker of industrial pumps. The seven SKUs on the next slide are a slice of a 2,400-SKU catalogue. Three executives want different things:
• The CFO wants 15% less inventory.
• The service director is losing aftermarket contracts because of late spare parts.
• The plant manager has suffered two line stoppages caused by late castings from an overseas foundry.

TEAM ASSIGNMENTS (each team does the classification for all seven SKUs, then a deep dive on two):
• Team 1: H-100 and F-400
• Team 2: S-200 and PK-700
• Team 3: M-300 and CB-500
• Team 4: IM-600 and H-100
• Team 5: S-200 and CB-500
• Team 6: M-300 and IM-600
With fewer teams, give priority to H-100, CB-500, IM-600, and PK-700. They produce the most debate.

TIME CALLS: announce "classification should be done" at 2 min, "pick your policies" at 7 min, and "one risk, then stop" at 8 min.

FACILITATION while walking the room:
• Push teams who apply the safety-stock formula to CB-500: "Is lead-time demand normal for an item ordered five times a year?"
• Push teams on H-100: "Can you trigger on on-hand stock when lead-time demand exceeds the order quantity?"
• Ask every team: "Where does the CFO's 15% come from? Is a uniform cut sensible?"
""", key="case")
header(s, "Mini-case · Meridian Pumps", "Three executives, three demands, one inventory policy")
badge_activity(s, "MINI-CASE  ·  14 MIN")
badge_illustrative(s, x=0.6, y=1.48, label="ILLUSTRATIVE CASE")
quotes = [("CFO", "“Cut inventory by 15% this year. Working capital is too high.”", NAVY),
          ("Service director", "“We are losing aftermarket contracts because spare parts arrive late.”", TEAL),
          ("Plant manager", "“Late castings from the overseas foundry stopped the line twice this quarter.”", RED)]
for i, (who, q, c) in enumerate(quotes):
    y = 1.95 + i * 1.05
    box(s, 0.6, y, 5.6, 0.92, fill=BG)
    box(s, 0.6, y, 0.07, 0.92, fill=c)
    text(s, 0.82, y + 0.04, 5.3, 0.86, [(who.upper(), {"size": 11, "color": c, "bold": True}), (q, {"size": 14.5, "italic": True})],
         color=INK, spacing=1, anchor="m")
text(s, 0.6, 5.2, 5.6, 0.95, "Mid-size industrial pump maker. The seven SKUs on the next slide are a slice of a 2,400-SKU catalogue.",
     size=13.5, color=SLATE)
box(s, 6.55, 1.48, 6.18, 4.67, fill=AMBER_L)
text(s, 6.8, 1.58, 5.7, 0.35, "YOUR TASK  ·  TEAMS OF 4–5", size=12, color=AMBER, bold=True)
tasks = [("2 min", "Classify all seven SKUs on ABC, VED, and FSN."),
         ("5 min", "For your two assigned SKUs, recommend a replenishment approach and a service target, with your reasoning."),
         ("1 min", "Name one risk your policy creates, and how you would monitor it.")]
for i, (t, d) in enumerate(tasks):
    y = 2.0 + i * 0.95
    b = box(s, 6.8, y, 0.95, 0.42, fill=AMBER, radius=0.4); shape_text(b, t, size=12, color=WHITE, bold=True, margin=0)
    text(s, 7.9, y - 0.05, 4.7, 0.9, d, size=14.5, color=NAVY)
text(s, 6.8, 4.85, 5.7, 0.35, "ASSIGNMENTS", size=11.5, color=AMBER, bold=True)
text(s, 6.8, 5.15, 5.7, 1.0, ["T1: H-100 + F-400   ·   T2: S-200 + PK-700   ·   T3: M-300 + CB-500",
                              "T4: IM-600 + H-100   ·   T5: S-200 + CB-500   ·   T6: M-300 + IM-600"],
     size=13, color=NAVY, spacing=3)
text(s, 0.6, 6.35, 12.13, 0.5, "Options: (s, Q) with EOQ · periodic review · two-bin · lot-for-lot · central pooling · last-time buy · stop / dispose",
     size=13.5, color=SLATE, italic=True)
footer(s, D, "Part 6 · Mini-case")

# =====================================================================
# 39 CASE DATA
# =====================================================================
s = D.new("""
TIMING: Keep this slide up during the 8 minutes of team work.

DATA NOTES (illustrative, internally consistent):
• Annual value = annual units × unit cost. Total across the seven SKUs = $3,844,000.
• Daily demand assumes 300 operating days.
• σ values are standard deviations of daily demand and of lead time in days.
• Months with demand counts the last 12 months. It is the FSN basis: Fast ≥ 10 months, Slow 3–9 months, Non-moving ≤ 2 months.
• Ordering cost S: $200 per order for overseas suppliers (H-100, CB-500), $80 for domestic (S-200, M-300, IM-600, PK-700), $40 for the local distributor (F-400).
• Carrying rate i = 25% per year, so H = 0.25 × unit cost.

QUICK REFERENCE FOR STUDENTS (put on the board if asked):
• z-values: 95% → 1.645, 98% → 2.054, 99% → 2.326, 99.5% → 2.576.
• σDL = √(L·σd² + d̄²·σL²).
""")
header(s, "Mini-case · Meridian Pumps", "Case data: seven SKUs")
badge_illustrative(s)
data = [["SKU", "Item", "Annual\nunits", "Unit\ncost", "Annual\nvalue", "Daily demand\nmean / σ", "Lead time (days)\nmean / σ",
         "Months with\ndemand (of 12)", "Supply & criticality notes"],
        ["H-100", "Cast pump housing", "12,000", "$85", "$1,020,000", "40 / 12", "56 / 10", "12",
         "Single overseas foundry; MOQ 2,000 (one container). No substitute: assembly stops."],
        ["S-200", "Mechanical seal kit", "30,000", "$40", "$1,200,000", "100 / 35", "21 / 3", "12",
         "Single domestic supplier. Every pump needs one; no substitute."],
        ["M-300", "5 kW motor", "6,000", "$210", "$1,260,000", "20 / 9", "14 / 1", "12",
         "Two qualified suppliers (switch ≈ 3 weeks). Shortage delays assembly; alternate models possible."],
        ["F-400", "Fastener kit", "200,000", "$0.30", "$60,000", "667 / 150", "3 / 1", "12",
         "Local distributor; same-day substitutes available."],
        ["IM-600", "Spare impeller (aftermarket)", "1,500", "$120", "$180,000", "5 / 4", "30 / 5", "9",
         "Sold from 4 regional depots. Service contracts promise 48-hour repair."],
        ["CB-500", "Legacy control board", "400", "$300", "$120,000", "Lumpy: 5 orders/yr\nof 40–120 units", "70 / 20", "5",
         "Supplier end-of-life notice: last orders within 6 months. Installed base under contract 5 more years."],
        ["PK-700", "Old-logo packaging", "1,000", "$4", "$4,000", "3 / 2", "21 / 0", "2",
         "9,000 units on hand. Brand refresh replaces this packaging in 6 months."]]
table(s, 0.45, 1.5, 12.43, data, [0.78, 1.55, 0.85, 0.7, 1.12, 1.35, 1.35, 1.1, 3.63], row_h=0.6, size=11.5,
      header_size=11, aligns=["l", "l", "r", "r", "r", "c", "c", "c", "l"])
text(s, 0.45, 6.4, 12.43, 0.55, "Assumptions: 300 operating days/yr · carrying rate 25%/yr (H = 0.25 × unit cost) · ordering cost S = $200 overseas, $80 domestic, $40 local · FSN: Fast ≥ 10 months with demand, Slow 3–9, Non-moving ≤ 2",
     size=11.5, color=SLATE, italic=True)
footer(s, D, "Part 6 · Mini-case")

# =====================================================================
# 40 CASE REVEAL 1: CLASSIFICATION
# =====================================================================
s = D.new("""
TIMING: 1:12:30–1:14 (1.5 min of the debrief). Show only after the teams have finished.

ABC (annual value, ranked):
• M-300: $1.26M, 32.8%, cumulative 32.8%
• S-200: $1.20M, 31.2%, cumulative 64.0%
• H-100: $1.02M, 26.5%, cumulative 90.5%
These three are A.
• IM-600: $180k, 4.7%, cumulative 95.2%
• CB-500: $120k, 3.1%, cumulative 98.3%
These two are B.
• F-400: $60k, 1.6%, cumulative 99.9%
• PK-700: $4k, 0.1%, cumulative 100%
These two are C.
With only seven SKUs the cut-offs are a judgement call. Accept defensible alternatives, such as IM-600 as A because of its contract exposure.

VED (judgement; accept reasoned alternatives):
• H-100 and S-200 are Vital: no substitute, and assembly stops.
• M-300 is Essential: a second source exists.
• IM-600 is Essential, arguably Vital for contract customers.
• CB-500 is Vital for the installed base under contract.
• F-400 is Desirable: same-day substitutes.
• PK-700 is Desirable.

FSN (months with demand): H-100, S-200, M-300 and F-400 are Fast (12 of 12). IM-600 (9) and CB-500 (5) are Slow. PK-700 (2) is Non-moving.

DEBRIEF QUESTION: "Which SKU would ABC alone have mismanaged?" The best answer is CB-500. It is a B item by value but Vital and end-of-life, and its biggest decision (the last-time buy) is about 5× its annual spend. A second good answer is F-400: C by value, so it gets little attention, which is fine. But it is cheap enough to hold at very high service.
""")
header(s, "Mini-case · suggested classification", "Three lenses, seven SKUs")
badge_reveal(s)
data = [["SKU", "ABC", "Share of value", "VED", "FSN", "Reading"],
        ["M-300", "A", "32.8%", "E", "F", "Biggest cash item, but a second source exists"],
        ["S-200", "A", "31.2%", "V", "F", "High value and line-critical: protect it"],
        ["H-100", "A", "26.5%", "V", "F", "Line-critical, long and erratic lead time"],
        ["IM-600", "B", "4.7%", "E/V", "S", "Contract-critical aftermarket spare at 4 depots"],
        ["CB-500", "B", "3.1%", "V", "S", "End-of-life: a one-time strategic decision"],
        ["F-400", "C", "1.6%", "D", "F", "Cheap to protect; automate it"],
        ["PK-700", "C", "0.1%", "D", "N", "Obsolete in 6 months: stop and dispose"]]
cfill = {"A": TEAL_L, "B": AMBER_L, "C": BG}
fills = {}
colors = {}
for r in range(1, 8):
    fills[(r, 1)] = cfill[data[r][1]]
    if "V" in data[r][3]:
        colors[(r, 3)] = RED
    if data[r][4] == "N":
        colors[(r, 4)] = RED
table(s, 0.6, 1.6, 12.13, data, [1.2, 0.85, 1.6, 0.9, 0.85, 6.73], row_h=0.56, size=14.5, header_size=13.5,
      aligns=["l", "c", "r", "c", "c", "l"], fills=fills, colors=colors)
text(s, 0.6, 6.15, 12.13, 0.3, "A = top ≈ 90% of value (3 SKUs) · B = next ≈ 8% · C = remainder. With few SKUs, cut-offs are a judgement call.",
     size=12, color=SLATE, italic=True)
takeaway(s, "ABC alone under-manages CB-500. Its last-time buy is worth about 5× its annual spend.",
         y=6.48, h=0.5)
footer(s, D, "Part 6 · Mini-case")

# =====================================================================
# 41 CASE REVEAL 2: POLICIES
# =====================================================================
s = D.new("""
TIMING: 1:14–1:17 (3 min of the debrief). Call on the teams assigned to H-100, CB-500 and IM-600 first, then compare their answers with the suggestions.

CALCULATIONS behind the suggested policies (i = 25%, 300 days):

H-100 (CSL 98%, z = 2.054):
σDL = √(56 × 12² + 40² × 10²) = √(8,064 + 160,000) = √168,064 ≈ 410.
SS = 2.054 × 410 ≈ 842 units (≈ $71.6k of stock, ≈ $17.9k a year to hold).
Lead-time demand = 40 × 56 = 2,240, so ROP ≈ 3,082. That exceeds Q, so trigger on inventory position.
EOQ = √(2 × 12,000 × 200 / 21.25) ≈ 475, but the 2,000-unit MOQ binds, so Q = 2,000 (one order every 50 days).
About 95% of the lead-time-demand variance comes from lead-time variability. The best lever is supplier reliability or a nearshore second source, not more stock.
Pipeline = 2,240 units ≈ $190k on the water.

S-200 (CSL 99%, z = 2.326):
σDL = √(21 × 35² + 100² × 3²) = √(25,725 + 90,000) ≈ 340.
SS ≈ 791 units. ROP ≈ 2,100 + 791 = 2,891. EOQ = √(2 × 30,000 × 80 / 10) ≈ 693.
Lead-time variability is about 78% of the variance. Push the supplier for reliability, vendor-managed inventory, or consignment stock.

M-300 (CSL 95%):
σDL = √(14 × 81 + 400 × 1) = √1,534 ≈ 39.2. SS ≈ 64. ROP ≈ 344. EOQ = √(2 × 6,000 × 80 / 52.5) ≈ 135.
This is the highest-value SKU but has a qualified second source. Tight forecasting and smaller lots are the best place to find the CFO's savings.

F-400 (CSL 99.5%, z = 2.576):
σDL ≈ 716. SS ≈ 1,843 units ≈ $553 of stock. EOQ ≈ 14,600 (about 22 days of supply).
Use a two-bin or VMI system with minimal attention.

IM-600:
At a single central point, σDL = √(30 × 16 + 25 × 25) ≈ 33.2, so SS at 95% ≈ 55 units ($6.6k). Splitting across four depots would need more, because demand per depot is lower and intermittent, and normal formulas fit poorly (use Poisson-based stock levels). Recommend pooling centrally with 24–48-hour express delivery, or one central DC plus transshipment, to honour the 48-hour promise.

CB-500:
A safety-stock formula is the wrong tool for lumpy, end-of-life demand. Frame it as a last-time buy. Five more years at about 400 a year is up to 2,000 units, or about $600k, roughly 5× its annual spend. Compare that with redesigning a replacement board, a partial buy plus a broker market, or buying back the installed base. Target service is set by the contracts. Review demand decline annually.

PK-700:
Stop replenishment. Six months of usage is about 500 units, so about 8,500 units (~$34k) become obsolete. Write down, recycle, or use internally. Free the space now.

THE CFO'S 15%: a uniform cut is the wrong answer. Savings come from M-300 lot sizes, the PK-700 write-off, and H-100 lead-time reliability (which shrinks both safety and pipeline stock). S-200 may need more safety stock, not less.
""")
header(s, "Mini-case · suggested policies", "Different items, different tools")
badge_reveal(s)
data = [["SKU", "Suggested approach", "Service target", "Key reasoning (calculations in speaker notes)"],
        ["H-100", "(s, Q) on inventory position; Q = 2,000 (MOQ binds)", "CSL 98%",
         "SS ≈ 842, ROP ≈ 3,080 > Q. ~95% of risk is lead-time variability: fix the supplier or add a nearshore source"],
        ["S-200", "(s, Q), Q ≈ 690 (EOQ); supplier VMI", "CSL 99%", "SS ≈ 790, ROP ≈ 2,890. Vital and single-sourced; lead-time variance dominates"],
        ["M-300", "(s, Q), Q ≈ 135; tight forecast review", "CSL 95%", "SS ≈ 64. Highest spend but dual-sourced: the main source of the CFO's savings"],
        ["F-400", "Two-bin or VMI; large lots (≈ 22 days)", "CSL 99.5%", "SS ≈ 1,840 units costs ≈ $550. Cheap insurance, minimal attention"],
        ["IM-600", "Pool centrally + 48-h express; Poisson base stock", "CSL 95% (central)", "Low, intermittent demand per depot; pooling cuts total SS"],
        ["CB-500", "Last-time buy decision vs. redesign", "Set by contracts", "Normal SS formula is the wrong tool. Up to ≈ 2,000 units (≈ $600k) over 5 years"],
        ["PK-700", "Stop replenishing; write down excess", "None", "≈ 500 units used in 6 months, ≈ 8,500 (≈ $34k) obsolete"]]
table(s, 0.45, 1.5, 12.43, data, [0.9, 3.65, 1.6, 6.28], row_h=0.6, size=12.5, header_size=12.5,
      fills={(r, 0): BG for r in range(1, 8)})
takeaway(s, "Do not cut 15% uniformly. Free cash where it is cheap, protect where shortages are costly.",
         y=6.42, h=0.5)
footer(s, D, "Part 6 · Mini-case")

# =====================================================================
# 42 METRICS DASHBOARD
# =====================================================================
s = D.new("""
TIMING: 1:17–1:19 (2 min).

DEFINITIONS AND PITFALLS:
• Inventory turns = cost of goods sold ÷ average inventory (at cost). Days of supply (days inventory outstanding, DIO) = average inventory ÷ average daily COGS ≈ 365 ÷ turns. Value inventory consistently, at cost and with the same averaging method.
• Fill rate: say whether it is measured by unit, order line, or complete order. Order fill rate is the strictest and closest to what customers experience.
• Stockout rate: the percentage of SKU-locations (or replenishment cycles) with zero stock. It shows the breadth of availability but not its depth. Pair it with fill rate or lost-sales estimates.
• Forecast error: MAPE or weighted MAPE (WMAPE) measures magnitude. Bias (mean error) and the tracking signal measure direction. Consistent over-forecasting inflates stock. Consistent under-forecasting starves it. Measure at the level where decisions are made: SKU-location, at the lead-time horizon.
• Obsolete and slow-moving stock: the percentage of inventory value with no movement in X days (for example, 180+). It is a leading indicator of write-downs.

KEY MESSAGE: Any single metric can be gamed. Turns improve if you cut safety stock on A items while service collapses. Fill rate improves if you over-stock. Read metrics in pairs, and segment them by classification. A single average across 20,000 SKUs hides the mix.

ASK (15 seconds): "Which metric would you put in a buyer's bonus, and what would they do to game it?"
""")
header(s, "Managerial implementation", "Monitor with a balanced set of metrics, never just one")
data = [["Metric", "Definition", "What it signals", "Watch out / pair with"],
        ["Inventory turns", "COGS ÷ average inventory (at cost)", "Capital efficiency", "Rises if you starve service → pair with fill rate"],
        ["Days of supply", "Average inventory ÷ average daily COGS (≈ 365 ÷ turns)", "Cash tied up, coverage",
         "Averages hide SKU mix → segment by class"],
        ["Fill rate", "Demand met from stock ÷ total demand (unit, line, or order)", "Customer experience",
         "State the unit; pair with backorder age"],
        ["Stockout rate", "% of SKU-locations (or cycles) with zero stock", "Breadth of availability",
         "Says nothing about volume lost → pair with fill rate"],
        ["Forecast error", "WMAPE (magnitude) and bias / tracking signal (direction)", "Quality of planning input",
         "Bias inflates or starves stock; measure at lead-time horizon"],
        ["Obsolete / slow-moving", "% of value with no movement in 180+ days", "Future write-downs",
         "Can grow while turns look healthy"]]
table(s, 0.6, 1.6, 12.13, data, [2.2, 3.85, 2.3, 3.78], row_h=0.64, size=13, header_size=13.5,
      fills={(r, 0): TEAL_L for r in range(1, 7)})
takeaway(s, "Every metric can be gamed alone. Read them in pairs (efficiency against service) and by segment.", y=6.28, h=0.6)
footer(s, D, "Part 6 · Performance management")

# =====================================================================
# 43 METRICS INTERPLAY & GOVERNANCE
# =====================================================================
s = D.new("""
TIMING: 1:19–1:21 (2 min).

THE 2×2: plot each segment (for example, an ABC × VED cell, or a product family) on turns against fill rate.
• Top-right (high turns, high fill rate): lean and reliable. This is the goal, usually reached through shorter lead times and better forecasts, not just less stock.
• Top-left (low turns, high fill rate): buying service with cash. Is the service target justified by the critical ratio?
• Bottom-right (high turns, low fill rate): starved. Inventory has been cut below what the uncertainty requires, which is the typical result of a blunt "cut 15%" mandate.
• Bottom-left (low turns, low fill rate): wrong stock in the wrong place. Fix the forecast, the mix, and the deployment (pooling and positioning).

GOVERNANCE CADENCE:
• Weekly: exceptions such as stockouts, items below ROP with no open order, expedites, and supplier lead-time slips.
• Monthly: sales and operations planning (S&OP) review of KPIs by segment and of forecast bias.
• Quarterly: re-run the ABC, VED and FSN classifications. Re-estimate σd, L, σL, S and H. Revisit service targets.
• Event-driven: new product, end-of-life, supplier change, or disruption. Revise immediately, without waiting for the cycle.

MISCONCEPTION: "Set the parameters once in the ERP and forget them." Stale σ and lead-time values are among the most common sources of chronic excess stock and stockouts at the same time.
""")
header(s, "Managerial implementation", "Metrics pull in opposite directions, so govern them deliberately")
qx, qy, qw, qh = 1.25, 1.75, 2.8, 1.95
quads = [(0, 0, "Buying service with cash", "Is the target justified?", AMBER_L, AMBER),
         (1, 0, "Lean and reliable", "The goal: shorter lead times, better forecasts", TEAL_L, TEAL),
         (0, 1, "Wrong stock, wrong place", "Fix forecast, mix, deployment", RED_L, RED),
         (1, 1, "Starved", "Cut below what uncertainty requires", RED_L, RED)]
for cx, cy, t, d, f, c in quads:
    x = qx + cx * (qw + 0.08); y = qy + cy * (qh + 0.08)
    box(s, x, y, qw, qh, fill=f)
    text(s, x + 0.2, y + 0.15, qw - 0.4, qh - 0.3, [(t, {"size": 17, "bold": True, "color": c}), (d, {"size": 13.5, "color": INK})],
         spacing=4, anchor="m", align="c")
line(s, qx, qy + 2 * qh + 0.2, qx + 2 * qw + 0.08, qy + 2 * qh + 0.2, color=NAVY, width=1.5, arrow=True)
text(s, qx, qy + 2 * qh + 0.25, 2 * qw, 0.35, "Inventory turns (efficiency) →", size=13, color=NAVY, bold=True, align="c")
line(s, qx - 0.2, qy + 2 * qh + 0.08, qx - 0.2, qy, color=NAVY, width=1.5, arrow=True)
tb = text(s, -0.55, 3.45, 2.6, 0.35, "Fill rate (service) →", size=13, color=NAVY, bold=True, align="c")
tb.rotation = -90
box(s, 7.45, 1.6, 5.28, 4.5, fill=NAVY)
text(s, 7.7, 1.7, 4.8, 0.35, "GOVERNANCE CADENCE", size=12, color=TEAL_M, bold=True)
cad = [("Weekly", "Exceptions: stockouts, items below ROP with no order, expedites, lead-time slips"),
       ("Monthly", "S&OP: KPIs by segment, forecast bias, service against target"),
       ("Quarterly", "Re-classify ABC / VED / FSN; re-estimate σ, L, S, H; revisit targets"),
       ("Event-driven", "New product, end-of-life, supplier change, disruption: revise now")]
for i, (t, d) in enumerate(cad):
    y = 2.1 + i * 0.98
    text(s, 7.7, y, 1.5, 0.9, t, size=15, color=AMBER, bold=True)
    text(s, 9.2, y, 3.4, 0.9, d, size=13.5, color=WHITE)
takeaway(s, "Plot segments on turns against service. Stale planning parameters cause excess stock and stockouts at once.",
         y=6.28, h=0.6)
footer(s, D, "Part 6 · Performance management")

# =====================================================================
# 44 EXECUTIVE DECISION FRAMEWORK
# =====================================================================
s = D.new("""
TIMING: 1:21–1:23 (2 min).

SAY: "Here is the whole session in one sequence. Every tool from today sits in one of these six steps."

1. CLASSIFY the item. ABC, VED and FSN decide how much attention it gets and what service it deserves.
2. IDENTIFY uncertainty and cost drivers: σd, L, σL, S, H, Cu and Co. Ask whether demand is smooth, lumpy, seasonal or end-of-life. What dominates the variance: demand or supply?
3. CHOOSE a replenishment policy: EOQ with (s, Q), periodic review, lot-for-lot, quantity discounts, capacity-constrained lots, pooling or positioning, a last-time buy, or stop.
4. SET service targets. Choose the metric (CSL or fill rate) and use the critical ratio for the level. Differentiate by segment.
5. MONITOR performance: turns, days of supply, fill rate, stockouts, forecast bias, and aged stock, read in pairs.
6. REVISE as conditions change. Re-classify, re-estimate, and re-locate. Disruptions and life-cycle shifts trigger an immediate revision.

The loop back to step 1 matters most. Inventory policy is a continuing process, not a one-time calculation.

ASK (optional): "Which step does your organisation skip?" Step 2 (using stale σ and lead-time values) and step 6 are the usual answers.
""", key="framework")
header(s, "Executive decision framework", "From item economics to a living inventory policy")
steps = [("1", "Classify the item", "ABC · VED · FSN", "Where should attention and service go?"),
         ("2", "Identify uncertainty & cost drivers", "σd · L · σL · S · H · Cu · Co", "What drives risk and cost?"),
         ("3", "Choose a replenishment policy", "(s, Q) · periodic · L4L · discounts · pooling", "How much, when, and where?"),
         ("4", "Set service targets", "CSL vs. fill rate · critical ratio", "What service do the economics justify?"),
         ("5", "Monitor performance", "Turns · DOS · fill rate · bias · aged stock", "Are the trade-offs still right?"),
         ("6", "Revise as conditions change", "Re-classify · re-estimate · re-locate", "What has changed?")]
cols = [NAVY, "16406B", "1F5F80", TEAL, "2C8F8F", AMBER]
w = 2.08
for i, (n, t, tools, q) in enumerate(steps):
    x = 0.45 + i * (w - 0.02)
    chevron(s, x, 1.65, w + 0.12, 0.85, cols[i], f"{n}", size=22, first=(i == 0))
    box(s, x + 0.05, 2.65, w - 0.15, 3.0, fill=BG)
    text(s, x + 0.15, 2.72, w - 0.35, 0.95, t, size=15.5, color=NAVY, bold=True, line=0.95)
    text(s, x + 0.15, 3.7, w - 0.35, 0.9, tools, size=12.5, color=cols[i], bold=True)
    text(s, x + 0.15, 4.6, w - 0.35, 1.0, q, size=13, color=SLATE, italic=True)
line(s, 12.45, 5.68, 12.45, 5.82, color=AMBER, width=1.75)
line(s, 12.45, 5.82, 0.9, 5.82, color=AMBER, width=1.75, dash=True)
line(s, 0.9, 5.82, 0.9, 5.68, color=AMBER, width=1.75, arrow=True)
text(s, 3.5, 5.86, 6.3, 0.35, "Loop back: inventory policy is a process, not a one-time calculation", size=12, color=AMBER,
     bold=True, align="c")
takeaway(s, "The formulas are steps 2 to 4. Most value is lost in steps 1, 5 and 6, where judgement and governance live.",
         y=6.28, h=0.6)
footer(s, D, "Part 6 · Decision framework")

# =====================================================================
# 45 KEY TAKEAWAYS
# =====================================================================
s = D.new("""
TIMING: 1:23–1:24 (1 min). Read the takeaways briskly. Students will have the deck.

Each takeaway maps to a learning objective:
• Functions and costs → objective 1
• Classification → objective 2
• EOQ and lot sizing → objective 3
• Reorder point and safety stock → objective 4
• Service metrics → objective 5
• Pooling → objective 6
• Policy fit → objective 7
""")
header(s, "Key takeaways", "Seven ideas to carry into any inventory decision")
tk = [("Every unit needs a reason", "Name the function (cycle, safety, anticipation, pipeline) before you cut it."),
      ("Classify before you calculate", "Money (ABC), consequence (VED), movement (FSN). Control ≠ service."),
      ("EOQ is robust, not literal", "Flat cost curve, √ scaling. Price breaks and capacity change the objective."),
      ("Trigger on inventory position", "ROP = lead-time demand + safety stock. Long lead times need IP."),
      ("Service is convex and has definitions", "95% → 99% costs +41% SS here. CSL ≠ fill rate."),
      ("Pooling is conditional", "Correlation, response time, freight, and concentration risk decide."),
      ("Fit the policy to the item", "Then govern with paired metrics and revise as conditions change.")]
for i, (t, d) in enumerate(tk):
    col, row = (0, i) if i < 4 else (1, i - 4)
    x = 0.6 + col * 6.2; y = 1.6 + row * 1.15
    b = box(s, x, y + 0.1, 0.55, 0.55, fill=TEAL if i < 6 else AMBER, shape=MSO_SHAPE.OVAL)
    shape_text(b, str(i + 1), size=16, color=WHITE, bold=True, margin=0)
    text(s, x + 0.75, y, 5.25, 1.05, [f"**{t}**", (d, {"size": 14, "color": SLATE})], size=17, color=NAVY, spacing=1)
footer(s, D, "Wrap-up")

# =====================================================================
# 46 CLOSING DISCUSSION
# =====================================================================
s = D.new("""
TIMING: 1:24–1:28 (4 min). Take one or two answers per question. If time is short, pick question 4 and assign the rest as a written reflection (about 300 words).

SUGGESTED POINTS:

1. CASH FLOW. A one-off inventory reduction releases cash once. It is not a recurring saving, though holding costs fall every year after. Ask where the cut comes from. Cutting cycle stock through setup or lot-size changes is sustainable. Cutting safety stock without reducing uncertainty just converts holding cost into stockout cost. Pipeline cuts need shorter flows. Watch for supplier-financed tactics such as stretched payables, which move cash without changing inventory risk.

2. CUSTOMER EXPERIENCE. Customers feel order fill rate and delivery time, not cycle-service level. A 95% fill rate per line on a 10-line order gives roughly 0.95^10 ≈ 60% complete orders if line stockouts are independent. That is a powerful argument for measuring at the order level. Differentiate by customer and product: not every SKU needs 99%.

3. RESILIENCE. Safety stock covers routine variability, not disruptions. Resilience needs strategic buffers for Vital items with concentrated supply, dual sourcing, visibility, and network design (avoiding a single central DC for critical items). Resilience has a cost, so treat it like insurance: price the expected disruption loss against the premium (the holding cost of the buffer).

4. INTEGRATIVE. Plausible answers: the first-year saving is real but one-time. If the cut lands on A-Vital items, stockouts, expediting, and lost contracts can exceed the saving within a year, and disruption exposure rises sharply. The bonus metric (turns or days of supply) should be paired with fill rate and aged stock, and segmented by item class.

CLOSE: "Inventory decisions are strategy decisions measured in units. The models give you the trade-offs. Judgement decides which trade-offs to make."
""", key="close")
header(s, "Closing discussion", "Inventory decisions are strategy decisions measured in units")
badge_activity(s, "DISCUSSION  ·  4 MIN")
qs = [("Cash flow", NAVY, "Inventory reduction releases cash once. When is it a sustainable gain, and when does it just move cost into stockouts?"),
      ("Customer experience", TEAL, "Customers feel order fill rate, not cycle-service level. How should service targets differ across customers and products?"),
      ("Resilience", RED, "Safety stock covers routine variability, not disruption. Which items deserve strategic buffers, and how would you justify the cost?")]
for i, (t, c, q) in enumerate(qs):
    x = 0.6 + i * 4.08
    box(s, x, 1.6, 3.95, 3.15, fill=WHITE, line=LINE)
    box(s, x, 1.6, 3.95, 0.08, fill=c)
    text(s, x + 0.25, 1.8, 3.5, 0.45, t.upper(), size=13, color=c, bold=True)
    text(s, x + 0.25, 2.25, 3.5, 2.45, q, size=16, color=NAVY)
box(s, 0.6, 4.95, 12.13, 1.85, fill=AMBER_L)
text(s, 0.85, 5.05, 11.7, 1.7, [("INTEGRATIVE QUESTION", {"size": 12, "color": AMBER, "bold": True}),
                                ("A CEO's bonus is tied to inventory turns. She cuts safety stock 30% across the board. Using today's tools, "
                                 "predict what happens to cash, customers, and resilience over the next 18 months.", {"size": 17})],
     size=17, color=NAVY, spacing=4, anchor="m")
footer(s, D, "Wrap-up")

# =====================================================================
# 47 APPENDIX FORMULA SHEET
# =====================================================================
s = D.new("""
APPENDIX: reference only. Do not present. Students can use it for revision and for the mini-case.

Additional formulas not shown on the main slides:
• Economic production quantity: Q* = √(2DS / (H(1 − d/p))), where p is the production rate and d the demand rate (same time units).
• Periodic review (order-up-to level), with review period R: S_up = d̄(R + L) + z·σd·√(R + L).
• Excel functions: z = NORM.S.INV(CSL). Standard normal loss G(z) = NORM.S.DIST(z,FALSE) − z*(1 − NORM.S.DIST(z,TRUE)).
""", key="formulas")
header(s, "Appendix · formula sheet", "Reference for revision and the mini-case")
rows = [("EOQ", "Q* = √(2DS / H)", "D annual demand; S cost per order; H holding cost per unit-year (= i × C)"),
        ("Total relevant cost", "TRC = (D/Q)·S + (Q/2)·H", "Excludes purchase cost unless price depends on Q"),
        ("Quantity discount", "TC = C·D + (D/Q)·S + (Q/2)·i·C", "Evaluate EOQ per tier; move infeasible Q to the break point"),
        ("EPQ", "Q* = √(2DS / (H(1 − d/p)))", "p = production rate; d = demand rate"),
        ("Inventory position", "IP = on-hand + on-order − backorders", "Order Q when IP ≤ ROP"),
        ("Reorder point", "ROP = d̄·L + SS", "Same time units for d̄ and L"),
        ("Lead-time demand σ", "σDL = √(L·σd² + d̄²·σL²)", "Reduces to σd·√L when lead time is constant"),
        ("Safety stock", "SS = z·σDL", "z = NORM.S.INV(CSL): 90% 1.282 · 95% 1.645 · 99% 2.326"),
        ("Fill rate", "FR = 1 − σDL·G(z) / Q", "G(z) = φ(z) − z(1 − Φ(z)), standard normal loss"),
        ("Periodic review", "Order-up-to = d̄(R + L) + z·σd·√(R + L)", "R = review period"),
        ("Critical ratio", "CSL* = Cu / (Cu + Co)", "Cu = cost per unit short; Co = cost per unit excess"),
        ("Risk pooling", "σcentral = σ·√(N + N(N − 1)ρ)", "Independent (ρ = 0): SS falls by 1/√N"),
        ("Turns / days of supply", "Turns = COGS ÷ avg inventory; DOS ≈ 365 ÷ turns", "Value inventory at cost")]
data = [["Concept", "Formula", "Notes"]] + [list(r) for r in rows]
table(s, 0.6, 1.5, 12.13, data, [2.4, 4.6, 5.13], row_h=0.37, size=12, header_size=12.5,
      fills={(r, 0): TEAL_L for r in range(1, len(data))})
footer(s, D, "Appendix")

# =====================================================================
# 48 REFERENCES & CREDITS
# =====================================================================
s = D.new("""
APPENDIX: references and image credits.

All numerical examples in this deck (Northline Outdoor, the EOQ item, the four-region pooling example, and Meridian Pumps) are illustrative and constructed for teaching. They are not empirical data.

The cited works are the classic sources for the models discussed. Silver, Pyke and Thomas is a comprehensive textbook treatment of all the formulas used here, including the loss-function fill-rate formula and periodic review.
""", key="refs")
header(s, "Appendix · references and credits", "Sources for the models, and image credits")
text(s, 0.6, 1.6, 7.3, 0.35, "FOUNDATIONAL SOURCES", size=12, color=TEAL, bold=True)
refs = ["Harris, F. W. (1913). How many parts to make at once. *Factory, The Magazine of Management*, 10(2), 135–136.",
        "Clark, A. J., & Scarf, H. (1960). Optimal policies for a multi-echelon inventory problem. *Management Science*, 6(4), 475–490.",
        "Eppen, G. D. (1979). Effects of centralization on expected costs in a multi-location newsboy problem. *Management Science*, 25(5), 498–501.",
        "Silver, E. A., Pyke, D. F., & Thomas, D. J. (2017). *Inventory and Production Management in Supply Chains* (4th ed.). CRC Press."]
text(s, 0.6, 1.95, 7.3, 3.6, [(r.replace("*", ""), {"bullet": True}) for r in refs], size=14, spacing=10)
box(s, 8.25, 1.6, 4.48, 3.95, fill=BG)
text(s, 8.45, 1.7, 4.1, 0.35, "IMAGE CREDITS (WIKIMEDIA COMMONS)", size=12, color=TEAL, bold=True)
text(s, 8.45, 2.05, 4.1, 3.45, [("Empty supermarket shelves (2020): Maksym Kozlenko, CC BY-SA 4.0", {"bullet": True}),
                                ("Warehouse shelving: Shixart1985, CC BY 2.0", {"bullet": True}),
                                ("Container cranes, Port of Oakland: Cullen328, CC BY-SA 4.0", {"bullet": True}),
                                ("Cabela's distribution centre, Prairie du Chien: Wikideas1, CC0", {"bullet": True})],
     size=13, spacing=8)
box(s, 0.6, 5.75, 12.13, 0.85, fill=AMBER_L)
text(s, 0.85, 5.75, 11.7, 0.85, "**Data note.** All company names, numbers, and cases in this deck are illustrative and were constructed for teaching. They are not empirical findings.",
     size=14.5, color=NAVY, anchor="m")
footer(s, D, "Appendix")

out = os.path.join(os.path.dirname(__file__), "..", "Inventory_Planning_and_Control_MBA_Lecture.pptx")
D.save(out)
print("slides:", D.n, "->", os.path.abspath(out))
