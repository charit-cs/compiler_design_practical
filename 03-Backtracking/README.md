# Practical 3: Backtracking Parser

## Aim
To implement a top-down parser that uses backtracking to choose among alternative productions.

## Theory
When one lookahead symbol cannot decide which alternative to use, a parser can **try** one. If it later fails, the parser restores the old input position and tries the next alternative. This is a depth-first search over all leftmost derivations.

Backtracking parsers accept more grammars than predictive parsers, but in the worst case they take exponential time. They cannot handle left recursion.

## Grammar

    S -> c A d | c A e
    A -> a | a b

This grammar needs backtracking for two reasons:
- Both alternatives of `S` start with `c`.
- Both alternatives of `A` start with `a`. `A -> a` can succeed and only **later** turn out to be wrong.

## Algorithm
The parser keeps a list of **goals**: the symbols that still have to be matched.

1. Start with the goal list `[S]` at position 0.
2. If there are no goals, succeed only if all input is used.
3. If the first goal is a terminal, it must equal the current symbol; continue with the remaining goals.
4. If it is a non-terminal, take its alternatives in order. Put the right-hand side in front of the remaining goals and recurse.
5. If the recursion fails, restore the position and try the next alternative.
6. If no alternative works, return failure to the previous choice.

Because the remaining goals are carried into every choice, the parser can come back to a non-terminal that had already matched. A parser that only returns "matched / not matched" from each non-terminal function would reject `cabd` here.

### Example: input `cabe`
1. Try `S -> c A d`: match `c`.
2. Try `A -> a`: match `a`, but `d` does not match `b`. **Backtrack.**
3. Try `A -> a b`: match `a b`, but `d` does not match `e`. **Backtrack.**
4. Try `S -> c A e`: try `A -> a` (fails at `e`), then `A -> a b`, which succeeds.

## Implementation details
| Part | Purpose |
|---|---|
| `match(goals, pos, depth)` | Recursive search with backtracking |
| `derivation` | Productions on the current path; popped when undone |
| `backtracks` | Number of choices that were undone |

The input position is a function parameter, so returning from a failed call automatically restores the earlier value.

**Restrictions:** the grammar must not be left recursive. Terminals are single characters. Very long inputs exceed Python's recursion limit and are reported as too long.

## How to run

    python backtracking_parser.py          # interactive
    python backtracking_parser.py --demo   # built-in test cases

## Sample input

    cabe
    cab

## Sample output

```text
==================================================================
Practical 3: Backtracking Parser
==================================================================
Grammar:
  S -> c A d | c A e
  A -> a | a b

Terminals: a b c d e   (example input: cabe)
Positions are counted from 0.

Enter input string (or 'exit'): cabe

Input: 'cabe'
  try S -> c A d (alternative 1 of 2) at position 0
    match 'c' at position 0
    try A -> a (alternative 1 of 2) at position 1
      match 'a' at position 1
      FAIL: expected 'd', found 'b' at position 2
    BACKTRACK: undo A -> a, restore position 1
    try A -> a b (alternative 2 of 2) at position 1
      match 'a' at position 1
      match 'b' at position 2
      FAIL: expected 'd', found 'e' at position 3
    BACKTRACK: undo A -> a b, restore position 1
    no alternative of A works at position 1
  BACKTRACK: undo S -> c A d, restore position 0
  try S -> c A e (alternative 2 of 2) at position 0
    match 'c' at position 0
    try A -> a (alternative 1 of 2) at position 1
      match 'a' at position 1
      FAIL: expected 'e', found 'b' at position 2
    BACKTRACK: undo A -> a, restore position 1
    try A -> a b (alternative 2 of 2) at position 1
      match 'a' at position 1
      match 'b' at position 2
      match 'e' at position 3

  Number of backtracks: 4
  Productions used (leftmost derivation):
    S -> c A e
    A -> a b
Result: ACCEPTED

Enter input string (or 'exit'): cab

Input: 'cab'
  try S -> c A d (alternative 1 of 2) at position 0
    match 'c' at position 0
    try A -> a (alternative 1 of 2) at position 1
      match 'a' at position 1
      FAIL: expected 'd', found 'b' at position 2
    BACKTRACK: undo A -> a, restore position 1
    try A -> a b (alternative 2 of 2) at position 1
      match 'a' at position 1
      match 'b' at position 2
      FAIL: expected 'd', found 'end of input' at position 3
    BACKTRACK: undo A -> a b, restore position 1
    no alternative of A works at position 1
  BACKTRACK: undo S -> c A d, restore position 0
  try S -> c A e (alternative 2 of 2) at position 0
    match 'c' at position 0
    try A -> a (alternative 1 of 2) at position 1
      match 'a' at position 1
      FAIL: expected 'e', found 'b' at position 2
    BACKTRACK: undo A -> a, restore position 1
    try A -> a b (alternative 2 of 2) at position 1
      match 'a' at position 1
      match 'b' at position 2
      FAIL: expected 'e', found 'end of input' at position 3
    BACKTRACK: undo A -> a b, restore position 1
    no alternative of A works at position 1
  BACKTRACK: undo S -> c A e, restore position 0
  no alternative of S works at position 0

  Number of backtracks: 6
Result: REJECTED

Enter input string (or 'exit'): exit
```

## Conclusion
Backtracking finds a derivation whenever one exists for a non-left-recursive grammar of this kind, at the cost of repeated work. The trace shows each choice, each failure and each restored input position.
