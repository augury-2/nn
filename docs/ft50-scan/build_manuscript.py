"""Builds the Rank 1 manuscript as a Word document.

Formatting:
  - Times New Roman 12 pt everywhere, including tables and captions
  - all body prose justified
  - all headings bold and italic
  - every table and figure carries a source line in italics
  - double line spacing in body prose, as expected for journal submission
"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT_NAME = "Times New Roman"
FONT_SIZE = Pt(12)
BODY_SPACING = 2.0

doc = Document()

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
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = BODY_SPACING
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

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


def para(text="", style=None, bold=False, italic=False,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, spacing=BODY_SPACING,
         before=0, after=0, indent=None, first_line=None):
    p = doc.add_paragraph(style=style)
    if text:
        _fmt(p.add_run(text), bold=bold, italic=italic)
    pf = p.paragraph_format
    pf.line_spacing = spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.alignment = align
    if indent is not None:
        pf.left_indent = Inches(indent)
    if first_line is not None:
        pf.first_line_indent = Inches(first_line)
    return p


def H(text, level=1):
    before = {0: 0, 1: 18, 2: 12, 3: 10}[level]
    return para(text, bold=True, italic=True,
                align=WD_ALIGN_PARAGRAPH.CENTER if level == 0
                else WD_ALIGN_PARAGRAPH.LEFT,
                spacing=BODY_SPACING, before=before, after=0)


def P(text, first_line=0.5):
    return para(text, first_line=first_line)


def PL(text):
    """Justified paragraph with no first-line indent."""
    return para(text)


def B(items):
    for it in items:
        para(it, style="List Bullet", spacing=1.5, after=2)


def N(items):
    for it in items:
        para(it, style="List Number", spacing=1.5, after=2)


def eq(text):
    return para(text, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True,
                spacing=1.5, before=8, after=8)


def caption(text):
    return para(text, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                spacing=1.0, before=14, after=6)


def source(text):
    return para(text, italic=True, spacing=1.0, before=4, after=14)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        p = hdr[i].paragraphs[0]
        _fmt(p.add_run(h), bold=True)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            p = cells[i].paragraphs[0]
            _fmt(p.add_run(str(val)))
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Inches(w)
    return t


def figure(path, width=6.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(path, width=Inches(width))
    return p


def page_break():
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    _fmt(p.add_run()).add_break(WD_BREAK.PAGE)


# ============================================================== title page
H("When Sustainability Becomes Visible", level=0)
H("Supplier Monitoring, Compliance and Capability Investment in Global Value "
  "Chains", level=0)

para("", spacing=1.0)
para("[Author name]", align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.5)
para("[Department, Institution, City, Country]",
     align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.5)
para("[Email address]", align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.5)
para("", spacing=1.0)

para("Status of this manuscript", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=10)
para("This version presents the theory, the hypotheses, the research design "
     "and the full pre-specified analysis plan for a two-phase study. Data "
     "collection has not yet taken place, so the manuscript reports no "
     "estimates, no test statistics and no findings. The results and the "
     "discussion of findings will be written once the qualitative interviews "
     "and the field experiment are complete. Table 8 gives the empty results "
     "template that the pre-registered analysis will populate. Nothing in this "
     "document should be read as an empirical claim about the effects under "
     "study.", italic=True, spacing=1.5)

page_break()

# ================================================================== abstract
H("Abstract", level=1)
PL("Buyers increasingly demand that suppliers make their environmental "
   "performance visible. Monitoring, verification and disclosure requirements "
   "now reach deep into global value chains. The dominant assumption is that "
   "making sustainability observable will also make it better. This study "
   "questions that assumption by separating two things that the literature "
   "usually treats as one. Visibility changes what a buyer can see and what a "
   "supplier is rewarded for reporting. It does not change what a supplier is "
   "able to do.")
PL("The study develops a visibility and capability account of supplier "
   "environmental response. Monitoring visibility raises performance pressure "
   "and therefore raises observable compliance. Buyer capability support "
   "raises feasibility and therefore raises substantive investment in "
   "environmental capability. The two mechanisms are distinct, and the "
   "interaction between them determines whether visible compliance ever "
   "becomes real change.")
PL("Five hypotheses are tested through a two-phase design in an Asian "
   "manufacturing and agricultural value chain. Interviews with 24 to 30 "
   "suppliers establish whether suppliers themselves separate the need to "
   "report from the need to change. A two-by-two field experiment then crosses "
   "monitoring visibility with buyer capability support across 400 suppliers. "
   "Outcomes are measured in three pre-specified families, covering "
   "administrative compliance, behavioural adoption and capability investment, "
   "using audit and verification data rather than self-report alone.")
PL("The contribution is a mechanism that explains when observability produces "
   "organizational change and when it produces only the appearance of change. "
   "The distinction travels beyond environmental management to monitoring, "
   "auditing and algorithmic oversight in interorganizational relationships.")

para("", spacing=1.5)
para("Keywords", bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
     spacing=1.5)
PL("supplier sustainability, monitoring and visibility, supplier development, "
   "organizational capability, decoupling, global value chains, field "
   "experiment")

page_break()

# ============================================================== introduction
H("1. Introduction", level=1)

P("Large buyers now ask suppliers to make environmental performance visible. "
  "Codes of conduct, audits, verification schemes and Scope 3 reporting "
  "requirements all push measurement further down the value chain. Regulators "
  "reinforce the same push through disclosure rules. The shared premise is "
  "simple. What gets measured gets managed, so making supplier environmental "
  "performance observable should improve it.", first_line=0)

P("That premise deserves closer inspection. Monitoring changes what a buyer "
  "can see and what a supplier is rewarded for showing. It does not change the "
  "equipment a supplier owns, the technical knowledge available on the shop "
  "floor, or the capital a small firm can raise. A supplier can therefore "
  "become far more visible without becoming any more able to reduce emissions, "
  "recover materials or cut water use.")

P("This gap matters because the two outcomes look similar in most datasets. "
  "Audit scores, completed disclosures and code compliance all improve when "
  "monitoring intensifies. Research that treats these indicators as measures "
  "of environmental performance will record an improvement in both cases. The "
  "supplier that reorganised its production and the supplier that reorganised "
  "its paperwork appear in the same cell.")

P("Existing work has established important pieces of the puzzle without "
  "assembling them. Studies of monitoring show that audits detect violations "
  "and that detection depends on auditor and buyer characteristics. Work on "
  "disclosure shows that suppliers respond to institutional pressure by "
  "revealing more. Research on supplier development shows that buyer "
  "investment can raise supplier performance. Recent experimental evidence "
  "shows that relational investment can raise supplier cooperation in "
  "decarbonization.")

P("What remains unresolved is the relationship between these findings. If "
  "monitoring raises compliance and support raises capability, then the two "
  "instruments are not substitutes and should not be modelled as one "
  "governance bundle. They act on different constraints. Monitoring acts on "
  "the incentive to report. Support acts on the ability to perform. A theory "
  "of supplier environmental response needs both, and needs to specify how "
  "they interact.")

P("This study develops that specification. Monitoring visibility is treated as "
  "an incentive shift that directs supplier attention towards whatever the "
  "buyer can verify. Buyer capability support is treated as a feasibility "
  "shift that changes the set of environmental improvements a supplier can "
  "actually attempt. The first mechanism produces compliance. The second "
  "produces capability. Only their combination reliably produces substantive "
  "environmental change.")

P("Five hypotheses follow from that account. Visibility raises observable "
  "compliance. Visibility alone raises compliance more than it raises "
  "capability. Support strengthens the effect of visibility on substantive "
  "improvement. The gap between compliance and capability widens as supplier "
  "resource constraints tighten. Relational commitment reduces the defensive "
  "reactions that monitoring can trigger.")

P("The design tests these claims in two phases. The first phase uses 24 to 30 "
  "supplier interviews to establish whether the distinction between reporting "
  "and changing is meaningful to suppliers themselves, and to build "
  "manipulations and outcome measures that reflect how suppliers describe "
  "their own constraints. The second phase runs a two-by-two field experiment "
  "that crosses monitoring visibility with capability support across 400 "
  "suppliers in an Asian value chain.")

P("Three features of the measurement strategy carry most of the empirical "
  "weight. Outcomes are pre-specified in three separate families rather than "
  "combined into a single sustainability performance index. Each family is "
  "measured through audit, verification or transaction records wherever "
  "possible. The analysis plan states in advance which contrast tests which "
  "hypothesis, which removes the temptation to reinterpret a compliance effect "
  "as a capability effect after the fact.")

P("The intended contribution is a mechanism rather than a context. The "
  "argument is that observability and capability are separate constructs with "
  "separate antecedents and separate consequences, and that conflating them "
  "has produced an optimistic reading of monitoring in value chains. The "
  "distinction is portable. It applies wherever a principal can observe an "
  "agent more closely than the agent can improve, which includes quality "
  "management, workplace safety, financial reporting and algorithmic "
  "oversight.")

P("The Asian setting is part of the theory rather than a convenience. Value "
  "chains in the region combine deep participation by small and medium "
  "enterprises with strong buyer governance and rapidly rising environmental "
  "requirements. Capability heterogeneity across suppliers is therefore wide, "
  "and the feasibility constraint that this study makes central is unusually "
  "visible. A setting with uniformly capable suppliers would hide the "
  "mechanism rather than reveal it.")

# ============================================================ theory
H("2. Theoretical background", level=1)

H("2.1 Monitoring and the observability of supplier environmental "
  "performance", level=2)

P("Monitoring in value chains is a response to an information problem. A buyer "
  "carries reputational and regulatory exposure for practices it does not "
  "control and cannot see. Audits, codes and disclosure requirements reduce "
  "that opacity. Research on monitoring accordingly focuses on detection, "
  "asking when violations are found and which auditors and buyers find them.",
  first_line=0)

P("Detection is not the same as improvement. An audit produces a record, and "
  "the record becomes the basis for reward, penalty and continued business. "
  "The supplier responds to the record. Where the record captures practice "
  "well, that response improves practice. Where the record captures "
  "documentation better than practice, the response improves documentation.")

P("Work on decoupling has long described this pattern in organizational terms. "
  "Organizations adopt visible structures that satisfy external expectations "
  "while internal activity changes far less. The decoupling literature "
  "explains why the appearance of conformity is rational and durable. It says "
  "less about the conditions under which conformity becomes substantive.")

H("2.2 Compliance as a rational response to measurement", level=2)

P("Incentive theory offers a clear reason to expect compliance rather than "
  "capability. When effort is multidimensional and only some dimensions are "
  "measured, agents shift effort towards the measured dimensions. The stronger "
  "the incentive attached to the measure, the sharper the shift. Environmental "
  "performance is a textbook case of multidimensional effort, since emissions, "
  "effluent, waste, energy and materials recovery are all partially observable "
  "and unevenly verifiable.", first_line=0)

P("Attention-based reasoning points the same way. Managerial attention is "
  "scarce, and visible external demands compete successfully for it. Raising "
  "the visibility of environmental performance therefore moves environmental "
  "issues up the supplier agenda. What that attention produces depends on what "
  "the supplier can do with it. Attention without capacity produces reporting "
  "activity, since reporting is the cheapest available response.")

P("These arguments together predict a robust compliance effect from "
  "monitoring. They also predict its limits. Compliance is bounded by what the "
  "supplier can achieve with existing equipment, knowledge and capital. Once "
  "the cheap administrative responses are exhausted, further improvement "
  "requires investment that visibility alone does not fund.")

H("2.3 Capability as a feasibility constraint", level=2)

P("Capability theory treats environmental improvement as the outcome of "
  "accumulated routines rather than of intention. Reducing process emissions "
  "or redesigning material flows requires technical knowledge, trained staff, "
  "measurement equipment and the absorptive capacity to use external advice. "
  "Suppliers vary widely in all of these, and the variation is largest among "
  "small firms in emerging economies.", first_line=0)

P("Supplier development research shows that buyers can shift this constraint. "
  "Direct investment, training, engineering assistance and knowledge transfer "
  "raise supplier performance in ways that arm's length pressure does not. "
  "Field evidence from management practices in Indian manufacturing points the "
  "same way, since firms improved when they received sustained technical "
  "assistance rather than instruction alone.")

P("Relational governance research adds the conditions under which such support "
  "is accepted. Trust, commitment and expected continuity make suppliers "
  "willing to disclose problems and absorb advice. Recent experimental "
  "evidence on value chain decarbonization shows that relational investment "
  "raises supplier cooperation. Support therefore works through a different "
  "channel from monitoring, and its effectiveness depends on the relationship "
  "rather than on the measurement system.")

P("The two literatures have developed largely in parallel. Monitoring research "
  "explains the incentive to appear compliant. Capability and supplier "
  "development research explains the ability to improve. Bringing them "
  "together yields a testable claim. Observability and feasibility are "
  "separate constraints, and environmental outcomes depend on which constraint "
  "a governance instrument relaxes.")

# ============================================================ hypotheses
H("3. Hypotheses", level=1)

H("3.1 Visibility and observable compliance", level=2)

P("Raising the visibility of supplier environmental performance attaches "
  "consequences to a record. Suppliers that expect verification prepare for "
  "it. Preparation includes completing documentation, formalising procedures, "
  "assigning responsibility and correcting easily corrected deficiencies. All "
  "of these raise measured compliance quickly and at low cost.", first_line=0)

para("H1. Greater supplier sustainability monitoring visibility increases "
     "observable compliance.", bold=True, italic=False, spacing=1.5,
     before=6, after=6, indent=0.4)

H("3.2 The divergence between compliance and capability", level=2)

P("Compliance and capability respond to different costs. Administrative "
  "responses are cheap, fast and fully within supplier control. Capability "
  "investment is expensive, slow and constrained by finance and knowledge. "
  "When visibility rises without any change in feasibility, suppliers should "
  "move along the cheap margin. The result is an uneven response, with "
  "administrative indicators improving more than indicators of productive "
  "capability.", first_line=0)

para("H2. Monitoring visibility alone produces smaller improvements in "
     "substantive environmental capability than in symbolic and administrative "
     "compliance.", bold=True, spacing=1.5, before=6, after=6, indent=0.4)

H("3.3 Capability support as a feasibility shift", level=2)

P("Capability support changes the option set. Training raises knowledge, "
  "engineering assistance lowers the cost of process change, and shared "
  "investment relieves the capital constraint. Support alone, however, lacks "
  "direction, since a supplier facing no verification has weak reasons to "
  "prioritise environmental improvement over other uses of new capacity.",
  first_line=0)

P("Combining the two instruments aligns direction with ability. Visibility "
  "tells the supplier which improvements will be noticed. Support makes those "
  "improvements achievable. The prediction is therefore an interaction rather "
  "than two additive main effects.")

para("H3. Buyer capability support strengthens the effect of monitoring "
     "visibility on substantive environmental improvement.", bold=True,
     spacing=1.5, before=6, after=6, indent=0.4)

H("3.4 Resource constraints as a boundary condition", level=2)

P("The argument implies a moderator that is observable before treatment. "
  "Suppliers with slack finance, technical staff and measurement equipment can "
  "convert attention into improvement without help. Suppliers without those "
  "resources cannot, so their response to visibility concentrates in the "
  "administrative margin. The divergence predicted in H2 should therefore be "
  "widest among the most constrained suppliers.", first_line=0)

para("H4. The divergence between observable compliance and substantive "
     "capability is greatest where suppliers face high resource constraints.",
     bold=True, spacing=1.5, before=6, after=6, indent=0.4)

H("3.5 Relational commitment and defensive response", level=2)

P("Monitoring can also provoke defence. Suppliers that expect penalties "
  "without continuity have reason to conceal problems, present selectively and "
  "avoid disclosing difficulties that would invite scrutiny. Relational "
  "commitment changes that calculation, since a supplier expecting a continuing "
  "relationship treats disclosure of a problem as a route to assistance rather "
  "than as an admission of failure.", first_line=0)

para("H5. Relational commitment reduces defensive responses to monitoring "
     "visibility.", bold=True, spacing=1.5, before=6, after=6, indent=0.4)

PL("Figure 1 summarises the two paths and the boundary conditions.")

figure("/projects/sandbox/ft50_scan/figure1_model.png", width=6.2)
caption("Figure 1. The visibility and capability model of supplier "
        "environmental response")
source("Source. Developed by the author from the monitoring, decoupling, "
       "supplier development and capability literatures reviewed above.")

# ============================================================ setting
H("4. Empirical setting", level=1)

P("The study is designed for a multi-tier value chain in Asia that supplies "
  "either processed agricultural goods or light manufactured components to "
  "buyers with formal environmental requirements. India offers a workable "
  "site, since it combines a large base of small and medium suppliers with "
  "buyers that already run supplier audit programmes.", first_line=0)

P("Three features make the setting appropriate for the theory. Supplier "
  "capability varies widely, which gives the feasibility constraint room to "
  "operate. Buyer governance is strong enough that a visibility manipulation "
  "is credible rather than hypothetical. Environmental requirements are "
  "tightening quickly, so the questions being asked are live for the firms "
  "involved.")

P("Access requires a partner buyer or an industry association that already "
  "conducts supplier assessment. The partner provides the audit "
  "infrastructure, the sampling frame and the authority that makes both "
  "manipulations real. Without such a partner the design cannot be "
  "implemented, and this dependency is the central execution risk of the "
  "study.")

# ============================================================ phase 1
H("5. Phase 1, qualitative mechanism discovery", level=1)

H("5.1 Sampling and interviews", level=2)

P("The first phase interviews 24 to 30 suppliers drawn from the partner's "
  "supplier base, stratified by size and by prior audit exposure. Interviews "
  "run for 45 to 75 minutes with the owner or the senior operations manager, "
  "since these are the people who decide what gets reported and what gets "
  "changed.", first_line=0)

P("The protocol asks how suppliers prepare for assessment, what they change "
  "before an audit, what they would change if resources allowed, and where "
  "they see the difference between satisfying a buyer and improving "
  "production. Appendix A gives the full protocol.")

H("5.2 Coding", level=2)

P("Transcripts are coded abductively against the two constructs of interest. "
  "First-order codes capture supplier language about reporting, verification, "
  "cost, equipment, knowledge and trust. Second-order codes group these into "
  "the observability and feasibility categories, with disconfirming material "
  "recorded rather than set aside. A second coder codes a random 25 per cent "
  "of transcripts, and agreement is reported.", first_line=0)

H("5.3 The role of Phase 1 in the design", level=2)

P("This phase is not the empirical contribution of the paper. It has three "
  "specific jobs. It establishes whether suppliers themselves separate "
  "reporting from changing, which is the premise of the whole design. It "
  "supplies the wording and content of both manipulations so that they match "
  "real buyer practice. It identifies which capability investments are "
  "realistic within a six-month window, which determines what the endline "
  "audit should measure.", first_line=0)

caption("Table 1. Phase 1 interview sample, planned composition")
table(
    ["Stratum", "Supplier size", "Prior audit exposure", "Target interviews"],
    [
        ["1", "Micro and small", "None or one assessment", "8 to 10"],
        ["2", "Micro and small", "Repeated assessment", "6 to 8"],
        ["3", "Medium", "None or one assessment", "5 to 6"],
        ["4", "Medium", "Repeated assessment", "5 to 6"],
        ["Total", "", "", "24 to 30"],
    ],
    widths=[0.8, 1.5, 2.1, 1.3],
)
source("Source. Planned by the author. Final composition will follow the "
       "partner's supplier register and will be reported as achieved rather "
       "than as planned.")

caption("Table 2. Phase 1 themes sought and their consequences for the "
        "experimental design")
table(
    ["Theme sought in interviews", "Consequence for the design"],
    [
        ["Language separating reporting duty from production change",
         "Confirms or refutes the premise of the compliance and capability "
         "distinction"],
        ["Actions taken specifically in anticipation of assessment",
         "Defines the administrative compliance outcome family"],
        ["Improvements suppliers want but cannot fund or staff",
         "Defines the capability investment outcome family"],
        ["Fear of penalty and selective presentation",
         "Defines the defensive response measures used to test H5"],
        ["Forms of buyer help considered useful and credible",
         "Determines the content of the capability support manipulation"],
        ["Time required for a visible process change",
         "Sets the interval between treatment and the endline audit"],
    ],
    widths=[3.0, 3.2],
)
source("Source. Planned by the author, following the design logic set out "
       "above.")

# ============================================================ phase 2
H("6. Phase 2, experimental design", level=1)

H("6.1 Design and randomisation", level=2)

P("The experiment crosses monitoring visibility with buyer capability support "
  "in a two-by-two between-supplier design. Randomisation is at the supplier "
  "level, stratified by buyer site, supplier size and baseline audit score, "
  "with equal allocation across the four cells. Stratification protects "
  "balance on the variables most likely to predict the outcomes.",
  first_line=0)

caption("Table 3. Experimental cells and treatment content")
table(
    ["Cell", "Visibility", "Capability support", "What the supplier receives"],
    [
        ["A", "Low", "Low",
         "Existing routine assessment only, with no additional verification "
         "and no assistance"],
        ["B", "Low", "High",
         "Routine assessment plus training, engineering assistance and a "
         "measurement toolkit"],
        ["C", "High", "Low",
         "Announced environmental verification with itemised feedback and "
         "buyer visibility of results"],
        ["D", "High", "High",
         "Announced verification with itemised feedback, plus training, "
         "engineering assistance and a measurement toolkit"],
    ],
    widths=[0.6, 0.9, 1.2, 3.5],
)
source("Source. Design developed by the author. Exact treatment content will "
       "be finalised from the Phase 1 interviews and from the partner's "
       "existing assessment protocol.")

H("6.2 Manipulating monitoring visibility", level=2)

P("Suppliers in the high visibility condition are informed that a specified "
  "set of environmental indicators will be verified on site, that results will "
  "be itemised and shared with the buyer's sourcing team, and that the same "
  "indicators will be reviewed again at a stated later date. The manipulation "
  "changes what the supplier expects to be seen and by whom.", first_line=0)

P("Suppliers in the low visibility condition continue under the existing "
  "assessment regime with no additional verification and no new reporting. "
  "The contrast is therefore an increase in verification and salience rather "
  "than the introduction of monitoring where none existed.")

H("6.3 Manipulating capability support", level=2)

P("The high support condition delivers a package with three components. A "
  "training component covers process improvement, resource use measurement and "
  "waste recovery. An engineering component provides on-site technical advice "
  "on a supplier-selected problem. A measurement component supplies simple "
  "metering or monitoring equipment so that the supplier can observe its own "
  "resource use.", first_line=0)

P("The low support condition receives no assistance beyond existing practice. "
  "Support content is held constant across suppliers so that the treatment is "
  "a shift in feasibility rather than a bundle that varies with supplier "
  "requests. Take-up is recorded for every supplier, which allows both "
  "intention-to-treat and treatment-on-the-treated estimation.")

H("6.4 Procedure and timeline", level=2)

P("A baseline audit and survey precede randomisation. Treatments are delivered "
  "over five weeks. A midline measurement at week 14 captures administrative "
  "response, which is expected to move first. An endline audit and independent "
  "verification at week 26 capture behavioural adoption and capability "
  "investment, which need longer to appear. Figure 2 sets out the sequence.",
  first_line=0)

figure("/projects/sandbox/ft50_scan/figure2_procedure.png", width=6.3)
caption("Figure 2. Procedure and measurement points for the field experiment")
source("Source. Prepared by the author. Intervals reflect the time suppliers "
       "are expected to need for administrative and physical changes "
       "respectively, and will be confirmed in Phase 1.")

# ============================================================ measures
H("7. Measures", level=1)

P("Outcomes are pre-specified in three families and are never combined into a "
  "single environmental performance index. The families exist because the "
  "theory predicts different treatment effects for each, and a combined index "
  "would average that prediction away.", first_line=0)

P("Within each family, indicators are standardised and averaged into a family "
  "index, and the family index is the primary outcome. Individual indicators "
  "are reported as secondary evidence. This keeps the number of primary tests "
  "small while preserving detail.")

caption("Table 4. Outcome families, indicators and data sources")
table(
    ["Family", "Indicators", "Source of data"],
    [
        ["Family 1. Administrative compliance",
         "Documentation completeness, written procedures in place, "
         "responsibility assigned, code items formally satisfied, disclosure "
         "completeness",
         "Buyer assessment records and audit checklists"],
        ["Family 2. Behavioural adoption",
         "Adoption of specified environmental practices, housekeeping and "
         "segregation of waste streams, maintenance routines actually "
         "performed, use of supplied measurement equipment",
         "Independent on-site verification and observation"],
        ["Family 3. Capability investment",
         "Expenditure on process or equipment change, staff time assigned to "
         "environmental work, training completed, metering installed, "
         "measured resource use per unit of output",
         "Supplier accounts, purchase records, meter readings and endline "
         "audit"],
        ["Reporting accuracy",
         "Agreement between supplier-reported values and independently "
         "verified values",
         "Comparison of self-report with verification data"],
        ["Defensive response",
         "Concealment observed at audit, refusal of access, selective "
         "presentation, non-disclosure of known problems",
         "Auditor records and verification notes"],
        ["Relationship outcomes",
         "Order continuation, order volume, supplier retention, buyer "
         "relationship quality rating",
         "Buyer transaction records"],
    ],
    widths=[1.5, 2.6, 2.1],
)
source("Source. Compiled by the author. Indicator wording will be finalised "
       "from the Phase 1 interviews and the partner's audit instrument, and "
       "the final list will be lodged in the pre-registration.")

P("Reporting accuracy deserves separate attention because it distinguishes the "
  "two mechanisms directly. If visibility raises reported performance while "
  "verified performance stays flat, accuracy falls. That pattern is the "
  "clearest available signature of compliance without capability.")

P("Two moderators are measured before treatment. Resource constraint combines "
  "access to finance, technical staff, measurement equipment and available "
  "working capital. Relational commitment combines expected continuity, trust "
  "in the buyer and relationship-specific investment. Both use established "
  "multi-item measures and are collected at baseline so that they cannot be "
  "affected by treatment.")

P("Covariates recorded at baseline include supplier size, age, ownership, "
  "product category, export share, prior audit exposure, baseline audit score, "
  "baseline resource use per unit and buyer site. These enter the analysis as "
  "controls and as the basis for the stratification.")

# ============================================================ analysis
H("8. Analysis plan", level=1)

P("The plan below is written before any data exist and will be lodged in a "
  "public registry before randomisation. Deviations will be reported as "
  "deviations.", first_line=0)

P("The main specification estimates the following equation for each outcome "
  "family, where the outcome is the standardised family index for supplier i, "
  "Vis and Sup are the two randomised indicators, X is the vector of baseline "
  "covariates including the baseline value of the outcome, and the model "
  "includes randomisation stratum fixed effects.")

eq("Y(i) = a + b1 Vis(i) + b2 Sup(i) + b3 Vis(i) x Sup(i) + c X(i) + "
   "stratum effects + e(i)")

P("H1 is tested by b1 on the administrative compliance family. H3 is tested by "
  "b3 on the capability investment family. H2 requires a comparison across "
  "families rather than within one, so the data are stacked by family and the "
  "test is the interaction between the visibility indicator and a family "
  "indicator, with standard errors clustered by supplier.", first_line=0)

eq("Y(i,f) = a + d1 Vis(i) + d2 Family(f) + d3 Vis(i) x Family(f) + "
   "c X(i) + stratum effects + u(i,f)")

P("H4 adds the baseline resource constraint measure and its interactions, so "
  "the relevant coefficient is the triple interaction between visibility, "
  "family and resource constraint. H5 estimates the effect of visibility on "
  "the defensive response index and tests the interaction between visibility "
  "and baseline relational commitment.", first_line=0)

P("Moderation analyses use continuous moderators without splitting, and "
  "marginal effects are reported at the twenty-fifth and seventy-fifth "
  "percentiles. Because both moderators are measured at baseline, these "
  "analyses are pre-specified rather than exploratory, but they remain "
  "correlational in the moderator dimension and will be described that way.")

P("Inference follows three rules. Primary tests are the six family-level "
  "contrasts named in Table 5, and their p-values are adjusted for multiple "
  "hypotheses using a stepdown resampling procedure. Secondary indicator-level "
  "results are reported without adjustment and labelled as descriptive. "
  "Estimates are reported as standardised effects with confidence intervals "
  "rather than as significance verdicts.")

caption("Table 5. Pre-specified mapping from hypotheses to statistical tests")
table(
    ["Hypothesis", "Outcome", "Coefficient", "Predicted sign"],
    [
        ["H1", "Administrative compliance index", "b1 (visibility)",
         "Positive"],
        ["H2", "Stacked families, compliance versus capability",
         "d3 (visibility x family)",
         "Compliance effect exceeds capability effect"],
        ["H3", "Capability investment index",
         "b3 (visibility x support)", "Positive"],
        ["H4", "Stacked families with moderator",
         "Triple interaction with resource constraint",
         "Divergence widens as constraint rises"],
        ["H5", "Defensive response index",
         "Interaction of visibility with relational commitment", "Negative"],
        ["Mechanism check", "Reporting accuracy",
         "b1 (visibility) with support held low", "Negative"],
    ],
    widths=[1.0, 2.0, 1.9, 1.3],
)
source("Source. Prepared by the author as part of the pre-analysis plan.")

# ============================================================ power
H("9. Statistical power", level=1)

P("Power calculations assume a two-sided test at the five per cent level with "
  "eighty per cent power, equal allocation across four cells, and a two-sample "
  "comparison of standardised means. The required sample per arm is twice the "
  "square of the sum of the two critical values divided by the squared effect "
  "size, which gives approximately 15.7 divided by the squared effect size.",
  first_line=0)

P("Main effects pool two cells against two, so they are well powered at "
  "feasible sample sizes. Interaction contrasts have four times the variance "
  "of a main-effect contrast, so the detectable interaction is twice as large. "
  "Covariate adjustment recovers part of that loss, and the figures below "
  "assume that baseline covariates explain forty per cent of outcome variance.")

caption("Table 6. Minimum detectable standardised effects by total sample size")
table(
    ["Total suppliers", "Per cell", "Main effect, unadjusted",
     "Main effect, adjusted", "Interaction, unadjusted",
     "Interaction, adjusted"],
    [
        ["250", "62 to 63", "0.35", "0.27", "0.71", "0.55"],
        ["400", "100", "0.28", "0.22", "0.56", "0.43"],
        ["500", "125", "0.25", "0.19", "0.50", "0.39"],
    ],
    widths=[1.1, 0.8, 1.1, 1.0, 1.1, 1.1],
)
source("Source. Calculated by the author using the stated assumptions, namely "
       "a two-sided test at the five per cent level, eighty per cent power, "
       "and forty per cent of outcome variance explained by baseline "
       "covariates in the adjusted columns.")

P("Three implications follow. A sample of 250 suppliers cannot credibly test "
  "the interaction that carries H3, since it would require an effect of more "
  "than half a standard deviation. A sample of 400 is the practical minimum. A "
  "sample of 500 is preferable and provides room for attrition.", first_line=0)

P("Clustering reduces effective sample size where suppliers share a buyer "
  "site. With an intra-cluster correlation of 0.05 and an average of eight "
  "suppliers per site, the design effect is approximately 1.35, which inflates "
  "the detectable effects above by about sixteen per cent. Randomising within "
  "site, as planned, keeps the treatment contrast inside clusters and limits "
  "this penalty.")

# ============================================================ validity
H("10. Threats to validity and planned robustness checks", level=1)

P("The design faces several specific threats, and each has a planned response. "
  "The responses are stated in advance so that they are not selected after "
  "seeing the results.", first_line=0)

caption("Table 7. Threats to validity and planned mitigation")
table(
    ["Threat", "Planned mitigation"],
    [
        ["Experimenter demand, since suppliers may respond to being studied "
         "rather than to visibility",
         "Deliver treatments through the buyer's normal channels, avoid "
         "research framing, and rely on verified outcomes rather than "
         "self-report for the primary indices"],
        ["Differential attrition across cells",
         "Report attrition by cell, bound the estimates using extreme value "
         "assumptions, and pre-specify an intention-to-treat analysis as "
         "primary"],
        ["Spillover between suppliers that know each other",
         "Randomise within site, measure supplier awareness of other "
         "suppliers' treatment at endline, and report estimates excluding "
         "suppliers who report awareness"],
        ["Gaming of verified indicators",
         "Use unannounced verification for a random subsample and compare "
         "announced with unannounced results"],
        ["Support take-up below assignment",
         "Report take-up rates and estimate both intention-to-treat and "
         "instrumented treatment-on-the-treated effects"],
        ["Outcome families that move at different speeds",
         "Measure administrative outcomes at midline and capability outcomes "
         "at endline, and report both measurement points for every family"],
        ["Partner buyer interest in a favourable result",
         "Contract independent verification, agree publication rights before "
         "data collection, and pre-register outcomes and analyses"],
    ],
    widths=[2.6, 3.6],
)
source("Source. Compiled by the author from the design constraints described "
       "above.")

P("Additional robustness checks are pre-specified. Estimates will be reported "
  "with and without covariates, with randomisation inference as well as "
  "conventional standard errors, using winsorised and untransformed outcomes, "
  "and separately for agricultural and manufacturing suppliers where both are "
  "present.", first_line=0)

P("A finding of no interaction effect would also be informative and will be "
  "reported as such. If capability support does not change how suppliers "
  "respond to visibility, the theoretical claim that feasibility is the "
  "binding constraint is wrong, and the paper will say so rather than search "
  "for a subgroup in which it holds.")

# ============================================================ ethics
H("11. Ethics and research governance", level=1)

P("The study requires institutional ethics approval before any contact with "
  "suppliers. Consent is obtained for the interviews and for the survey "
  "components, and suppliers are told that participation does not affect their "
  "commercial relationship.", first_line=0)

P("Two design features raise specific obligations. Withholding capability "
  "support from half the sample is defensible only because support is an "
  "addition to existing practice rather than a removal of anything suppliers "
  "already receive, and the partner agrees to extend the support package to "
  "control suppliers after the endline audit. Verification results are shared "
  "with suppliers alongside the buyer so that the study does not create a "
  "one-sided information advantage.")

P("Data handling follows a plan agreed with the partner. Supplier identifiers "
  "are separated from analysis data, published results are reported at a level "
  "that prevents identification of individual firms, and the publication "
  "agreement prevents the partner from suppressing unfavourable findings.")

# ============================================================ contribution
H("12. Expected contributions", level=1)

P("The first contribution is conceptual. Observability and capability are "
  "treated as separate constructs with separate antecedents, and the study "
  "provides a measurement strategy that keeps them apart. That separation "
  "gives a precise account of when governance produces the appearance of "
  "improvement and when it produces improvement.", first_line=0)

P("The second contribution is theoretical integration. Monitoring research, "
  "decoupling research and supplier development research each explain part of "
  "supplier environmental response. The visibility and capability account "
  "specifies how they fit together, since one literature describes an "
  "incentive constraint and the other describes a feasibility constraint.")

P("The third contribution is methodological. Pre-specifying three outcome "
  "families and measuring them through verification rather than self-report "
  "offers a template for research on supplier sustainability, where combined "
  "performance indices have made compliance and capability difficult to "
  "distinguish.")

P("The fourth contribution is practical. If the predictions hold, buyers that "
  "increase verification without funding capability should expect better "
  "records and unchanged emissions. That result would matter for Scope 3 "
  "programmes, for due diligence regulation and for the design of supplier "
  "development budgets.")

P("The distinction is also portable beyond environmental management. Any "
  "setting in which a principal can observe an agent more closely than the "
  "agent can improve should show the same divergence, which includes quality "
  "systems, workplace safety, financial reporting and algorithmic monitoring "
  "of work.")

# ============================================================ limitations
H("13. Limitations", level=1)

P("Four limitations are known in advance. The study runs inside one value "
  "chain with one partner buyer, so the estimates describe suppliers in that "
  "relationship rather than suppliers in general. Replication with a second "
  "partner in a different sector would address this and is planned as an "
  "extension.", first_line=0)

P("The observation window of twenty-six weeks is short relative to capability "
  "formation. Some investments that visibility and support together make "
  "possible will not appear within the window, so the capability estimates "
  "should be read as lower bounds. A follow-up audit twelve months after "
  "treatment is planned where access permits.")

P("Capability support is delivered as a fixed package, which identifies the "
  "effect of that package rather than the effect of support in general. "
  "Component-level effects cannot be separated in this design, and doing so "
  "would require a larger factorial study.")

P("Finally, the moderators are measured rather than manipulated. Tests of H4 "
  "and H5 therefore support claims about boundary conditions with less "
  "confidence than the randomised tests of H1 and H3, and they will be "
  "reported with that qualification stated.")

# ============================================================ conclusion
H("14. Conclusion", level=1)

P("Making supplier sustainability visible has become the default instrument of "
  "value chain environmental governance. This study argues that the instrument "
  "is well suited to a problem it is not usually asked to solve. Visibility "
  "changes what suppliers are rewarded for showing, and it does that "
  "reliably. It does not change what suppliers are able to do.", first_line=0)

P("The design separates those two outcomes and tests whether buyer capability "
  "support is what converts one into the other. The value of the study does "
  "not depend on the direction of the result. Evidence that visibility alone "
  "produces substantive change would be equally informative, since it would "
  "show that feasibility is not the binding constraint that this account "
  "assumes.")

caption("Table 8. Results template, to be populated after data collection")
table(
    ["Outcome family", "Visibility effect", "Support effect",
     "Interaction effect", "Observations"],
    [
        ["Administrative compliance", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["Behavioural adoption", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["Capability investment", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["Reporting accuracy", "[ ]", "[ ]", "[ ]", "[ ]"],
        ["Defensive response", "[ ]", "[ ]", "[ ]", "[ ]"],
    ],
    widths=[1.7, 1.2, 1.1, 1.2, 1.0],
)
source("Source. Template prepared by the author. Cells are deliberately empty "
       "because no data have been collected, and they will be filled with "
       "standardised effects and confidence intervals from the pre-registered "
       "specification.")

# ============================================================ references
page_break()
H("References", level=1)

para("The list below records the works the argument draws on and the journal "
     "sources used to establish current editorial and empirical activity. "
     "Every entry should be checked against the original record before "
     "submission, and page ranges in particular should be verified.",
     italic=True, spacing=1.5, after=8)

refs = [
    "Baker, G. P. 1992. Incentive contracts and performance measurement. "
    "Journal of Political Economy 100(3) 598-614.",
    "Bloom, N., B. Eifert, A. Mahajan, D. McKenzie, J. Roberts. 2013. Does "
    "management matter? Evidence from India. Quarterly Journal of Economics "
    "128(1) 1-51.",
    "Bloom, N., J. Van Reenen. 2007. Measuring and explaining management "
    "practices across firms and countries. Quarterly Journal of Economics "
    "122(4) 1351-1408.",
    "Bromley, P., W. W. Powell. 2012. From smoke and mirrors to walking the "
    "talk, decoupling in the contemporary world. Academy of Management Annals "
    "6(1) 483-530.",
    "Chen, L., H. L. Lee. 2017. Sourcing under supplier responsibility risk, "
    "the effects of certification, audit, and contingency payment. Management "
    "Science 63(9) 2795-2812.",
    "Cohen, W. M., D. A. Levinthal. 1990. Absorptive capacity, a new "
    "perspective on learning and innovation. Administrative Science Quarterly "
    "35(1) 128-152.",
    "DiMaggio, P. J., W. W. Powell. 1983. The iron cage revisited, "
    "institutional isomorphism and collective rationality in organizational "
    "fields. American Sociological Review 48(2) 147-160.",
    "Distelhorst, G., J. Hainmueller, R. M. Locke. 2017. Does lean capability "
    "building improve labor standards? Evidence from the Nike supply chain. "
    "Management Science 63(3) 707-728.",
    "Dyer, J. H., H. Singh. 1998. The relational view, cooperative strategy "
    "and sources of interorganizational competitive advantage. Academy of "
    "Management Review 23(4) 660-679.",
    "Holmstrom, B., P. Milgrom. 1991. Multitask principal-agent analyses, "
    "incentive contracts, asset ownership, and job design. Journal of Law, "
    "Economics, and Organization 7(special issue) 24-52.",
    "Jira, C., M. W. Toffel. 2013. Engaging supply chains in climate change. "
    "Manufacturing and Service Operations Management 15(4) 559-577.",
    "Kalkanci, B., E. L. Plambeck. 2020. Managing supplier social and "
    "environmental impacts with voluntary versus mandatory disclosure to "
    "investors. Management Science 66(8) 3311-3328.",
    "Kim, Y. H., G. F. Davis. 2016. Challenges for global supply chain "
    "sustainability, evidence from conflict minerals reports. Academy of "
    "Management Journal 59(6) 1896-1916.",
    "Krause, D. R., R. B. Handfield, B. B. Tyler. 2007. The relationships "
    "between supplier development, commitment, social capital accumulation and "
    "performance improvement. Journal of Operations Management 25(2) 528-545.",
    "Locke, R., F. Qin, A. Brause. 2007. Does monitoring improve labor "
    "standards? Lessons from Nike. Industrial and Labor Relations Review 61(1) "
    "3-31.",
    "Meyer, J. W., B. Rowan. 1977. Institutionalized organizations, formal "
    "structure as myth and ceremony. American Journal of Sociology 83(2) "
    "340-363.",
    "Ocasio, W. 1997. Towards an attention-based view of the firm. Strategic "
    "Management Journal 18(S1) 187-206.",
    "Pagell, M., Z. Wu. 2009. Building a more complete theory of sustainable "
    "supply chain management using case studies of 10 exemplars. Journal of "
    "Supply Chain Management 45(2) 37-56.",
    "Plambeck, E. L., T. A. Taylor. 2016. Supplier evasion of a buyer's audit, "
    "implications for motivating supplier social and environmental "
    "responsibility. Manufacturing and Service Operations Management 18(2) "
    "184-197.",
    "Poppo, L., T. Zenger. 2002. Do formal contracts and relational governance "
    "function as substitutes or complements? Strategic Management Journal "
    "23(8) 707-725.",
    "Prendergast, C. 1999. The provision of incentives in firms. Journal of "
    "Economic Literature 37(1) 7-63.",
    "Short, J. L., M. W. Toffel, A. R. Hugill. 2016. Monitoring global supply "
    "chains. Strategic Management Journal 37(9) 1878-1897.",
    "Teece, D. J., G. Pisano, A. Shuen. 1997. Dynamic capabilities and "
    "strategic management. Strategic Management Journal 18(7) 509-533.",
    "Villena, V. H., D. A. Gioia. 2018. On the riskiness of lower-tier "
    "suppliers, managing sustainability in supply networks. Journal of "
    "Operations Management 64 65-87.",
    "Westphal, J. D., E. J. Zajac. 2001. Decoupling policy from practice, the "
    "case of stock repurchase programs. Administrative Science Quarterly 46(2) "
    "202-228.",
]
for r in refs:
    para(r, spacing=1.5, after=6)

para("Journal and publisher sources consulted for current editorial and "
     "empirical activity", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=12, after=6)

online = [
    "Management Science. Editorial statement, Strategy. "
    "https://pubsonline.informs.org/doi/10.1287/mnsc.2026.stratstmt.v72.n5",
    "Management Science. Eliciting supplier cooperation for value chain "
    "decarbonization, a field experiment with smallholder farmers in India. "
    "https://pubsonline.informs.org/doi/10.1287/mnsc.2024.05744",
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
    "Journal of International Business Studies. The uneven path to global "
    "value chain upgrading, regulations, private governance and supplier "
    "compliance. https://link.springer.com/article/10.1057/"
    "s41267-026-00888-1",
    "Journal of International Business Studies. Small worlds within global "
    "supply chains, implications for multinational enterprises' environmental, "
    "social and governance controversies. "
    "https://link.springer.com/article/10.1057/s41267-025-00796-w",
    "Strategic Management Journal. Physical climate change exposure and firms' "
    "adaptation strategy. "
    "https://sms.onlinelibrary.wiley.com/doi/full/10.1002/smj.3674",
]
for r in online:
    para(r, spacing=1.5, after=6)

source("Source. All online items above are publisher or journal pages "
       "consulted during design of this study. Content drawn from them was "
       "rephrased for compliance with licensing restrictions.")

# ============================================================ appendices
page_break()
H("Appendix A. Supplier interview protocol for Phase 1", level=1)

para("Opening and context", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=8)
N([
    "Describe the products supplied and the main buyers.",
    "Describe how buyers currently assess environmental performance.",
    "Describe what happens in the weeks before an assessment.",
])
para("Reporting and changing", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=8)
N([
    "Which requirements are satisfied mainly through records and documents.",
    "Which requirements need a change in equipment or in daily work.",
    "Where does the assessment record differ from what happens in production.",
    "What would an assessor miss on an ordinary working day.",
])
para("Constraints", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=8)
N([
    "Which environmental improvements have been considered and not made.",
    "What stopped them, considering cost, knowledge, staff and equipment.",
    "What help from a buyer would change that answer.",
    "How long would a visible change take once a decision was made.",
])
para("Relationship and disclosure", bold=True, italic=True,
     align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.5, before=8)
N([
    "How is a problem raised with a buyer, and what usually follows.",
    "What would make it easier to disclose a problem early.",
    "How does the expectation of continuing orders affect that decision.",
])
source("Source. Protocol drafted by the author. Wording will be piloted with "
       "three suppliers and revised before the main interviews.")

H("Appendix B. Manipulation content", level=1)

P("The high visibility condition is delivered as a written notice from the "
  "buyer's sourcing team, followed by a scheduled verification visit. The "
  "notice states the indicators to be verified, states that itemised results "
  "will be recorded and shared internally, and states the date of the "
  "follow-up review.", first_line=0)

P("The high support condition is delivered as three components over five "
  "weeks. The training component runs two half-day sessions on process "
  "improvement, resource measurement and waste recovery. The engineering "
  "component provides two on-site visits addressing a problem the supplier "
  "selects. The measurement component supplies metering equipment with "
  "instruction in its use.")

P("Both scripts will be finalised from the Phase 1 interviews so that wording "
  "matches existing buyer communication. Final scripts will be lodged with the "
  "pre-registration and reproduced in the published paper.")
source("Source. Prepared by the author. Content is provisional until the "
       "partner's communication practice is documented in Phase 1.")

H("Appendix C. Pre-specified primary outcomes", level=1)

N([
    "Administrative compliance index, measured at midline and endline.",
    "Behavioural adoption index, measured at endline through independent "
    "verification.",
    "Capability investment index, measured at endline through records and "
    "meter readings.",
    "Reporting accuracy, measured as agreement between self-report and "
    "verification.",
    "Defensive response index, measured from auditor records.",
    "Relationship outcomes, measured from buyer transaction records.",
])
P("Any outcome not listed here is secondary and will be reported as "
  "descriptive. The list will be fixed in the pre-registration before "
  "randomisation and will not be revised after the first data are seen.",
  first_line=0)
source("Source. Prepared by the author as part of the pre-analysis plan.")

out = "/projects/sandbox/ft50_scan/manuscript-visibility-capability.docx"
doc.save(out)
print("saved", out)
