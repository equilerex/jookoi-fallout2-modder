# SSL language

SSL as the sfall build of `sslc` accepts it (banner "sfall edition 4.5.1"). Rules were checked by compiling. Run-time meaning comes from the CE interpreter source and was not run in the game. Events, variable stores and `scripts.lst` are in `references/script-model.md`. Array lifetime and array functions are in `references/sfall-on-ce.md`. Install and paths are in `references/setup-and-tools.md`.

SSL looks like Pascal with C expressions. Where you would guess from Pascal or C, read the traps at the end first.

## File skeleton

Order that compiles and behaves:

```ssl
// sample: skeleton
#define LOG_TAG "demo"

procedure start;
procedure helper(variable amount, variable bonus := 0);

variable gCalls := 0;

procedure helper(variable amount, variable bonus) begin
   gCalls += 1;
   return amount + bonus;
end

procedure start begin
   variable total;
   total := helper(2, 3);
   display_msg(LOG_TAG + ": " + total);
end
```

| Part | Rule |
|---|---|
| `#include`, `#define` | Top to bottom. A macro must be defined above its first use |
| `procedure name;` | Forward declaration. Needed for every procedure called above its definition and for mutual recursion. Self recursion needs none |
| `variable` at file level | Script variable, starts at 0 or at a constant. Lives as long as the script instance |
| `procedure name begin ... end` | Definition. The compiler lists procedures in order of first mention, a forward declaration counts. Name `start` first (why: `references/script-model.md`) |
| no `main` | The engine calls procedures by fixed name. A missing `start` is only a warning |

Nothing else may stand at file level. No statements, no `;` after the final `end`.

## Statements

Every statement ends with `;` except blocks (`begin ... end`). A stray `;` is an error, see the traps.

| Statement | Exact accepted form |
|---|---|
| assign | `a := expr;` or `a = expr;` (statement only, never inside an expression) |
| compound | `a += 1;` `-=` `*=` `/=` and `a++;` `a--;`. No `%=`, no prefix `++a`, not usable inside an expression |
| if | `if (c) then stmt;` `if c then stmt;` `then` is required, parentheses are not |
| if else | `if (c) then a := 1; else a := 2;` the `;` before `else` is required for a plain statement. With blocks: `end else begin` |
| while | `while (c) do stmt;` `do` is required |
| for | `for (i := 0; i < 3; i++) begin ... end`. Also `for (variable i := 0; ...)`. Empty parts (`for (;;)`) fail. No `do` |
| foreach | `foreach (v in arr) begin ... end`. See the array section |
| switch | `switch (expr) begin case 1: stmts case 2: stmts default: stmts end` |
| break, continue | Only inside while, for, foreach. `continue` in a `for` runs the third part first |
| return | `return expr;` or `return;`. A procedure that ends without `return` gives 0. `return` hands a value to the calling procedure. `scr_return(expr);` is a different thing: it hands a value to the engine, see `references/script-model.md` |
| call | `call Name;` `call Name(Args);` `call Name in N;` (timed call, no arguments allowed: `call Name(1) in 5;` fails with "arguments not currently allowed to events"). `call` is required for a user procedure used as a statement |
| ternary | `x := a if cond else b;` also inside arguments |
| empty block | `begin end` |

```ssl
// sample: statements
procedure check(variable v);
procedure check(variable v) begin
   return v * 2;
end

procedure start begin
   variable i, r, list;
   if (random(0, 1) == 0) then r := 1; else r := 2;
   while (r < 4) do begin
      r++;
   end
   for (i := 0; i < 5; i++) begin
      if (i == 1) then continue;
      if (i == 3) then break;
      r += i;
   end
   switch (r) begin
      case 1: display_msg("one");
      case 2: begin
         display_msg("two");
         display_msg("still two");
      end
      default: display_msg("other");
   end
   list := [10, 20, 30];
   foreach (variable idx: k in list) begin
      r += k + idx;
   end
   call check(r);
   r := check(r) if r > 0 else 0;
end
```

