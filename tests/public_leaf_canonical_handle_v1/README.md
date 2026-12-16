# Paired canonical public leaf contract

This route builds and executes the complete original 2440 source and its
canonical-handle correction. Both images receive the same successful return
contract, and every real native response is retained. Public qualification
remains **HOLD**.

## Actual population and cold builds

Each side receives two fresh builds of all 44 units with the existing native
compiler and image16 linker. The four builds retain 176 objects and 180 actual
compiler/link calls. Images within a side must reproduce byte-for-byte,
including all objects, unit records, stack results and limits. Across sides,
the leaf unit is the only changed source/object unit; the other 43 must match.

One admitted cold-a/heptatorch is executed per side. The identical cold-b image
is fully read and admitted. Each of the two actual runtime children executes
160 primary scenarios and 16 fixed admission guards, for 320 and 32 total.

The 20 recipes combine F32/F64/F16/BF16 with scalar, contiguous 2x3,
noncontiguous 2x3 with an offset, rank 5 and rank 64 geometries. All are nonempty.
Eight scenarios cover literal tokens, same-frame reference(1), repeated
reference(1), subsequent reference(2), nonfirst ordinals, an already enabled
leaf, fresh-frame rollback and preexisting-leaf rollback. Rollback scenarios
perform a successful recovery in the same child.

The candidate must pass all 160 common success contracts. The old source must
produce its 100 affected counterexamples and pass the 60 unaffected scenarios.
The expected canonical return is never replaced by the old reference marker.

The 16 separate guards cover unsupported versions, invalid actions, all four
reserved words, missing/unbound handles, Bool/Int64 refusal and four actual
nonleaf views. Released handles are also tested after each cleanup. These
repeated stale-handle frames remain in the full frame/rollback census; they are
not added to the fixed 16 guard denominator.

## Complete physical and raw evidence

The complete existing strict-leaf physical reader preserves the original
84-word descriptor, Storage, Version, geometry, ownership and refcount checks
through its existing explicit source inverse. Every observation compares the
whole public query payload and logical bytes to the actual owned Tensor.
Physical input bytes, shape, strides, offset, width and initial Version are
independently checked.

A literal enable may change exactly the original requires-grad word in the
whole Owner. A repeated enable changes no Owner bytes. Successful query/read
can replace the clone pointer while preserving every Owner byte and live
extent. Failed frames retain the whole Owner and pointer and publish no partial
results.

The unchanged Owner transport writes complete framed requests/responses.
The unchanged lossless CAS retains every Owner manifest and compressed block.
The real child executable, complete /proc/exe bytes and inode, maps, limits,
exit and EOF evidence are retained. No response value or opcode is projected.

## Entry points

Use CPython3.12 with -I -S -B and assertions. Run check.py with
--output /absolute/paired-root/source-preflight.json. It checks all complete
source pins, compiles Python for syntax, executes the builder/archive/workflow
whole forward and positional/global inverses, checks whole function
derivations, and reconstructs the full candidate from sealed 2440. Complete
input snapshots are retained. Native and pure stages rerun this checker.

For each side, use the published canonical source builder:

```sh
python3.12 -I -S -B tools/current_runtime/public_leaf_canonical_handle_v1/build.py \
  --profile 2440 --side candidate \
  --parent reports/f32_factory_explicit_modes_v1/original2440.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker-image16 \
  --output /absolute/paired-root/candidate-build
```

Repeat with --side parent and a separate parent-build directory. The builder
writes complete composed/parent.hepta and composed/aggregate.hepta,
composed/source-admission.json and producer copies, source/manifest.json and
all units, both cold-a/cold-b trees, complete process/input snapshots and
candidate.json. The generic builder also accepts the sealed 2469/2483 profiles;
this paired reader explicitly admits 2440.

Then run the actual native producer and pure reader:

```sh
python3.12 -I -S -B tests/public_leaf_canonical_handle_v1/native.py \
  --parent-build /absolute/paired-root/parent-build \
  --candidate-build /absolute/paired-root/candidate-build \
  --preflight /absolute/paired-root/source-preflight.json \
  --output /absolute/paired-root/native

python3.12 -I -S -B tests/public_leaf_canonical_handle_v1/replay.py \
  --native /absolute/paired-root/native \
  --parent-build /absolute/paired-root/parent-build \
  --candidate-build /absolute/paired-root/candidate-build \
  --preflight /absolute/paired-root/source-preflight.json \
  --output /absolute/paired-root/complete-paired-final.json
```

The pure admission.admit(parent_build, candidate_build) interface reexecutes
source construction and the complete original partition/module/stack readers.
It reads all four ELF files, all 176 objects, every compiler/link
input/output/receipt, input snapshots and stable inode facts. The pure replay
regenerates each exact request, parses every raw response and replays each
complete Owner witness through the physical predicates. It consumes every CAS
member and both complete transport streams through EOF.

The final schema is
heptatorch.public-leaf-canonical-handle.paired-final.v1;
the required status is
PASS_COMPLETE_ACTUAL_PAIRED_LEAF_CONTRACT_AND_PURE_REPLAY.
The qualification scope is complete_fixed2440_leaf_return_contract_only.

## Workflow and qualification boundary

.github/workflows/hia-public-leaf-canonical-handle.yml keeps the original fixed
Hepta checkout and complete compiler/linker bootstrap. Its 360-minute job runs
source admission, both cold pairs, both actual children and the independent
pure reader. The final workflow gate requires all 320 primary observations,
32 fixed guards and the exact parent/candidate outcomes above. The archive
runs after success or failure, retains the entire tree and rereads every
archived member.

The existing typed3104 setup equality is unchanged. Its historical saved
failure and diagnostic are separate evidence published by the parent review.
This route does not reread that historical artifact or reclassify the failed
run. It also does not execute the full 3104 graphs, fresh Torch, other families
or public compatibility qualification. A future 2483 receiver must retain its
own complete ancestry, source, cold and numerical admission.

These files were authored with complete source reads and JavaScript
byte/hash/inverse checks. Python, the compiler, the native runtime and Torch
were not executed during authoring. The success fields above are requirements
for the new CI route and are not observations already obtained.
