# Checked word helpers in the integrated activation runtime

This package applies the five existing native HIA checked word helpers to the
exact integrated activation **1027** source. It preserves every other complete
function, their definition order, all numerical bodies, graph ownership,
descriptor allocation, view synchronization and transaction handling.

| Identity | SHA-256 |
| --- | --- |
| Integrated activation1027 parent | `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4` |
| Five-helper candidate1027 | `65f8b2f975581e1b20cf33541051829b0303a2c724c72c337b58e7bfc426bf89` |
| Cold-built candidate ELF | `0bf0eb7c9586556edfea48f5109adf326eb715b1f907c7dc433419afc7138fb7` |

The replaced functions are `getr`, `getw`, `putw`, `so_uget` and `so_uput`.
Their complete signatures and the ordered checked byte accesses are unchanged.
The HIA replacements come from the immutable
[`owner_word_io/words.hepta`](../owner_word_io/words.hepta); there is no second
copy of those function bodies in this package. The older exact933 projector and
its tests remain unchanged.

`project.py` requires the entire sealed1027 parent, verifies each old helper
body, replaces only the five definitions, and reverses the entire candidate to
the original parent bytes. Its command additionally verifies the full original
activation integration derivation back to the fixed858 source. The remaining
**1022 complete definitions** are byte-identical.

## Actual native result

The [2026-12-10 qualification](evidence/native-20261210/qualification.json)
passed with **1027 functions and 21 native objects**. It completed the original
full source derivation, a fresh baseline build and two independent candidate
cold builds, every one of the 22,838 native helper cases, and 864 complete protocol frames per
image. All requests, responses and complete Owner checkpoints at descriptor
high-water marks 2, 256, 1024 and 4096 matched byte for byte. Three real allocation
refusal/recovery scenarios ran on each image; each preserved the complete Owner
on refusal and succeeded when the same request was retried after restoring the
memory limit. Both native runtime processes exited 0.

The [complete evidence archive](evidence/native-20261210/native-evidence.tar.xz)
retains all 319 generated files and 98,610,877 original bytes, including the three
builds, source projections, objects, ELFs, executable helper probes, generated
qualifiers, complete transports, Owner snapshots, process logs and reports.
The [archive manifest](evidence/native-20261210/archive-manifest.json) records a
complete entry-by-entry byte readback, not a check of selected summaries. Its
archive SHA-256 is
`772503558af16021802aeb0ec710b9325cbcfb761c68552894c269b504a81fb1`.

## Reproduce the native gate

Use the fixed compiler and native linker accepted by the current runtime
builder. Supply the exact integrated1027 source and its original fixed858
source. The output directory must be new:

```sh
python3 -I -S -B tools/current_runtime/owner_word_io_integration/qualify.py \
  --parent-source /absolute/path/to/integrated1027.hepta \
  --fixed858-source /absolute/path/to/fixed858.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker \
  --output /absolute/path/to/fresh-native-evidence
```

The gate builds the baseline and independently cold-builds the candidate twice.
It uses the original physical build reader, compares every candidate source,
object and ELF file, then executes the complete existing **22,838-case helper
differential** and bounded full-runtime protocol, Owner and allocation-refusal
differential. PyTorch is not required for this native structural and behavioral
comparison.

Both original differential scripts are fixed by their full SHA-256. The gate
derives executable copies with one declared edit: the `HERE` package-directory
constant points to this exact1027 source admission. Every case, request,
numerical predicate, complete byte comparison and resource test is preserved.
The complete before/after source inverse and generated-script identities are
written to `qualifier-derivation.json`. The native helper probe uses the fixed
compiler and the system linker only for small callable test libraries; the full
runtime continues to use the native HIA linker.

## Scope

A passing report establishes the exact source projection, independent cold
build reproduction, actual helper boundary behavior, bounded complete protocol
and Owner equality, and the real allocation-refusal/recovery controls exercised
by these scripts. It does not execute the full9672 observer, transfer any prior
activation matrix, or qualify a different1036 successor. It does not change the
canonical runtime or close a whole PyTorch declaration or system contract.

This optimization removes loop overhead in word access. It does not introduce
descriptor recycling or remove the cumulative ordinary-operation descriptor
high-water limit. Reported runtime timings remain observations on a shared
host; this package makes no whole-application speedup claim.