Switch details, all from `sslc` source and tests:

- It becomes an if and else chain. There is no fall through. A case body is every statement up to the next `case`, `default` or `end`, so `begin` is optional.
- `default` must be last. `case 1, 2:` does not exist. Write two cases.
- `break` inside a `switch` that is not inside a loop is an error. Inside a loop it leaves the loop, not the switch.
- If the subject starts with a plain name (variable, user procedure) it must be only that name. `switch a + 1 begin` and `switch Userproc(1) begin` fail with `Expected begin`. Write `switch (a + 1) begin`.
- Case values may be expressions, variables or strings. Duplicates are not reported.

## Types and conversions

There are no declared types. `variable` holds whatever value it gets. The run-time types are int (32 bit), float (32 bit), string, object pointer and, in sfall, array id (an int handle).

| Case | Result (CE interpreter) |
|---|---|
| `int + int` | int. On overflow the result is a float |
| `int + float`, `float + int` | float |
| string on either side of `+` | String join. An int is written as `%d`, a float as `%.5f` (`"" + 2.5` is `2.50000`), an object as a pointer text `%p` |
| `5 / 2` | `2`. Integer division, truncates toward zero. Constant divide by zero is a compile error, a variable one is a fatal script error |
| `5 / 2.0`, `5.0 / 2` | `2.5` |
| `div` (sfall) | Unsigned integer division |
| `%` | Integer only. A float on either side is a fatal script error. `mod` is not an operator |
| `^` (sfall) | Power |
| `floor x` | Cuts toward zero, so `floor -1.5` is `-1`. Returns int. Written without parentheses it still takes one operand |
| `-`, `*` with a string | No valid result. Do not do it |
| `bwand`, `bwor`, `bwxor`, `bwnot` | Float operands are cut to int first |
| `==` between string and string | Case sensitive text compare |
| `==` between number and string | The number is written as text and compared as text: `5 == "5"` is true |
| `<`, `>` on two strings | Text order |
| `1 == 1.0` | True |

Truth: `0`, `0.0` and a null object are false. Everything else is true. A script must not test a string for truth. In `and` and `or` a string counts as true.

Null object: there is no `null` keyword. Compare with `0` (`if (obj == 0)`, `if (not obj)`). `NULL` exists only when a header defines it. `true` and `false` are predefined (1 and 0).

Numbers: decimal, `0x1F` hex, floats `1.5` `.5` `5.`. Not available: octal (`010` is ten), exponent (`1e3`), binary (`0b101`), `_` separators. A literal wraps at 32 bit: `4294967295` is `-1`. `'a'` is 97. `-5` and `- -5` work, `+5` and `--5` do not.

Strings: `"text"` with escapes `\n \t \r \a \b \f \\ \"`. `\v` gives a tab. An unknown escape is a warning. Two literals next to each other join into one: `"ab" "cd"`. A literal cannot hold a raw line break. No length limit showed up at compile time up to 3000 characters. Limits of the display and message functions are not checked [unverified].

Case: keywords and names are not case sensitive (`IF`, `Begin`, `ABC` equals `abc`). Macro names are.

Reserved words, not allowed as variable or procedure names: `in when pure inline begin end exit detach fork spawn callstart exec noop wait call cancel cancelall if then else switch case default and or bwand bwor bwnot bwxor not floor return do while for foreach break continue andalso orelse div startcritical endcritical critical true false variable procedure import export`. These are fine as names: `mod null int float string`.

## Operators

From the compiler's own expression parser, confirmed by compiling pairs of expressions and comparing the opcodes. High to low:

