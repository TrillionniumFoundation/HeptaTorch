# Triangle and captured typed-owned training in one native image

This successor joins the exact 2,299-function captured training source and the
frozen native `tril` / `triu` implementation. The combined HIA application has
**2,305 functions**. It retains captured optimizer exception behavior, weight
decay, strict typed-alpha checks, and the earlier owned-training paths in the
same application as opcode 60010.

The triangle protocol and implementation stay in
[`rankn_triangle_v1`](../rankn_triangle_v1/README.md). This package does not add
new triangle semantics: six supported dtypes, rank 2 through 64, complete signed
64-bit diagonal values, nonnegative strided inputs, independent contiguous
outputs, canonical Bool truth values, and explicit autograd rejection remain
unchanged. Triangle autograd is still an open feature.

## Complete source admission

`compose.py` requires both exact complete sources:

| Input | Functions | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Captured training parent | 2,299 | 7,169,806 | `ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3` |
| Original triangle parent | 2,269 | 7,087,677 | `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839` |
| Joined source | 2,305 | 7,184,627 | `9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572` |

The complete frozen triangle composer and kernel file are admitted by their
SHA-256 identities. The original 2,275-function triangle source is regenerated
and checked against its complete fixed identity. Every one of the triangle
kernel's **202 transitive HIA dependencies** is resolved in both parents and
compared byte for byte. This closure contains no external function dependency.

The integration changes only the outer `command` router. Its complete captured
parent body remains under the triangle fallback alias. All 2,298 other captured
parent functions retain their original bytes. Removing the exact new suffix and
restoring that router recovers every byte of the original 2,299-function source.
The composer also checks complete source extent, function uniqueness, direct call
resolution, block arity, SSA uniqueness, and absence of a parent router assignment
for opcode 60010.

```sh
python3 -I -S -B tools/current_runtime/triangle_captured_training_v1/compose.py \
  --parent /absolute/captured2299/aggregate.hepta \
  --triangle-parent /absolute/owned2269/aggregate.hepta \
  --output /absolute/fresh/joined-source
```

## Paired native construction

The build entry point derives the complete frozen triangle paired coordinator
through fifteen named single-anchor edits in `build-edits.json`. Reversing those
edits recovers the complete original coordinator. All process, input and product
helpers, plus the entire paired compile/link and final recheck sequence, are
independently checked to remain byte-identical.

Both inherited source registries run on the final joined source: registered
opcodes 225 through 229, with 225, 226, 227 and 229 required, and captured optimizer
opcode 72 / kind 3 / mode 1. These partial registries do not register opcode 60010;
the frozen triangle source admission covers that addition separately. The
registry checkers and registry files are admitted by exact whole-file hashes.

```sh
python3 -I -S -B tools/current_runtime/triangle_captured_training_v1/build.py \
  --parent /absolute/captured2299/aggregate.hepta \
  --triangle-parent /absolute/owned2269/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --output /absolute/fresh/joined-build
```

Omitting both parent options invokes the existing captured2299 coordinator,
checks its exact source and executable identities, and uses its complete
`combined` stage as the original triangle parent. That route additionally needs
`--linker` for the fixed input32 linker. The optional `--unified-source`,
`--source2019`, `--source2077`, `--original1572`, and `--ca-bundle` arguments
are forwarded to that existing coordinator. Reconstruction options are rejected
in provided-parent mode rather than ignored.

Each final application is built from fresh objects with the fixed compiler and
image16 linker. The two complete inventories of sources, objects, tools, link
requests, stderr files and executable bytes must match. Every bound input and
child report is rechecked afterwards. The final `build.json` files retain the
original portable native builder schema for independent runtime gates.

## Qualification boundary

The build status is `PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY`. Source
inverses, dependency preservation and reproducible construction do not transfer
runtime acceptance from either old executable. The joined image needs its own
unmodified 4,944-case triangle differential and Owner/rollback replay, together
with the inherited training and captured-exception gates.

Keep those numerical reports separate from the construction report. A supplied
parent build does not establish execution of the default reconstruction route.
This package neither promotes the repository default runtime nor declares
whole-PyTorch compatibility. The inherited process-group timeout cleanup scope
remains recorded in every build report.
