import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

DOC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(DOC_DIR, ".."))
SRC_DIR = os.path.join(PROJECT_DIR, "src")
OUTPUT_PDF = os.path.join(DOC_DIR, "Coman_Ioan_Alexandru_project1.pdf")

NAVY = colors.HexColor("#0F294A")
ACCENT = colors.HexColor("#1D4ED8")
TEXT = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#475569")
SURFACE = colors.HexColor("#F4F7FB")
ZEBRA = colors.HexColor("#F8FAFC")
HEADER_BG = colors.HexColor("#E8EEF7")
BORDER = colors.HexColor("#CBD5E1")
GRID_LIGHT = colors.HexColor("#E2E8F0")
GREEN = colors.HexColor("#166534")
CRIMSON = colors.HexColor("#991B1B")

CONTENT_W = 512  # letter width 612 - 2 * 50pt margin


def register_code_fonts():
    consola = r"C:\Windows\Fonts\consola.ttf"
    consolab = r"C:\Windows\Fonts\consolab.ttf"
    if os.path.exists(consola) and os.path.exists(consolab):
        pdfmetrics.registerFont(TTFont("Consolas", consola))
        pdfmetrics.registerFont(TTFont("Consolas-Bold", consolab))
        return "Consolas", "Consolas-Bold"
    return "Courier", "Courier-Bold"


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 7.8)
        self.setStrokeColor(BORDER)
        self.setLineWidth(0.5)
        self.setFillColor(MUTED)

        if self._pageNumber > 1:
            self.drawString(50, 761, "KRR Project 1 \u2014 Resolution & Davis-Putnam SAT Solver")
            self.drawRightString(562, 761, "Coman Ioan Alexandru")
            self.line(50, 754, 562, 754)

        self.line(50, 44, 562, 44)
        self.drawString(50, 34, "Faculty of Mathematics and Computer Science, University of Bucharest (FMI UniBuc)")
        self.drawRightString(562, 34, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def build_pdf():
    code_font, code_font_bold = register_code_fonts()

    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=52,
        bottomMargin=52,
        title="Project 1: Knowledge Representation and Reasoning - Coman Ioan Alexandru",
        author="Coman Ioan Alexandru",
    )

    base_style = getSampleStyleSheet()["Normal"]

    def make_style(name, font_name="Helvetica", font_size=9, leading=12.5, color=TEXT, **kwargs):
        return ParagraphStyle(
            name,
            parent=base_style,
            fontName=font_name,
            fontSize=font_size,
            leading=leading,
            textColor=color,
            **kwargs,
        )

    kicker_style = make_style("Kicker", font_name="Helvetica-Bold", font_size=7.8, leading=10, color=ACCENT, spaceAfter=3)
    title_style = make_style("DocTitle", font_name="Helvetica-Bold", font_size=17, leading=21, color=NAVY, spaceAfter=3)
    subtitle_style = make_style("DocSubTitle", font_size=10, leading=13.5, color=MUTED, spaceAfter=8)
    meta_cell_style = make_style("MetaCell", font_size=8.6, leading=12.2, color=TEXT, spaceAfter=0)

    h1_style = make_style("Heading1_Custom", font_name="Helvetica-Bold", font_size=12, leading=15, color=NAVY, spaceBefore=0, spaceAfter=0)
    h2_style = make_style("Heading2_Custom", font_name="Helvetica-Bold", font_size=10, leading=13.5, color=ACCENT, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    body_style = make_style("Body_Custom", font_size=8.8, leading=12.4, color=TEXT, spaceAfter=5)
    body_tight_style = make_style("Body_Tight", font_size=8.6, leading=12, color=TEXT, spaceAfter=3)
    list_style = make_style("List_Custom", font_size=8.6, leading=12, color=TEXT, leftIndent=16, firstLineIndent=-10, spaceAfter=2.5)
    step_style = make_style("Step_Custom", font_size=8.6, leading=12.2, color=TEXT, leftIndent=18, firstLineIndent=-12, spaceAfter=2.5)
    formula_style = make_style("Formula_Custom", font_size=8.8, leading=13, color=NAVY, alignment=TA_CENTER, spaceAfter=0)
    caption_style = make_style("Caption_Custom", font_size=8.2, leading=11.5, color=MUTED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=6)
    ref_style = make_style("Ref_Custom", font_size=8.5, leading=12, color=TEXT, leftIndent=16, firstLineIndent=-16, spaceAfter=3.5)

    cell_style = make_style("Cell_Custom", font_size=7.7, leading=10.2, color=TEXT, spaceAfter=0)
    cell_center_style = make_style("Cell_Center", font_size=7.7, leading=10.2, color=TEXT, alignment=TA_CENTER, spaceAfter=0)
    cell_code_style = make_style("Cell_Code", font_name=code_font, font_size=7.3, leading=9.8, color=TEXT, spaceAfter=0)
    clause_cell_style = make_style("Clause_Cell", font_size=8.4, leading=11.8, color=TEXT, spaceAfter=0)

    code_hdr_style = make_style("Code_Hdr", font_name=code_font_bold, font_size=8.5, leading=11, color=NAVY, spaceAfter=0)
    code_sub_style = make_style("Code_Sub", font_name="Helvetica", font_size=8, leading=11, color=MUTED, spaceAfter=0)
    code_style = make_style("Code_Custom", font_name=code_font, font_size=6.5, leading=6.85, color=TEXT, spaceAfter=0)

    def section_banner(title_text, top_space=8):
        tbl = Table([[Paragraph(title_text, h1_style)]], colWidths=[CONTENT_W])
        tbl.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), top_space),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LINEBELOW", (0, 0), (-1, -1), 1.1, ACCENT),
        ]))
        return tbl

    def callout_box(inner_flowables, border_color=ACCENT, bg_color=SURFACE, pad_v=6, pad_h=9):
        tbl = Table([[inner_flowables]], colWidths=[CONTENT_W])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), bg_color),
            ("LINEBEFORE", (0, 0), (0, -1), 2.5, border_color),
            ("LINEABOVE", (0, 0), (-1, 0), 0.4, BORDER),
            ("LINEBELOW", (0, -1), (-1, -1), 0.4, BORDER),
            ("LINEAFTER", (-1, 0), (-1, -1), 0.4, BORDER),
            ("LEFTPADDING", (0, 0), (-1, -1), pad_h),
            ("RIGHTPADDING", (0, 0), (-1, -1), pad_h),
            ("TOPPADDING", (0, 0), (-1, -1), pad_v),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ]))
        return tbl

    def make_data_table(data, col_widths, align_rules=None, pad_v=4.5):
        table = Table(data, colWidths=col_widths, repeatRows=1)
        styles = [
            ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
            ("TEXTCOLOR", (0, 0), (-1, 0), NAVY),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 7.8),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 7.7),
            ("LINEABOVE", (0, 0), (-1, 0), 0.8, NAVY),
            ("LINEBELOW", (0, 0), (-1, 0), 1.0, ACCENT),
            ("LINEBELOW", (0, -1), (-1, -1), 0.8, NAVY),
            ("INNERGRID", (0, 1), (-1, -1), 0.35, GRID_LIGHT),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ZEBRA]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, 0), 5),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
            ("TOPPADDING", (0, 1), (-1, -1), pad_v),
            ("BOTTOMPADDING", (0, 1), (-1, -1), pad_v),
        ]
        if align_rules:
            styles.extend(align_rules)
        table.setStyle(TableStyle(styles))
        return table

    def code_listing_box(num_label, rel_path, desc, fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            code_text = f.read().rstrip("\n")
        header_p = Paragraph(
            f"<b>{num_label} &nbsp;{rel_path}</b> &nbsp;<font name='Helvetica' size='8.2' color='#475569'>\u2014 {desc}</font>",
            code_hdr_style,
        )
        code_pre = Preformatted(code_text, code_style)
        tbl = Table([[header_p], [code_pre]], colWidths=[CONTENT_W])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
            ("BACKGROUND", (0, 1), (-1, 1), ZEBRA),
            ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACCENT),
            ("LINEABOVE", (0, 0), (-1, 0), 0.5, BORDER),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, BORDER),
            ("LINEBELOW", (0, 1), (-1, 1), 0.5, BORDER),
            ("LINEAFTER", (-1, 0), (-1, -1), 0.5, BORDER),
            ("LEFTPADDING", (0, 0), (-1, 0), 8),
            ("RIGHTPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, 0), 4.5),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 4.5),
            ("LEFTPADDING", (0, 1), (-1, 1), 8),
            ("RIGHTPADDING", (0, 1), (-1, 1), 6),
            ("TOPPADDING", (0, 1), (-1, 1), 5),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 5),
        ]))
        return tbl

    story = []

    # ==================== PAGE 1 ====================
    story.append(Paragraph("KNOWLEDGE REPRESENTATION AND REASONING &nbsp;&middot;&nbsp; PROJECT 1", kicker_style))
    story.append(Paragraph("Project 1: Knowledge Representation and Reasoning", title_style))
    story.append(Paragraph("Automated Theorem Proving via Resolution and the Davis-Putnam SAT Solver", subtitle_style))

    meta_table = Table(
        [
            [
                Paragraph("<b>Author:</b> Coman Ioan Alexandru", meta_cell_style),
                Paragraph("<b>Institution:</b> FMI, University of Bucharest (UniBuc)", meta_cell_style),
            ],
            [
                Paragraph("<b>Course:</b> Knowledge Representation and Reasoning", meta_cell_style),
                Paragraph("<b>Instructor:</b> Conf. dr. Marina Anca Cidota", meta_cell_style),
            ],
            [
                Paragraph("<b>Implementation:</b> SWI-Prolog + Python Tkinter GUI", meta_cell_style),
                Paragraph("<b>Submission Deadline:</b> December 12th, 2026", meta_cell_style),
            ],
        ],
        colWidths=[256, 256],
    )
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, NAVY),
        ("LINEABOVE", (0, 0), (-1, 0), 0.5, BORDER),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, BORDER),
        ("LINEAFTER", (-1, 0), (-1, -1), 0.5, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 8))

    story.append(KeepTogether([
        section_banner("1. Subject 1: First-Order and Propositional Resolution", top_space=4),
        Spacer(1, 2),
        Paragraph("1.a) Knowledge Base in Natural Language and First-Order Representation", h2_style),
    ]))

    story.append(Paragraph(
        "The chosen original domain models the academic standing and graduation eligibility of university students. "
        "The knowledge base consists of four sentences expressed with universal quantifiers and individual constants:",
        body_style,
    ))
    story.append(Paragraph("1. Every student who submits all required assignments and passes the final exam qualifies for graduation.", list_style))
    story.append(Paragraph("2. Any student who is diligent submits all required assignments.", list_style))
    story.append(Paragraph("3. Every student who attends all lectures passes the final exam.", list_style))
    story.append(Paragraph("4. Alex is an enrolled student who is diligent and attends all lectures.", list_style))
    story.append(Paragraph("<b>Question (Entailment Query):</b> Does Alex qualify for graduation? (Goal: <i>graduates(alex)</i>)", list_style))
    story.append(Spacer(1, 4))

    fol_box_content = [
        Paragraph(
            "<b>Vocabulary:</b> Constant: <i>alex</i> &nbsp;|&nbsp; "
            "Predicates: <i>student(X), submits(X), passes(X), diligent(X), attends(X), graduates(X)</i>",
            body_tight_style,
        ),
        Paragraph(
            "<b>First-Order Logic (FOL) Formalization:</b><br/>"
            "1. &nbsp;&forall;X ((student(X) &and; submits(X) &and; passes(X)) &rarr; graduates(X))<br/>"
            "2. &nbsp;&forall;Y ((student(Y) &and; diligent(Y)) &rarr; submits(Y))<br/>"
            "3. &nbsp;&forall;Z ((student(Z) &and; attends(Z)) &rarr; passes(Z))<br/>"
            "4. &nbsp;student(alex) &and; diligent(alex) &and; attends(alex)<br/>"
            "<b>Query:</b> &nbsp;<i>graduates(alex)</i>",
            ParagraphStyle("FOLInner", parent=body_tight_style, spaceAfter=0, leading=13),
        ),
    ]
    story.append(callout_box(fol_box_content, border_color=ACCENT, bg_color=SURFACE, pad_v=6, pad_h=10))
    story.append(Spacer(1, 6))

    story.append(Paragraph("1.b) Transformation to CNF and Manual Resolution Proof", h2_style))
    story.append(Paragraph(
        "By eliminating implications (&alpha; &rarr; &beta; &equiv; &not;&alpha; &or; &beta;), applying De Morgan's laws, "
        "dropping universal quantifiers, and adjoining the negated query (&not;graduates(alex)), we obtain the seven-clause refutation set:",
        body_style,
    ))

    clause_table = Table(
        [
            [
                Paragraph("<b>C1:</b> {&not;student(X), &not;submits(X), &not;passes(X), graduates(X)}", clause_cell_style),
                Paragraph("<b>C4:</b> {student(alex)}", clause_cell_style),
            ],
            [
                Paragraph("<b>C2:</b> {&not;student(Y), &not;diligent(Y), submits(Y)}", clause_cell_style),
                Paragraph("<b>C5:</b> {diligent(alex)}", clause_cell_style),
            ],
            [
                Paragraph("<b>C3:</b> {&not;student(Z), &not;attends(Z), passes(Z)}", clause_cell_style),
                Paragraph("<b>C6:</b> {attends(alex)}", clause_cell_style),
            ],
            [
                Paragraph("<b>C7:</b> {&not;graduates(alex)} &nbsp;<font color='#991B1B'><i>(Negated Goal)</i></font>", clause_cell_style),
                Paragraph("", clause_cell_style),
            ],
        ],
        colWidths=[326, 186],
    )
    clause_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ZEBRA),
        ("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#FEF2F2")),
        ("SPAN", (0, 3), (1, 3)),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBELOW", (0, 2), (-1, 2), 0.4, BORDER),
        ("LINEBEFORE", (1, 0), (1, 2), 0.4, GRID_LIGHT),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(clause_table)
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        "Applying binary resolution with MGU substitutions [X/alex], [Y/alex], and [Z/alex] derives the empty clause [] in eight steps "
        "(see Figure 1 on the next page), proving that <i>KB |= graduates(alex)</i>.",
        body_style,
    ))

    # ==================== PAGE 2 ====================
    story.append(PageBreak())

    tree_img_path = os.path.join(DOC_DIR, "resolution_tree.png")
    # Preserve native aspect ratio (2474 x 2724 -> 0.90822)
    img_w = 390
    img_h = round(img_w * 2724 / 2474)  # 429pt
    tree_img = Image(tree_img_path, width=img_w, height=img_h)
    tree_img.hAlign = "CENTER"

    img_frame = Table([[tree_img]], colWidths=[CONTENT_W])
    img_frame.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(img_frame)
    story.append(Paragraph(
        "<b>Figure 1:</b> Manual Refutation Resolution Tree in First-Order Logic. Deriving the empty clause [] confirms <i>KB |= graduates(alex)</i>.",
        caption_style,
    ))

    fol_table_data = [
        ["Test Instance", "Course Example / CNF Formula Summary", "Result", "Ops Done"],
        [
            Paragraph("<b>Own Example</b>", cell_style),
            Paragraph("Alex university graduation (4 sentences + negated query)", cell_style),
            Paragraph("<font color='#0F294A'><b>refutation_success</b></font>", cell_center_style),
            Paragraph("<b>10</b>", cell_center_style),
        ],
        [
            Paragraph("<b>C3 p.30</b>", cell_style),
            Paragraph("Three-block problem: On(a,b), On(b,c), Green(a), &not;Green(c), &not;On(x,y) &or; &not;Green(x) &or; Green(y)", cell_style),
            Paragraph("<font color='#0F294A'><b>refutation_success</b></font>", cell_center_style),
            Paragraph("<b>5</b>", cell_center_style),
        ],
        [
            Paragraph("<b>C3 p.33</b>", cell_style),
            Paragraph("Peano Plus: Plus(zero,x,x), &not;Plus(x,y,z) &or; Plus(succ(x),y,succ(z)), &not;Plus(2,3,u)", cell_style),
            Paragraph("<font color='#0F294A'><b>refutation_success</b></font>", cell_center_style),
            Paragraph("<b>3</b>", cell_center_style),
        ],
        [
            Paragraph("<b>C4 p.12</b>", cell_style),
            Paragraph("Skolemization (Hounds, Cats, Mice &amp; Light sleepers / John; 8 CNF clauses, C4 p.14)", cell_style),
            Paragraph("<font color='#0F294A'><b>refutation_success</b></font>", cell_center_style),
            Paragraph("<b>34</b>", cell_center_style),
        ],
    ]
    t_fol = make_data_table(
        fol_table_data,
        [72, 294, 96, 50],
        align_rules=[("ALIGN", (2, 0), (-1, -1), "CENTER")],
        pad_v=4,
    )

    story.append(KeepTogether([
        Paragraph("1.c) Automatic FOL Resolution Evaluation", h2_style),
        Paragraph(
            "The First-Order Logic resolution prover (<i>src/resolution_fol.pl</i>) uses a DCG grammar parser (<i>src/parser.pl</i>), "
            "standardizing apart (<i>copy_term</i>), Robinson MGU unification with occurs-check (<i>unify_with_occurs_check</i>), "
            "duplicate literal factoring (<i>sort/2</i>), strict syntactic tautology elimination (<i>PosAtom == NegAtom</i>, during preprocessing and on resolvents), "
            "subsumption filtering (<i>numbervars</i> + <i>subset/2</i>), pure clause elimination to fixpoint (C5 p.6), and shortest-pair unit preference (C5 p.7). "
            "Repeated resolutions on identical clause/literal positions are prevented via <i>History</i>.",
            body_tight_style,
        ),
        Spacer(1, 3),
        t_fol,
    ]))

    # ==================== PAGE 3 ====================
    story.append(PageBreak())

    story.append(Paragraph("1.d) Propositional Resolution &amp; Optimizations", h2_style))
    story.append(Paragraph(
        "The propositional resolution prover (<i>src/resolution_prop.pl</i>) implements the Brachman &amp; Levesque (2004) procedure "
        "enhanced with all clause-elimination optimizations from C5 p.6 and ordering heuristics from C5 p.7:",
        body_tight_style,
    ))
    story.append(Paragraph("&bull; <b>Tautology Elimination:</b> clauses containing complementary literals {L, &not;L} are discarded during preprocessing and dynamically.", list_style))
    story.append(Paragraph("&bull; <b>Subsumption Elimination:</b> preprocessing plus dynamic forward and backward subsumption remove redundant clauses.", list_style))
    story.append(Paragraph("&bull; <b>Pure Clause Elimination:</b> iterated to a fixpoint to prune clauses containing literals without complements.", list_style))
    story.append(Paragraph("&bull; <b>Unit Preference &amp; Repeated-Pair Prevention:</b> selects the shortest resolvable pair (<i>IdA &lt; IdB</i>) and records pivots in <i>History</i>.", list_style))
    story.append(Spacer(1, 3))

    prop_table_data = [
        ["No.", "Propositional CNF Formula", "Result", "Ops", "Status"],
        [
            Paragraph("<b>i</b>", cell_center_style),
            Paragraph("(&not;a or b) and (c or d) and (&not;d or b) and &not;b and (&not;c or b) and e and (f or a or b or &not;f)", cell_style),
            Paragraph("<b>refutation_success</b>", cell_center_style),
            Paragraph("<b>4</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>UNSAT</b></font>", cell_center_style),
        ],
        [
            Paragraph("<b>ii</b>", cell_center_style),
            Paragraph("(&not;b or a) and (&not;a or b or e) and (a or &not;e) and &not;a and e", cell_style),
            Paragraph("<b>refutation_success</b>", cell_center_style),
            Paragraph("<b>2</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>UNSAT</b></font>", cell_center_style),
        ],
        [
            Paragraph("<b>iii</b>", cell_center_style),
            Paragraph("(&not;a or b) and (c or f) and &not;c and (&not;f or b) and (&not;c or b)", cell_style),
            Paragraph("refutation_failure", cell_center_style),
            Paragraph("<b>0</b>", cell_center_style),
            Paragraph("<font color='#166534'><b>SAT</b></font>", cell_center_style),
        ],
        [
            Paragraph("<b>iv</b>", cell_center_style),
            Paragraph("(a or b) and (&not;a or &not;b) and c", cell_style),
            Paragraph("refutation_failure", cell_center_style),
            Paragraph("<b>2</b>", cell_center_style),
            Paragraph("<font color='#166534'><b>SAT</b></font>", cell_center_style),
        ],
        [
            Paragraph("<b>v</b>", cell_center_style),
            Paragraph("(a or &not;b) and (b or &not;c) and &not;c", cell_style),
            Paragraph("refutation_failure", cell_center_style),
            Paragraph("<b>0</b>", cell_center_style),
            Paragraph("<font color='#166534'><b>SAT</b></font>", cell_center_style),
        ],
    ]
    t_prop = make_data_table(
        prop_table_data,
        [24, 294, 96, 40, 58],
        align_rules=[("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (2, 0), (-1, -1), "CENTER")],
        pad_v=4.5,
    )
    story.append(t_prop)
    story.append(Spacer(1, 10))

    story.append(KeepTogether([
        section_banner("2. Subject 2: Davis-Putnam SAT Solver", top_space=4),
        Spacer(1, 2),
        Paragraph("2.a) The Davis-Putnam Procedure (Brachman &amp; Levesque 2004, C4 p.30-34)", h2_style),
    ]))

    story.append(Paragraph(
        "Following Brachman &amp; Levesque (2004) and lecture slides C4 p.30-31, for a finite clause set <i>C</i> and literal <i>m</i> "
        "(with complement <i>&not;m</i>), the conditioning operation <b>C &bull; m</b> is defined as:",
        body_style,
    ))
    story.append(callout_box(
        [Paragraph("<b>C &bull; m</b> &nbsp;=&nbsp; { c &in; C &nbsp;|&nbsp; m &notin; c, &not;m &notin; c } &nbsp;&cup;&nbsp; { c &minus; {&not;m} &nbsp;|&nbsp; c &in; C, m &notin; c, &not;m &in; c }", formula_style)],
        border_color=NAVY,
        bg_color=SURFACE,
        pad_v=5.5,
        pad_h=10,
    ))
    story.append(Spacer(1, 5))
    story.append(Paragraph("The recursive decision procedure <b>DP(C)</b> operates in four steps:", body_tight_style))
    story.append(Paragraph("1. If <i>C</i> is empty, return <b>YES</b> together with the collected truth assignments.", step_style))
    story.append(Paragraph("2. If <i>C</i> contains the empty clause [], return <b>NOT</b>.", step_style))
    story.append(Paragraph("3. Select an atom <i>p</i> occurring in <i>C</i> using the chosen selection strategy.", step_style))
    story.append(Paragraph("4. Recursively evaluate <b>DP(C &bull; p)</b> (assigning <i>p/true</i>); if YES, return YES; otherwise evaluate <b>DP(C &bull; &not;p)</b> (assigning <i>p/false</i>).", step_style))
    story.append(Paragraph(
        "As noted in C4 p.34, unassigned atoms (such as <i>infant</i> in Example i) require no explicit value because every clause in <i>C</i> "
        "is already satisfied by the returned partial model under any completion.",
        body_style,
    ))

    story.append(Paragraph("2.b) Atom Selection Strategies &amp; Comparative Analysis (C4 p.32)", h2_style))
    story.append(Paragraph(
        "Two distinct selection heuristics from C4 p.32 (not an opposite pair such as least/most) were implemented for the &bull; operation:",
        body_tight_style,
    ))
    story.append(Paragraph(
        "&bull; <b>Strategy 1 &mdash; Shortest Clause (<i>shortest</i>):</b> Selects an atom from a clause of minimum length in <i>C</i>. "
        "Whenever unit clauses exist, they are picked immediately, forcing deterministic simplification and early contradiction detection.",
        list_style,
    ))
    story.append(Paragraph(
        "&bull; <b>Strategy 2 &mdash; Most Balanced Atom (<i>most_balanced</i>):</b> Selects the atom minimizing |pos_count &minus; neg_count| across <i>C</i> "
        "(breaking ties by higher total clause frequency), aiming to balance reductions across both branches.",
        list_style,
    ))
    story.append(Spacer(1, 4))
    story.append(callout_box(
        [Paragraph(
            "<b>Comparative Discussion:</b> On unsatisfiable formulas containing unit constraints (notably <b>Example iii</b>), "
            "<b>Shortest Clause</b> dramatically outperforms <b>Most Balanced</b> (<b>8</b> vs <b>32</b> &bull; operations &mdash; <b>4&times; faster</b>), "
            "because <i>most_balanced</i> defers unbalanced unit literals (like &not;b) and branches on balanced atoms (a, c, d, f) first. "
            "Conversely, on satisfiable formulas with structured clauses (<b>Examples i and v</b>), <b>Most Balanced</b> reaches a model in fewer &bull; operations "
            "(<b>5 vs 6</b> on Example i; <b>3 vs 4</b> on Example v) and produces smaller partial models by branching first on highly connected central atoms (<i>child</i>, <i>e</i>).",
            ParagraphStyle("CompInner", parent=body_tight_style, spaceAfter=0, leading=12.4),
        )],
        border_color=ACCENT,
        bg_color=SURFACE,
        pad_v=6,
        pad_h=10,
    ))

    # ==================== PAGE 4 ====================
    story.append(PageBreak())

    story.append(Paragraph("2.c) Davis-Putnam Benchmark Results", h2_style))
    story.append(Paragraph(
        "The table below reports satisfiability outcomes, conditioning (&bull;) operation counts, and satisfying truth assignments "
        "(<b>S:</b> Shortest Clause, <b>B:</b> Most Balanced Atom) across all six CNF test sets.",
        body_style,
    ))

    dp_table_data = [
        ["Set", "Result", "Shortest\n(\u2022 ops)", "Balanced\n(\u2022 ops)", "Models Found (Shortest / Most Balanced)"],
        [
            Paragraph("<b>i</b>", cell_center_style),
            Paragraph("<font color='#166534'><b>YES</b></font>", cell_center_style),
            Paragraph("<b>6</b>", cell_center_style),
            Paragraph("<b>5</b>", cell_center_style),
            Paragraph(
                "<b>S:</b> {boy/true; child/true; female/true; girl/true; male/true; toddler/true}<br/>"
                "<b>B:</b> {boy/true; child/true; female/true; girl/true; toddler/true}",
                cell_style,
            ),
        ],
        [
            Paragraph("<b>ii</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>NOT</b></font>", cell_center_style),
            Paragraph("<b>8</b>", cell_center_style),
            Paragraph("<b>8</b>", cell_center_style),
            Paragraph("{}", cell_code_style),
        ],
        [
            Paragraph("<b>iii</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>NOT</b></font>", cell_center_style),
            Paragraph("<b>8</b>", cell_center_style),
            Paragraph("<b>32</b>", cell_center_style),
            Paragraph("{}", cell_code_style),
        ],
        [
            Paragraph("<b>iv</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>NOT</b></font>", cell_center_style),
            Paragraph("<b>4</b>", cell_center_style),
            Paragraph("<b>4</b>", cell_center_style),
            Paragraph("{}", cell_code_style),
        ],
        [
            Paragraph("<b>v</b>", cell_center_style),
            Paragraph("<font color='#166534'><b>YES</b></font>", cell_center_style),
            Paragraph("<b>4</b>", cell_center_style),
            Paragraph("<b>3</b>", cell_center_style),
            Paragraph(
                "<b>S:</b> {a/true; b/true; e/true; f/true}<br/>"
                "<b>B:</b> {b/true; e/true; f/true}",
                cell_style,
            ),
        ],
        [
            Paragraph("<b>vi</b>", cell_center_style),
            Paragraph("<font color='#991B1B'><b>NOT</b></font>", cell_center_style),
            Paragraph("<b>6</b>", cell_center_style),
            Paragraph("<b>6</b>", cell_center_style),
            Paragraph("{}", cell_code_style),
        ],
    ]
    t_dp = make_data_table(
        dp_table_data,
        [28, 44, 62, 62, 316],
        align_rules=[("ALIGN", (0, 0), (3, -1), "CENTER")],
        pad_v=5.5,
    )
    story.append(t_dp)
    story.append(Spacer(1, 14))

    story.append(KeepTogether([
        section_banner("3. References &amp; Resources Cited", top_space=4),
        Spacer(1, 6),
        Paragraph("1. Ronald J. Brachman and Hector J. Levesque. <i>Knowledge Representation and Reasoning</i>. Morgan Kaufmann / Elsevier, 2004.", ref_style),
        Paragraph("2. Conf. dr. Marina Anca Cidota. Lecture slides on <i>Knowledge Representation and Reasoning</i> (C1\u2013C5), FMI UniBuc, 2026.", ref_style),
        Paragraph("3. Gordon S. Novak Jr. Resolution example (Hounds, Cats &amp; Mice, C4 p.12): <font color='#1D4ED8'>https://www.cs.utexas.edu/users/novak/reso.html</font>", ref_style),
        Paragraph("4. J. Alan Robinson. <i>A Machine-Oriented Logic Based on the Resolution Principle</i>. Journal of the ACM, 12(1):23\u201341, 1965.", ref_style),
        Paragraph("5. SWI-Prolog Documentation (Version 10.0.2): <font color='#1D4ED8'>https://www.swi-prolog.org/</font>", ref_style),
        Paragraph("6. AI Assistance: Google Gemini / Antigravity coding assistant consulted for code review, edge-case testing, and formatting the report and GUI.", ref_style),
    ]))

    # ==================== PAGES 5-8: SOURCE CODE APPENDIX ====================
    story.append(PageBreak())
    story.append(section_banner("4. Source Code Appendix (Algorithms Only)", top_space=0))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<i>Note: In strict compliance with project guidelines, only the Prolog algorithm implementations are included below (excluding the GUI), without explanatory comments.</i>",
        ParagraphStyle("AppendixNote", parent=body_tight_style, color=MUTED, spaceAfter=8),
    ))

    files_to_include = [
        ("4.1.", "src/parser.pl", "DCG Grammar Parser for Propositional & FOL CNF", os.path.join(SRC_DIR, "parser.pl")),
        ("4.2.", "src/resolution_prop.pl", "Optimized Propositional Resolution (C5 p.6-7)", os.path.join(SRC_DIR, "resolution_prop.pl")),
        ("4.3.", "src/resolution_fol.pl", "First-Order Logic Resolution with MGU & Occurs-Check", os.path.join(SRC_DIR, "resolution_fol.pl")),
        ("4.4.", "src/davis_putnam.pl", "Davis-Putnam SAT Solver (Brachman & Levesque, C4 p.30-34)", os.path.join(SRC_DIR, "davis_putnam.pl")),
    ]

    for idx, (num_label, rel_path, desc, fpath) in enumerate(files_to_include):
        if idx > 0:
            story.append(PageBreak())
        story.append(code_listing_box(num_label, rel_path, desc, fpath))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {OUTPUT_PDF}")


if __name__ == "__main__":
    build_pdf()