| Level | Operators | Notes |
|---|---|---|
| 1 | `( )`, `F(x)`, `a[i]`, `m.key`, `[ ]`, `{ }` | |
| 2 | `-` `not` `bwnot` `floor` | Bind to the next operand only |
| 3 | `*` `/` `%` `div` `^` | Left to right |
| 4 | `+` `-` `bwand` `bwor` `bwxor` | One level. `a + b bwand c` is `(a + b) bwand c` |
| 5 | `<` `>` `<=` `>=` `==` `!=` | One comparison only. `a < b < c` is a syntax error |
| 6 | `and` `or` `andAlso` `orElse` | One level, left to right |
| 7 | `x if c else y` | Lowest. Nests to the right |

Consequences that differ from C and Pascal:

- `a or b and c` is `(a or b) and c`. `a and b or c` is `(a and b) or c`. Always write brackets.
- Bitwise operators bind tighter than comparison, unlike C. `a bwand b == c` is `(a bwand b) == c` and `a == b bwand c` is `a == (b bwand c)`.
- `not a == b` is `(not a) == b`. `not a and b` is `(not a) and b`. `-a * b` is `(-a) * b`. Write `not (a == b)`.
- `a != b` is the only not equal. `<>`, `&&`, `||`, `!`, `=` as comparison do not exist.

### andAlso and orElse

| Form | Right side | Value |
|---|---|---|
| `a and b`, `a or b` | Always evaluated | `0` or `1` |
| `a andAlso b`, `a orElse b` | Skipped when the left side decides | The last operand evaluated, not `0` or `1` |

- Use them when the right side is only safe if the left is true: `if (obj andAlso obj_pid(obj) == 5) then ...`. `obj_pid(0)` is a script error (it is logged in `debug.log`) and plain `and` would still run it.
- `x := obj orElse "none";` gives the string when `obj` is 0.
- Same level as `and` and `or`, so mixes are read left to right: `a or b andAlso c` is `(a or b) andAlso c`. Brackets.
- The compiler flag `-s` and the line `#pragma sce` turn every plain `and` and `or` into the short-circuit form. Tested: same opcodes as `andAlso` and `orElse`. The value then also changes: `r := 5 and 3;` is `3` with `-s` and `1` without.
- So the meaning of plain `and` and `or` depends on the project's flags (UP and the CE tests use `-s`, RPU does not). New code: use `andAlso` and `orElse` where the right side depends on the left, and plain ones only when both sides are safe and free of side effects. Then the code means the same under any flag.
- The decompiler prints `andAlso`, `orElse` and anything built with `-s` as plain `and` and `or`. Recompiling that without `-s` loses the guard.

## Variables and procedures

Variables:

- `variable a;` `variable a, b, c;` `variable a := 1, b := 2;` `variable begin a; b; end`. Initial value 0.
- A local is visible in the whole procedure from the start, also outside the block or loop it was declared in. There is no block scope.
- A constant initializer is stored once when the procedure starts. `variable n := 7;` inside a loop does not reset `n` on each pass. A non-constant initializer (`variable t := tile_num(dude_obj);`) is an assignment at that line.
- A local may reuse the name of a script variable (it hides it). A script variable may not reuse a procedure name.
- File level initializers must be constants. `variable g := 2 + 2;` fails.
- Arrays: `variable a[3];` only inside a procedure, size a constant. See the array section.
- Variable stores that persist (LVAR, MVAR, GVAR, sfall globals, `export variable`) are in `references/script-model.md`.

Procedures:

| Topic | Rule |
|---|---|
| Parameters | `procedure F(variable a, variable b)`. Every parameter needs the word `variable`. `(a, b)` fails |
| Default values | `variable b := 5`. Constants only (number, string, float, a `#define` constant). Must come last. A call may omit them |
| Default values and forward declaration | Give the default on the forward declaration only. Both places gives an error. Only on the later definition makes calls fail with "Wrong number of arguments" |
| Return | `return value;` Every procedure returns something. A procedure with no `return` gives 0. There is no void type |
| Use as statement | `call F(1);` or `call F;` A bare `F(1);` fails. The result of `call` is dropped |
| Use in expression | `x := F(1);` `x := F;` `x := F();` No `call` |
| Recursion | Allowed. Locals and parameters are per call |
| Call before definition | Needs a forward declaration, else "Undefined procedure" |
| Call by name | `P := @F; call P(1); X := P();`. `@F` turns the name into a string and counts as a reference |

