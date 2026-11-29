# Practical 6: SLR(1) Parsing

## Aim
To construct the LR(0) item sets and SLR(1) parsing table of a grammar and to parse input with it.

## Theory
LR parsers are **bottom-up**: L means Left to right scanning, R means Rightmost derivation in reverse. **SLR** (Simple LR) is the easiest of them.

- An **LR(0) item** is a production with a dot, e.g. `E -> E . + T`. The dot shows how much has been seen.
- The grammar is **augmented** with `E' -> E` so that acceptance is unambiguous.
- **CLOSURE** adds the items for every non-terminal that follows a dot.
- **GOTO(I, X)** moves the dot over X and takes the closure.
- SLR enters a reduction by `A -> α` under every terminal in **FOLLOW(A)**.

## Grammar

    0. E' -> E
    1. E  -> E + T
    2. E  -> T
    3. T  -> T * F
    4. T  -> F
    5. F  -> ( E )
    6. F  -> id

## Algorithm
1. Augment the grammar.
2. Compute FIRST and FOLLOW.
3. Start with I0 = CLOSURE({`E' -> . E`}) and apply GOTO until no new set appears.
4. Fill the table:
   - `A -> α . a β` in Ii and GOTO(Ii, a) = Ij: ACTION[i, a] = shift j
   - `A -> α .` in Ii (A ≠ E'): ACTION[i, a] = reduce, for all a in FOLLOW(A)
   - `E' -> E .` in Ii: ACTION[i, $] = accept
   - GOTO(Ii, A) = Ij: GOTO[i, A] = j
5. Parse with a stack of states: shift pushes a state; reduce pops one state per right-hand side symbol and then uses GOTO.

## Implementation details
| Function | Purpose |
|---|---|
| `closure()`, `goto()`, `canonical_collection()` | LR(0) item sets |
| `compute_first()`, `compute_follow()` | Sets for reductions |
| `build_table()` | ACTION, GOTO and conflict detection |
| `lr_parse()` | Stack-based parser |

An item is a pair `(production number, dot position)`. The grammar gives 12 states (I0 to I11).

**Restriction:** the grammar must be SLR(1). The `--conflict-demo` grammar `S -> L = R | R`, `L -> * R | id`, `R -> L` is unambiguous but not SLR(1): state 2 has a shift-reduce conflict on `=`.

## How to run

    python slr_parser.py                   # interactive
    python slr_parser.py --demo            # built-in test cases
    python slr_parser.py --conflict-demo   # grammar that is not SLR(1)

## Sample input

    id*id+id
    (id

## Sample output

```text
==================================================================
Practical 6: SLR(1) Parsing
==================================================================
Augmented grammar:
  0. E' -> E
  1. E -> E + T
  2. E -> T
  3. T -> T * F
  4. T -> F
  5. F -> ( E )
  6. F -> id

  FIRST(E')  = { (, id }
  FIRST(E)  = { (, id }
  FIRST(T)  = { (, id }
  FIRST(F)  = { (, id }
  FOLLOW(E') = { $ }
  FOLLOW(E) = { $, ), + }
  FOLLOW(T) = { $, ), *, + }
  FOLLOW(F) = { $, ), *, + }

Canonical collection of LR(0) items (12 states):

  I0:
      E' -> . E
      E -> . E + T
      E -> . T
      T -> . T * F
      T -> . F
      F -> . ( E )
      F -> . id
    goto: E -> I1,  T -> I2,  F -> I3,  ( -> I4,  id -> I5

  I1:
      E' -> E .
      E -> E . + T
    goto: + -> I6

  I2:
      E -> T .
      T -> T . * F
    goto: * -> I7

  I3:
      T -> F .

  I4:
      F -> ( . E )
      E -> . E + T
      E -> . T
      T -> . T * F
      T -> . F
      F -> . ( E )
      F -> . id
    goto: E -> I8,  T -> I2,  F -> I3,  ( -> I4,  id -> I5

  I5:
      F -> id .

  I6:
      E -> E + . T
      T -> . T * F
      T -> . F
      F -> . ( E )
      F -> . id
    goto: T -> I9,  F -> I3,  ( -> I4,  id -> I5

  I7:
      T -> T * . F
      F -> . ( E )
      F -> . id
    goto: F -> I10,  ( -> I4,  id -> I5

  I8:
      F -> ( E . )
      E -> E . + T
    goto: ) -> I11,  + -> I6

  I9:
      E -> E + T .
      T -> T . * F
    goto: * -> I7

  I10:
      T -> T * F .

  I11:
      F -> ( E ) .

SLR(1) Parsing Table (ACTION columns, then GOTO columns):
+-------+----+----+----+-----+----+-----+---+---+----+
| State | +  | *  | (  | )   | id | $   | E | T | F  |
+-------+----+----+----+-----+----+-----+---+---+----+
| 0     |    |    | s4 |     | s5 |     | 1 | 2 | 3  |
| 1     | s6 |    |    |     |    | acc |   |   |    |
| 2     | r2 | s7 |    | r2  |    | r2  |   |   |    |
| 3     | r4 | r4 |    | r4  |    | r4  |   |   |    |
| 4     |    |    | s4 |     | s5 |     | 8 | 2 | 3  |
| 5     | r6 | r6 |    | r6  |    | r6  |   |   |    |
| 6     |    |    | s4 |     | s5 |     |   | 9 | 3  |
| 7     |    |    | s4 |     | s5 |     |   |   | 10 |
| 8     | s6 |    |    | s11 |    |     |   |   |    |
| 9     | r1 | s7 |    | r1  |    | r1  |   |   |    |
| 10    | r3 | r3 |    | r3  |    | r3  |   |   |    |
| 11    | r5 | r5 |    | r5  |    | r5  |   |   |    |
+-------+----+----+----+-----+----+-----+---+---+----+
  sN = shift and go to state N, rN = reduce by production N, acc = accept

No conflicts: the grammar is SLR(1).
Any name or whole number counts as 'id' (example: a+b*10).

Enter input string (or 'exit'): id*id+id

Input: 'id*id+id'

  STACK (state symbol state...)           INPUT  ACTION
  ---------------------------------------------------------------------
  0                              id * id + id $  shift id, go to 5
  0 id 5                            * id + id $  reduce by F -> id
  0 F 3                             * id + id $  reduce by T -> F
  0 T 2                             * id + id $  shift *, go to 7
  0 T 2 * 7                           id + id $  shift id, go to 5
  0 T 2 * 7 id 5                         + id $  reduce by F -> id
  0 T 2 * 7 F 10                         + id $  reduce by T -> T * F
  0 T 2                                  + id $  reduce by E -> T
  0 E 1                                  + id $  shift +, go to 6
  0 E 1 + 6                                id $  shift id, go to 5
  0 E 1 + 6 id 5                              $  reduce by F -> id
  0 E 1 + 6 F 3                               $  reduce by T -> F
  0 E 1 + 6 T 9                               $  reduce by E -> E + T
  0 E 1                                       $  accept
Result: ACCEPTED

Enter input string (or 'exit'): (id

Input: '(id'

  STACK (state symbol state...)   INPUT  ACTION
  -------------------------------------------------------------
  0                              ( id $  shift (, go to 4
  0 ( 4                            id $  shift id, go to 5
  0 ( 4 id 5                          $  reduce by F -> id
  0 ( 4 F 3                           $  reduce by T -> F
  0 ( 4 T 2                           $  reduce by E -> T
  0 ( 4 E 8                           $  error

  Syntax error: unexpected '$' in state 8; expected: + )
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
SLR builds a small table from LR(0) items. Using FOLLOW sets is easy but imprecise, so some unambiguous grammars produce conflicts that CLR and LALR avoid.
