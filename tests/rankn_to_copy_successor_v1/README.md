# Original typed-copy gate on the logical-reduction successor

This adapter runs the complete frozen
[`rankn_to_copy_v1`](../rankn_to_copy_v1) gate on the exact logical2462 image,
optionally followed by the explicit F64 `compatible-preserve` profile. It keeps
all1,738 actual-Torch inputs, all36 ordered dtype pairs, both memory formats,
exact output bits, complete Owner observations, lifetime checks, refusal order,
rollback controls and real allocation failures.

The adapter changes exactly one module-level assignment in the original runner:
its `binder` import. Every function definition, including the complete `main`,
is byte-identical. An exact reverse replacement recovers the entire original
runner. The original native predicates, controls, fixtures, reference reader and
producer snapshot loop are imported unchanged. All43 inherited source files
used by the new admission are pinned by complete size and SHA-256.

## Complete source and native binding

The new binder first invokes the original whole native-build reader. It checks
the actual ELF, complete source, every compilation unit and object, pinned
compiler/linker snapshots, process streams and complete linker request. It then
proves these exact source relationships:

| Stage | Complete source SHA-256 |
| --- | --- |
| Parent before typed copy,2444 functions | `5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09` |
| Typed-copy2455 | `b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e` |
| Logical2462 | `c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69` |
| Optional final F64 profile,2464 functions | `7d4433ae99ce29996cd54647c8e1f3217d1ff97d8befaee38ada4e2b0c90ebe5` |

The frozen copy composer freshly reconstructs2455 from the explicitly supplied
2444 parent. The complete logical-extension suffix is removed, and its retained
dispatcher alias is restored; every resulting byte must equal that fresh2455
composition. All logical dependencies, constructor specializations and literal
kernels are checked as well.

When the optional profile is present, its original inverse must first recover
the exact2462 source, including non-function bytes. The profile aliases must form
the final suffix; both wrapped scalars, all unchanged parent functions and all
fixed dependencies remain checked. No arbitrary later extension is admitted.

New adapter and admission producers are added through `source_admission.inputs`,
which the original unmodified snapshot loop already reads. The original runner
rebinds the entire image and compares every producer after executing the gate.
No native result is inherited from an earlier image.

The actual logical2462 image passed the complete gate:1,738 successful cases,
1,614,518 compared elements,54 protocol/rollback controls,6 output-lifetime
cases,6 genuine allocation failures and6 recoveries. The run executed5,345
frames and5,396 complete Owner observations across57 clean sessions. Its ELF is
`fb90f6b87e3ad281dc407c3183e04f4781ae7b2b4d518c495b1082bc18de6315`.
The exact receipt is [`result-v1.json`](result-v1.json). The optional2464 profile
has source-admission evidence only until its complete native gate is run.

## Reproduction

The CLI is the original copy gate's CLI. The parent argument identifies the
complete source immediately before copy2455, not the source immediately before
the final logical or profile extension.

```sh
python3 -I -S -B tests/rankn_to_copy_successor_v1/run.py \
  --binary /absolute/path/to/final/native/heptatorch \
  --build-report /absolute/path/to/final/native/build.json \
  --source-sha256 c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69 \
  --parent-source /absolute/path/to/arg2444/aggregate.hepta \
  --parent-sha256 5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09 \
  --reference /absolute/path/to/fixed-copy-reference \
  --output /new/absolute/native-copy-test-directory
```

For the optional final profile, supply its complete source hash and corresponding
native image/build report. The reference remains the original actual-Torch copy
population. The profile changes F64 truncation and does not alter any typed-copy
numerical function.

The admission-only checks passed for the actual2462 build and the optional2464
source. Extra trailing bytes, a changed scalar literal, a removed retained alias
and a changed parent pin were all refused. Source admission alone is not native
qualification; each selected image must execute the complete original gate.

Public compact results are kept beside this README. Complete actual transcripts
and producer snapshots are retained outside Git as execution checkpoints; private
Library identifiers are not published. The default runtime is unchanged and no
full-PyTorch completion claim is made.
