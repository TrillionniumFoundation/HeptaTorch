# Original training gates on the triangular-indices 2313 image

This package executes the unchanged original training gates against the new
2313 ELF. The old 2305 gate wrappers, original sources, actual Torch reference
streams, and earlier raw observations remain unchanged. No prior PASS is used
as the result of the new execution.

| Original gate | Cases | Complete Owner observations | Logical Owner bytes |
| --- | ---: | ---: | ---: |
| Functional SGD | 120 | 9,720 | 6,794,513,280 |
| Captured SGD exceptions and partial effects | 96 | 23,596 | 16,494,170,304 |
| Owned SGD momentum | 168 | 24,528 | 17,145,660,672 |
| Owned SGD maximize | 96 | 14,016 | 9,797,520,384 |
| Genuine momentum views and lifetimes | 12 | 1,212 | 837,779,904 |
| Total | 492 | 73,072 | 51,069,644,544 |

The first four populations compare retained independent actual Torch
references for 480 cases. The 12 genuine-view cases are native ownership and
lifetime checks; they are not claimed as additional Torch executions.

## Execution

```sh
python3 -I -S -B tests/triangle_indices_training_v1/run.py \
  --application "$indices2313_paired_build" \
  --parent-application "$captured2305_paired_build" \
  --ancestor-records "$recovered_original_inputs" \
  --repository "$repository" \
  --output "$fresh_training492_evidence"
```

The recovered input directory supplies the already materialized immutable
source/reference files under:

* `sgd120-captured2305-v1/{original-repository,reference}`;
* `captured96-captured2305-v1/{original-repository,reference}`;
* `owned276-captured2305-v1/{original-repository,momentum168-reference,maximize96-reference}`.

These directory names identify recovered inputs. Their old native outputs and
old PASS reports are not read by this runner. Every input file must match its
complete frozen source/reference digest in `inputs.json`. Copies of all
required original source and reference files are retained in the new output.

Every original native runner already accepts `--binary`; the new coordinator
uses that existing option directly. There are zero original gate source or
image-admission edits. Original input populations, exact numerical checks,
metadata, Version, ownership, rollback, exception/partial-state assertions,
and complete reclamation remain in their original gate code. The momentum
and maximize gates retain their original `--keep-going` behavior so failures
cannot silently remove later cases from the census.

The same original complete Owner replayers run for functional SGD, captured
SGD, momentum, and maximize. The captured replay also runs its original
private-copy corruption refusal control. The genuine-view runner performs
its complete original Owner readback internally. All raw frame streams,
native child termination records, full lossless CAS members, replay reports,
and coordinator stdout/stderr are preserved in the output.

## Source and cold-build admission

Before and after native execution, the unchanged indices `recheck.py`
regenerates the full 2313-to-2305 source inverse. It reads all 133 products
from each actual cold build, all 86 native compile/link processes, and all
four coordinator processes, including exact stream extent and EOF records.
The two complete product inventories must still be identical. The original
2305 parent's full two-parent source/build binding is also checked before
and after. All qualification producers and copied original files are checked
again after the gates finish.

The fixed successor source is
`42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450`;
the fixed executed ELF is
`fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9`.
The parent source is
`9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572`.

The local qualification reuses the complete independent actual Torch records
recovered from the original Training2269 and captured2299 evidence. It does
not run Torch again. It establishes these bounded ancestor behaviors on the
new ELF; it does not qualify every ancestor feature, change the original
mode-zero OPEN state-gap result, qualify the public mode-one frontend on this
new image, or establish a complete PyTorch rewrite. The independently run
triangular-indices feature gate has its own records.

## Observed complete run

The new execution returned
`PASS_ORIGINAL_TRAINING492_ON_TRIANGLE_INDICES2313`. All 492 cases and 73,072
full Owner observations completed. The original gates recorded 48,738 native
frames, 8,040 exact Owner refusal controls, 1,876 parameter updates, 1,328
None-gradient steps, and 72 caught optimizer exceptions. All four original
standalone replay processes passed, along with the views gate's built-in
readback and the captured gate's corruption refusal. Both complete indices
build rechecks produced byte-identical reports. All 11 coordinator processes
ended with exit code zero, full stream EOF, and empty stderr.

The machine-readable receipt is `observed-training492.json`; it binds the
complete new report, all five actual gate results, the four replay reports,
both build rechecks, exact source and ELF identities, and the unchanged
qualification producers. No prior report or raw evidence was overwritten.
