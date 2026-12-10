import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

DOC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(DOC_DIR, ".."))
SRC_DIR = os.path.join(PROJECT_DIR, "src")
OUTPUT_PDF = os.path.join(DOC_DIR, "Coman_Ioan_Alexandru_project1.pdf")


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
        self.setFont("Helvetica", 8)
        self.setStrokeColor(colors.HexColor("#CCCCCC"))
        self.setFillColor(colors.HexColor("#555555"))

        if self._pageNumber > 1:
            self.drawString(54, 755, "KRR Project 1 - Resolution & Davis-Putnam | Coman Ioan Alexandru")
            self.line(54, 748, 558, 748)

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 38, page_str)
        self.drawString(54, 38, "Faculty of Mathematics and Computer Science, University of Bucharest (UniBuc)")
        self.line(54, 48, 558, 48)
        self.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    base_style = getSampleStyleSheet()['Normal']

    def make_style(name, font_name='Helvetica', font_size=9, leading=12, color='#212121', **kwargs):
        return ParagraphStyle(
            name,
            parent=base_style,
            fontName=font_name,
            fontSize=font_size,
            leading=leading,
            textColor=colors.HexColor(color),
            **kwargs,
        )

    title_style = make_style('DocTitle', font_name='Helvetica-Bold', font_size=20, leading=24, color='#1A237E', spaceAfter=6)
    subtitle_style = make_style('DocSubTitle', font_size=12, leading=16, color='#283593', spaceAfter=15)
    meta_style = make_style('DocMeta', font_size=9.5, leading=14, color='#333333', spaceAfter=15)
    h1_style = make_style('Heading1_Custom', font_name='Helvetica-Bold', font_size=13, leading=17, color='#0D47A1', spaceBefore=14, spaceAfter=6, keepWithNext=True)
    h2_style = make_style('Heading2_Custom', font_name='Helvetica-Bold', font_size=10.5, leading=14, color='#1565C0', spaceBefore=10, spaceAfter=4, keepWithNext=True)
    body_style = make_style('Body_Custom', font_size=9, leading=12.5, spaceAfter=6)
    bullet_style = make_style('Bullet_Custom', font_size=8.5, leading=12, leftIndent=15, spaceAfter=3)
    code_style = make_style('Code_Custom', font_name='Courier', font_size=7, leading=8.5, color='#1B5E20')
    cell_style = make_style('Cell_Custom', font_size=7.5, leading=9.5, spaceAfter=0)

    def make_table(data, col_widths, font_size, align_rules):
        table = Table(data, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8EAF6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1A237E')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), font_size),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDBDBD')),
            *align_rules,
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
        ]))
        return table

    story = []

    story.append(Paragraph("Project 1: Knowledge Representation and Reasoning", title_style))
    story.append(Paragraph("Automated Theorem Proving via Resolution and the Davis-Putnam SAT Solver", subtitle_style))

    meta_text = """
    <b>Author:</b> Coman Ioan Alexandru &nbsp;&nbsp;|&nbsp;&nbsp; <b>Institution:</b> Faculty of Mathematics and Computer Science, University of Bucharest<br/>
    <b>Course:</b> Knowledge Representation and Reasoning (KRR) &nbsp;&nbsp;|&nbsp;&nbsp; <b>Instructor:</b> Conf. dr. Marina Anca Cidota<br/>
    <b>Submission Deadline:</b> December 12th, 2026
    """
    story.append(Paragraph(meta_text, meta_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("1. Subject 1: First-Order and Propositional Resolution", h1_style))

    story.append(Paragraph("1.a) Knowledge Base in Natural Language and First-Order Representation", h2_style))
    p1 = """
    The chosen original domain represents the academic standing and graduation eligibility of university students. The knowledge base consists of four sentences formulated with universal quantifiers and individual constants:
    """
    story.append(Paragraph(p1, body_style))
    story.append(Paragraph("1. Every student who submits all required assignments and passes the final exam qualifies for graduation.", bullet_style))
    story.append(Paragraph("2. Any student who is diligent submits all required assignments.", bullet_style))
    story.append(Paragraph("3. Every student who attends all lectures passes the final exam.", bullet_style))
    story.append(Paragraph("4. Alex is an enrolled student who is diligent and attends all lectures.", bullet_style))
    story.append(Paragraph("<b>Question:</b> Does Alex qualify for graduation? (Goal: <i>graduates(alex)</i>).", bullet_style))

    story.append(Paragraph("<b>Formal Vocabulary:</b> Constants: <i>alex</i>. Predicates: <i>student(X)</i>, <i>submits(X)</i>, <i>passes(X)</i>, <i>diligent(X)</i>, <i>attends(X)</i>, <i>graduates(X)</i>.", body_style))
    story.append(Paragraph("<b>FOL Formalization:</b><br/>"
                           "1. &forall;X ((student(X) &and; submits(X) &and; passes(X)) &rarr; graduates(X))<br/>"
                           "2. &forall;Y ((student(Y) &and; diligent(Y)) &rarr; submits(Y))<br/>"
                           "3. &forall;Z ((student(Z) &and; attends(Z)) &rarr; passes(Z))<br/>"
                           "4. student(alex) &and; diligent(alex) &and; attends(alex)<br/>"
                           "<b>Query:</b> graduates(alex)", body_style))

    story.append(Paragraph("1.b) Transformation to CNF and Manual Resolution Proof", h2_style))
    p_cnf = """
    By eliminating implications (&alpha; &rarr; &beta; &equiv; &not;&alpha; &or; &beta;), applying De Morgan's laws, dropping universal quantifiers, and adding the negated query (&not;graduates(alex)), we obtain the refutation clause set:
    <br/>
    &bull; C1: {&not;student(X), &not;submits(X), &not;passes(X), graduates(X)} &nbsp;&nbsp;&nbsp;&nbsp; &bull; C4: {student(alex)}<br/>
    &bull; C2: {&not;student(Y), &not;diligent(Y), submits(Y)} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&bull; C5: {diligent(alex)}<br/>
    &bull; C3: {&not;student(Z), &not;attends(Z), passes(Z)} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&bull; C6: {attends(alex)}<br/>
    &bull; C7: {&not;graduates(alex)} (Negated Goal)
    """
    story.append(Paragraph(p_cnf, body_style))

    tree_img_path = os.path.join(DOC_DIR, "resolution_tree.png")
    story.append(KeepTogether([
        Image(tree_img_path, width=470, height=520),
        Spacer(1, 4),
        Paragraph("<b>Figure 1:</b> Refutation Resolution Tree in First-Order Logic. The derivation of the empty clause [] completes the proof, verifying that <i>KB |= graduates(alex)</i>.", body_style)
    ]))

    story.append(Paragraph("1.c) Automatic FOL Resolution Evaluation", h2_style))
    story.append(Paragraph(
        "The First-Order Logic resolution prover (<i>resolution_fol.pl</i>) uses a DCG grammar parser (<i>parser.pl</i>), "
        "standardizing apart (<i>copy_term</i>), Robinson MGU unification with occurs-check (<i>unify_with_occurs_check</i>), "
        "duplicate literal collapsing (<i>sort/2</i>), strict syntactic tautology elimination (<i>PosAtom == NegAtom</i>, applied both in preprocessing and on resolvents), "
        "subsumption checks (<i>numbervars</i> + <i>subset/2</i>), pure clause elimination (fixpoint, C5 p.6), and shortest-pair selection "
        "(unit preference, C5 p.7). Repeated resolutions on the same clause/literal positions are tracked in <i>History</i>.",
        body_style
    ))

    fol_table_data = [
        ["Test Instance", "Course Example / CNF Formula Summary", "Result", "Ops Done"],
        ["Own Example", Paragraph("Alex university graduation (4 sentences + negated query)", cell_style), "refutation_success", "10"],
        ["C3 p.30", Paragraph("Three-block problem: On(a,b), On(b,c), Green(a), &not;Green(c), &not;On(x,y)&or;&not;Green(x)&or;Green(y)", cell_style), "refutation_success", "5"],
        ["C3 p.33", Paragraph("Peano Plus: Plus(zero,x,x), &not;Plus(x,y,z)&or;Plus(succ(x),y,succ(z)), &not;Plus(2,3,u)", cell_style), "refutation_success", "3"],
        ["C4 p.12", Paragraph("Skolemization (Hounds/Cats/Mice/Light sleepers/John, 8 CNF clauses, C4 p.14)", cell_style), "refutation_success", "34"]
    ]
    t_fol = make_table(fol_table_data, [68, 268, 92, 52], 7.5, [('ALIGN', (2, 0), (-1, -1), 'CENTER')])
    story.append(t_fol)
    story.append(Spacer(1, 4))

    story.append(Paragraph("1.d) Propositional Resolution & Optimizations", h2_style))
    story.append(Paragraph(
        "The propositional resolution prover (<i>resolution_prop.pl</i>) implements the Brachman &amp; Levesque (2004) procedure "
        "with all clause elimination optimizations from C5 p.6 and ordering from C5 p.7: (1) <b>Tautology Elimination</b> ({L, &not;L} discarded), "
        "(2) <b>Subsumption Elimination</b> (preprocessing plus dynamic forward/backward subsumption), "
        "(3) <b>Pure Clause Elimination</b> (iterated to fixpoint), (4) <b>Unit Preference / Shortest-Pair Ordering</b>, and "
        "(5) <b>Repeated Resolution Prevention</b> (unique ordered pairs <i>IdA &lt; IdB</i> with pivot tracked in <i>History</i>).",
        body_style
    ))

    prop_table_data = [
        ["No.", "Propositional CNF Formula", "Result", "Ops", "Status"],
        ["i", Paragraph("(&not;a or b) and (c or d) and (&not;d or b) and &not;b and (&not;c or b) and e and (f or a or b or &not;f)", cell_style), "refutation_success", "4", "UNSAT"],
        ["ii", Paragraph("(&not;b or a) and (&not;a or b or e) and (a or &not;e) and &not;a and e", cell_style), "refutation_success", "2", "UNSAT"],
        ["iii", Paragraph("(&not;a or b) and (c or f) and &not;c and (&not;f or b) and (&not;c or b)", cell_style), "refutation_failure", "0", "SAT"],
        ["iv", Paragraph("(a or b) and (&not;a or &not;b) and c", cell_style), "refutation_failure", "2", "SAT"],
        ["v", Paragraph("(a or &not;b) and (b or &not;c) and &not;c", cell_style), "refutation_failure", "0", "SAT"]
    ]
    t_prop = make_table(prop_table_data, [20, 275, 105, 35, 45], 7.5, [('ALIGN', (0, 0), (0, -1), 'CENTER'), ('ALIGN', (2, 0), (-1, -1), 'CENTER')])
    story.append(t_prop)
    story.append(Spacer(1, 6))

    story.append(Paragraph("2. Subject 2: Davis-Putnam SAT Solver", h1_style))
    story.append(Paragraph("2.a) The Davis-Putnam Procedure (Brachman & Levesque 2004, C4 p.30-34)", h2_style))
    p_dp = """
    Following Brachman &amp; Levesque (2004) and course slides C4 p.30-31, for a clause set C and literal m (with complement &not;m), the conditioning operation <b>C &bull; m</b> is defined as:
    <i>C &bull; m = { c &in; C | m &notin; c, &not;m &notin; c } &cup; { c &minus; {&not;m} | c &in; C, m &notin; c, &not;m &in; c }</i>.
    The recursive procedure <b>DP(C)</b> works as follows:<br/>
    1. If C is empty, return <b>YES</b> (along with the collected truth assignments).<br/>
    2. If C contains the empty clause [], return <b>NOT</b>.<br/>
    3. Select an atom p appearing in C using the chosen heuristic strategy.<br/>
    4. Recursively evaluate <b>DP(C &bull; p)</b> (assigning <i>p/true</i>); if YES, return YES; otherwise evaluate <b>DP(C &bull; &not;p)</b> (assigning <i>p/false</i>).<br/>
    As noted in C4 p.34, unassigned atoms (such as <i>infant</i> in Example i) do not need truth values because the returned partial model already satisfies every clause in C under any completion.
    """
    story.append(Paragraph(p_dp, body_style))

    story.append(Paragraph("2.b) Atom Selection Strategies & Comparative Analysis (C4 p.32)", h2_style))
    p_strat = """
    Two distinct selection heuristics from C4 p.32 (not an opposite pair) were implemented for the &bull; operation:<br/>
    &bull; <b>Strategy 1 &mdash; Shortest Clause (<i>shortest</i>):</b> Selects an atom from the clause of minimum length in C. Whenever unit clauses exist, they are chosen immediately, triggering rapid deterministic simplification and early contradiction detection.<br/>
    &bull; <b>Strategy 2 &mdash; Most Balanced Atom (<i>most_balanced</i>):</b> Selects the atom minimizing |pos_count &minus; neg_count| across C (breaking ties by higher total clause frequency), aiming to partition the clause set evenly on both branches.<br/>
    <b>Comparison:</b> On unsatisfiable formulas containing unit constraints (especially Example iii), <b>Shortest Clause</b> dramatically outperforms <b>Most Balanced</b> (<b>8</b> vs <b>32</b> &bull; operations &mdash; 4&times; faster), because <i>most_balanced</i> defers unbalanced unit literals (like &not;b) and branches on balanced atoms (a, c, d, f) first. Conversely, on satisfiable formulas with uniform or structured clauses (Examples i and v), <b>Most Balanced</b> finds a model in fewer &bull; operations (<b>5 vs 6</b> on Example i; <b>3 vs 4</b> on Example v) and yields even more compact partial models by prioritizing highly connected central atoms (such as <i>child</i> and <i>e</i>).
    """
    story.append(Paragraph(p_strat, body_style))

    story.append(Paragraph("2.c) Davis-Putnam Benchmark Results", h2_style))
    dp_table_data = [
        ["Set", "Result", "Shortest (• ops)", "Balanced (• ops)", "Models Found (Shortest / Most Balanced)"],
        ["i", "YES", "6", "5", "S: {boy/true; child/true; female/true; girl/true; male/true; toddler/true}\nB: {boy/true; child/true; female/true; girl/true; toddler/true}"],
        ["ii", "NOT", "8", "8", "{}"],
        ["iii", "NOT", "8", "32", "{}"],
        ["iv", "NOT", "4", "4", "{}"],
        ["v", "YES", "4", "3", "S: {a/true; b/true; e/true; f/true}\nB: {b/true; e/true; f/true}"],
        ["vi", "NOT", "6", "6", "{}"]
    ]
    t_dp = make_table(dp_table_data, [22, 36, 62, 62, 298], 7, [('ALIGN', (0, 0), (3, -1), 'CENTER')])
    story.append(t_dp)
    story.append(Spacer(1, 6))

    story.append(Paragraph("3. Theoretical Questions: Herbrand's Theorem (C4 p.21-25)", h1_style))
    p_herb = """
    <b>Herbrand's Theorem (Jacques Herbrand, 1930)</b> connects first-order satisfiability to propositional satisfiability:<br/>
    &bull; <b>Herbrand Universe (H<sub>S</sub>):</b> The set of all ground terms (no variables) built from the constants and function symbols in S (introducing one constant <i>a</i> if S has none).<br/>
    &bull; <b>Herbrand Base (H<sub>S</sub>(S)):</b> As defined in Brachman &amp; Levesque / C4 p.22, the set of all ground clauses <i>c&theta;</i> obtained by substituting terms from H<sub>S</sub> for all variables in clauses <i>c &in; S</i>.<br/>
    &bull; <b>Herbrand's Theorem (C4 p.23):</b> <i>A set of first-order clauses S is satisfiable if and only if its Herbrand base H<sub>S</sub>(S) is satisfiable</i> (equivalently, S is unsatisfiable iff a finite subset of ground clauses in H<sub>S</sub>(S) is propositionally unsatisfiable).<br/>
    &bull; <b>Consequence:</b> When S contains no function symbols (finite H<sub>S</sub>, e.g., the three-block problem), H<sub>S</sub>(S) is finite and resolution terminates. With function symbols (e.g., <i>succ</i>), H<sub>S</sub>(S) is infinite so resolution is semi-decidable: breadth-first search guarantees finding [] when S is unsatisfiable, but may not terminate when S is satisfiable.
    """
    story.append(Paragraph(p_herb, body_style))

    story.append(Paragraph("4. References & Resources Cited", h1_style))
    p_ref = """
    1. Ronald J. Brachman and Hector J. Levesque. <i>Knowledge Representation and Reasoning</i>. Morgan Kaufmann / Elsevier, 2004.<br/>
    2. Conf. dr. Marina Anca Cidota. Lecture slides on <i>Knowledge Representation and Reasoning</i> (C1-C5), FMI UniBuc, 2026.<br/>
    3. Gordon S. Novak Jr. Resolution example (Hounds/Cats/Mice, C4 p.12): https://www.cs.utexas.edu/users/novak/reso.html<br/>
    4. J. Alan Robinson. <i>A Machine-Oriented Logic Based on the Resolution Principle</i>. Journal of the ACM, 12(1):23-41, 1965.<br/>
    5. SWI-Prolog Documentation (Version 10.0.2): https://www.swi-prolog.org/<br/>
    6. AI Assistance: Google Gemini / Antigravity coding assistant consulted for code review, edge-case testing, and formatting the report/GUI.
    """
    story.append(Paragraph(p_ref, body_style))

    story.append(PageBreak())
    story.append(Paragraph("5. Source Code Appendix (Algorithms Only - Without Explanatory Comments)", h1_style))
    story.append(Paragraph("<i>Note: In strict compliance with evaluation rules, all Prolog source code is provided without explanatory comments.</i>", body_style))

    files_to_include = [
        ("5.1. src/parser.pl (DCG Grammar Parser)", os.path.join(SRC_DIR, "parser.pl")),
        ("5.2. src/resolution_prop.pl (Optimized Propositional Resolution)", os.path.join(SRC_DIR, "resolution_prop.pl")),
        ("5.3. src/resolution_fol.pl (First-Order Logic Resolution)", os.path.join(SRC_DIR, "resolution_fol.pl")),
        ("5.4. src/davis_putnam.pl (Davis-Putnam SAT Solver)", os.path.join(SRC_DIR, "davis_putnam.pl"))
    ]

    for title, fpath in files_to_include:
        story.append(Paragraph(title, h2_style))
        with open(fpath, "r", encoding="utf-8") as f:
            code_text = f.read()
        story.append(Preformatted(code_text, code_style))
        story.append(Spacer(1, 8))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {OUTPUT_PDF}")


if __name__ == "__main__":
    build_pdf()
