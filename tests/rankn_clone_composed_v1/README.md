# Clone and chained-layout qualification on one native image

These gates execute the original clone tests and explicit 60020/60021
cross-entry controls on the complete 2,506-function native image. The source
composer is in `tools/current_runtime/rankn_clone_composed_v1/`. Every source
and native admission reconstructs the original clone derivation, the logical
parent and the migrated layout parent before accepting the actual executable.

Both complete gates passed on their first native execution. The original
clone gate records 7,055 frames, 9,265 Owner observations and 3,617 independently
replayed actual states across 52 clean native sessions. Including the
cross-entry gate, the totals are 7,469 frames, 9,787 Owner observations and
3,813 replayed states across 66 clean sessions. `qualification.json` binds
the source, fresh build, original reference evidence and both exact reports.

`inputs-lock.json` fixes all 27 source dependencies of the published clone
gate. `admission.py` loads its entire unchanged runner and substitutes only
the source/native admission dependency. No original numerical, Owner,
lifetime, reference-reader, replay or resource-test function is changed.
The new admission still invokes the original complete cold-build verifier,
checks every actual runtime byte against the reconstructed source, and binds
the compiler, image16 linker, all 45 fresh objects and the final executable.

## Complete original clone gate

`run.py` executes the full 260-case population, all 1,040 main backward calls,
12 source-mutation cases, four lifetime controls, 32 protocol/admission
refusals and two real OOM failures with identical-request recovery. Nothing
is filtered from the original gate. Its raw transport, complete Owner CAS,
state receipts and original report remain under the output's `native/`
directory. The outer report also binds every new admission input before and
after the complete run.

The original actual Torch observations are read with the unchanged strict
reader. They cover both output formats, all ranks 5 through 64, finite seed
bit patterns, exceptional forward values, repeated backward and gradient
clears. A separate actual reference covers source-value mutation after
forward. The native test does not compute expected values or gradients.

## Cross-entry tests

`cross.py` fixes 22 scenarios:

- Twelve accepted cases use ranks 5 and 64, view depths 1, 2 and 8, and both
  clone formats. The original constructor changes only its wire opcode from
  60016 to 60021. Every geometry word and value bit remains unchanged. The
  complete original `execute` function performs forward, four backward calls,
  gradient get/clear, ownership and cleanup comparisons against the actual
  Torch observations. These 48 backward comparisons use the original exact
  numerical and Owner predicates.
- Six refusal cases use transpose, zero-stride and positively overlapping
  intermediate views at ranks 5 and 64. The 60021 entry creates and queries
  the actual two-view graph. Clone refuses its noncontiguous intermediate
  parent, and 60016 still refuses the expanded construction. A successful
  new-view prefix followed by the rejected clone rolls back the whole frame.
- Four reverse-direction cases create actual rank-5/rank-64 clones in both
  formats, compare their full states with actual Torch, and reject the copy
  as a 60021 view base. A fresh clone prefix followed by this refusal also
  rolls back the entire frame. Every copied value, identity and Version is
  checked again afterward.

The cross-entry run passes 12 accepted cases and 26 refusal frames, with
414 frames, 522 Owner observations and 196 independently replayed actual
states. Its 14 native processes exit cleanly; all graph owners are reclaimed.
All recorded raw Owner bytes are reread with the unchanged replay code.

The source validator remains the original `stridedchain2409_view_valid`, and
the clone VJP remains `stridedchain2409_contribution`. This test demonstrates
the overlap of the existing contracts. It does not expand clone to arbitrary
layout chains, copy-to-copy graphs, copies as view bases, other gradient
dtypes or higher-order derivatives.

## Commands

Use fresh output directories and the four complete aggregates whose hashes
are fixed by the source composer. `SOURCE_2506` is
`e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14`.

```sh
python3 -I -S -B tests/rankn_clone_composed_v1/run.py \
  --binary BUILD/native/heptatorch \
  --build-report BUILD/native/build.json \
  --parent-source COMPLETE_2484_AGGREGATE \
  --original-parent COMPLETE_2455_AGGREGATE \
  --logical-parent COMPLETE_2462_AGGREGATE \
  --layout-original-parent COMPLETE_2414_AGGREGATE \
  --reference ACTUAL_CLONE_REFERENCE \
  --mutation-reference ACTUAL_MUTATION_REFERENCE \
  --expected-source-sha256 SOURCE_2506 \
  --output FRESH_COMPLETE_GATE

python3 -I -S -B tests/rankn_clone_composed_v1/cross.py \
  --binary BUILD/native/heptatorch \
  --build-report BUILD/native/build.json \
  --parent-source COMPLETE_2484_AGGREGATE \
  --original-parent COMPLETE_2455_AGGREGATE \
  --logical-parent COMPLETE_2462_AGGREGATE \
  --layout-original-parent COMPLETE_2414_AGGREGATE \
  --reference ACTUAL_CLONE_REFERENCE \
  --expected-source-sha256 SOURCE_2506 \
  --output FRESH_CROSS_GATE
```

The bound initial native SHA256 is
`cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1`.
The original Current35 read-only closure predicate passes on this source,
with 16 functions in the public closure and 97 in the private closure.
This isolated qualification does not change the default runtime or CLI and
does not claim a complete PyTorch rewrite.
