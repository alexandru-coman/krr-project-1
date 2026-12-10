# Project 1: Knowledge Representation and Reasoning (KRR)
**Automated Theorem Proving via Resolution and the Davis-Putnam SAT Solver**

* **Student:** Coman Ioan Alexandru  
* **Faculty:** Faculty of Mathematics and Computer Science, University of Bucharest (FMI UniBuc)  
* **Course:** Knowledge Representation and Reasoning (KRR)  
* **Instructor:** Conf. dr. Marina Anca Cidotă  
* **Submission Date:** December 2026  

---

## 1. Subject 1: First-Order and Propositional Resolution

### 1.a) Knowledge Base in Natural Language & FOL Representation

#### Natural Language Description (Domain: University Academic Standing)
1. Every student who submits all assignments and passes the final exam qualifies for graduation.
2. Any student who is diligent submits all assignments.
3. Every student who attends all lectures passes the final exam.
4. Alex is a student who is diligent and attends all lectures.

#### Question (Entailment Query)
* Does Alex qualify for graduation?

#### Formal Vocabulary
* **Constants:** `alex`
* **Unary Predicates:** `student(X)`, `submits(X)`, `passes(X)`, `diligent(X)`, `attends(X)`, `graduates(X)`

#### First-Order Logic (FOL) Formulas
1. $\forall X \, ((\text{student}(X) \land \text{submits}(X) \land \text{passes}(X)) \to \text{graduates}(X))$
2. $\forall Y \, ((\text{student}(Y) \land \text{diligent}(Y)) \to \text{submits}(Y))$
3. $\forall Z \, ((\text{student}(Z) \land \text{attends}(Z)) \to \text{passes}(Z))$
4. $\text{student}(\text{alex}) \land \text{diligent}(\text{alex}) \land \text{attends}(\text{alex})$
* **Query:** $\text{graduates}(\text{alex})$

---

### 1.b) Transformation to Conjunctive Normal Form (CNF) & Manual Proof

* $C_1$: $\{\neg \text{student}(X), \neg \text{submits}(X), \neg \text{passes}(X), \text{graduates}(X)\}$
* $C_2$: $\{\neg \text{student}(Y), \neg \text{diligent}(Y), \text{submits}(Y)\}$
* $C_3$: $\{\neg \text{student}(Z), \neg \text{attends}(Z), \text{passes}(Z)\}$
* $C_4$: $\{\text{student}(\text{alex})\}$
* $C_5$: $\{\text{diligent}(\text{alex})\}$
* $C_6$: $\{\text{attends}(\text{alex})\}$
* $C_7$: $\{\neg \text{graduates}(\text{alex})\}$ (Negated Goal)

Resolving $C_7$ with $C_1$ ($X/\text{alex}$), then cancelling $\text{student}(\text{alex})$ ($C_4$), expanding $\neg \text{submits}(\text{alex})$ via $C_2$ ($Y/\text{alex}$) and $C_4, C_5$, and expanding $\neg \text{passes}(\text{alex})$ via $C_3$ ($Z/\text{alex}$) and $C_4, C_6$ derives the empty clause $\Box$ (see Figure 1 in the PDF).

---

### 1.c) Automatic FOL Resolution & Benchmark Evaluation

Implemented in `src/resolution_fol.pl` with:
* DCG parser (`src/parser.pl`) for CNF and nested FOL terms.
* Standardizing apart (`copy_term`) and MGU unification with occurs-check (`unify_with_occurs_check`).
* Duplicate literal collapsing (`sort/2`), strict syntactic tautology elimination (`PosAtom == NegAtom`), subsumption check (`numbervars` + `subset/2`), and pure clause elimination iterated to fixpoint (C5 p.6).
* Shortest-pair heuristic (`pick_shortest_unifiable_pair`, C5 p.7) and repeated-resolution avoidance (`History`).

#### Test Results:
1. **User Own Example (`s1_fol_own.txt`):** `refutation_success`, **10 resolution operations** (8 trace steps).
2. **Course Example 1 — C3 p.30 (`s1_fol_c3_p30.txt`, Three-block problem):** `on(a,b) ∧ on(b,c) ∧ green(a) ∧ ¬green(c) ∧ (¬on(X,Y) ∨ ¬green(X) ∨ green(Y))` $\rightarrow$ `refutation_success`, **5 resolution operations** (5 trace steps).
3. **Course Example 2 — C3 p.33 (`s1_fol_c3_p33.txt`, Peano `Plus`):** `plus(zero,X,X) ∧ (¬plus(X,Y,Z) ∨ plus(succ(X),Y,succ(Z))) ∧ ¬plus(succ(succ(zero)),succ(succ(succ(zero))),U)` $\rightarrow$ `refutation_success`, **3 resolution operations** (3 trace steps).
4. **Course Example 3 — C4 p.12 (`s1_fol_c4_p12.txt`, Hounds/Cats/Mice/Light sleepers/John, 8 CNF clauses on C4 p.14):** `refutation_success`, **34 resolution operations** (17 trace steps).

---

### 1.d) Propositional Resolution: Implementation, Optimizations & Analysis

