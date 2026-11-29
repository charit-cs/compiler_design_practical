# Practical 2: Predictive Parsing (LL(1))

## Aim
To construct the FIRST sets, FOLLOW sets and LL(1) parsing table of a grammar and to implement a table-driven predictive parser.

## Theory
A predictive parser is a **top-down** parser that never backtracks. In **LL(1)**, the first L means the input is read Left to right, the second L means a Leftmost derivation is produced, and 1 is the number of lookahead symbols. Instead of recursive calls it uses an explicit **stack** and a **table** `M[non-terminal, terminal]`.

- **FIRST(α)**: terminals that can begin a string derived from α (includes `eps` if α can derive the empty string).
- **FOLLOW(A)**: terminals that can appear immediately after A in some sentential form.

A grammar is LL(1) if no table cell receives two productions. Left recursive and ambiguous grammars are never LL(1).

## Grammar

    E  -> T E'
    E' -> + T E' | eps
    T  -> F T'
    T' -> * F T' | eps
    F  -> ( E ) | id

Any name or whole number is treated as `id`.

## Algorithm

**FIRST** (repeat until nothing changes): for each production `A -> X1 X2 ... Xn`, add FIRST(X1) without `eps`; if X1 can derive `eps`, continue with X2, and so on. If every Xi can derive `eps`, add `eps`.

**FOLLOW** (repeat until nothing changes):
1. Put `$` in FOLLOW(start symbol).
2. For `A -> α B β`, add FIRST(β) − `eps` to FOLLOW(B).
3. If β is empty or can derive `eps`, add FOLLOW(A) to FOLLOW(B).

**Table:** for each `A -> α`, enter it in `M[A, a]` for every a in FIRST(α). If `eps` is in FIRST(α), also enter it in `M[A, b]` for every b in FOLLOW(A).

**Parsing:** start with the stack `$ E`.
- Top is a non-terminal: replace it by the right-hand side from `M[top, current]`, pushed in reverse order. A blank cell is an error.
- Top is a terminal: it must equal the current input symbol; pop and advance.
- Accept when both the stack and the input are at `$`.

## Implementation details
| Function | Purpose |
|---|---|
| `compute_first()`, `first_of_sequence()` | FIRST sets |
| `compute_follow()` | FOLLOW sets |
| `build_table()` | Table construction and conflict detection |
| `ll1_parse()` | Stack-based parser |

All sets and the table are computed from the `GRAMMAR` dictionary; none are typed in by hand.

**Restriction:** the grammar must be LL(1). If it is not, the conflicts are listed and parsing is not attempted.

## How to run

    python predictive_parser.py                   # interactive
    python predictive_parser.py --demo            # built-in test cases
    python predictive_parser.py --conflict-demo   # dangling-else grammar (not LL(1))

## Sample input

    id+id*id
    id+

## Sample output

```text
==================================================================
Practical 2: Predictive Parsing (LL(1))
==================================================================
Grammar:
  E  -> T E'
  E' -> + T E' | eps
  T  -> F T'
  T' -> * F T' | eps
  F  -> ( E ) | id

FIRST sets:
  FIRST(E) = { (, id }
  FIRST(E') = { +, eps }
  FIRST(T) = { (, id }
  FIRST(T') = { *, eps }
  FIRST(F) = { (, id }

FOLLOW sets:
  FOLLOW(E) = { $, ) }
  FOLLOW(E') = { $, ) }
  FOLLOW(T) = { $, ), + }
  FOLLOW(T') = { $, ), + }
  FOLLOW(F) = { $, ), *, + }

LL(1) Parsing Table (blank = error):
+----+--------------+--------------+------------+-----------+-----------+-----------+
|    | +            | *            | (          | )         | id        | $         |
+----+--------------+--------------+------------+-----------+-----------+-----------+
| E  |              |              | E -> T E'  |           | E -> T E' |           |
+----+--------------+--------------+------------+-----------+-----------+-----------+
| E' | E' -> + T E' |              |            | E' -> eps |           | E' -> eps |
+----+--------------+--------------+------------+-----------+-----------+-----------+
| T  |              |              | T -> F T'  |           | T -> F T' |           |
+----+--------------+--------------+------------+-----------+-----------+-----------+
| T' | T' -> eps    | T' -> * F T' |            | T' -> eps |           | T' -> eps |
+----+--------------+--------------+------------+-----------+-----------+-----------+
| F  |              |              | F -> ( E ) |           | F -> id   |           |
+----+--------------+--------------+------------+-----------+-----------+-----------+

No conflicts: the grammar is LL(1).
Any name or whole number counts as 'id' (example: a+b*10).

Enter input string (or 'exit'): id+id*id

Input: 'id+id*id'

  STACK (top at right)           INPUT  ACTION
  ----------------------------------------------------------
  $ E                   id + id * id $  Expand E -> T E'
  $ E' T                id + id * id $  Expand T -> F T'
  $ E' T' F             id + id * id $  Expand F -> id
  $ E' T' id            id + id * id $  Match id
  $ E' T'                  + id * id $  Expand T' -> eps
  $ E'                     + id * id $  Expand E' -> + T E'
  $ E' T +                 + id * id $  Match +
  $ E' T                     id * id $  Expand T -> F T'
  $ E' T' F                  id * id $  Expand F -> id
  $ E' T' id                 id * id $  Match id
  $ E' T'                       * id $  Expand T' -> * F T'
  $ E' T' F *                   * id $  Match *
  $ E' T' F                       id $  Expand F -> id
  $ E' T' id                      id $  Match id
  $ E' T'                            $  Expand T' -> eps
  $ E'                               $  Expand E' -> eps
  $                                  $  Accept
Result: ACCEPTED

Enter input string (or 'exit'): id+

Input: 'id+'

  STACK (top at right)   INPUT  ACTION
  --------------------------------------------------
  $ E                   id + $  Expand E -> T E'
  $ E' T                id + $  Expand T -> F T'
  $ E' T' F             id + $  Expand F -> id
  $ E' T' id            id + $  Match id
  $ E' T'                  + $  Expand T' -> eps
  $ E'                     + $  Expand E' -> + T E'
  $ E' T +                 + $  Match +
  $ E' T                     $  Error

  Syntax error: no entry M[T, $]; expected one of: ( id
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
The LL(1) parser runs in time proportional to the input length because the table always gives at most one choice. FIRST and FOLLOW decide where each production goes, and a doubly filled cell shows that a grammar is not LL(1).
