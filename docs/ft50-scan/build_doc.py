"""Builds the FT50 research-opportunity scan as a Word document.

Formatting rules applied throughout:
  - Times New Roman 12 pt for every paragraph, table cell and caption
  - all headings in bold and italics
  - every table, figure and picture carries a source line in italics
"""

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT_NAME = "Times New Roman"
FONT_SIZE = Pt(12)

doc = Document()

# ---------------------------------------------------------------- base styles
for style_name in ("Normal", "List Bullet", "List Number", "Caption"):
    try:
        st = doc.styles[style_name]
    except KeyError:
        continue
    st.font.name = FONT_NAME
    st.font.size = FONT_SIZE
    st.font.color.rgb = RGBColor(0, 0, 0)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), FONT_NAME)

normal = doc.styles["Normal"]
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)


def _fmt(run, bold=False, italic=False):
    run.font.name = FONT_NAME
    run.font.size = FONT_SIZE
    run.font.bold = bold
    run.font.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), FONT_NAME)
    return run


def para(text="", style=None, bold=False, italic=False, align=None,
         space_before=0, space_after=6, indent=None):
    p = doc.add_paragraph(style=style)
    if text:
        _fmt(p.add_run(text), bold=bold, italic=italic)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if align is not None:
        p.alignment = align
    if indent is not None:
        p.paragraph_format.left_indent = Inches(indent)
    return p


def H(text, level=1):
    """Heading, bold and italic, Times New Roman 12."""
    before = {0: 0, 1: 14, 2: 10, 3: 8}[level]
    p = para(text, bold=True, italic=True, space_before=before, space_after=6)
    if level == 0:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def P(text):
    return para(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY)


def B(items):
    for it in items:
        para(it, style="List Bullet", space_after=2)


def N(items):
    for it in items:
        para(it, style="List Number", space_after=2)


def quote(text):
    p = para(text, italic=True, indent=0.4, space_before=4, space_after=8)
    return p


def caption(text):
    """Table or figure title, bold and italic."""
    return para(text, bold=True, italic=True, space_before=10, space_after=4)


def source(text):
    """Source heading and note, in italics."""
    return para(text, italic=True, space_before=2, space_after=12)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        p = hdr[i].paragraphs[0]
        _fmt(p.add_run(h), bold=True)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            p = cells[i].paragraphs[0]
            _fmt(p.add_run(str(val)))
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Inches(w)
    return t


