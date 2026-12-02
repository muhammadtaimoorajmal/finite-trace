# FiniteTrace: Project 29

**RE → ε-NFA (Thompson's Construction) → DFA (Subset Construction) → Minimized DFA**

Semester project (Complex Computing Problem) for *Theory of Automata*, Riphah International University.
Student: **Muhammad Taimoor Ajmal**, Project 29.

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
| 2 | ε-closure and **Subset Construction** (each DFA state is a subset of NFA states; start and final states marked) | next |
| 3 | **DFA Minimization**, done by hand two ways: **Table-Filling** and **Partition** method, with before/after tables and merged states highlighted | |
| 4 | **String simulation** module (`q0 --a--> q1 … Final State → String Accepted`), many strings, animation, full interface | |
| 5 | Full live testing, documentation, final polish | |

## Module 1: what it does

- **Validation:** clear, position-based messages, for example
  `(a+b` → *Invalid Regular Expression: Missing closing parenthesis at position 4*,
  `a++b` → *Invalid repetition '++' at position 3*.
- **Parser:** recursive descent, one function per precedence level (`*` > concatenation > `+`).
- **Thompson's Construction:** every sub-expression becomes a fragment with one start and one final
  state, joined with ε-moves. For Project 29 this gives **36 states (q0 to q35)**, 13 symbol moves and
  28 ε-moves, with start **q0** and final **q35**. The app lists all 26 intermediate steps and shows the
  ε-NFA transition table and diagram (start green, final blue double circle, ε-moves dashed).

## Project structure

```text
app.py                  Streamlit interface
automata/
  regex.py              validation (position-based errors) and the recursive descent parser
  thompson.py           Thompson's Construction: syntax tree -> ε-NFA, with every step recorded
  model.py              the Automaton class used by every machine
  diagram.py            automatic Graphviz state diagrams
tests/
  test_regex.py         validation messages and operator precedence
  test_thompson.py      NFA structure, and the language checked against Python's re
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

## License

MIT