Built-in functions follow other rules than procedures:

- Zero argument functions take no parentheses: `dude_obj`, `script_overrides;`. `dude_obj()` fails. Your own procedures accept both.
- Some value-returning functions cannot stand alone as a statement: `obj_pid(x);` `random(1, 2);` `get_sfall_global_int("a");` fail with `expecting ';'`. Assign the result: `r := random(1, 2);`. Others (for example `critter_heal`, `item_caps_adjust`, `sfall_func1`) are accepted as statements. `scripts/check_ssl.py` tells you which.
- The compiler does not check argument types. It checks the argument count only.

The trap of procedures named only by a string: the optimizer keeps a procedure only if the engine calls it by its fixed name or something visible refers to it. Details in the compile section. `call "name";` and `call s;` with a string variable do not count. Use `@name`.

## Preprocessor

The sfall build has the `mcpp` preprocessor inside. It runs only with `-p`. Without `-p` the lines `#define` and `#include` are skipped without a message and the first use of the name fails with "Undefined symbol".

| Feature | Behaviour |
|---|---|
| `#include "x.h"` | Searched in the including file's folder, then in each `-I<dir>`. `/` and `\` both work. Nested includes are relative to the including file. `#include <x.h>` with `-I` works |
| `-I<dir>` | No space after `-I`. `-I dir` fails |
| `#define NAME value` | Replaces the name before the compiler sees it. Case sensitive. Not replaced inside strings and comments |
| `#define F(a, b) body` | Function macro. `F (x)` with a space is an object macro. A wrong argument count is an error |
| Multi-line | End each line with `\` |
| Conditions | `#if #elif #else #endif #ifdef #ifndef #undef` and `defined`, `#error`, `#pragma`, `#line`, `#x` (string), `a##b` (join), `__FILE__`, `__LINE__` |
| `-m<name>=<value>` | Predefines a macro. A later `#define` of it gives the warning "The macro is redefined". Guard with `#ifndef` |
| Comments | `//` and `/* */`. No nesting. `# text` is "Unknown #directive" under `-p` |

Macro traps:

- A macro is text. `#define SUM 1 + 2` then `SUM * 3` is `1 + 2 * 3`. Wrap bodies in brackets: `#define SUM (1 + 2)`.
- Wrap each argument use in brackets too: `#define DBL(x) ((x) * 2)`.
- Do not end a macro body with `;` if you also write one at the call. `SETA(5);` becomes `a := 5;;` and the empty statement fails. Leave the `;` out of the body.
- A macro with two statements used as the branch of `if ... then M(a) else ...` breaks the `else`. Make the body one block: `begin ... end`.
- Arguments split at commas outside round brackets only. `LEN([1,2])` and `LEN({1:2})` fail with "More than necessary 1 argument(s)". Write `LEN(([1,2]))`.
- A function macro name without brackets is not expanded.

Project macros. `define.h` and `command.h` belong to a mod or to the original mapper kit, not to sfall. The sfall headers are `sfall.h`, `define_lite.h`, `define_extra.h`, `command_lite.h`, `dik.h` and `lib.*.h`. When a guide or script uses `Reply`, `NOption`, `mstr`, `NAME`, `GVAR_`, `LVAR_`, `PID_`, `SCRIPT_`, `Node999` or similar:

1. Look the name up in `assets/macro-index.tsv`. `Reply`, `NOption`, `mstr` are in `command_lite.h` and need `#define NAME <script name constant>` before use.
2. If it is not there, it comes from that mod's own `scripts\headers`. Add that folder with `-I`, or write the plain call (`gsay_reply(NAME, id)`) instead.
3. Never invent a macro body. `NAME` is also the message list number, so a wrong guess breaks dialogue silently.

