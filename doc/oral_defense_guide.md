# Ghid Complet pentru Colocviu — Explicații Linie cu Linie (KRR Project 1)

> **Notă:** Acest fișier este strict ghidul tău de studiu pentru proba orală (nu intră în PDF-ul de predare și nu încalcă regula „fără comentarii în `src/`”). Numerotarea liniilor corespunde exact codului final minimal (`311` linii în cele 4 module de algoritmi: `parser.pl` 52 + `resolution_prop.pl` 85 + `resolution_fol.pl` 93 + `davis_putnam.pl` 81).

---

## 0. Cum înveți totul rapid

Nu toci liniile pe de rost — **la colocviu ai codul deschis pe ecran**. Trebuie doar să știi să citești orice bloc și să explici *de ce* există.

### Cele 7 „cărămizi” Prolog folosite peste tot
1. **`member(X, Lista)`** — verifică dacă `X` e în listă (sau ia elementele pe rând).
2. **`findall(Ce, Conditii, Rezultat)`** — ca un `for + if`: adună într-o listă toate rezultatele.
3. **`forall(Conditie, Test)`** — verifică dacă *toate* elementele trec testul.
4. **`sort` / `keysort`** — sortează și scoate dublurile (`keysort` sortează perechi `Cheie-Valoare`).
5. **`copy_term` + `numbervars`** — face copie cu variabile proaspete (*standardizing apart*) / îngheață variabilele (`$VAR(0)`) pentru printare sau test de subsumpție.
6. **`unify_with_occurs_check` vs `==`** — `unify_with_occurs_check` unifică sigur (previne cicluri infinite gen `X = f(X)`), `==` verifică identitatea sintactică strictă fără a lega variabile.
7. **`\+ \+ (...)`** — probează o condiție fără să păstreze legările de variabile.

### „Povestea în 4 pași” a fiecărui fișier
* **`src/parser.pl` (52 linii):** Gramatică DCG minimală (`and`, `or`, `not ` cu `space1`, paranteze opționale `(...)`, `_`, termeni imbricați `f(a, X)`) $\rightarrow$ liste de `pos(Term)` / `neg(Term)` cu `var(Name)` pentru litere mari.
* **`src/resolution_prop.pl` (85 linii):** Curăță dublurile, tautologiile, clauzele subsumate și clauzele cu literali puri (`preprocess_clauses` + `drop_pure`, C5 p.6) $\rightarrow$ ia mereu cea mai scurtă pereche neîncercată (`pick_shortest_pair`, C5 p.7) $\rightarrow$ taie pivotul și sortează (`resolve_on_pivot`) $\rightarrow$ `[]` e succes; altfel elimină clauzele vechi subsumate de rezolvent și continuă.
* **`src/resolution_fol.pl` (93 linii):** Elimină tautologiile inițiale (`is_tautology` cu `==`), convertește `var('X')` în variabile Prolog izolate per clauză (`index_and_convert_clauses`) și scoate clauzele cu literali puri (`drop_pure`, cu unificare) $\rightarrow$ alege cea mai scurtă pereche unificabilă (`unify_with_occurs_check`) $\rightarrow$ `copy_term`, extrage literalii cu `nth1/4`, deduplică cu `sort/2` $\rightarrow$ verifică `[]`, tautologia și subsumpția (`numbervars` + `subset`).
* **`src/davis_putnam.pl` (81 linii):** Implementează exact `DP(C)` din **C4 pag. 30–32** (Brachman & Levesque): `[]` $\rightarrow$ `YES`, `member([], C)` $\rightarrow$ `NOT`, altfel alege atomul `p` cu una din cele 2 strategii (`shortest` / `most_balanced`), aplică operația `•` (`bullet_op`) pe `pos(p)` (cu `p/true`), iar dacă eșuează face backtracking pe `neg(p)` (cu `p/false`), numărând toate operațiile `•`.

---

## 1. Rezultatele celor 15 teste obligatorii

