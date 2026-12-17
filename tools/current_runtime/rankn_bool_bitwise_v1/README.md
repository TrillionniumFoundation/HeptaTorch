# Bool and mixed Bool/I64 bitwise operations

This isolated native extension adds Bool/Bool, Bool/I64 and I64/Bool inputs to
the existing opcode158 actions1/2/3 (`bitwise_and`, `bitwise_or`, `bitwise_xor`).
The original I64/I64 function remains complete under a private alias, and the
new entry delegates to it unchanged. Unsupported dtype pairs also retain that
original refusal path. No other old HIA function changes.

The initial parent is the complete common2699 source
`0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503`.
Composition adds five functions and proves a complete byte inverse of the
parent. Three new native bodies are complete specializations of the existing
min/max promotion, allocation and strided iteration functions, with explicit
whole-body inverses. The new scalar function normalizes Bool truth values and
uses the original 64-bit and/or/xor kernel. Mixed pairs use the existing complete
Bool-to-I64 copy, release, promotion and default-layout paths.

The target domain is CPU ranks0–64, nonnegative strides and offsets admitted by
the current tensor ABI, broadcasting, retained no-gradient views, same-input
calls, empty outputs and fresh independent Storage/Version objects. Bool output
is canonical; a mixed pair produces I64. Floating inputs, other integer widths,
Python scalars, out/in-place variants, accelerators and complete PyTorch schema
qualification remain outside this extension.

```sh
python -I -S -B tools/current_runtime/rankn_bool_bitwise_v1/build.py \
  --parent /absolute/common2699-build/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/stack-linker-session \
  --output /absolute/fresh-bool-bitwise-build
```

The fixed official Torch discovery and original native counterexample are
separate programs in `tests/rankn_bool_bitwise_v1`. Initial discovery observed
all65,536 raw Bool byte pairs for all three operators and six mixed signed-I64
calls; the old2699 image actually refused the nine new-domain commands with
status7 and complete Owner rollback. These observations do not qualify the new
image. Cold build and full numerical/Owner/resource replay results must be
recorded separately before claiming runtime support.
