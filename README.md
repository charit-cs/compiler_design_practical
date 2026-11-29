# Compiler Design Practicals

Python 3 implementations of eight parsing techniques for a B.Tech Compiler Design laboratory.

## Overview
Parsing (syntax analysis) is the compiler phase that checks whether a token sequence follows the grammar of a language. Each practical here is a single, independent Python program that shows its grammar, prints the sets and tables it computes, parses your input step by step and reports **ACCEPTED** or **REJECTED**.

## List of practicals
| # | Practical | Type | Program |
|---|---|---|---|
| 1 | Recursive Descent Parsing | Top-down | [recursive_descent.py](01-Recursive-Descent/recursive_descent.py) |
| 2 | Predictive Parsing (LL(1)) | Top-down | [predictive_parser.py](02-Predictive-LL1/predictive_parser.py) |
| 3 | Backtracking Parser | Top-down | [backtracking_parser.py](03-Backtracking/backtracking_parser.py) |
| 4 | Shift-Reduce Parsing | Bottom-up | [shift_reduce.py](04-Shift-Reduce/shift_reduce.py) |
| 5 | Operator Precedence Parsing | Bottom-up | [operator_precedence.py](05-Operator-Precedence/operator_precedence.py) |
| 6 | SLR(1) Parsing | Bottom-up | [slr_parser.py](06-SLR/slr_parser.py) |
| 7 | CLR(1) Parsing | Bottom-up | [clr_parser.py](07-CLR/clr_parser.py) |
| 8 | LALR(1) Parsing | Bottom-up | [lalr_parser.py](08-LALR/lalr_parser.py) |

## The techniques in brief
- **Recursive descent:** one function per non-terminal.
- **LL(1):** a stack and a table built from FIRST and FOLLOW; no backtracking.
- **Backtracking:** tries alternatives and restores the input position on failure.
- **Shift-reduce:** pushes symbols and reduces handles to reach the start symbol.
- **Operator precedence:** decides shift or reduce from relations between operators.
- **SLR(1):** LR(0) items; reductions decided by FOLLOW sets.
- **CLR(1):** LR(1) items; each reduction has its exact lookahead.
- **LALR(1):** LR(1) states with equal cores are merged.

## Technologies used
Python 3 and its standard library only (`re`, `sys`). No external packages.

## Repository structure

    Compiler-Design-Practicals/
    ├── README.md
    ├── VIVA_QUESTIONS.md
    ├── .gitignore
    ├── 01-Recursive-Descent/     recursive_descent.py, README.md
    ├── 02-Predictive-LL1/        predictive_parser.py, README.md
    ├── 03-Backtracking/          backtracking_parser.py, README.md
    ├── 04-Shift-Reduce/          shift_reduce.py, README.md
    ├── 05-Operator-Precedence/   operator_precedence.py, README.md
    ├── 06-SLR/                   slr_parser.py, README.md
    ├── 07-CLR/                   clr_parser.py, README.md
    └── 08-LALR/                  lalr_parser.py, README.md

## Installation
1. Install Python 3 from [python.org](https://www.python.org/downloads/). On Windows, tick "Add Python to PATH".
2. Check it with `python --version`.

The programs were tested with Python 3.12.7 on Windows. Older Python 3 versions have not been tested.

No `pip install` is needed.

## How to run
From the repository folder:

    python 01-Recursive-Descent/recursive_descent.py
    python 02-Predictive-LL1/predictive_parser.py
    python 03-Backtracking/backtracking_parser.py
    python 04-Shift-Reduce/shift_reduce.py
    python 05-Operator-Precedence/operator_precedence.py
    python 06-SLR/slr_parser.py
    python 07-CLR/clr_parser.py
    python 08-LALR/lalr_parser.py

Type an input string at the prompt, or `exit` to quit. On Linux or macOS use `python3`.

Options:

| Option | Programs | Effect |
|---|---|---|
| `--demo` | all eight | Runs built-in sample inputs (valid and invalid) |
| `--conflict-demo` | 2, 5, 6, 7, 8 | Shows a grammar that the method cannot handle |

## Sample inputs
| # | Valid | Invalid |
|---|---|---|
| 1 | `id+id*id`, `(a+b)*c-10/d` | `id+*id` |
| 2 | `id+id*id`, `(a+b)*c` | `id+` |
| 3 | `cad`, `cabe` | `cab` |
| 4 | `id+id*id`, `(a+b)*c` | `(id` |
| 5 | `id+id*id`, `a^b^c` | `id id` |
| 6 | `id+id*id`, `(a+b)*c` | `id)` |
| 7 | `id=id`, `**x=*y` | `id=id=id` |
| 8 | `dd`, `ccdcd` | `ccd` |

## Using your own grammar
Each program keeps its grammar in a variable near the top of the file. Practicals 2, 6, 7 and 8 compute everything from that variable and report conflicts. Note that:
- The `tokenize()` function must be able to recognise your terminals.
- Practical 1 has one function per non-terminal, so the functions must be rewritten.
- Practicals 3, 4 and 5 have grammar restrictions described in their README files.

## Learning objectives
- Understand top-down and bottom-up parsing.
- Compute FIRST, FOLLOW, FIRSTVT and LASTVT sets.
- Construct LL(1), operator precedence and LR parsing tables.
- Understand LR(0) and LR(1) items, CLOSURE and GOTO.
- Recognise shift-reduce and reduce-reduce conflicts.
- Compare the power and table size of SLR, CLR and LALR.

For examination preparation see [VIVA_QUESTIONS.md](VIVA_QUESTIONS.md).
