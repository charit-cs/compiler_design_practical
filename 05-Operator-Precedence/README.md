# Practical 5: Operator Precedence Parsing

## Aim
To compute FIRSTVT and LASTVT, build the operator precedence table and parse arithmetic expressions with it.

## Theory
Operator precedence parsing is a **bottom-up** method for **operator grammars**: no production is `eps` and no right-hand side has two adjacent non-terminals. Three relations are defined between terminals:

| Relation | Meaning |
|---|---|
| a `<` b | a yields precedence to b (a handle starts) |
| a `=` b | a and b are in the same handle |
| a `>` b | a takes precedence over b (a handle ends) |

- **FIRSTVT(A)**: first terminals that can appear in strings derived from A.
- **LASTVT(A)**: last terminals that can appear in strings derived from A.

## Grammar

    E -> E + T | E - T | T
    T -> T * F | T / F | F
    F -> P ^ F | P
    P -> ( E ) | id

`^` is right associative; `+ - * /` are left associative. Any name or whole number is treated as `id`.

## Algorithm

**FIRSTVT:** if `A -> a...` or `A -> B a...`, add a. If `A -> B...`, add FIRSTVT(B). **LASTVT** is the mirror image.

**Relations**, from every right-hand side:
- `a b` or `a B b`: a `=` b
- `a B`: a `<` every terminal in FIRSTVT(B)
- `B b`: every terminal in LASTVT(B) `>` b
- `$ <` FIRSTVT(E) and LASTVT(E) `> $`

Two different relations in one cell is a **precedence conflict**.

**Parsing:** let a be the topmost terminal on the stack and b the current input.
- a `<` b or a `=` b: shift b.
- a `>` b: pop the handle, back to the point where the terminal below has `<` with the last terminal popped. The handle must have the shape of some right-hand side; push `N` in its place.
- No relation: error.
- Accept when the stack is `$ N` and the input is `$`.

## Implementation details
| Function | Purpose |
|---|---|
| `check_operator_grammar()` | Verifies the grammar form |
| `compute_vt()` | FIRSTVT and LASTVT |
| `build_relations()`, `find_conflicts()` | Precedence table |
| `precedence_parse()` | Shift and reduce decisions |

`N` stands for any non-terminal.

## Grammar restrictions and limitations
- Only operator grammars with at most one relation per terminal pair are supported.
- Unary minus is not supported: it would need a separate operator token.
- Unit productions such as `E -> T` are never reduced separately, so the output is not a full parse tree.
- Because all non-terminals look alike, an operator precedence parser for some grammars can accept strings outside the language. For this grammar no such case appeared in testing.

## How to run

    python operator_precedence.py                   # interactive
    python operator_precedence.py --demo            # built-in test cases
    python operator_precedence.py --conflict-demo   # ambiguous grammar

## Sample input

    id+id*id
    id id

## Sample output

```text
==================================================================
Practical 5: Operator Precedence Parsing
==================================================================
Grammar:
  E -> E + T | E - T | T
  T -> T * F | T / F | F
  F -> P ^ F | P
  P -> ( E ) | id

  FIRSTVT(E) = { (, *, +, -, /, ^, id }
  FIRSTVT(T) = { (, *, /, ^, id }
  FIRSTVT(F) = { (, ^, id }
  FIRSTVT(P) = { (, id }
  LASTVT(E)  = { ), *, +, -, /, ^, id }
  LASTVT(T)  = { ), *, /, ^, id }
  LASTVT(F)  = { ), ^, id }
  LASTVT(P)  = { ), id }

Operator Precedence Table (row = stack top terminal, column = input):
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
|     | +   | -   | *   | /   | ^   | (   | )   | id  | $   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| +   | >   | >   | <   | <   | <   | <   | >   | <   | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| -   | >   | >   | <   | <   | <   | <   | >   | <   | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| *   | >   | >   | >   | >   | <   | <   | >   | <   | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| /   | >   | >   | >   | >   | <   | <   | >   | <   | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| ^   | >   | >   | >   | >   | <   | <   | >   | <   | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| (   | <   | <   | <   | <   | <   | <   | =   | <   |     |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| )   | >   | >   | >   | >   | >   |     | >   |     | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| id  | >   | >   | >   | >   | >   |     | >   |     | >   |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
| $   | <   | <   | <   | <   | <   | <   |     | <   |     |
+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+
  <  yields precedence     =  equal precedence
  >  takes precedence      blank = error

No precedence conflicts.
Any name or whole number counts as 'id'. Unary minus is not supported.

Enter input string (or 'exit'): id+id*id

Input: 'id+id*id'

  STACK (top at right)           INPUT  RELATION  OPERATION
  ------------------------------------------------------------------------------
  $                     id + id * id $  $ < id    SHIFT id
  $ id                     + id * id $  id > +    REDUCE id  (P -> id)
  $ N                      + id * id $  $ < +     SHIFT +
  $ N +                      id * id $  + < id    SHIFT id
  $ N + id                      * id $  id > *    REDUCE id  (P -> id)
  $ N + N                       * id $  + < *     SHIFT *
  $ N + N *                       id $  * < id    SHIFT id
  $ N + N * id                       $  id > $    REDUCE id  (P -> id)
  $ N + N * N                        $  * > $     REDUCE N * N  (T -> T * F)
  $ N + N                            $  + > $     REDUCE N + N  (E -> E + T)
  $ N                                $            ACCEPT
Result: ACCEPTED

Enter input string (or 'exit'): id id

Input: 'id id'

  STACK (top at right)    INPUT  RELATION  OPERATION
  -----------------------------------------------------------------------
  $                     id id $  $ < id    SHIFT id
  $ id                     id $            ERROR

  Syntax error: no precedence relation between 'id' and 'id'
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
Operator precedence parsing is simple and needs only a small table, which suits arithmetic expressions. It works only for a restricted class of grammars.
