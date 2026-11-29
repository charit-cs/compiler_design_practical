# Practical 4: Shift-Reduce Parsing

## Aim
To implement a shift-reduce (bottom-up) parser and show its stack operations.

## Theory
Shift-reduce parsing builds the parse tree from the leaves up to the start symbol. It traces a **rightmost derivation in reverse**.

| Operation | Meaning |
|---|---|
| Shift | Push the next input symbol on the stack |
| Reduce | Replace a handle on top of the stack by the left-hand side |
| Accept | Only the start symbol is on the stack and the input is finished |
| Error | Neither shift nor reduce is possible |

A **handle** is a substring matching a right-hand side whose reduction is one step of the reverse rightmost derivation. Matching a right-hand side is not enough: in `id + id * id`, reducing `E + T` to `E` before reading `*` is wrong.

Typical conflicts are **shift-reduce** and **reduce-reduce**.

## Grammar

    1. E -> E + T
    2. E -> T
    3. T -> T * F
    4. T -> F
    5. F -> ( E )
    6. F -> id

## Algorithm
A production `A -> β` is taken as the handle when:
1. β is on top of the stack,
2. the next input symbol is in **FOLLOW(A)**, and
3. the stack symbol just below β is in **PRECEDE(A)**, the symbols that may appear immediately before A.

If several productions pass, the longest one is used. If none passes, the next symbol is shifted. If nothing can be shifted, the input is rejected.

For this grammar:

| Non-terminal | FOLLOW | PRECEDE |
|---|---|---|
| E | `+ ) $` | `$ (` |
| T | `+ * ) $` | `$ ( +` |
| F | `+ * ) $` | `$ ( + *` |

## Implementation details
| Function | Purpose |
|---|---|
| `compute_first()`, `compute_follow()`, `compute_precede()` | Context sets |
| `find_handle()` | Applies the three tests |
| `shift_reduce_parse()` | Main loop and step recording |

**Restrictions:** this handle test is enough for this grammar (it is in the style of weak precedence parsing). It is **not** a general method: the grammar must have no `eps` productions, and for other grammars these sets may not identify the handle correctly. The program does not check this for you. The LR parsers (practicals 6 to 8) are the general solution.

## How to run

    python shift_reduce.py          # interactive
    python shift_reduce.py --demo   # built-in test cases

## Sample input

    id+id*id
    (id

## Sample output

```text
==================================================================
Practical 4: Shift-Reduce Parsing
==================================================================
Grammar:
  1. E -> E + T
  2. E -> T
  3. T -> T * F
  4. T -> F
  5. F -> ( E )
  6. F -> id

Sets used to recognise handles:
  FOLLOW(E)  = { $, ), + }
  PRECEDE(E) = { $, ( }
  FOLLOW(T)  = { $, ), *, + }
  PRECEDE(T) = { $, (, + }
  FOLLOW(F)  = { $, ), *, + }
  PRECEDE(F) = { $, (, *, + }

Any name or whole number counts as 'id' (example: a+b*10).

Enter input string (or 'exit'): id+id*id

Input: 'id+id*id'

  STACK (top at right)           INPUT  OPERATION
  ----------------------------------------------------------
  $                     id + id * id $  SHIFT id
  $ id                     + id * id $  REDUCE F -> id
  $ F                      + id * id $  REDUCE T -> F
  $ T                      + id * id $  REDUCE E -> T
  $ E                      + id * id $  SHIFT +
  $ E +                      id * id $  SHIFT id
  $ E + id                      * id $  REDUCE F -> id
  $ E + F                       * id $  REDUCE T -> F
  $ E + T                       * id $  SHIFT *
  $ E + T *                       id $  SHIFT id
  $ E + T * id                       $  REDUCE F -> id
  $ E + T * F                        $  REDUCE T -> T * F
  $ E + T                            $  REDUCE E -> E + T
  $ E                                $  ACCEPT
Result: ACCEPTED

Enter input string (or 'exit'): (id

Input: '(id'

  STACK (top at right)   INPUT  OPERATION
  --------------------------------------------------
  $                     ( id $  SHIFT (
  $ (                     id $  SHIFT id
  $ ( id                     $  REDUCE F -> id
  $ ( F                      $  REDUCE T -> F
  $ ( T                      $  REDUCE E -> T
  $ ( E                      $  ERROR

  Syntax error: no handle to reduce and no input left to shift
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
A shift-reduce parser accepts left recursive grammars naturally. The main problem is deciding when the top of the stack is a handle; here FOLLOW and PRECEDE sets answer it.
