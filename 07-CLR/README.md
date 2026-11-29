# Practical 7: CLR (Canonical LR(1)) Parsing

## Aim
To construct the canonical collection of LR(1) item sets and the CLR(1) parsing table, and to parse input with it.

## Theory
CLR is the most powerful of the LR(1) table methods in this set. Each item carries a **lookahead**:

    [ A -> α . β , a ]

When the dot reaches the end, reduction happens **only** if the next input symbol is `a`. SLR instead uses the whole of FOLLOW(A), which may contain symbols that cannot really follow in that particular state.

States with the same items but different lookaheads stay separate, so CLR tables are larger.

## Grammar

    0. S' -> S
    1. S  -> L = R
    2. S  -> R
    3. L  -> * R
    4. L  -> id
    5. R  -> L

This is the classic grammar that is **LR(1) but not SLR(1)** (think of C assignments such as `*p = q`). In SLR, `=` is in FOLLOW(R), so the state containing `S -> L . = R` and `R -> L .` has a conflict. In CLR the lookahead of `R -> L .` in that state is only `$`, so there is no conflict.

## Algorithm
1. Augment the grammar and compute FIRST.
2. Start with I0 = CLOSURE({`[S' -> . S, $]`}).
3. **CLOSURE:** for `[A -> α . B β, a]` and each `B -> γ`, add `[B -> . γ, b]` for every b in **FIRST(β a)**.
4. **GOTO:** move the dot over the symbol, keep the lookahead, take the closure.
5. Two states are the same only if items **and** lookaheads match.
6. Table: shift and goto as in SLR; for `[A -> α ., a]` put the reduction in ACTION[i, a]; `[S' -> S ., $]` means accept.
7. Parse with the standard LR stack algorithm.

## Implementation details
| Function | Purpose |
|---|---|
| `closure()`, `goto()`, `canonical_collection()` | LR(1) item sets |
| `build_table()` | Table and conflict detection |
| `lr_parse()` | Stack-based parser |

An item is a triple `(production number, dot position, lookahead)`. The display joins lookaheads of the same item with `/`. This grammar gives **14 states**.

**Restriction:** the grammar must be LR(1). Ambiguous grammars always produce conflicts (see `--conflict-demo`).

## How to run

    python clr_parser.py                   # interactive
    python clr_parser.py --demo            # built-in test cases
    python clr_parser.py --conflict-demo   # ambiguous grammar

## Sample input

    *id=id
    id=

## Sample output

```text
==================================================================
Practical 7: CLR (Canonical LR(1)) Parsing
==================================================================
Augmented grammar:
  0. S' -> S
  1. S -> L = R
  2. S -> R
  3. L -> * R
  4. L -> id
  5. R -> L

  FIRST(S') = { *, id }
  FIRST(S) = { *, id }
  FIRST(L) = { *, id }
  FIRST(R) = { *, id }

Canonical collection of LR(1) items (14 states):

  I0:
      [ S' -> . S , $ ]
      [ S -> . L = R , $ ]
      [ S -> . R , $ ]
      [ L -> . * R , = / $ ]
      [ L -> . id , = / $ ]
      [ R -> . L , $ ]
    goto: S -> I1,  L -> I2,  R -> I3,  * -> I4,  id -> I5

  I1:
      [ S' -> S . , $ ]

  I2:
      [ S -> L . = R , $ ]
      [ R -> L . , $ ]
    goto: = -> I6

  I3:
      [ S -> R . , $ ]

  I4:
      [ L -> * . R , = / $ ]
      [ R -> . L , = / $ ]
      [ L -> . * R , = / $ ]
      [ L -> . id , = / $ ]
    goto: R -> I7,  L -> I8,  * -> I4,  id -> I5

  I5:
      [ L -> id . , = / $ ]

  I6:
      [ S -> L = . R , $ ]
      [ R -> . L , $ ]
      [ L -> . * R , $ ]
      [ L -> . id , $ ]
    goto: R -> I9,  L -> I10,  * -> I11,  id -> I12

  I7:
      [ L -> * R . , = / $ ]

  I8:
      [ R -> L . , = / $ ]

  I9:
      [ S -> L = R . , $ ]

  I10:
      [ R -> L . , $ ]

  I11:
      [ L -> * . R , $ ]
      [ R -> . L , $ ]
      [ L -> . * R , $ ]
      [ L -> . id , $ ]
    goto: R -> I13,  L -> I10,  * -> I11,  id -> I12

  I12:
      [ L -> id . , $ ]

  I13:
      [ L -> * R . , $ ]

CLR(1) Parsing Table (ACTION columns, then GOTO columns):
+-------+----+-----+-----+-----+---+----+----+
| State | =  | *   | id  | $   | S | L  | R  |
+-------+----+-----+-----+-----+---+----+----+
| 0     |    | s4  | s5  |     | 1 | 2  | 3  |
| 1     |    |     |     | acc |   |    |    |
| 2     | s6 |     |     | r5  |   |    |    |
| 3     |    |     |     | r2  |   |    |    |
| 4     |    | s4  | s5  |     |   | 8  | 7  |
| 5     | r4 |     |     | r4  |   |    |    |
| 6     |    | s11 | s12 |     |   | 10 | 9  |
| 7     | r3 |     |     | r3  |   |    |    |
| 8     | r5 |     |     | r5  |   |    |    |
| 9     |    |     |     | r1  |   |    |    |
| 10    |    |     |     | r5  |   |    |    |
| 11    |    | s11 | s12 |     |   | 10 | 13 |
| 12    |    |     |     | r4  |   |    |    |
| 13    |    |     |     | r3  |   |    |    |
+-------+----+-----+-----+-----+---+----+----+
  sN = shift and go to state N, rN = reduce by production N, acc = accept

No conflicts: the grammar is CLR(1).
Any name or whole number counts as 'id' (example: *p=q).

Enter input string (or 'exit'): *id=id

Input: '*id=id'

  STACK (state symbol state...)        INPUT  ACTION
  ------------------------------------------------------------------
  0                              * id = id $  shift *, go to 4
  0 * 4                            id = id $  shift id, go to 5
  0 * 4 id 5                          = id $  reduce by L -> id
  0 * 4 L 8                           = id $  reduce by R -> L
  0 * 4 R 7                           = id $  reduce by L -> * R
  0 L 2                               = id $  shift =, go to 6
  0 L 2 = 6                             id $  shift id, go to 12
  0 L 2 = 6 id 12                          $  reduce by L -> id
  0 L 2 = 6 L 10                           $  reduce by R -> L
  0 L 2 = 6 R 9                            $  reduce by S -> L = R
  0 S 1                                    $  accept
Result: ACCEPTED

Enter input string (or 'exit'): id=

Input: 'id='

  STACK (state symbol state...)   INPUT  ACTION
  -------------------------------------------------------------
  0                              id = $  shift id, go to 5
  0 id 5                            = $  reduce by L -> id
  0 L 2                             = $  shift =, go to 6
  0 L 2 = 6                           $  error

  Syntax error: unexpected '$' in state 6; expected: * id
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
Precise lookaheads let CLR handle grammars that SLR cannot. The price is a larger number of states.
