# Common F32 sign/frac AD and F64 rounding/abs traversal

This composition combines the frozen F32 sign/frac derivatives and the frozen
F64 rounding and abs traversal functions over the exact fixed858 parent.
It changes six existing functions and appends the two existing derivative
helpers. The frozen native parser reports 860 functions; the F64 projections
replace the same traversal function and do not add helper functions.

The exact source is
`4ef92cf67f9046ec700f8b486c680aa864311f36b12ba3f0156128f2cfa74ece`.
The complete parent is
`6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd`.
All 852 unrelated parent function bodies remain byte for byte unchanged,
including the earlier corrections at scalar_binary and incoming_merge_edge.
The existing function order is preserved, followed by the original sign
helper and then the original frac helper.

The composer checks every input component against its SHA256, invokes the
original component projectors without modifying them, and uses the frozen
native builder parser for function counts and bodies. It derives the
standalone sign/frac, F64 rounding, and F64 abs sources and also the combined
intermediate sources. Nine whole-source inverses recover their respective
parents exactly. Three separate function-delta replays confirm that the
sign/frac and F64 changes commute. Both helper bodies and both F64 traversal
bodies must equal the original checked-in native component bytes.

The projection report is source evidence only. It does not claim that the
combined image has passed native/Torch numerical or ownership qualification.
Native compilation and later whole-image qualification remain separate gates.

## Reproduce the complete source and two cold builds

Use the fixed858 preparation output and pinned compiler/linker. Every output
directory must be new. Replace the placeholder paths with absolute paths.

```sh
python3.12 -I -S -B tools/current_runtime/unified_autograd/sign_frac_f64.py \
  --parent-source /path/to/prepared/candidate/aggregate.hepta \
  --output /path/to/common-build1

python3.12 -I -S -B tools/current_runtime/build.py \
  --manifest /path/to/common-build1/source/manifest.json \
  --source-root /path/to/common-build1/source \
  --compiler /path/to/prepared/inputs/stack-module-compiler \
  --linker /path/to/prepared/inputs/generator-session-linker \
  --output /path/to/common-build1/native

python3.12 -I -S -B tools/current_runtime/unified_autograd/sign_frac_f64.py \
  --parent-source /path/to/prepared/candidate/aggregate.hepta \
  --output /path/to/common-build2 \
  --expected-build /path/to/common-build1/native/build.json

python3.12 -I -S -B tools/current_runtime/build.py \
  --manifest /path/to/common-build2/source/manifest.json \
  --source-root /path/to/common-build2/source \
  --compiler /path/to/prepared/inputs/stack-module-compiler \
  --linker /path/to/prepared/inputs/generator-session-linker \
  --output /path/to/common-build2/native
```

The second manifest requires every partition, object, and final ELF identity
from the first actual cold build. No previously compiled object is reused.

## Programmatic interface

`compose(parent6df_bytes)` returns the six complete sources, keyed by
fixed858, sign_frac, f64_rounding, f64_abs, sign_frac_f64_rounding, and combined.
`transform(parent6df_bytes)` returns the combined source.
`source_report(parent6df_bytes, candidate_bytes)` and `verify(...)`
perform the full pinned derivation and exact-candidate check.

The CLI saves every intermediate under `stages/` so later qualification can
bind the actual stage parent it needs. Original projectors, numerical
observers, and CI scripts remain unchanged.
