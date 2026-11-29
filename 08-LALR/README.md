# Practical 8: LALR(1) Parsing

## Aim
To build an LALR(1) parser by merging LR(1) states that have the same core.

## Theory
**LALR** (Look-Ahead LR) gives a table as small as SLR while keeping much of the power of CLR. The **core** of an LR(1) state is its set of items without lookaheads. States with equal cores are merged and their lookaheads are united.

Merging:
- **cannot** create a new shift-reduce conflict,
- **can** create a reduce-reduce conflict,
- may let the parser do a few extra reductions before reporting an error, but it never shifts a wrong symbol.

Tools such as YACC and Bison use LALR(1) by default.

## Grammar

    0. S' -> S
    1. S  -> C C
    2. C  -> c C
    3. C  -> d

The language is two blocks of the form `c...cd`, for example `dd`, `cdd`, `ccdcd`.

## Algorithm
1. Augment the grammar and compute FIRST.
2. Build the canonical LR(1) collection (10 states).
3. Group states by core.
4. Merge each group, taking the union of lookaheads.
5. Renumber the GOTO transitions.
6. Build ACTION and GOTO from the merged states and check for conflicts.
7. Parse with the standard LR stack algorithm.

Merges for this grammar (10 states become 7):

| LALR state | LR(1) states |
|---|---|
| 3 | I3 + I6 |
| 4 | I4 + I7 |
| 6 | I8 + I9 |

## Implementation details
| Function | Purpose |
|---|---|
| `closure()`, `goto()`, `canonical_collection()` | LR(1) item sets |
| `core_of()`, `merge_by_core()` | Core comparison and merging |
| `build_table()` | Table and conflict detection |
| `lr_parse()` | Stack-based parser |

This program first builds all LR(1) states and then merges them. It is the easiest method to understand; production tools compute LALR lookaheads more efficiently without building the full collection.

**Restriction:** the grammar must be LALR(1). The `--conflict-demo` grammar is conflict free in CLR but gets two reduce-reduce conflicts after merging:

    S -> a A d | b B d | a B e | b A e      A -> c      B -> c

## How to run

    python lalr_parser.py                   # interactive
    python lalr_parser.py --demo            # built-in test cases
    python lalr_parser.py --conflict-demo   # LR(1) but not LALR(1)

## Sample input

    cdd
    ccd

## Sample output

```text
==================================================================
Practical 8: LALR(1) Parsing
==================================================================
Augmented grammar:
  0. S' -> S
  1. S -> C C
  2. C -> c C
  3. C -> d

  FIRST(S') = { c, d }
  FIRST(S) = { c, d }
  FIRST(C) = { c, d }

Step A - canonical LR(1) item sets (10 states):

  I0:
      [ S' -> . S , $ ]
      [ S -> . C C , $ ]
      [ C -> . c C , c / d ]
      [ C -> . d , c / d ]
    goto: S -> I1,  C -> I2,  c -> I3,  d -> I4

  I1:
      [ S' -> S . , $ ]

  I2:
      [ S -> C . C , $ ]
      [ C -> . c C , $ ]
      [ C -> . d , $ ]
    goto: C -> I5,  c -> I6,  d -> I7

  I3:
      [ C -> c . C , c / d ]
      [ C -> . c C , c / d ]
      [ C -> . d , c / d ]
    goto: C -> I8,  c -> I3,  d -> I4

  I4:
      [ C -> d . , c / d ]

  I5:
      [ S -> C C . , $ ]

  I6:
      [ C -> c . C , $ ]
      [ C -> . c C , $ ]
      [ C -> . d , $ ]
    goto: C -> I9,  c -> I6,  d -> I7

  I7:
      [ C -> d . , $ ]

  I8:
      [ C -> c C . , c / d ]

  I9:
      [ C -> c C . , $ ]

Step B - merge states that have the same LR(0) core:
  LALR state 0 = LR(1) I0
  LALR state 1 = LR(1) I1
  LALR state 2 = LR(1) I2
  LALR state 3 = LR(1) I3 + I6 (merged)
  LALR state 4 = LR(1) I4 + I7 (merged)
  LALR state 5 = LR(1) I5
  LALR state 6 = LR(1) I8 + I9 (merged)
  States reduced from 10 to 7.

Step C - LALR(1) item sets (lookaheads combined):

  I0:
      [ S' -> . S , $ ]
      [ S -> . C C , $ ]
      [ C -> . c C , c / d ]
      [ C -> . d , c / d ]
    goto: S -> I1,  C -> I2,  c -> I3,  d -> I4

  I1:
      [ S' -> S . , $ ]

  I2:
      [ S -> C . C , $ ]
      [ C -> . c C , $ ]
      [ C -> . d , $ ]
    goto: C -> I5,  c -> I3,  d -> I4

  I3:
      [ C -> c . C , c / d / $ ]
      [ C -> . c C , c / d / $ ]
      [ C -> . d , c / d / $ ]
    goto: C -> I6,  c -> I3,  d -> I4

  I4:
      [ C -> d . , c / d / $ ]

  I5:
      [ S -> C C . , $ ]

  I6:
      [ C -> c C . , c / d / $ ]

LALR(1) Parsing Table (ACTION columns, then GOTO columns):
+-------+----+----+-----+---+---+
| State | c  | d  | $   | S | C |
+-------+----+----+-----+---+---+
| 0     | s3 | s4 |     | 1 | 2 |
| 1     |    |    | acc |   |   |
| 2     | s3 | s4 |     |   | 5 |
| 3     | s3 | s4 |     |   | 6 |
| 4     | r3 | r3 | r3  |   |   |
| 5     |    |    | r1  |   |   |
| 6     | r2 | r2 | r2  |   |   |
+-------+----+----+-----+---+---+
  sN = shift and go to state N, rN = reduce by production N, acc = accept

Conflicts in the canonical LR(1) table: 0
Conflicts in the LALR(1) table        : 0
No conflicts: the grammar is LALR(1).
Terminals: c d   (example input: cdd)

Enter input string (or 'exit'): cdd

Input: 'cdd'

  STACK (state symbol state...)    INPUT  ACTION
  --------------------------------------------------------------
  0                              c d d $  shift c, go to 3
  0 c 3                            d d $  shift d, go to 4
  0 c 3 d 4                          d $  reduce by C -> d
  0 c 3 C 6                          d $  reduce by C -> c C
  0 C 2                              d $  shift d, go to 4
  0 C 2 d 4                            $  reduce by C -> d
  0 C 2 C 5                            $  reduce by S -> C C
  0 S 1                                $  accept
Result: ACCEPTED

Enter input string (or 'exit'): ccd

Input: 'ccd'

  STACK (state symbol state...)    INPUT  ACTION
  --------------------------------------------------------------
  0                              c c d $  shift c, go to 3
  0 c 3                            c d $  shift c, go to 3
  0 c 3 c 3                          d $  shift d, go to 4
  0 c 3 c 3 d 4                        $  reduce by C -> d
  0 c 3 c 3 C 6                        $  reduce by C -> c C
  0 c 3 C 6                            $  reduce by C -> c C
  0 C 2                                $  error

  Syntax error: unexpected '$' in state 2; expected: c d
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
LALR reduces the number of states by merging equal cores and is a practical compromise between SLR and CLR. Some LR(1) grammars are still rejected because merging can cause reduce-reduce conflicts.