## Array and string syntax added by the compiler

Needs sfall or CE at run time. The sugar compiles to array functions. Lifetime (`fix_array`, `save_array`) and the function list are in `references/sfall-on-ce.md`.

```ssl
// sample: arrays
procedure start begin
   variable list, map, v, k, small[3];
   list := [10, 20, 30];
   map := {"hp": 5, 7: "seven"};
   small[0] := list[1];
   list[2] += 5;
   map.hp := map.hp + 1;
   map["name"] := "rat";
   foreach (v in list) begin
      display_msg("" + v);
   end
   foreach (k: v in map) begin
      display_msg(k + "=" + v);
   end
   foreach (variable idx: item in list while idx < 2) begin
      display_msg("" + item);
   end
end
```

| Form | Meaning |
|---|---|
| `[a, b, c]` | New temporary list. Empty `[]` is fine. A trailing comma fails |
| `{k: v, k2: v2}` | New temporary map. Keys may be expressions |
| `a[i]`, `a[i] := x`, `a[i] += x`, `a[i]++` | Element read and write |
| `m.name` | Same as `m["name"]`. The word is a string key, not a variable |
| `m.a.b`, `a[1][0]`, `m.list[2]` | Chains |
| `variable a[N];` | Procedure local, a temporary array of N elements. N must be a constant. Not allowed at file level |
| `foreach (v in arr)` | Loop over values. `foreach (variable v in arr)` declares `v` |
| `foreach (k: v in arr)` | Key (index for lists) and value. Both names must already exist, or write `foreach (variable k: v in arr)` which declares both. `foreach (k: variable v ...)` fails |
| `foreach (v in arr while cond)` | Stops early when `cond` is false |

`continue` inside `foreach` is safe. The loop keeps hidden variables, which is why a script with many `foreach` loops grows. A list or map from a literal is temporary. Use `fix_array` or `save_array` to keep it, see the sfall reference.

## Compiler messages

Real text from `compile.exe`. `file:line:col` comes first. For `expecting ';'` the position is the token after the problem.

