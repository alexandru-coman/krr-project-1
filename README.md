# Resolution prover and Davis-Putnam SAT solver in Prolog

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

Two classic automated reasoning procedures written in SWI-Prolog, with a Python (Tkinter) interface to run them and follow each step:

- **Resolution** for propositional and first-order logic, with a count of the resolution operations used
- **Davis-Putnam** satisfiability checking, with two strategies for choosing the next atom

Individual project for the Knowledge Representation and Reasoning course (FMI, University of Bucharest, 2026), by Coman Ioan Alexandru. The algorithms follow Brachman and Levesque, *Knowledge Representation and Reasoning* (2004). The [full report](doc/Coman_Ioan_Alexandru_project1.pdf) explains the approach and lists all sources.

## How it works

**Resolution**
- Input is parsed with a Prolog definite clause grammar (DCG)
- First-order terms are unified with an occurs check, and variables are renamed apart in each clause
- Tautologies, subsumed clauses and clauses with pure literals are removed
- The shortest pair of clauses is resolved first, and no pair is tried twice on the same literal

**Davis-Putnam**
- `shortest`: picks an atom from the shortest clause
- `most_balanced`: picks the atom whose positive and negative counts are closest
- For satisfiable input, it prints the truth values it found

## Results

| Resolution test | Proved | Operations |
| --- | :---: | ---: |
| Own example (university graduation) | yes | 10 |
| Three-block problem | yes | 5 |
| Peano addition | yes | 3 |
| Hounds, cats and mice | yes | 34 |

| Davis-Putnam test | Satisfiable | `shortest` | `most_balanced` |
| --- | :---: | ---: | ---: |
| 1 | yes | 6 | 5 |
| 2 | no | 8 | 8 |
| 3 | no | 8 | 32 |
| 4 | no | 4 | 4 |
| 5 | yes | 4 | 3 |
| 6 | no | 6 | 6 |

Starting from the shortest clause finds contradictions early, which is why it is four times faster on test 3.

![Resolution tree for the graduation example](doc/resolution_tree.png)

## Run

You need [SWI-Prolog](https://www.swi-prolog.org/) on your PATH and Python 3 with Tkinter.

```bash
git clone https://github.com/alexandru-coman/krr-project-1.git
cd krr-project-1

python gui/app.py                                # graphical interface
swipl -s src/main.pl -g "run_all, halt."         # all 15 tests in the terminal
```

## Input format

Clauses are joined with `and`, literals with `or`, and negation is written `not`:

```text
(not a or b) and (c or d) and not b
(not on(X, Y) or not green(X) or green(Y)) and green(a)
```

Names that start with a lowercase letter are constants, functions or predicates. Names that start with an uppercase letter are variables. Terms can be nested, for example `succ(succ(zero))`.

## Files

- `src/`: the parser, both resolution provers, the Davis-Putnam solver and the test runner
- `gui/app.py`: graphical interface
- `tests/`: the 15 test inputs
- `doc/`: the report and the scripts that build it

## License

[MIT](./LICENSE)
