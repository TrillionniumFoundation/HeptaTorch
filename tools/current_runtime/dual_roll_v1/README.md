# Dual AD plus roll: pre-correction composition

This directory records an exact source composition and its scoped native tests.
It does **not** qualify the image against PyTorch. The original 2154 parent has
an actual repeat boundary mismatch involving an empty result and a repeat factor
outside Torch's inline SymInt range. Public metadata for flattened roll results
also requires the independent actual Torch observations. Both corrections must
be admitted separately and tested on a newly built image.

## Complete source relationship

| Input or result | Functions | Complete source SHA-256 |
| --- | ---: | --- |
| Common layout ancestor | 2102 | `ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae` |
| Dual AD parent | 2154 | `96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9` |
| Original roll donor | 2122 | `fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516` |
| Combined pre-correction source | 2174 | `4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac` |

`compose.py` reconstructs the original donor through its pinned composer, checks
the complete 2102 ancestry from both branches, and admits the disjoint additions.
The outer dispatcher is the complete roll dispatcher. Its fallback is the entire
2154 dispatcher with only its declaration renamed. The other 2153 parent bodies
and all nineteen roll bodies remain byte-identical. The proof restores the whole
2154 parent and the whole 2122 donor, including their complete append regions.
Every combined function is checked for SSA, branch arity and the original ABI.

`build.py` requires the completed full original donor gate before compiling. It
does not transfer that donor's qualification to the combination. All application
units are compiled from source. The independent image16 linker pin is
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`;
the unchanged compiler pin is
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.
The application retains the original 8 MiB stack and the original object,
module, relocation and protocol predicates. The explicit executable limit is
16 MiB. The resulting pre-correction image has 39 units, 8,294,400 bytes and SHA
`f2e5a0dc48f12be9f41aa613e4701060fa4726445d10f38b3c1d865ed1298bc6`.

## Reproduce the source and cold build

Run from the repository containing the pinned original producer files. The
input files must have the complete hashes above; an unrelated newer checkout
is not an admitted substitute.

```bash
python3 -I -S -B tools/current_runtime/dual_roll_v1/build.py \
  --parent build/dual-autograd2154-v1/native/runtime.hepta \
  --common build/unfold227-native2102-v1/composed/aggregate.hepta \
  --donor build/roll228-native-v1/composed/aggregate.hepta \
  --donor-validation build/roll228-native-tests-v2/report.json \
  --compiler build/fresh-pinned-toolchain/hepta-stack-budget/native/stack-module-compiler \
  --linker build/linker-image16-cold2-v1/generator-session-linker-image16 \
  --output build/dual-roll2174-v1
```

The output directory must be new. `composed/source-admission.json` records all
whole-source inverse checks. `native/build.json` binds every actual compiler and
linker process and complete input. `candidate.json` records the outer process
captures and independent source/tool custody. No application has executed merely
because this command succeeds.

## Tests on this exact image

| Gate | Actual completed pre-correction scope |
| --- | --- |
| Roll | 4,602 analytic recipes: 3,060 successes, 894 argument refusals and 648 separate native profile refusals |
| Roll protocol and resources | 150 protocol/handle refusals, 12 late rollbacks, 32 AD refusals, 3 separate profile refusals, 1 dimension boundary success, 6 actual allocation failures with same-child recovery |
| Roll raw-capture audit | 151 children, 34,031 complete frames, 32,647 Owner observations, 4,805 rollbacks; all 21,514 Owner gzip files decompressed and checked |
| Mixed AD | Original mixed12: 404 frames, 1,336 Owner observations, 338 complete audits and 12 mixed transaction rollbacks |
| Shared-leaf AD | Original shared8: 356 frames, 1,012 Owner observations, 196 audits, 36 rollbacks and 48 successful backwards |
| Expand | 138 fixed cases plus the original protocol, late-error and 24 AD controls |
| Repeat | 210 protocol refusals, 12 exact cap successes, 12 cap refusals, 26 AD refusals and 6 actual OOM/recovery children |
| Expand/repeat integration | 36 owned-copy cases, 325 frames and 180 Owner observations |
| Unfold | 1,800 analytic recipes, 1,242 successes, 558 argument refusals and its unchanged separate controls |

The AD wrappers in `tests/dual_roll_v1/ad_regressions.py` change only the original
top-level binding import. They prove a complete source inverse of the original
mixed/shared producers and retain every numerical, lifetime, population and Owner
predicate. `binding.py` adapts the original complete artifact reader to exactly
39 units and the independent linker pin, proves its full source inverse, reads
all 123 artifacts and all external inputs, and reruns the source composition
proof. Historical A-side Torch records remain historical; B-side exact models
remain models.

The original roll runner and capture audit accept this complete successor:

```bash
python3 -I -S -B tests/rankn_roll_v1/native.py \
  --runtime build/dual-roll2174-v1/native/heptatorch \
  --build-report build/dual-roll2174-v1/native/build.json \
  --output build/dual-roll2174-roll-analytic-v1
python3 -I -S -B tools/current_runtime/rankn_roll_v1/reports/check_captures.py \
  --native build/dual-roll2174-roll-analytic-v1 \
  --binary build/dual-roll2174-v1/native/heptatorch \
  --build-report build/dual-roll2174-v1/native/build.json \
  --output build/dual-roll2174-roll-captures-v1
python3 -I -S -B tests/dual_roll_v1/ad_regressions.py --suite mixed \
  --build build/dual-roll2174-v1/native --output build/dual-roll2174-mixed12-v1
python3 -I -S -B tests/dual_roll_v1/ad_regressions.py --suite shared \
  --build build/dual-roll2174-v1/native --output build/dual-roll2174-shared8-r2
```

The first shared8 attempt was interrupted by the execution environment and has
no completed report. Only the separate `shared8-r2` result counts. Original
reports and raw captures are retained. The cold-pair helper is available for two
fresh complete builds; the pre-correction image has not yet been admitted by
that optional two-build comparison. No actual Torch differential, full original
44-child AD regression, complete repeat 2004 population, or complete PyTorch
rewrite is asserted for this image.