### Subiectul 1 — Rezoluție Propozițională (`tests/s1_prop_1..5.txt`)
* **`s1_prop_1.txt`** $\rightarrow$ `refutation_success`, **4 ops**, **4 pași**.
* **`s1_prop_2.txt`** $\rightarrow$ `refutation_success`, **2 ops**, **2 pași**.
* **`s1_prop_3.txt`** $\rightarrow$ `refutation_failure` (SAT), **0 ops** (toate eliminate de `drop_pure` la punct fix).
* **`s1_prop_4.txt`** $\rightarrow$ `refutation_failure` (SAT), **2 ops**, **0 pași** (cele 2 rezoluții dau tautologii).
* **`s1_prop_5.txt`** $\rightarrow$ `refutation_failure` (SAT), **0 ops** (`not c` subsumează `(b or not c)`, apoi literali puri).

### Subiectul 1 — Rezoluție FOL (`tests/s1_fol_*.txt`)
* **`s1_fol_own.txt`** (Alex absolvent) $\rightarrow$ `refutation_success`, **10 ops**, **8 pași**.
* **`s1_fol_c3_p30.txt`** (C3 p.30 — Three-block problem) $\rightarrow$ `refutation_success`, **5 ops**, **5 pași** (identic cu arborele optim din C3 pag. 31).
* **`s1_fol_c3_p33.txt`** (C3 p.33 — `Plus` cu `zero`/`succ`) $\rightarrow$ `refutation_success`, **3 ops**, **3 pași** (identic cu derivarea din C3 pag. 33).
* **`s1_fol_c4_p12.txt`** (C4 p.12 — Hounds / Cats / Mice / Light sleepers / John, cele 8 clauze CNF din C4 pag. 14) $\rightarrow$ `refutation_success`, **34 ops**, **17 pași**.

### Subiectul 2 — Davis-Putnam (`tests/s2_dp_1..6.txt`, `shortest` vs `most_balanced`)
* **`s2_dp_1.txt`** $\rightarrow$ `YES` | `shortest`: **6 ops** `{boy/true; child/true; female/true; girl/true; male/true; toddler/true}` | `most_balanced`: **5 ops** `{boy/true; child/true; female/true; girl/true; toddler/true}` (`infant` — și la balanced și `male` — rămân neatribuiți, exact ca observația din C4 pag. 34!).
* **`s2_dp_2.txt`** $\rightarrow$ `NOT` | `shortest`: **8 ops** | `most_balanced`: **8 ops**.
* **`s2_dp_3.txt`** $\rightarrow$ `NOT` | `shortest`: **8 ops** | `most_balanced`: **32 ops** (`shortest` câștigă de 4× datorită clauzei unitare `not b`).
* **`s2_dp_4.txt`** $\rightarrow$ `NOT` | `shortest`: **4 ops** | `most_balanced`: **4 ops**.
* **`s2_dp_5.txt`** $\rightarrow$ `YES` | `shortest`: **4 ops** `{a/true; b/true; e/true; f/true}` | `most_balanced`: **3 ops** `{b/true; e/true; f/true}`.
* **`s2_dp_6.txt`** $\rightarrow$ `NOT` | `shortest`: **6 ops** | `most_balanced`: **6 ops**.

---

## 2. Explicație linie cu linie — `src/parser.pl` (Liniile 1–52)

* **1–4:** Modulul `parser` exportă `parse_kb_file/2`; `encoding(utf8)` și `double_quotes = chars`.
* **6–9:** Citește tot fișierul în `Text`, îl sparge în `Chars` și pornește gramatica DCG `cnf_formula`.
* **11–15:** `cnf_formula` — una sau mai multe clauze legate prin `"and"` (cu `!`).
* **17–18:** `clause_expr` — clauză între paranteze `( ... )` sau direct `disjunction`.
* **20–24:** `disjunction` — unul sau mai mulți literali legați prin `"or"`.
* **26–27:** `literal` — `"not"` urmat de minim un spațiu (`space1`) dă `neg(Atom)`; altfel `pos(Atom)`.
* **29–34:** `fol_term` — nume urmat de `(Args)` construit cu `=..`, altfel verifică prima literă: literă mare $\rightarrow$ `var(Name)`, literă mică $\rightarrow$ atom/constantă.
* **36–40:** `args` — argumente separate prin `,`.
* **42–52:** `ident`, `id_rest`, `space1`, `spaces`.