| Message | Usual cause | Fix |
|---|---|---|
| `expecting ';'.` | Missing `;`. Or a stray `;` before the reported token (after `end`, double `;;`, macro ending in `;`). Or a value-returning built-in used as a statement. Or `x++` inside an expression. Or `a mod b` | Add or remove the `;`. Assign the result to a variable |
| `Mismatched parenthesis.` | `if (a = 1)`, `&&`, `\|\|`, a missing `)` | Use `==`, `and`, `or` |
| `Expression expected.` | `!a`, `+a`, `for (;;)`, an empty call, a trailing comma in a list, built-in with too few arguments | Fix the expression |
| `Expected 'then'.` | `if (c) stmt` | Add `then` |
| `Expected 'do'.` | `while (c) begin` | Add `do` |
| `Expected begin` | `switch a + 1 begin`, `switch Proc(1) begin` | `switch (expr) begin` |
| `Expected ':'` | `case 1, 2:` or `case 1 stmt` | One value per case |
| `Premature EOF encountered.` | A `begin` without `end` | Count the blocks |
| `Expecting top-level statement` | `end;` after a procedure, a statement at file level, `variable g := expr;`, a reserved word as a procedure name | Remove it |
| `Assignment operator expected.` | `Foo(1);` for a user procedure | `call Foo(1);` |
| `Undefined symbol X.` | Variable not declared, or a macro or header missing | Declare it, include the header |
| `Undefined symbol X in factor` | Unknown name inside an expression. Often a missing header constant or a procedure called above its definition | Same |
| `Unknown name identifier X.` | Unknown name at the start of a statement. Often a project macro (`Reply`) with no header | Same |
| `Undefined procedure X.` | `call X` above a definition with no forward declaration | Add `procedure X;` at the top |
| `Redefinition of X.` / `Redefinition of procedure X.` | Same name twice. Also a parameter named like another parameter | Rename |
| `X already defined.` | A script variable and a procedure share a name | Rename |
| `Wrong number of arguments to procedure X, must be from 1 to 1.` | Argument count. For defaults see the procedure table | Fix the call, or the default placement |
| `')' expected after args list` | Too many arguments to a built-in, or a missing comma | Check the argument list |
| `'variable' expected.` | `procedure F(a, b)` | `procedure F(variable a, variable b)` |
| `Optional arguments must not precede required arguments.` | Default value before a required parameter | Move it last |
| `Constant expected.` | A default value or a file level initializer that is not a constant | Use a constant |
| `Default argument values are not allowed for a forward-declared procedure: X` | Default on both declaration and definition | Keep the one on the declaration |
| `Division by zero!` | `/` or `%` with the constant 0 | Fix the constant |
| `Cannot use break or continue outside of loop` | `break` in a `switch` with no loop around | Use `if` and a flag |
| `switch statement with no cases` | `default` before the first `case` | Put `default` last |
| `Array variable declarations not allowed here.` | `variable a[3];` at file level | Declare it inside a procedure |
| `Initialization of array bounds with non-constant.` | `variable a[n];` | Constant size, or `create_array` |
| `Expected variable name symbol or 'begin' block.` | A reserved word as a variable name | Rename |
| `Error during code generation: No code for procedure X` | Forward declared and never defined. The `.int` may be left on disk anyway | Define it. Delete the `.int` |
| `Can't open include file "x.h"` | Wrong path, `-I` missing | Check the folder and `-I<dir>` |
| `Unknown #directive "text"` | A `#` comment under `-p` | Use `//` |
| More than necessary N argument(s) in macro call | Comma inside `[ ]` or `{ }` in a macro argument | Extra round brackets |
| Less than necessary N argument(s) in macro call | Too few macro arguments | Fix the call |
| `Unterminated string literal, skipped the line` | Quote not closed or a raw line break | Close it. Use `\n` |
| `Illegally formated character constant` | `'ab'` | Use a string |
| `The macro is redefined` (warning) | A `#define` for a name given with `-m` or defined twice | `#ifndef` guard |
| `Procedure X not referenced` (warning) | Nothing names the procedure. Shown only with `-O0` | See stripping |
| `Warning, no 'start' procedure` | No `start` | Add it, or ignore for a script that needs none |
| `Unrecognised escape character 'q'` (warning) | `"\q"` | Use `\\` for a backslash |

Exit code is 1 on errors. Read the exit code, not only the text, because a failed compile can leave an old or partial `.int`.

## Compile commands

```
compile.exe -q -l -p -I<headers> file.ssl -o file.int
```

Run it in the folder of the `.ssl` and give the bare file name. A path with a folder (`sub/file.ssl`) fails with `Couldn't find file file.ssl`. For the tools, versions and paths see `references/setup-and-tools.md`, and prefer `scripts/check_ssl.py`.

| Flag | Meaning |
|---|---|
| `-q` | Do not wait for a key on error |
| `-l` | No logo |
| `-p` | Run the preprocessor. Needed for `#define` and `#include` |
| `-P` | Preprocess only. Writes `name.preprocessed.ssl` beside the source. Good for seeing macro results |
| `-I<dir>` | Add an include folder. No space |
| `-o <path>` | Output path, after the source name |
| `-m<name>[=<v>]` | Predefine a macro |
| `-s` | Short-circuit for plain `and` and `or`. Do not assume it |
| `-n` | No warnings. Do not use it |
| `-b` | Old mode. `switch`, `for`, `foreach`, `break`, `continue`, `andAlso`, `div` stop being keywords |
| `-O0` `-O1` `-O2` `-O3` | Optimization. No flag is `-O1`. `-O` alone is `-O2`. `-O3` is experimental |

What each level removes (tested on procedures, read in `sslc` source for the rest):

