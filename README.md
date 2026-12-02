# FiniteTrace: Project 29

[![tests](https://github.com/muhammadtaimoorajmal/finite-trace/actions/workflows/tests.yml/badge.svg)](https://github.com/muhammadtaimoorajmal/finite-trace/actions/workflows/tests.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![92 tests passing](https://img.shields.io/badge/tests-92%20passing-2ea44f)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**RE → ε-NFA (Thompson's Construction) → DFA (Subset Construction) → Minimized DFA**, with step-by-step string simulation.

Semester project (Complex Computing Problem) for *Theory of Automata*, Riphah International University.
Student: **Muhammad Taimoor Ajmal**, Project 29.

![The minimized DFA reading the string bbd, one symbol at a time](assets/demo.gif)

## Results at a glance

| Stage | Method | Result for Project 29 |
| --- | --- | --- |
| Regular expression | validation + recursive descent parser | `(b + bbb + bb)* cc + ad + bbd` |
| ε-NFA | Thompson's Construction (26 steps) | **36 states** (q0 to q35), 13 symbol moves, 28 ε-moves |
| DFA | ε-closure + Subset Construction | **10 states** (A to I and the dead state ∅), finals E, G, I |
| Minimized DFA | Table-Filling, Partition, Hopcroft (all agree) | **8 states**: E, G, I merge into EGI |
| Simulation | step-by-step trace + animation | `bbd`, `cc`, `bbbcc`, `ad` accepted; `abb`, `bd` rejected |

```text
Regular Expression: (b + bbb + bb)* cc + ad + bbd
Test String: bbd

A --b--> C
C --b--> F
F --d--> EGI
EGI is Final State → String Accepted

String Result: Accepted
```

| | |
| --- | --- |
| **Project 29 expression** | `(b + bbb + bb)* cc + ad + bbd` |
| **Notation** | `+` = union (OR), `*` = Kleene star, side by side = concatenation, `ε` = empty string |
| **Language** | `b*cc ∪ {ad, bbd}` over the alphabet {a, b, c, d} |

The program is built **only for the Project 29 expression** (spaces ignored). Any other valid expression
is declined with a warning, and a malformed one gets a position-based syntax error.

## Progress (built in 5 modules)

| Module | Content | Status |
| --- | --- | --- |
| 1 | RE validation with position-based errors, parser, **Thompson's Construction** (all intermediate steps, ε-NFA transition table, diagram) | ✅ done |
| 2 | ε-closure and **Subset Construction** (each DFA state is a subset of NFA states; start and final states marked) | ✅ done |
| 3 | **DFA Minimization**, done by hand three ways: **Table-Filling**, **Partition** method and **Hopcroft's algorithm**, with before/after tables and merged states highlighted | ✅ done |
| 4 | **String simulation** module (`q0 --a--> q1 … Final State → String Accepted`), many strings, animation, full interface | ✅ done |
| 5 | **Input/output example**, **connection between theory and code**, full live testing, documentation | ✅ done |

![Home](assets/home.png)

## Module 1: what it does

- **Validation:** clear, position-based messages, for example
  `(a+b` → *Invalid Regular Expression: Missing closing parenthesis at position 4*,
  `a++b` → *Invalid repetition '++' at position 3*.
- **Parser:** recursive descent, one function per precedence level (`*` > concatenation > `+`).
- **Thompson's Construction:** every sub-expression becomes a fragment with one start and one final
  state, joined with ε-moves. For Project 29 this gives **36 states (q0 to q35)**, 13 symbol moves and
  28 ε-moves, with start **q0** and final **q35**. The app lists all 26 intermediate steps and shows the
  ε-NFA transition table and diagram (start green, final blue double circle, ε-moves dashed).

## Module 2: what it does

- **ε-closure** (depth-first search over ε-moves) and **move(T, x)**.
- **Subset Construction:** start state **A = ε-closure({q0})**; for every DFA state T and symbol x,
  U = ε-closure(move(T, x)). For Project 29 this gives **10 DFA states: A to I and the dead state ∅**,
  with start **A** and finals **E, G, I** (each contains the NFA final state q35).
- The app shows the start-state computation, every move / ε-closure step, each DFA state as a subset of
  NFA states, the DFA transition table and the DFA diagram (the dead state ∅ can be shown with a switch).

## Module 3: what it does

DFA minimization written by hand in three ways (no library), and the program checks that all three agree:

- **Table-Filling method:** round 0 marks every (final, non-final) pair; each later round marks a pair
  whose moves lead to a pair marked earlier; unmarked pairs are equivalent. For Project 29: rounds 0, 1, 2,
  and the unmarked pairs are (E, G), (E, I), (G, I).
- **Partition method:** P0 = {non-final}, {final}; each round splits a group whose states go to different
  groups. For Project 29: P0, P1, P2, then no group splits.
- **Hopcroft's algorithm, O(n log n):** the algorithm named in the project brief. A worklist of splitter
  groups: the states whose move on x lands in the splitter are split from the rest of their group, and only
  the smaller half of each split is queued. For Project 29: 5 splits in 28 splitter checks.
- **Result:** E, G, I merge into **EGI**; the DFA goes from **10 to 8 states** (A, B, C, D, EGI, F, H, ∅).
  The app shows the distinguishability table, every round with reasons, the partitions, before/after tables
  with the merged states highlighted, and the minimized diagram (merged state with an orange border).

## Module 4: what it does

- **String simulation module:** enter a string and test it on the minimized DFA (or the DFA before
  minimization). Every step is shown in the format of the instructions, for example for `bbd`:
  `A --b--> C`, `C --b--> F`, `F --d--> EGI`, `EGI is Final State → String Accepted`.
- **Animation** with Reset, Back, Play/Pause and Next: the current state glows yellow, the arrow just
  used turns yellow, and an input tape shows the next symbol.
- **Test multiple strings:** one per line; the table shows the result and the path, and checks that the
  DFA before minimization gives the same answer. Symbols outside {a, b, c, d} are reported.

![String simulation](assets/sim.png)

## Module 5: what it does

- **Input and Output tab:** the example in the format of the instructions
  (`Regular Expression: …`, `Test String: …`), followed by the ε-NFA table, the DFA table, the minimized
  DFA table, the step-by-step trace and `String Result: Accepted / Rejected` for the string being tested.
- **Theory and Code tab:** a table linking every automata concept (Thompson's Construction, ε-closure,
  subset construction, Table-Filling, Partition, Hopcroft, merging, string acceptance, diagrams) to the function
  that implements it and how, plus why these algorithms were chosen.
- **Testing:** 92 automated tests (pytest + Streamlit AppTest), with Python's `re` used as an independent
  check of the language, and a live browser test of every requirement (42 checks: error messages,
  diagram colours, dashed ε-moves, every animation step, phone-width layout).

## Screenshots

| ε-NFA (Thompson) | DFA (Subset Construction) |
| --- | --- |
| ![ε-NFA](assets/nfa.png) | ![DFA](assets/dfa.png) |
| **Table-Filling** | **Minimized DFA** |
| ![Table-Filling](assets/min.png) | ![Minimized DFA](assets/min2.png) |
| **Input and Output** | **Theory and Code** |
| ![Input and Output](assets/io.png) | ![Theory and Code](assets/theory.png) |
| **Hopcroft's algorithm** | **Phone width** |
| ![Hopcroft's algorithm](assets/hopcroft.png) | ![Phone width](assets/phone.png) |

## Project structure

```text
app.py                  Streamlit interface: tabs ① ε-NFA, ② DFA, ③ Minimization,
                        ④ String Simulation, ⑤ Input and Output, ⑥ Theory and Code
assets/                 screenshots used in this README
automata/
  regex.py              validation (position-based errors) and the recursive descent parser
  thompson.py           Thompson's Construction: syntax tree -> ε-NFA, with every step recorded
  subset.py             ε-closure, move and Subset Construction: ε-NFA -> DFA
  minimize.py           DFA minimization: Table-Filling, Partition method, Hopcroft, and merging
  simulate.py           string simulation: runs a string on a DFA and prints every step
  model.py              the Automaton class used by every machine
  diagram.py            automatic Graphviz state diagrams
tests/
  test_regex.py         validation messages and operator precedence
  test_thompson.py      NFA structure, and the language checked against Python's re
  test_subset.py        ε-closure, the DFA states and subsets, and the DFA language
  test_minimize.py      all three minimization methods, against the report, and minimality
  test_simulate.py      the step-by-step traces and the accepted language
  test_app.py           the interface (Streamlit AppTest)
```

## Run it

You need Python 3.11 or newer.

```bash
python -m venv .venv
# Windows
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
# macOS / Linux
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Then open <http://localhost:8501>. After pulling new code, stop the app with Ctrl+C and start it again.

## Tests

```bash
python -m pytest
```

All 92 tests pass (also run by GitHub Actions on Python 3.11 and 3.13).

## License

MIT