---

## 3. Explicație linie cu linie — `src/resolution_prop.pl` (Liniile 1–85)

* **5–9:** `prove_propositional/4` — citește clauzele, preprocesează, ia `MaxId = length(Clauses)` și rulează `prop_loop`.
* **11–17:** `preprocess_clauses` — sortează fiecare clauză (scoate dublurile), aruncă tautologiile, elimină subsumatele (`drop_subsumed`), elimină clauzele cu literali puri (`drop_pure`) și numerotează `1..N`.
* **19–28:** `drop_pure` — păstrează doar clauzele în care fiecare literal are opusul într-o altă clauză; repetă până la punct fix (`FilteredClauses == Clauses`).
* **30–38:** `is_tautology` și `drop_subsumed`.
* **40–43:** `index_clauses` — atribuie ID-uri `1, 2, 3...`.
* **45–62:** `prop_loop` — alege perechea cea mai scurtă neîncercată (`pick_shortest_pair`), rezolvă (`resolve_on_pivot`), salvează `resolved(Id1, Id2, Pivot)` în `History`; dacă `Resolvent == []` $\rightarrow$ succes; dacă e tautologie/subsumat îl aruncă; altfel elimină clauzele vechi subsumate de el (`\+ subset(Resolvent, ExistingClause)`), îl adaugă cu `NewId` și continuă.
* **64–85:** `pick_shortest_pair` (`IdA < IdB`, sortare după `LenA + LenB`), `resolve_on_pivot`, `opposite_lit`, `subsumed_by_any`.

---

## 4. Explicație linie cu linie — `src/resolution_fol.pl` (Liniile 1–93)

* **5–10:** `prove_fol/4` — citește clauzele, aruncă tautologiile inițiale (`\+ is_tautology`), convertește variabilele per clauză (`index_and_convert_clauses`), ia `MaxId` înainte de `drop_pure` și rulează `fol_loop`.
* **12–24:** `drop_pure` — un literal `Lit` e pur dacă niciun literal de semn opus din nicio copie proaspătă (`copy_term`) a unei clauze nu unifică cu el (`\+ \+ unify_with_occurs_check`); punct fix verificat prin `length`.
* **26–27:** `is_tautology` — verifică identitatea strictă `PosAtom == NegAtom` (fără unificare!).
* **29–48:** `index_and_convert_clauses`, `convert_term`, `convert_terms` — transformă `var(VarName)` într-o variabilă Prolog comună per clauză și reconstruiește termenii compuși cu `=..`.
* **50–67:** `fol_loop` — alege perechea cea mai scurtă unificabilă, face `copy_term` (*standardizing apart*), extrage literalii cu `nth1/4`, rezolvă (`resolve_and_factor`), îngheață o copie cu `numbervars` pentru afișare, verifică `[]`, tautologia și subsumpția (`subsumed_by_existing`).
* **69–93:** `pick_shortest_unifiable_pair` (`IdA < IdB`, `unify_with_occurs_check`), `opposite_atoms`, `resolve_and_factor` (MGU + `sort/2`), `subsumed_by_existing` (`numbervars` + `subset` sub `\+ \+`).

---

## 5. Explicație linie cu linie — `src/davis_putnam.pl` (Liniile 1–81)

