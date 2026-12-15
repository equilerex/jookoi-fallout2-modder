# int2ssl

Checked: `falltergeist/int2ssl` at `438fef9`, version 8.4.4. The `JanSimekint/int2ssl` fork fails on the same 6 scripts.

## 1. `and` and `or` are swapped when the second value is a number

Level: `reproduced`, with [int2ssl/swapped-and-or.ssl](int2ssl/swapped-and-or.ssl), and found in a real script (`LVC95` of Mutants Rising 0.0.3).

| | Condition |
|---|---|
| Source | `a and (b or 5) and d` |
| Decompiled | `a or (b and 5) and d` |

- Only with short-circuit code, compiled with sslc `-s`. Without `-s` the result is right.
- The same condition with a variable, `a and (b or c) and d`, is right.
- No warning. The output compiles and does something else.
- With the two conditions in `LVC95` corrected by hand, the recompiled script is identical to the original.

Steps: `compile.exe -q -l -p -O0 -s swapped-and-or.ssl -o test.int`, then `int2ssl.exe test.int out.ssl`, and look at procedure `four`.

## 2. Short-circuit evaluation is not shown

Level: `reproduced`. `andAlso`, `orElse` and everything compiled with `-s` come out as plain `and` and `or`, with no hint. Recompiling without `-s` then evaluates both sides, and a test like "object exists and its id is X" loses its protection. 505 of 1221 scripts in Mutants Rising need `-s`. A comment at the top of the output would be enough.

## 3. Six scripts do not decompile

Level: `reproduced`. `CEDC1`, `CEDC2`, `GROOMC31`, `GROOMC32`, `GROOMC6`, `pelkc1` of Mutants Rising 0.0.3: "Expression required for" an offset. All six fail at a jump, five of them at two jumps in a row in the same shared procedure (`transit_begin_a`). The cause in the decompiler is not known.
