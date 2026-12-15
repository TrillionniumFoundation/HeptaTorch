# Original captured-exception96 on the combined 2305 image

`captured_exception96.py` runs the complete original
`tests/typed_owned_sgd_captured_v1/run.py` against the new captured2299 plus
triangle 2305 image. It then runs the original complete Owner readback program
and that program's private-copy corruption control. The original case generator,
numerical comparisons, exception observations, partial-state checks, ownership
checks and rollback predicates are copied byte for byte. There are no original
gate edits or image-admission edits, and no case selector is supplied.

## Binding and evidence

`captured-exception96-inputs.json` pins both original archives, all 16 gate and
transport sources, all seven retained reference artifacts, the original 96-case
population, and the previously frozen source/build helper. The original native
archive supplies its 11 complete producer files; the repository supplies the
five pinned replay and transport dependencies. The reference archive supplies
the complete independent actual Torch observations and installed-member records.
Original observations are never inferred from the new implementation.

The wrapper imports the frozen `functional_sgd120.py` source/build binding helper.
Before and after execution it reads both complete cold-build inventories, all
original build inputs, child reports and process streams. It also reconstructs
the entire source through the checked two-parent composer and verifies its
identity against the source adjacent to the executed ELF. The 2299 parent inverse
and the byte-identical 202-function triangle dependency closure must both hold.
Importing the helper does not execute or alter the earlier SGD120 qualification.

The local qualification uses the original recorded actual Torch reference, so
`actual_torch_executed_this_run` remains false. Native execution and complete Owner
reconstruction are new executions on the 2305 image. The original reference
reader independently checks its frozen population, source identities, complete
observation stream and pinned official Torch custody.

Expected original totals are 96 cases, 960 actual Torch events, 384 step effects,
72 caught exceptions, 76 parameter updates, 296 None-gradient steps, 1,512 exact
Owner refusals, 13,206 native frames and zero reference mismatches. Complete
readback covers 23,596 Owner observations and 16,494,170,304 logical bytes. These
counts are required denominators of the original gate, not a measure of PyTorch
feature completeness. The private-copy corruption test must reject the altered
block while preserving the original evidence.

## Reproduction

The output directory must not exist. Paths below are placeholders supplied by
the caller; both archive identities are pinned in the input lock.

```sh
python3 -I -S -B tests/triangle_captured_training_v1/captured_exception96.py \
  --application CAPTURED2305_PAIRED_BUILD \
  --native-archive typed-owned-captured2299-complete96-and-owner-replay.tar.gz \
  --reference-archive typed-owned-captured-reference96.tar.gz \
  --repository REPOSITORY \
  --original-repository REPOSITORY \
  --output FRESH_EVIDENCE
```

The wrapper retains complete native transcripts, all Owner CAS blocks and
manifests, the original source copies and references, process stdout/stderr and
exit receipts, a fresh source inverse report, and full Owner replay. The compact
`observed-captured-exception96.json` is a report identity and scope receipt;
the complete execution directory is the actual evidence.

For CI with a newly produced independent reference, invoke the unchanged
reference producer with the private CPython 3.12 executable using `-I -B` and
`--wheel OFFICIAL_WHEEL --output FRESH_REFERENCE`. Run the unchanged native gate
with system Python `-I -S -B`, `--binary` pointing to the same paired 2305 ELF,
and `--reference FRESH_REFERENCE`. Then invoke its original `owner_replay.py`
with `--records NATIVE_EVIDENCE --output REPLAY_JSON --negative-control FRESH_COPY`.
The two native/replay commands also accept `--repository REPOSITORY`. No command
may supply `--case` or otherwise reduce the original population.

Fresh references additionally require the original
`tests/unified_owned_sgd_v1/{gate_support.py,stream_store.py}`,
`tests/rankn_expand_v1/reference.py`, and
`compatibility/pytorch-official-wheel-members.json`. The original captured
custody code pins those complete helper sources and retains its checked inverse
for the bounded wheel-read expression. The original reference checks all 12,567
immutable installed official members before and after actual Torch execution.

## Qualification scope

This gate qualifies the original captured-exception96 behavior on the combined
image. It does not close historical mode-0 state gaps, qualify every ancestor
training gate, or establish a full PyTorch rewrite. Earlier SGD120 source files,
receipts and native evidence remain frozen and separate.