def figure(path, width=6.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.add_run().add_picture(path, width=Inches(width))
    return p


# =============================================================== front matter
H("FT50 Research-Opportunity Scan across Strategy, Supply Chain Management, "
  "Marketing Psychology, Circular Economy and ESG", level=0)

P("Research date 4 September 2026. The evidence window runs from 2023 to 2026, "
  "with emphasis on 2024 to 2026. The geographic focus is Asia, and India is "
  "treated as a feasible empirical site. The aim is a theory-driven FT50 "
  "submission rather than one more paper about ESG in India.")

P("One timing qualification matters from the outset. A four-month horizon is "
  "realistic for research execution and submission. It is not realistic for "
  "assured FT50 publication, because even journals with fast first-review "
  "cycles normally require several revision rounds.")

H("Guiding principle", level=1)
P("The paper should not ask merely whether sustainability monitoring works. It "
  "should explain when visibility changes incentives, when capability support "
  "changes feasibility, and why the two together decide whether observed "
  "compliance becomes substantive transformation.")

# ==================================================================== 1
H("1. The FT50 population has changed, so the 2026 list should be used", 1)

P("Many FT50 lists still circulating online are out of date, which matters "
  "directly for target selection. The Financial Times revised the list in "
  "April 2026, its first major revision since 2016. Three journals were added "
  "and three were removed.")

caption("Table 1. Changes to the FT50 in the April 2026 revision")
table(
    ["Journals added", "Journals removed"],
    [
        ["Academy of Management Annals", "Human Relations"],
        ["American Sociological Review", "Journal of Business Ethics"],
        ["Psychological Science", "Organization Studies"],
    ],
    widths=[3.1, 3.1],
)
source("Source. Compiled from the Financial Times FT50 journal page "
       "(https://www.ft.com/ft50-journals) and the Singapore Management "
       "University library guide of August 2026 "
       "(https://library.smu.edu.sg/topics-insights/updating-your-ft50-search-"
       "strategies-verified-issns-literature-search-scopus-and). Content was "
       "rephrased for compliance with licensing restrictions.")

P("The revised list still contains 50 journals and spans management, "
  "accounting, economics, finance, marketing, operations and information "
  "systems, organizational behaviour and human resources, entrepreneurship, "
  "strategy and international business. The Singapore Management University "
  "guide also supplies verified ISSNs for database searching, which matters "
  "because title-only searches return false matches.")

H("Direct implication for the research agenda", 2)
P("Journal of Business Ethics and Organization Studies should no longer be "
  "treated as FT50 targets, even though many older papers and institutional "
  "web pages still classify them that way. The addition of Psychological "
  "Science helps the marketing-psychology strand only in a limited sense. That "
  "outlet is not a general marketing journal, so it expects a psychological "
  "phenomenon of genuine importance rather than an applied sustainability "
  "study.")

# ==================================================================== 2
H("2. Which FT50 journals actually fit this agenda", 1)

P("The relevant part of the 2026 list can be sorted by how well each outlet "
  "matches the combination of strategy, supply chains, consumer psychology, "
  "circularity and ESG.")

caption("Table 2. Fit between FT50 outlets and the proposed research agenda")
table(
    ["Journal", "Fit", "Reason"],
    [
        ["Management Science", "Very high",
         "Strategy, sustainability, supply chains, decisions and causal "
         "inference, drawing on economics, psychology and operations"],
        ["Journal of Operations Management", "Very high",
         "Supply chains, operations, sustainability and circular economy, "
         "with empirical and analytical work both welcome"],
        ["Strategic Management Journal", "Very high",
         "Strategy, climate, capabilities, innovation, adaptation and "
         "organizational response"],
        ["Organization Science", "Very high",
         "Organizations, networks, technology, innovation, Global South "
         "settings and diverse methods"],
        ["Journal of International Business Studies", "Very high",
         "Asian and global value chain settings, international supply "
         "chains, sustainability and institutional heterogeneity"],
        ["Journal of Marketing", "Very high on the marketing side",
         "Sustainability, stakeholders, market consequences, experiments "
         "and field studies"],
        ["Journal of Marketing Research", "Very high for experiments and ML",
         "Marketing methods, quantitative research and computational "
         "approaches"],
        ["Journal of the Academy of Marketing Science", "Very high",
         "Consumer and marketing theory, AI, sustainability, measurement "
         "and empirical work"],
        ["Journal of Consumer Research", "High",
         "Consumer psychology and theoretically rich experimentation"],
        ["Journal of Consumer Psychology", "High",
         "Stronger fit for psychological mechanisms than for managerial "
         "sustainability alone"],
        ["Journal of Management Studies", "High",
         "Sustainability, strategy, institutions, paradox and qualitative "
         "theory work"],
        ["Academy of Management Journal", "High",
         "Empirical theory testing and building across qualitative, "
         "quantitative, experimental and mixed designs"],
        ["Academy of Management Review", "High for theory only",
         "Suited to a genuinely new theoretical model and unsuited to a "
         "conventional empirical study"],
        ["Academy of Management Annals", "High for synthesis",
         "Suited to theory-integrating reviews rather than a new primary "
         "dataset"],
        ["Marketing Science", "High but method-specific",
         "Quantitative modelling, consumer decisions, platforms, pricing "
         "and sustainability"],
        ["Production and Operations Management", "High",
         "Explicit coverage of operations and supply chain management, "
         "including sustainability"],
        ["Manufacturing and Service Operations Management", "High",
         "Strong operations fit, with current interest in developing "
         "economies and SDG-related problems"],
        ["Research Policy", "High for innovation and climate",
         "Attractive for green innovation, transition and technology "
         "questions"],
        ["MIS Quarterly and Journal of Management Information Systems",
         "Moderate to high",
         "Appropriate only when digitalization, AI or data is central "
         "rather than decorative"],
    ],
    widths=[1.9, 1.4, 3.0],
)
source("Source. Author's assessment based on the official scope statements, "
       "editorial statements and recent article lists of the journals cited in "
       "the reference list. Content was rephrased for compliance with "
       "licensing restrictions.")

H("Outlets that are less suitable for this agenda", 2)
P("The finance and economics outlets in the FT50, such as Journal of Finance, "
  "Journal of Financial Economics, Review of Financial Studies, American "
  "Economic Review, Quarterly Journal of Economics and Econometrica, are not "
  "sensible targets unless the central question becomes a genuine finance or "
  "economics question. The same logic applies to the accounting outlets, "
  "namely Accounting Review, Journal of Accounting Research, Accounting, "
  "Organizations and Society and Review of Accounting Studies. They fit only "
  "when reporting, disclosure or audit becomes the theoretical core rather "
  "than one more ESG variable.")

# ==================================================================== 3
H("3. What the leading relevant journals are explicitly looking for", 1)

H("Management Science", 2)
P("Management Science is arguably the most interesting FT50 outlet for this "
  "intersection. Its submission guidelines cover strategy, entrepreneurship, "
  "innovation, technology and organizations alongside the functional areas of "
  "marketing and operations. The journal accepts both normative and "
  "descriptive work and draws on economics, psychology, sociology, statistics "
  "and computer science.")

P("The current editorial statement for the Strategy department is more "
  "specific still. It names sustainability, stakeholder engagement, nonmarket "
  "strategy, governance, purpose and new strategic challenges as relevant "
  "questions, and it welcomes a range of methods.")

P("One recent precedent is especially informative. A 2026 Management Science "
  "field experiment with smallholder farmers in India examined how relational "
  "investments shape supplier cooperation in value chain decarbonization. That "
  "is unusually strong evidence that a supplier-level causal design run in "
  "India can be credible at this journal.")

H("Journal of Operations Management", 2)
P("Journal of Operations Management is a natural fit because its mission "
  "covers product and process design, operations and supply chains, and "
  "because it welcomes any research paradigm. Recent issues show a clear "
  "sustainability and circularity agenda, including closed-loop supply chains "
  "and remanufacturing, circular economy configurations, carbon neutrality and "
  "Scope 3 emissions, environmental disclosure in global manufacturing supply "
  "networks, and supplier responses to institutional complexity.")

P("The editorial on closed-loop supply chains carries one warning that matters "
  "here. Circular economy researchers should not simply relabel existing "
  "remanufacturing and reverse-logistics knowledge as circular economy. The "
  "journal wants work that identifies what is genuinely different under "
  "circularity, which rules out a large share of current submissions in this "
  "space.")

H("Strategic Management Journal", 2)
P("Strategic Management Journal states an unusually broad openness. It "
  "welcomes theory development and testing, interesting phenomena, "
  "replication, qualitative research, computational models, mathematical "
  "models, datasets and emerging research lines. It also accepts papers that "
  "report an absence of statistical support, which signals tolerance for "
  "theoretically informative null results.")

P("Recent work at the journal treats climate exposure as a strategic problem "
  "in its own right. One 2025 paper built a global dataset linking the "
  "physical climate exposure of firms to their adaptation strategies. The "
  "wider strategy debate has also become explicit about planetary boundaries, "
  "cross-level interaction and temporality, rather than treating "
  "sustainability as one more firm-level performance variable.")

H("Editorial implication for framing", 3)
P("A paper built on the chain from ESG capability to sustainability "
  "performance to competitive advantage is now almost certainly too generic. A "
  "stronger strategy paper asks which organizational mechanism changes when "
  "firms face an environmental problem whose consequences appear outside the "
  "firm's time horizon or outside its organizational boundary.")

# ==================================================================== 4
H("4. Organization Science", 1)
P("Organization Science publishes fundamental research on organizations, "
  "processes, structures, technology, identities, forms and people. It "
  "welcomes several disciplines, multiple levels of analysis and diverse "
  "methods.")

P("Its Global South special issue of 2025 and 2026 is especially relevant to "
  "an Asian focus. The call included Asia, India and China explicitly, and "
  "invited varied methods while holding submissions to the same theoretical "
  "standard as regular papers. The deadline for that call has passed, so it "
  "should be read as evidence of editorial openness rather than as an "
  "available outlet.")

P("A recent editorial on artificial intelligence shows the same willingness to "
  "engage with large institutional and organizational transformations rather "
  "than incremental technology-adoption questions.")

# ==================================================================== 5
H("5. Journal of International Business Studies", 1)
P("Journal of International Business Studies becomes attractive when the Asian "
  "setting is theoretically relevant rather than a sampling convenience. The "
  "relevant hooks are global value chains, multinational enterprises, "
  "institutional heterogeneity, cross-border supply networks, "
  "internationalization and geopolitical variation.")

P("Three recent papers illustrate the opening. One examines small-world "
  "structures within global supply chains and their implications for the ESG "
  "controversies of multinational enterprises, using Fortune 500 data from "
  "2010 to 2019. A second addresses the global sourcing of green products. A "
  "third, published in July 2026, links global value chain upgrading to "
  "regulation, private governance and supplier compliance. Taken together they "
  "show a clear opening for work on sustainability, global value chains and "
  "Asia.")

# ==================================================================== 6
H("6. The marketing outlets", 1)

H("Journal of Marketing", 2)
P("The editorial mission of Journal of Marketing centres on real-world "
  "marketing questions that are useful to scholars, managers, policymakers, "
  "consumers and wider societal stakeholders. The current agenda aligns "
  "closely with a sustainability interest.")

P("The special issue on better marketing for a better world covers "
  "sustainability and climate alongside social empowerment and other societal "
  "challenges, and it accepts lab experiments, field experiments, archival "
  "analysis and ethnography. A further current call asks researchers to move "
  "beyond the consumer and firm dyad and to study tensions among multiple "
  "stakeholders. That points to a promising design combining consumer, firm, "
  "supplier and societal stakeholder rather than green purchase intention "
  "alone.")

H("Journal of Marketing Research", 2)
P("Journal of Marketing Research suits experimental and computational work. "
  "Its stated mission covers marketing research concepts, methods and "
  "applications. A 2026 editorial welcomes the growth of qualitative work at "
  "the journal, so it should not be read as an exclusively quantitative "
  "outlet. Recent articles include deep learning for product design, field "
  "experiments, consumer search, AI-assisted methods and multimedia data.")

H("Journal of the Academy of Marketing Science", 2)
P("Journal of the Academy of Marketing Science has become an active home for "
  "work combining AI, consumer behaviour and measurement. Recent papers cover "
  "generative AI, influencer marketing, virtual influencers, consumer "
  "engagement and configurational approaches.")

P("One 2026 methodological paper matters directly for any scale-development "
  "plan. It argues that scale development often overemphasises empirical "
  "procedure while underdeveloping the theoretical basis of the construct, and "
  "it proposes a six-stage process covering construct specification, item "
  "development, dimensional assessment, scale assessment and generalizability. "
  "The journal is therefore receptive to a strong scale and markedly less "
  "receptive to a weak one.")

H("Journal of Consumer Research", 2)
P("Journal of Consumer Research welcomes empirical, theoretical and "
  "methodological consumer research spanning psychology, marketing, sociology, "
  "economics and anthropology, with an academic rather than managerial "
  "orientation. Its current environment engages heavily with generative AI and "
  "other emerging consumer phenomena, and the review process is "
  "double-anonymized and developmental. A sustainability paper submitted there "
  "must be consumer-psychology theory rather than managerial sustainability.")

# ==================================================================== 7
H("7. What the recent literature is actually doing", 1)

P("The evidence base for this scan is a topic-filtered scan of publisher pages "
  "covering recent papers, mainly from 2024 to 2026, across the directly "
  "relevant FT50 journals. It does not pretend to be a complete Scopus or Web "
  "of Science corpus.")

H("Sampling rule", 2)
P("A paper entered the scan when all of the following conditions held.")
N([
    "It appeared in a journal on the 2026 FT50 list.",
    "It was published or available online first mainly during 2024 to 2026.",
    "It related substantively to sustainability, ESG or climate, to circular "
    "economy, to supply chains or global value chains, to consumer psychology "
    "or sustainable consumption, or to digital and AI mechanisms bearing on "
    "these topics.",
    "Publisher or journal material allowed the research design and the "
    "substantive problem to be identified.",
])
P("This procedure is not equivalent to a bibliometric census, and the "
  "saturation judgements below should be read with that limitation in mind.")

caption("Table 3. Dominant themes observed in the 2024 to 2026 evidence scan")
table(
    ["Theme", "Presence in the sample", "Interpretation"],
    [
        ["Climate adaptation and resilience", "Strong", "Durable"],
        ["Scope 3 and value chain decarbonization", "Strong",
         "Durable and growing"],
        ["Supplier ESG and compliance", "Strong", "Growing"],
        ["Network structure of sustainable supply chains",
         "Moderate to strong", "Emerging"],
        ["Green and circular innovation", "Strong", "Durable"],
        ["Consumer sustainable choice", "Strong",
         "Mature, so a sharper mechanism is needed"],
        ["ESG disclosure and misreporting", "Strong",
         "Mature but still unresolved"],
        ["ESG ratings and rating disagreement", "Growing", "Emerging"],
        ["AI in marketing and consumer behaviour", "Very strong",
         "Very active and possibly crowded"],
        ["AI in sustainability decisions", "Emerging",
         "Promising and less mature"],
        ["Circular economy", "Strong",
         "Saturated at the level of generic adoption and enabler studies"],
        ["Claims that digitalization improves sustainability", "Very common",
         "Over-saturated unless causal and mechanistic"],
        ["ESG to performance mediation models", "Very common",
         "Over-saturated"],
        ["Country-specific green supply chain adoption surveys",
         "Very common outside top journals", "Weak FT50 proposition"],
    ],
    widths=[2.4, 1.7, 2.2],
)
source("Source. Author's topic-filtered scan of publisher pages for FT50 "
       "journals, 2024 to 2026, as described above. Content was rephrased for "
       "compliance with licensing restrictions.")

# ==================================================================== 8
H("8. The important methodological trend", 1)
P("A clear shift is visible in this literature. Earlier sustainability "
  "research moved from a survey to latent constructs, then to structural "
  "equation modelling and a sustainability performance outcome. The frontier "
  "at leading journals now moves from an identifiable shock, field experiment, "
  "natural experiment, longitudinal panel, network dataset, archival text or "
  "computational method towards an explicit mechanism.")

P("Recent examples include supplier field experiments in India, "
  "quasi-experimental work on ESG rating changes, studies of ESG misreporting "
  "built on observable reporting inconsistencies, climate exposure linked to "
  "firm adaptation, global supply network structures linked to ESG "
  "controversies, and machine learning methods in marketing.")

P("The implication for this agenda is direct. Strength in experimentation, "
  "qualitative fieldwork, archival data, machine learning and multilevel "
  "modelling is worth more than a further structural equation modelling "
  "capability.")

# ==================================================================== 9
H("9. Project ideas that should be rejected before any time is spent", 1)
P("Each of the following framings would face a hostile editorial screen at "
  "FT50 level, and none is recommended.")
B([
    "Green supply chain practices and sustainability performance in Indian "
    "firms, which is too generic.",
    "Factors affecting circular economy adoption, which is extremely crowded.",
    "ESG practices leading to green innovation leading to firm performance, "
    "which is a very common causal architecture.",
    "Digitalization as a mediator between ESG and sustainability, which lacks "
    "theoretical novelty.",
    "A new green or circular supply chain capability scale, which is likely "
    "redundant unless the construct is genuinely distinct.",
    "AI adoption and sustainable performance, since adding AI to a "
    "sustainability model does not create novelty.",
    "An Indian test of an existing Western model, since a country "
    "contribution without theoretical significance rarely clears the screen.",
])

# ==================================================================== 10
H("10. Ranked research opportunities", 1)

H("Rank 1. The supplier visibility paradox", 2)
P("Working title. When Sustainability Becomes Visible, namely Supplier "
  "Monitoring, Compliance and Capability Investment in Global Value Chains.")

H("Core research question", 3)
P("Does greater sustainability visibility motivate substantive supplier "
  "capability development, or does it mainly increase symbolic compliance?")

H("The unresolved problem", 3)
P("Existing work establishes several things. Buyers seek supplier "
  "sustainability, supplier disclosure responds to institutional pressure, "
  "relational investment can raise supplier cooperation, and supply network "
  "structure shapes ESG outcomes.")

P("What those streams do not yet explain well is the difference between being "
  "visibly compliant and actually becoming more capable of sustainable "
  "production. That distinction matters theoretically because disclosure and "
  "verification can improve what a buyer observes without improving what a "
  "supplier can do. The Journal of Operations Management work on institutional "
  "complexity and supplier disclosure, read together with the Management "
  "Science field experiment on relational investment, makes this the natural "
  "next step.")

H("Theoretical contribution", 3)
P("The contribution is a visibility and capability distinction. Monitoring "
  "visibility raises performance pressure and therefore compliance behaviour. "
  "Monitoring visibility combined with capability support raises substantive "
  "sustainability investment. Visibility changes incentives, whereas "
  "capability support changes feasibility.")

P("That formulation allows an integration of the attention-based view, "
  "institutional theory, relational governance, capability theory and work on "
  "decoupling.")

H("Hypotheses", 3)
B([
    "H1. Greater supplier sustainability monitoring visibility increases "
    "observable compliance.",
    "H2. Monitoring visibility alone produces smaller improvements in "
    "substantive sustainability capability than in symbolic or administrative "
    "compliance.",
    "H3. Buyer capability support strengthens the effect of monitoring "
    "visibility on substantive sustainability improvement.",
    "H4. The gap between visibility and capability is widest where suppliers "
    "face high resource constraints.",
    "H5. Relational commitment reduces defensive responses to monitoring.",
])

H("Method", 3)
P("The best design is a field experiment with a two-by-two structure crossing "
  "visibility with buyer capability support.")

caption("Table 4. Proposed two-by-two field experimental design")
table(
    ["", "Low buyer support", "High buyer support"],
    [
        ["Low visibility", "Control", "Support only"],
        ["High visibility", "Monitoring only", "Monitoring and support"],
    ],
    widths=[2.0, 2.1, 2.1],
)
source("Source. Author's proposed design. Content was rephrased for compliance "
       "with licensing restrictions.")

P("Outcomes should not rest on survey perceptions. The measures should include "
  "actual reporting accuracy, adoption of environmental practices, investment "
  "decisions, verified compliance, process-level indicators and buyer "
  "continuation or ordering behaviour.")

H("Data", 3)
P("The ideal sample is 250 to 500 suppliers, preferably small and medium "
  "manufacturers or agricultural suppliers. India is an acceptable site, and a "
  "multinational buyer or a cross-border supply relationship would strengthen "
  "the paper considerably.")

H("Target journals", 3)
P("The primary target is Management Science. The alternatives are Journal of "
  "Operations Management, Organization Science and Journal of International "
  "Business Studies.")

H("Why the idea travels", 3)
P("The distinction between visibility and capability can be reused in research "
  "on ESG, supply chain monitoring, AI monitoring, workplace monitoring, "
  "safety, quality and global value chain governance.")

H("Why it might fail", 3)
P("Field access is the obvious danger. A second danger is a reviewer response "
  "arguing that the study is supplier monitoring plus relational governance "
  "under a new name. The distinction between compliance and capability must "
  "therefore be empirically unmistakable.")

H("How to strengthen it", 3)
P("Pre-register three separate outcome families, namely administrative "
  "compliance, behavioural adoption and capability investment. A single vague "
  "sustainability performance outcome would waste the design.")

caption("Table 5. Assessment of Rank 1")
table(
    ["Dimension", "Score"],
    [
        ["Novelty", "4.7 / 5"],
        ["Theoretical value", "4.8 / 5"],
        ["Feasibility", "3.2 / 5"],
        ["Journal fit", "4.9 / 5"],
        ["Citation potential", "4.5 / 5"],
        ["Weighted score", "4.48 / 5"],
        ["Confidence", "Moderate to high"],
    ],
    widths=[3.1, 3.1],
)
source("Source. Author's assessment. Content was rephrased for compliance with "
       "licensing restrictions.")

# ---------------------------------------------------------------- rank 2
H("Rank 2. The circular-product rebound problem", 2)
P("Working title. When Circularity Encourages Replacement, namely Consumer "
  "Inferences About the Durability of Circular Products.")

H("Research question", 3)
P("Can communicating the circularity of a product unintentionally increase "
  "replacement intentions by making the product seem environmentally "
  "replaceable?")

H("The problem", 3)
P("Much sustainable-consumption research assumes that more environmental "
  "concern produces more sustainable behaviour. Recent Marketing Science work "
  "shows conditions in which rising eco-sensitivity creates unintended "
  "environmental consequences through dynamic replacement behaviour. The "
  "opening is to test a different mechanism, in which consumer interpretation "
  "of circularity raises perceived environmental harmlessness and so lowers "
  "the psychological cost of replacement.")

H("Theoretical contribution", 3)
P("The candidate contribution is circularity moral licensing, or a "
  "replaceability inference. The mechanism should explain when a "
  "pro-environmental product attribute produces less sustainable downstream "
  "behaviour.")

H("Method", 3)
P("A three-study experimental sequence fits. Study 1 contrasts a circularity "
  "claim with a conventional claim. Study 2 tests mediation through perceived "
  "environmental harmlessness and replaceability. Study 3 tests a boundary "
  "condition by contrasting a repair and maintenance frame with a "
  "replaceability frame. A field experiment could follow.")

H("Target journals", 3)
P("The primary target is Journal of Consumer Research. The alternatives are "
  "Journal of Consumer Psychology, Journal of Marketing and Journal of the "
  "Academy of Marketing Science.")

H("Why it might fail", 3)
P("Consumer sustainability research is crowded, and a green claim leading to "
  "purchase intention is dead on arrival. The paper needs a genuinely "
  "counterintuitive psychological mechanism and behavioural consequences "
  "rather than intentions alone.")

H("How to strengthen it", 3)
P("Measure actual choice, willingness to repair, replacement timing, disposal "
  "choice and willingness to pay.")

caption("Table 6. Assessment of Rank 2")
table(
    ["Dimension", "Score"],
    [
        ["Novelty", "4.6 / 5"],
        ["Theoretical value", "4.5 / 5"],
        ["Feasibility", "4.6 / 5"],
        ["Journal fit", "4.7 / 5"],
        ["Citation potential", "4.5 / 5"],
        ["Weighted score", "4.59 / 5"],
        ["Confidence", "Moderate"],
    ],
    widths=[3.1, 3.1],
)
source("Source. Author's assessment. Content was rephrased for compliance with "
       "licensing restrictions.")

# ---------------------------------------------------------------- rank 3
H("Rank 3. ESG disagreement as strategic ambiguity", 2)
P("Working title. When ESG Ratings Disagree, namely Strategic Responses to "
  "Ambiguous Sustainability Signals.")

H("Research question", 3)
P("How do firms respond when external ESG evaluators disagree about their "
  "sustainability performance?")

H("Why it matters", 3)
P("Rating disagreement is becoming an important empirical phenomenon. Recent "
  "Management Science work shows that mechanical changes to ESG ratings can "
  "move investor responses even when underlying firm activity does not change. "
  "Another study documents ESG misreporting and finds that scrutiny and "
  "auditing affect it. The next theoretical move is to ask what the "
  "uncertainty itself does to corporate sustainability strategy.")

H("Theoretical contribution", 3)
P("The contribution develops ESG signal ambiguity as a strategic condition. "
  "Where disagreement is low, firms should respond through substantive "
  "adaptation. Where disagreement is high, firms should increase symbolic "
  "disclosure, because external evaluators do not agree about what counts as "
  "improvement. Candidate moderators include institutional scrutiny, investor "
  "sophistication, governance quality, environmental uncertainty and "
  "stakeholder salience.")

H("Method", 3)
P("An archival panel is appropriate. Sources include several ESG rating "
  "providers, annual reports, sustainability reports, green patents, "
  "environmental controversies, corporate investment data and report text. "
  "Machine learning can quantify reporting specificity, symbolic language, "
  "decoupling and substantive innovation.")

H("Target journals", 3)
P("The primary target is Management Science. The alternatives are Strategic "
  "Management Journal, Journal of International Business Studies and "
  "Organization Science.")

H("Why it might fail", 3)
P("Data availability is the main constraint, since reliable multi-provider "
  "ratings are expensive. A simple dispersion measure can also read as a "
  "finance or accounting contribution rather than a strategy one.")

H("How to strengthen it", 3)
P("Make the corporate strategic response the dependent variable rather than "
  "the stock price.")

caption("Table 7. Assessment of Rank 3")
table(
    ["Dimension", "Score"],
    [
        ["Novelty", "4.4 / 5"],
        ["Theoretical value", "4.6 / 5"],
        ["Feasibility", "2.9 / 5"],
        ["Journal fit", "4.5 / 5"],
        ["Citation potential", "4.6 / 5"],
        ["Weighted score", "4.24 / 5"],
        ["Confidence", "Moderate"],
    ],
    widths=[3.1, 3.1],
)
source("Source. Author's assessment. Content was rephrased for compliance with "
       "licensing restrictions.")

# ---------------------------------------------------------------- ranks 4-8
H("Rank 4. Sequencing green and circular innovation", 2)
P("Working title. From Green Efficiency to Circular Design, namely How Firms "
  "Sequence Environmental Innovation. The core question asks when firms move "
  "from pollution-reducing innovation towards circular business model and "
  "product innovation.")

P("Green innovation is often treated as a single construct, which hides "
  "distinct trajectories running through efficiency, substitution, redesign, "
  "circular recovery and systemic circularity. The contribution would be a "
  "temporal theory of environmental innovation trajectories, which is stronger "
  "than one more study of green innovation performance.")

P("The method is an archival patent panel with machine learning, built from "
  "environmental patents, patent text, circular economy classifications, "
  "regulatory exposure, product market competition and firm capabilities. The "
  "primary target is Strategic Management Journal, with Research Policy, "
  "Management Science and Journal of International Business Studies as "
  "alternatives. The main risk is classification, since circular innovation "
  "must be defined defensibly rather than by keyword. The weighted score is "
  "4.30 out of 5, with moderate confidence.")

H("Rank 5. Delegating sustainability decisions to AI", 2)
P("Working title. Delegating Sustainability Decisions to AI, namely "
  "Efficiency, Responsibility and Human Judgment. The question asks whether AI "
  "assistance improves sustainability decisions while reducing the sense of "
  "responsibility that decision-makers feel for environmental consequences.")

P("The interesting issue is not whether AI improves sustainability outcomes. "
  "It is whether AI changes agency and responsibility, which connects "
  "sustainability to moral psychology, bounded rationality, decision "
  "delegation and responsibility attribution. Recent FT50 activity confirms "
  "intense interest in how AI reshapes decision-making, organizing and "
  "consumer research.")

P("The method is a multi-study experiment manipulating human decision, AI "
  "recommendation, human and AI jointly, and AI autonomy, with measures of "
  "sustainability choice, confidence, felt responsibility, willingness to "
  "justify and post-decision corrective behaviour. Targets include Journal of "
  "Consumer Research, Journal of Consumer Psychology, Psychological Science "
  "and Organizational Behavior and Human Decision Processes. The risk is rapid "
  "saturation of AI research, so the responsibility mechanism rather than AI "
  "itself must carry the contribution. The weighted score is 4.20 out of 5, "
  "with moderate confidence.")

H("Rank 6. Supplier network structure and ESG resilience", 2)
P("Working title. Network Structure and Sustainability Resilience in Global "
  "Supply Chains. This could work for Journal of International Business "
  "Studies or Organization Science, but recent papers there already examine "
  "small-world supplier networks and supply base diversification. A design "
  "that simply tests diversification against ESG outcomes arrives too late. "
  "The remaining opportunity requires network topology interacting with an "
  "environmental shock and an organizational response, preferably observed "
  "longitudinally. The weighted score is 3.95 out of 5, with moderate "
  "confidence.")

H("Rank 7. Multi-stakeholder sustainable marketing", 2)
P("Working title. Whose Sustainability Counts, namely Consumer, Firm, Supplier "
  "and Community Trade-Offs in Sustainable Market Decisions. The current "
  "multiple-stakeholder agenda at Journal of Marketing makes this timely, but "
  "the contribution must be more than adding four stakeholders to an existing "
  "model. The weighted score is 3.90 out of 5, with moderate confidence.")

H("Rank 8. Green disclosure and actual environmental performance", 2)
P("This question is important but already heavily populated by work on ESG "
  "disclosure, greenwashing and reporting quality, with several strong "
  "examples in Management Science alone. It is worth pursuing only with a "
  "novel institutional shock or an unusually strong identification strategy. "
  "The weighted score is 3.65 out of 5, with high confidence.")

# ==================================================================== 11
H("11. Journal ranking for this research agenda", 1)
P("The scores below are not acceptance probabilities. They combine substantive "
  "fit, methodological fit, evidence of relevant recent publications, "
  "contextual feasibility and theoretical opportunity.")

caption("Table 8. Journal ranking for the proposed research agenda")
table(
    ["Rank", "Journal", "Relevance", "Similar recent work", "Methods fit",
     "Context fit", "Theory fit", "Feasibility", "Breadth",
     "Editorial signal", "Overall"],
    [
        ["1", "Management Science", "5", "5", "5", "4", "5", "3", "5", "5",
         "4.63"],
        ["2", "Journal of Operations Management", "5", "5", "5", "4", "5", "3",
         "5", "5", "4.63"],
        ["3", "Organization Science", "5", "4", "5", "5", "5", "3", "5", "5",
         "4.63"],
        ["4", "Strategic Management Journal", "5", "5", "5", "4", "5", "3", "5",
         "4", "4.50"],
        ["5", "Journal of International Business Studies", "5", "5", "4", "5",
         "5", "3", "5", "5", "4.63"],
        ["6", "Journal of Marketing", "5", "5", "5", "4", "5", "4", "5", "5",
         "4.75"],
        ["7", "Journal of Marketing Research", "4", "5", "5", "4", "4", "4",
         "5", "5", "4.50"],
        ["8", "Journal of the Academy of Marketing Science", "5", "5", "5", "4",
         "5", "4", "5", "5", "4.75"],
        ["9", "Journal of Consumer Research", "4", "5", "5", "3", "5", "4", "5",
         "5", "4.50"],
        ["10", "Journal of Management Studies", "4", "4", "5", "4", "5", "4",
         "5", "4", "4.38"],
        ["11", "Academy of Management Journal", "5", "5", "5", "4", "5", "3",
         "5", "5", "4.63"],
        ["12", "Production and Operations Management", "5", "5", "5", "4", "4",
         "4", "4", "5", "4.63"],
        ["13", "Manufacturing and Service Operations Management", "5", "4", "5",
         "5", "4", "3", "5", "5", "4.50"],
        ["14", "Marketing Science", "4", "5", "5", "4", "4", "3", "5", "5",
         "4.38"],
    ],
    widths=[0.4, 1.5, 0.6, 0.7, 0.6, 0.6, 0.5, 0.6, 0.5, 0.6, 0.5],
)
source("Source. Author's assessment based on journal scope statements, "
       "editorial statements and the evidence scan described above. Content "
       "was rephrased for compliance with licensing restrictions.")

H("How the table should be read", 2)
P("The highest scores do not identify the easiest journals. The opposite "
  "holds, since Academy of Management Journal, Management Science, Strategic "
  "Management Journal, Journal of Operations Management, Journal of Consumer "
  "Research, Journal of Marketing and Organization Science are all high-risk "
  "and high-reward targets. A journal should be chosen because the question "
  "belongs there and not because the title is prestigious.")

# ==================================================================== 12
H("12. Should a new scale be developed?", 1)
P("The honest answer for all three leading ideas is no, and the reasons differ "
  "by idea.")

H("Idea 1, the supplier visibility and capability distinction", 2)
P("No scale is needed. Monitoring intensity, reporting accuracy, "
  "sustainability practices, actual investment, supplier behaviour and "
  "emissions or process outcomes are all directly observable. A new "
  "psychological scale would convert a causal paper into a measurement paper. "
  "Existing measures combined with objective behavioural outcomes are the "
  "better choice.")

H("Idea 2, circularity and replacement behaviour", 2)
P("No standalone scale is needed, because the central construct can be "
  "manipulated experimentally. Established measures cover environmental "
  "concern, perceived sustainability, moral licensing, psychological ownership "
  "and replacement intention, and the key dependent variables should be "
  "behavioural.")

H("Idea 3, ESG signal ambiguity", 2)
P("A scale would actively weaken this paper. Rating disagreement can be "
  "constructed objectively from dispersion across providers, so a reviewer "
  "could reasonably ask why an externally observable disagreement is being "
  "measured as a perceptual construct.")

# ==================================================================== 13
H("13. When a new sustainability scale would be justified", 1)
P("A new scale becomes defensible only when all of the following conditions "
  "hold.")
B([
    "Conceptual distinctiveness, so the construct explains something that "
    "circular capability, dynamic capability, sustainability orientation, "
    "environmental orientation, green capability and supply chain resilience "
    "do not.",
    "Nomological distinctiveness, so the construct produces a meaningfully "
    "different network of relationships.",
    "Behavioural consequence, so the construct predicts actual outcomes rather "
    "than other perceptions.",
    "Cross-context usefulness, so the measure works beyond one industry and "
    "one country.",
    "Theoretical necessity, so the literature cannot explain the phenomenon "
    "without the construct.",
])
P("This standard matters more now that the 2026 methodological paper in "
  "Journal of the Academy of Marketing Science has called explicitly for "
  "stronger theoretical foundations in scale development.")

# ==================================================================== 14
H("14. If a scale-development project were insisted upon", 1)
P("The only construct family worth investigating would be something close to "
  "supplier sustainability transformation capability. Even that is not yet "
  "justified, since it would have to be separated from dynamic capabilities, "
  "green dynamic capabilities, environmental management capability, "
  "sustainable supply chain capability, supplier development capability, "
  "absorptive capacity, supply chain integration and relational capability.")

P("A publication-grade programme would need the following nine studies.")
N([
    "Construct conceptualization through literature synthesis and interviews "
    "with 20 to 30 experts.",
    "Item generation producing 40 to 60 candidate items from the literature "
    "and the interviews.",
    "Expert screening with 8 to 15 experts.",
    "Cognitive interviews with 15 to 30 respondents.",
    "Exploratory factor analysis with roughly 250 to 350 respondents.",
    "Confirmatory factor analysis with roughly 300 to 500 independent "
    "respondents.",
    "Nomological and predictive validity testing on a further independent "
    "sample of 300 or more.",
    "Measurement invariance testing across two countries or groups, with 300 "
    "or more per group.",
    "Out-of-sample or temporal replication on an independent dataset.",
])
P("That is a very substantial programme, and it is not the right route for a "
  "four-month objective.")

# ==================================================================== 15
H("15. The better alternative paper type", 1)
P("A field-experimental multi-study paper is the strongest option. The paper "
  "should not ask whether supplier sustainability monitoring works. It should "
  "ask when sustainability visibility produces substantive change rather than "
  "compliance. That framing delivers a phenomenon, a theoretical puzzle, a "
  "mechanism, a causal test and a boundary condition, which is close to the "
  "logic an FT50 paper needs.")

# ==================================================================== 16
H("16. Recommended minimum viable design", 1)

H("Phase 1, qualitative discovery", 2)
P("Conduct roughly 20 to 30 supplier interviews. The purpose is to establish "
  "whether suppliers themselves distinguish the need to report something from "
  "the need to change something. The interviews should look for monitoring "
  "fear, reporting burden, capability deficits, relationship trust, buyer "
  "technical support, strategic compliance and unreported sustainability "
  "practices. This phase is mechanism discovery rather than the main "
  "contribution of the paper.")

H("Phase 2, field experiment", 2)
P("Visibility is manipulated between routine monitoring and explicit "
  "sustainability verification. Capability support is manipulated between no "
  "additional assistance and technical assistance, training or resources. The "
  "resulting cells are shown in Table 4.")

P("Primary outcomes are actual practice adoption, objective compliance, "
  "emissions or resource use, investment and verified performance. Secondary "
  "outcomes are reporting completeness, cooperation, supplier retention and "
  "buyer relationship quality. Together these separate a compliance effect, "
  "where the supplier says it improved, from a capability effect, where the "
  "supplier actually changed.")

# ==================================================================== 17
H("17. Theoretical model", 1)
P("The mechanism can be stated in two parallel paths. Sustainability "
  "visibility raises performance pressure and managerial attention, which "
  "produces a compliance response. Buyer capability support raises feasibility "
  "and capability formation, which produces substantive sustainability "
  "transformation. Supplier resource scarcity and relationship trust act as "
  "boundary conditions, and the interaction of visibility with capability "
  "support is the theoretical centre of the model.")

figure("/projects/sandbox/ft50_scan/figure1_model.png", width=6.2)
caption("Figure 1. The visibility and capability model of supplier "
        "sustainability response")
source("Source. Author's own model, developed from the literature reviewed "
       "above. Content was rephrased for compliance with licensing "
       "restrictions.")

P("This structure is more interesting than a conventional mediation model, "
  "because it predicts a systematic divergence between what a buyer observes "
  "and what a supplier can do.")

# ==================================================================== 18
H("18. Why Asia is not merely a sample here", 1)
P("The paper should not claim to extend a Western literature by examining "
  "India. Asian supply networks matter theoretically for other reasons, "
  "namely substantial participation by small and medium enterprises, layered "
  "supplier relationships, heterogeneous capability levels, strong buyer "
  "governance, rapidly changing environmental requirements and institutional "
  "variation across jurisdictions.")

P("The Asian setting therefore functions as a boundary condition and a "
  "theory-building site rather than geographic decoration. Recent work in "
  "Journal of International Business Studies on global value chain "
  "sustainability, together with the Management Science supplier experiment in "
  "India, shows that this setting supports high-level theory when the question "
  "is broader than country description.")

# ==================================================================== 19
H("19. The journal strategy to use", 1)

H("Primary target, Management Science", 2)
P("The proposed paper sits at the intersection of strategy, supply chains, "
  "sustainability, behavioural mechanism and causal identification. The "
  "current Strategy editorial statement welcomes sustainability, stakeholder "
  "engagement and diverse empirical methods, and the India supplier field "
  "experiment provides direct evidence of topical and methodological fit.")

H("First fallback, Journal of Operations Management", 2)
P("This route is strongest when supplier processes, operations and measurable "
  "sustainability outcomes dominate the paper. The scope covers supply chain "
  "management and sustainability directly, and recent articles show active "
  "interest in circularity and supplier environmental behaviour.")

H("Second fallback, Organization Science", 2)
P("This route fits when the paper becomes more about visibility, "
  "organizational interpretation, responses to monitoring, decoupling, "
  "routines, organizational change and buyer and supplier relationships. The "
  "methodological and contextual openness of the journal suits a mixed "
  "qualitative and experimental design.")

H("A Journal of International Business Studies route", 2)
P("This becomes attractive if the research incorporates cross-border global "
  "value chain governance rather than domestic suppliers alone.")

# ==================================================================== 20
H("20. The marketing alternative", 1)
P("If the real data opportunity turns out to be much easier on the consumer "
  "side, the switch should be to Journal of Consumer Research with the "
  "circularity, perceived replaceability and replacement behaviour chain. That "
  "is the strongest purely experimental alternative. The journal welcomes "
  "interdisciplinary theoretical and empirical consumer research, and current "
  "consumer research is engaging actively with major technological and "
  "societal shifts.")

# ==================================================================== 21
H("21. Citation potential without citation chasing", 1)
P("The most durable idea is not necessarily the most fashionable topic. Ranked "
  "by long-run usefulness, the visibility and capability distinction comes "
  "first, because it can be reused across ESG, supply chain monitoring, audit, "
  "AI monitoring, quality, safety, workplace surveillance and supplier "
  "governance.")

P("Circularity-induced replacement comes second, with reuse across "
  "sustainable consumption, repair, durable goods, product design, consumer "
  "psychology and behavioural environmental economics. ESG signal ambiguity "
  "comes third, with reuse across rating research, corporate disclosure, "
  "investor behaviour, organizational strategy and institutional theory. The "
  "first has the greatest cross-domain portability.")

# ==================================================================== 22
H("22. What an FT50 reviewer is most likely to attack", 1)
P("The five most probable objections to the supplier paper, and the response "
  "each requires, are set out below.")

caption("Table 9. Anticipated reviewer objections and required responses")
table(
    ["Likely objection", "Required response"],
    [
        ["Visibility and supplier monitoring are already well studied.",
         "Define and measure the difference between compliance and capability "
         "transformation."],
        ["This is an India-specific phenomenon.",
         "Build the theory around resource-constrained exchange partners in "
         "monitored interorganizational relationships, with India as a "
         "theoretically informative setting."],
        ["The sustainability measure is perceptual.",
         "Use behavioural and objective outcomes."],
        ["This is just relational governance.",
         "Demonstrate the interaction between visibility and capability "
         "support."],
        ["The paper is practically interesting but theoretically incremental.",
         "Frame the contribution around the distinction between observability "
         "and organizational capability rather than around supplier "
         "sustainability."],
    ],
    widths=[2.6, 3.6],
)
source("Source. Author's assessment. Content was rephrased for compliance with "
       "licensing restrictions.")

# ==================================================================== 23
H("23. What would be rejected at the screening stage", 1)
P("A manuscript containing the following combination would be desk-rejected at "
  "this level.")
B([
    "Partial least squares structural equation modelling with five to eight "
    "latent constructs.",
    "Questionnaire data from 300 Indian managers.",
    "ESG pressure as the independent variable.",
    "Green innovation as the mediator.",
    "Sustainability performance as the dependent variable.",
    "Dynamic capabilities or the resource-based view as the whole theoretical "
    "justification.",
    "A long list of hypotheses without a mechanism.",
    "India as the only source of novelty.",
])
P("That kind of paper may be publishable elsewhere. It is not a strategy for "
  "an FT50 outcome.")

# ==================================================================== 24
H("24. Final recommendation", 1)
P("The best overall opportunity is the paper provisionally titled When "
  "Sustainability Becomes Visible, covering supplier monitoring, compliance "
  "and capability investment in global value chains.")

P("The theoretical gap lies between visibility and compliance on one side and "
  "capability transformation and substantive sustainability on the other. The "
  "central argument is that monitoring makes sustainability observable, while "
  "observation does not by itself create the capability needed to improve it. "
  "Buyer support is what can turn monitoring from a compliance mechanism into "
  "a capability-building mechanism.")

P("The primary target is Management Science, with Journal of Operations "
  "Management as the first fallback and Organization Science as the second. No "
  "new scale should be developed. Established constructs should be used where "
  "necessary, and priority should go to experimental manipulation, behavioural "
  "outcomes and objective sustainability indicators. The minimum viable study "
  "runs from 20 to 30 qualitative supplier interviews into a two-by-two field "
  "experiment with objective behavioural and sustainability outcomes, and a "
  "stronger version adds an independent replication or an archival component.")

# ==================================================================== 25
H("25. Four-month execution plan", 1)

caption("Table 10. Four-month execution plan to submission")
table(
    ["Month", "Work to complete"],
    [
        ["Month 1",
         "Lock the theoretical construct. Review the literature on attention, "
         "institutional theory, relational governance, supplier development, "
         "organizational capabilities, decoupling and sustainability "
         "monitoring. Run 20 to 30 supplier interviews."],
        ["Month 2",
         "Finalize the manipulations, pretest them experimentally, secure "
         "organizational access and pre-register the causal design where "
         "appropriate."],
        ["Month 3",
         "Run the field experiment, collect behavioural and objective "
         "outcomes and conduct robustness tests."],
        ["Month 4",
         "Complete the theory, mechanism tests, boundary conditions, "
         "robustness section and discussion, then prepare the "
         "journal-specific manuscript and cover letter."],
    ],
    widths=[1.0, 5.2],
)
source("Source. Author's plan. Content was rephrased for compliance with "
       "licensing restrictions.")

P("The goal of this plan is submission within four months rather than "
  "publication within four months.")

# ==================================================================== 26
H("26. The three actions recommended next", 1)
N([
    "Stop developing a new ESG or supply chain scale for this project, because "
    "the evidence does not justify a measurement contribution.",
    "Secure access to a real buyer and supplier ecosystem within the next "
    "research cycle, since without credible field access the leading idea "
    "collapses into a conceptual proposition.",
    "Build the two-by-two experimental protocol that separates compliance from "
    "capability transformation before any main data collection, and make that "
    "distinction the intellectual centre of the paper.",
])

# ==================================================================== notes
H("Evidence, interpretation and limitations", 1)

H("High-confidence evidence", 2)
P("The 2026 FT50 revision and the exact journal population are verified "
  "through the Financial Times list and the Singapore Management University "
  "library guide of August 2026. The stated scopes and methodological "
  "orientations of Management Science, Academy of Management Journal, Academy "
  "of Management Review, Organization Science, Journal of Consumer Research, "
  "Journal of Marketing, Journal of Marketing Research, Journal of Operations "
  "Management and Strategic Management Journal come from official journal "
  "material. The individual articles cited are verified from journal and "
  "publisher pages.")

H("Moderate-confidence interpretation", 2)
P("The judgements that certain topics are over-saturated or emerging, and that "
  "certain designs would produce a stronger FT50 contribution, are a synthesis "
  "of the evidence sample rather than claims made by the journals themselves. "
  "The proposed theoretical gaps are hypotheses about gaps and not assertions "
  "that no prior paper exists.")

H("Important limitation", 2)
P("This scan did not use authenticated access to a live Scopus, Web of Science "
  "or Dimensions export. For that reason it deliberately reports no "
  "article-level citation counts, no field-normalized citation rates, no "
  "acceptance rates, no submission-to-publication times, no comprehensive "
  "five-year or ten-year publication frequencies and no exact proportions of "
  "methods or topics within the FT50.")

P("A genuinely bibliometric second stage should use a Scopus or Web of Science "
  "export built on the verified FT50 ISSNs supplied by the Singapore "
  "Management University guide, since title-only searches produce false "
  "matches. That additional layer would support analysis of topic growth, "
  "author and institution concentration, country participation, method "
  "frequency, citation velocity, co-citation networks and emerging-topic "
  "detection.")

H("Most important conclusion", 2)
P("The opportunity is not to find another ESG topic. It is to find a "
  "sustainability phenomenon where the causal chain assumed by the existing "
  "literature is incomplete. For a profile combining supply chain management, "
  "strategy, experiments, qualitative work, archival data and Asian empirical "
  "access, the strongest candidate is the possibility that sustainability "
  "visibility improves what firms can observe without improving what suppliers "
  "can do. The missing mechanism is the conversion of monitoring into supplier "
  "capability. That question is broad enough to matter beyond India, "
  "operationalizable enough to test causally, and close enough to current FT50 "
  "conversations to justify serious pursuit.")

# ==================================================================== refs
H("References and sources consulted", 1)
refs = [
    "Financial Times. FT50 journals. https://www.ft.com/ft50-journals",
    "Singapore Management University Libraries. Updating your FT50 search "
    "strategies, verified ISSNs for literature search in Scopus and Web of "
    "Science, August 2026. https://library.smu.edu.sg/topics-insights/"
    "updating-your-ft50-search-strategies-verified-issns-literature-search-"
    "scopus-and",
    "Management Science. Submission guidelines. "
    "https://pubsonline.informs.org/page/mnsc/submission-guidelines",
    "Management Science. Editorial statement, Strategy. "
    "https://pubsonline.informs.org/doi/10.1287/mnsc.2026.stratstmt.v72.n5",
    "Management Science. Eliciting supplier cooperation for value chain "
    "decarbonization, a field experiment with smallholder farmers in India. "
    "https://pubsonline.informs.org/doi/10.1287/mnsc.2024.05744",
    "Management Science. Investor reliance on ESG ratings and stock price "
    "performance. https://pubsonline.informs.org/doi/10.1287/mnsc.2024.08288",
    "Management Science. Misreporting of mandatory ESG disclosures, evidence "
    "from gender pay gap information. "
    "https://pubsonline.informs.org/doi/10.1287/mnsc.2024.05125",
    "Journal of Operations Management. How do suppliers respond to "
    "institutional complexity, examining voluntary public environmental "
    "disclosure in a global manufacturing supply network. "
    "https://onlinelibrary.wiley.com/doi/10.1002/joom.1293",
    "Journal of Operations Management. Closed-loop supply chains with product "
    "remanufacturing, challenges and opportunities. "
    "https://onlinelibrary.wiley.com/doi/abs/10.1002/joom.1298",
    "Production and Operations Management. Journal overview. "
    "https://onlinelibrary.wiley.com/page/journal/19375956/homepage/"
    "productinformation.html",
    "Strategic Management Journal. Journal overview. "
    "https://sms.onlinelibrary.wiley.com/hub/journal/10970266/homepage/"
    "productinformation.html",
    "Strategic Management Journal. Physical climate change exposure and firms' "
    "adaptation strategy. "
    "https://sms.onlinelibrary.wiley.com/doi/full/10.1002/smj.3674",
    "Journal of Management Studies. What is the strategy of strategy to tackle "
    "climate change. "
    "https://onlinelibrary.wiley.com/doi/full/10.1111/joms.13114",
    "Organization Science. Submission guidelines. "
    "https://pubsonline.informs.org/page/orsc/submission-guidelines",
    "Organization Science. Calls for papers. "
    "https://pubsonline.informs.org/page/orsc/calls-for-papers",
    "Organization Science. More versus better, artificial intelligence, "
    "incentives and the emerging crisis in peer review. "
    "https://pubsonline.informs.org/doi/10.1287/orsc.2026.ed.v37.n3",
    "Journal of International Business Studies. Small worlds within global "
    "supply chains, implications for multinational enterprises' environmental, "
    "social and governance controversies. "
    "https://link.springer.com/article/10.1057/s41267-025-00796-w",
    "Journal of International Business Studies. The global sourcing of green "
    "products. https://link.springer.com/article/10.1057/s41267-025-00801-2",
    "Journal of International Business Studies. The uneven path to global "
    "value chain upgrading, regulations, private governance and supplier "
    "compliance. "
    "https://link.springer.com/article/10.1057/s41267-026-00888-1",
    "American Marketing Association. Journal of Marketing. "
    "https://www.ama.org/journal-of-marketing/",
    "American Marketing Association. Journal of Marketing special issue, "
    "better marketing for a better world. "
    "https://www.ama.org/journal-of-marketing-special-issue-better-marketing-"
    "for-a-better-world/",
    "American Marketing Association. Call for papers, Journal of Marketing, "
    "analyzing trade-offs and advancing solutions to society's challenges "
    "using an integrated multiple stakeholders perspective. "
    "https://www.ama.org/2025/07/09/call-for-papers-journal-of-marketing-"
    "analyzing-trade-offs-and-advancing-solutions-to-societys-challenges-"
    "using-an-integrated-multiple-stakeholders-perspective/",
    "American Marketing Association. Journal of Marketing Research. "
    "https://www.ama.org/journal-of-marketing-research/",
    "American Marketing Association. Qualitative methods in the Journal of "
    "Marketing Research. https://www.ama.org/marketing-news/qualitative-"
    "methods-in-the-journal-of-marketing-research/",
    "Journal of the Academy of Marketing Science. Standards for scale "
    "development in marketing, elevating the role of theory. "
    "https://link.springer.com/article/10.1007/s11747-026-01153-5",
    "Journal of the Academy of Marketing Science. Introducing the special "
    "issue on influencer marketing with extension into synthetic word of "
    "mouth. https://link.springer.com/article/10.1007/s11747-026-01198-6",
    "Journal of Consumer Research. About the journal. "
    "https://academic.oup.com/jcr/pages/about",
    "Journal of Consumer Research. GenAI and the future of consumer research. "
    "https://academic.oup.com/jcr/article/52/1/4/8132289",
    "Journal of Consumer Research. Why submit. "
    "https://academic.oup.com/jcr/pages/why-submit",
    "Marketing Science. Can rising eco-sensitivity hurt sustainability, "
    "eco-impact of durable goods innovations. "
    "https://pubsonline.informs.org/doi/abs/10.1287/mksc.2022.0304",
    "Academy of Management Proceedings. Rethinking management theories in the "
    "age of AI. "
    "https://journals.aom.org/doi/10.5465/AMPROC.2026.10188symposium",
]
for r in refs:
    para(r, space_after=4)

source("Source. All items above are publisher, journal or association pages "
       "consulted for this scan. Content drawn from them was rephrased for "
       "compliance with licensing restrictions.")

out = "/projects/sandbox/ft50_scan/FT50-research-opportunity-scan.docx"
doc.save(out)
print("saved", out)