| Level | Removes |
|---|---|
| `-O0` | Nothing. Warns for unreferenced procedures |
| `-O1` (default) | Procedures nothing reaches, and unreferenced variables. It also removes what only an already removed procedure used |
| `-O2` | Plus constant folding, constant propagation, dead code after `return` or a constant `if`, dead stores, merged variables |

A procedure survives `-O1` when its name is an engine event name (`start`, `use_p_proc`, `talk_p_proc`, and the rest of the CE list), when it is declared `export procedure X;`, when it is a timed call target (`call X in 5;`), or when a surviving procedure names it as an identifier (`call X;`, `X(1)`, `@X`, `register_hook_proc(1, X)`). It is removed when it is named only by a string, or when only a removed procedure names it. `critical` does not protect a procedure, although the sfall docs say it does. Exported variables are kept.

Constant folding changes nothing visible. Do not use `-O3`. `-O0` is for rebuilding a decompiled script (see `references/review-checklist.md`).

## Traps for a Pascal or C mind

| You write | What happens | Write instead |
|---|---|---|
| `a == b` for assignment, or `a = b` in a condition | `:=` or `=` assign only as a statement. `if (a = 1)` is an error | `if (a == 1)` |
| `end;` after an `if` or `while` block | Error `expecting ';'` at the next token | `end` with no `;` |
| `if (c) then a := 1 else a := 2;` | Error. The plain statement needs its `;` | `... a := 1; else a := 2;` |
| `while (c) begin` | Missing `do` | `while (c) do begin` |
| `if (c) a := 1;` | Missing `then` | `if (c) then a := 1;` |
| `Foo(1);` for your procedure | Error | `call Foo(1);` |
| `obj_pid(x);` alone | Error `expecting ';'` | `r := obj_pid(x);` |
| `dude_obj()` | Error | `dude_obj` |
| `a && b`, `a \|\| b`, `!a`, `a <> b` | Not SSL | `and`, `or`, `not`, `!=` |
| `a or b and c` read as C | It is `(a or b) and c` | Brackets |
| `x < y < z`, `a == b == c` | Syntax error | Two comparisons joined by `and` |
| `a mod b` | Not an operator | `a % b` |
| `5 / 2` expecting 2.5 | `2`. Integer division | `5 / 2.0` |
| `floor -1.5` expecting -2 | `-1` | Round yourself |
| `"n=" + 2.5` | `n=2.50000` | `sprintf` |
| `case 1, 2:` | Error | Two cases. There is no fall through either |
| `break` in `switch` | Error, or it leaves the surrounding loop | `if` and a flag |
| `switch F(x) begin` for your procedure | `Expected begin` | `switch (F(x)) begin` |
| `variable` inside a block, expecting block scope | Visible in the whole procedure. Constant initializer set once | Assign explicitly where needed |
| `variable g := F();` at file level | Error | Assign in `start` |
| Calling a procedure above its definition | `Undefined procedure` | Forward declaration |
| Default value on declaration and definition | Error | Declaration only |
| `call "name"` and keeping the procedure | Stripped by default | `@name`, or name it in code |
| `if (obj and obj_pid(obj) == 5)` | `obj_pid(0)` still runs | `andAlso` |
| `r := a and b` as a clean boolean under `-s` | Gives the value of `b` | `andAlso` in guards only, `(a != 0) and (b != 0)` if you need 0 or 1 |
| Octal `010`, `1e3`, `0b11`, `1_000` | Ten, error, error, error | Decimal or `0x` |
| `# comment` with `-p` | Error | `//` |
| `-s` assumed | Plain `and` and `or` then do not short-circuit | Decide per project |
| A guide's `Reply(...)`, `GVAR_X` | Project macro, not in sfall | See project macros above |
| `compile.exe sub/x.ssl` | `Couldn't find file x.ssl` | Run in the folder |
| A failed compile | May leave a `.int` on disk | Check the exit code, delete the `.int` |
| `\v` in a string | Tab | Do not use it |
| Reading `null` | Not a name | `0` |