Implemented in `src/resolution_prop.pl` following Brachman & Levesque (2004) with C5 p.6/p.7 optimizations:
1. Tautology elimination (preprocessing and dynamic).
2. Subsumption elimination (preprocessing + forward and backward dynamic subsumption).
3. Pure clause elimination iterated to fixpoint.
4. Unit preference / shortest-pair ordering (`pick_shortest_pair`).
5. Repeated resolution prevention (`resolved(IdA, IdB, Pivot)` with `IdA < IdB`).

| No. | Formula | Result | Ops | Status |
| :--- | :--- | :---: | :---: | :---: |
| **i** | `(¬a or b) and (c or d) and (¬d or b) and ¬b and (¬c or b) and e and (f or a or b or ¬f)` | `refutation_success` | **4** | UNSAT |
| **ii** | `(¬b or a) and (¬a or b or e) and (a or ¬e) and ¬a and e` | `refutation_success` | **2** | UNSAT |
| **iii** | `(¬a or b) and (c or f) and ¬c and (¬f or b) and (¬c or b)` | `refutation_failure` | **0** | SAT |
| **iv** | `(a or b) and (¬a or ¬b) and c` | `refutation_failure` | **2** | SAT |
| **v** | `(a or ¬b) and (b or ¬c) and ¬c` | `refutation_failure` | **0** | SAT |

---

## 2. Subject 2: Davis-Putnam SAT Solver

### 2.a) Algorithmic Formulation (Brachman & Levesque 2004, C4 p.30–34)

For clause set $C$ and literal $m$:
$$C \bullet m = \{c \in C \mid m \notin c,\; \bar{m} \notin c\} \cup \{c \setminus \{\bar{m}\} \mid c \in C,\; m \notin c,\; \bar{m} \in c\}$$

Recursive procedure `DP(C)` (C4 p.31):
1. If $C = \emptyset$, return `YES` (with accumulated partial assignment).
2. If $[] \in C$, return `NOT`.
3. Select atom $p$ occurring in $C$ according to the chosen strategy.
4. If `DP(C • p) = YES`, return `YES` with `p/true`; else return `DP(C • ¬p)` with `p/false`.

### 2.b) Atom Selection Strategies (C4 p.32) & Comparative Analysis

* **Strategy 1 — Shortest Clause (`shortest`):** Selects an atom from a minimum-length clause in $C$. Automatically prioritizes unit clauses, forcing contradictions early.
* **Strategy 2 — Most Balanced Atom (`most_balanced`):** Selects the atom minimizing $|\text{pos}(p) - \text{neg}(p)|$ (ties broken by highest total clause frequency).

**Comparison:** On unsatisfiable formulas with unit clauses (Example iii), `shortest` takes **8** `•` operations vs **32** for `most_balanced` (4× faster), because `most_balanced` defers unbalanced unit literals (`¬b`). On satisfiable formulas (Examples i and v), `most_balanced` needs fewer `•` operations (**5 vs 6** on i; **3 vs 4** on v) and yields more compact partial models.

### 2.c) Benchmark Results

| Test | Result | Shortest (`•` ops) | Most Balanced (`•` ops) | Models |
| :--- | :---: | :---: | :---: | :--- |
| **i** | `YES` | 6 | 5 | Shortest: `{boy/true; child/true; female/true; girl/true; male/true; toddler/true}`<br>Balanced: `{boy/true; child/true; female/true; girl/true; toddler/true}` |
| **ii** | `NOT` | 8 | 8 | `{}` |
| **iii** | `NOT` | 8 | 32 | `{}` |
| **iv** | `NOT` | 4 | 4 | `{}` |
| **v** | `YES` | 4 | 3 | Shortest: `{a/true; b/true; e/true; f/true}`<br>Balanced: `{b/true; e/true; f/true}` |
| **vi** | `NOT` | 6 | 6 | `{}` |

---

## 3. Theoretical Question: Herbrand's Theorem (C4 p.21–25)

* **Herbrand Universe ($H_S$):** All ground terms built from constants and function symbols in $S$ (or a single constant $a$ if $S$ has none).
* **Herbrand Base ($H_S(S)$, C4 p.22):** All ground clauses $c\theta$ obtained by substituting terms from $H_S$ for variables in $c \in S$.
* **Herbrand's Theorem (C4 p.23):** A set of clauses $S$ is satisfiable iff its Herbrand base $H_S(S)$ is satisfiable.

---

## 4. References & Resources Cited

1. Ronald J. Brachman and Hector J. Levesque. *Knowledge Representation and Reasoning*. Morgan Kaufmann / Elsevier, 2004.
2. Conf. dr. Marina Anca Cidotă. *Knowledge Representation and Reasoning* (Lecture slides C1–C5), FMI UniBuc, 2026.
3. Gordon S. Novak Jr. Resolution example (`https://www.cs.utexas.edu/users/novak/reso.html`, referenced in C4 p.12).
4. J. Alan Robinson. *A Machine-Oriented Logic Based on the Resolution Principle*. JACM, 12(1):23–41, 1965.
5. SWI-Prolog Documentation, Version 10.0.2 (`https://www.swi-prolog.org/`).
6. AI Assistance: Google Gemini / Antigravity coding assistant consulted for code review, edge-case testing, and formatting.