* **5–14:** `solve_dp/5` — citește clauzele, le sortează (`maplist(sort, ...)`), rulează `dp_solve/6` pornind de la `0` operații `•`, și formatează `'YES'` + `{...}` sau `'NOT'` + `'{}'`.
* **16–35:** `dp_solve/6` — exact pseudocodul din **C4 pag. 31**:
  * `[]` (mulțime vidă de clauze) $\rightarrow$ `sat`;
  * `member([], Clauses)` (conține clauza vidă) $\rightarrow$ `unsat`;
  * altfel alege `Atom` (`pick_atom`), incrementează contorul `•`, calculează `C • p` (`bullet_op(..., pos(Atom), ...)`), încearcă recursiv; dacă iese `sat` adaugă `assign(Atom, true)`, altfel incrementează din nou contorul și încearcă `C • ¬p` (`assign(Atom, false)`).
* **37–41:** `bullet_op/3` — exact definiția lui `C • m` din **C4 pag. 30**: elimină clauzele cu `Lit` (`\+ member(Lit, Clause)`) și șterge `OppLit` din celelalte (`delete`).
* **43–60:** `pick_atom/3` — cele 2 strategii din **C4 pag. 32**:
  * `shortest` (L43–47): sortează clauzele după lungime cu `keysort` și ia atomul din cea mai scurtă clauză (clauzele unitare au prioritate maximă).
  * `most_balanced` (L48–60): pentru fiecare atom numără aparițiile `pos` și `neg`, calculează `Diff is abs(PosCount - NegCount)` (cât mai aproape de 0) și la egalitate preferă frecvența totală mai mare (`NegTotal is -(PosCount + NegCount)`).
* **62–81:** `collect_all_atoms`, `lit_atom`, `opposite_lit`, `atom_label` (afișează frumos și atomi cu literă mare ca `Toddler`), `format_solution` (`{a/true; b/false}`).

---

## 6. Întrebări-cheie posibile la colocviu (C1–C5)

1. **Ce este operația `C • m` în Davis-Putnam (C4 p.30)?**
   > Elimină din `C` toate clauzele care conțin literalul `m` și șterge complementul `m̄` din clauzele rămase.
2. **De ce `shortest` bate `most_balanced` de 4× pe Exemplul iii (8 vs 32), dar `most_balanced` e mai bun pe i (5 vs 6) și v (3 vs 4)?**
   > `shortest` alege imediat clauzele unitare (ex. `not b`), provocând contradicție rapid pe formule UNSAT; `most_balanced` ignoră clauzele unitare dezechilibrate, dar pe formule SAT alege atomi centrali (`child`, `e`) care satisfac multe clauze dintr-o singură atribuire și dau modele parțiale mai scurte.
3. **De ce în Exemplul i nu apare `infant` în soluție (C4 p.34)?**
   > Nu e necesar ca toți simbolii propoziționali să aibă valoare atribuită: modelul parțial găsit satisface deja toate clauzele pentru orice valoare (`true` sau `false`) a lui `infant`.
4. **C5 p.6: Între `[P(a)]` și `[P(x), Q(a)]`, care clauză se elimină prin subsumpție?**
   > **Niciuna!** `[P(a)]` nu poate fi instanțiat la `[P(x)]` (pentru că `a` e constantă, nu variabilă), iar `[P(x), Q(a)]` are în plus `Q(a)` deci nu e inclusă în `[P(a)]`.
5. **De ce folosești `unify_with_occurs_check` și `copy_term` în FOL?**
   > `copy_term` face *standardizing apart* (ca variabilele a două clauze să nu se lege accidental între ele), iar `unify_with_occurs_check` previne unificările ciclice infinite (ex. `X = f(X)`, vezi C4 p.11).
6. **Enunțul Teoremei lui Herbrand (C4 p.21–23):**
   > Universul Herbrand $H_S$ = toți termenii ground din constantele și funcțiile lui $S$ (sau `{a}`). Baza Herbrand $H_S(S)$ = toate clauzele ground $c\theta$ cu substituții din $H_S$. **Teorema:** $S$ este satisfiabilă $\iff$ baza sa Herbrand $H_S(S)$ este satisfiabilă.
