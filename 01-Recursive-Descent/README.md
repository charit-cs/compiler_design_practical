# Practical 1: Recursive Descent Parsing

## Aim
To implement a recursive descent parser in Python for arithmetic expressions.

## Theory
Recursive descent is a **top-down** parsing method. Every non-terminal of the grammar is written as one function. A function chooses a production by looking at the current input symbol, matches the terminals in it, and calls the functions of the non-terminals in it. The parse starts from the start symbol and succeeds only if the whole input is consumed.

The grammar must not be **left recursive**: a function for `E -> E + T` would call itself forever without reading any input. So left recursion is removed first:

    A -> A a | b      becomes      A -> b A'      A' -> a A' | eps

This parser needs no backtracking, because one lookahead symbol is enough to pick the production.

## Grammar

    E  -> T E'
    E' -> + T E' | - T E' | eps
    T  -> F T'
    T' -> * F T' | / F T' | eps
    F  -> ( E ) | id

`eps` means the empty string. Any name or whole number in the input is treated as `id`.

## Algorithm
1. Split the input into tokens and add the end marker `$`.
2. Set the input position to 0 and call `E()`.
3. In each function, choose the production using the current token.
4. For a terminal, call `match()`: if it equals the current token, advance the position; otherwise report a syntax error.
5. For a non-terminal, call its function.
6. For an `eps` production, return without consuming input.
7. Accept if `E()` returns and the current token is `$`.

## Implementation details
| Part | Purpose |
|---|---|
| `tokenize()` | Converts text into tokens and rejects unknown symbols |
| `E`, `E_prime`, `T`, `T_prime`, `F` | One function per non-terminal |
| `match()` | Consumes one expected terminal |
| `pos` | Current input position |
| `ParseError` | Raised on the first syntax error |

The trace is indented to show how deep the recursive calls are.

**Limitation:** Python limits recursion depth, so input with several hundred nested brackets is reported as "nested too deeply" and rejected.

## How to run

    python recursive_descent.py          # interactive
    python recursive_descent.py --demo   # built-in test cases

## Sample input

    id+id*id
    id+*id

## Sample output

```text
==================================================================
Practical 1: Recursive Descent Parsing
==================================================================
Grammar:
  E  -> T E'
  E' -> + T E' | - T E' | eps
  T  -> F T'
  T' -> * F T' | / F T' | eps
  F  -> ( E ) | id

Any name or whole number counts as 'id' (example: a+b*10).

Enter input string (or 'exit'): id+id*id

Input: 'id+id*id'
  PRODUCTION / ACTION                        REMAINING INPUT
  --------------------------------------------------------------
  E  -> T E'                                 id + id * id $
  | T  -> F T'                               id + id * id $
  | | F  -> id                               id + id * id $
  | | | match 'id'                           id + id * id $
  | | T' -> eps                              + id * id $
  | E' -> + T E'                             + id * id $
  | | match '+'                              + id * id $
  | | T  -> F T'                             id * id $
  | | | F  -> id                             id * id $
  | | | | match 'id'                         id * id $
  | | | T' -> * F T'                         * id $
  | | | | match '*'                          * id $
  | | | | F  -> id                           id $
  | | | | | match 'id'                       id $
  | | | | T' -> eps                          $
  | | E' -> eps                              $
Result: ACCEPTED

Enter input string (or 'exit'): id+*id

Input: 'id+*id'
  PRODUCTION / ACTION                        REMAINING INPUT
  --------------------------------------------------------------
  E  -> T E'                                 id + * id $
  | T  -> F T'                               id + * id $
  | | F  -> id                               id + * id $
  | | | match 'id'                           id + * id $
  | | T' -> eps                              + * id $
  | E' -> + T E'                             + * id $
  | | match '+'                              + * id $
  | | T  -> F T'                             * id $
  Syntax error: expected '(' or 'id' but found '*' at token 3
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
A recursive descent parser follows the grammar directly in code, which makes it short and easy to write by hand. It needs a grammar without left recursion, and here the alternatives are told apart by a single lookahead symbol.
