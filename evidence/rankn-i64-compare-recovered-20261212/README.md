# Recovered native I64 comparisons and new resource qualification

This packet publishes the complete opcode-153 HIA implementation, independently
replays its recovered original execution, and adds a newly executed native
allocation-failure/recovery gate. Recovery readback is explicitly marked
`runtime_executed_here=false`; the new resource report is marked
`native_executed_here=true`. The original runtime source and ELF are unchanged.

## What is actually verified

| Check | Result |
| --- | --- |
| Complete source reconstruction | 1,421 HIA functions; whole inverse to exact 1,409 parent; all other 1,408 bodies unchanged |
| Original cold build, independently read back | Every source, object, compiler/linker, stream/exit receipt, link request and ELF; 27 objects |
| Fixed actual Torch matrix | 2,566 physical input pairs; 15,396 calls, 15,012 successes and 384 incompatible-broadcast errors |
| Recovered native matrix | 82 actual processes; 8,491 original frames; all 2,566 cases in original order |
| New independent matrix replay | 15,090 successful comparisons including lifecycle/chain operations; 25,338 logical reads; 728 rejected transactions |
| Full Owner replay | 179 physical matrix observations, 12 lifecycles, 508,889,472 rollback bytes, 17,475,600 read-only bytes |
| Actual-frame mutation controls | Original frame accepted; eight independent value/schema/layout/ownership mutations refused |
| Newly executed allocation gate | Rank 64; 24 MiB process limit; six actual allocation refusals for a 16 MiB Bool result; six subsequent exact small comparisons in the same process |
| Resource physical replay | All 11 original frames, six actions, 4,194,144 rollback bytes, source/output geometry release and successful recovery |
| Complete archive recovery | 1,187 original files / 86,335,229 bytes, exact contents and modes restored; matrix, resource and complete build readers pass from restored paths |

The 9,954 stride differences in the original report mean default Torch layout
versus C-contiguous layout. Native results agree with the actual default Torch
layout on this matrix. The original report's
`allocation_pressure_gate_complete=false` remains unchanged; the new
[resource report](resource-native.json) and [independent replay](resource-replay.json)
are a separate supplement for the same image.

The first resource probe requested more than the inherited 16,777,216-element
cap and correctly got shape error 2, before allocation. The second set a
16 MiB address-space limit below the actual tiny-input footprint and got error 3
during input creation. Both unsuccessful probe designs, their original streams
and source files are retained in the archive. A footprint probe then measured
16,952 KiB for the tiny-input child. The final 24 MiB gate uses a valid result
at the inherited element cap and observes six resource errors plus successful
recovery. These were test-design corrections; the production HIA did not change.

## Exact artifacts

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4` |
| Actual executed image | `67dda91667b66ba72a978cd53efe4b65399eb941e884afbd602a5b17ce007867` |
| Original Torch observations | `fe1fdb0fd776f03fd2b5cd0f6585942c6c01e2fe594aaadb04805374a322ba64` |
| Original matrix native report | `401414e7d8e513002f5a032dca92358a3d3ee91a8dc4b5f1109066d4868b8d0d` |
| Complete original archive | `879f3eeb0acbb462521b17706b1cf51e957720a4fe2b3fa0108a3fc96b65e510` |

`actual-records.tar.xz` is 6,692,112 bytes. Its externally readable
[manifest](archive-manifest.json) lists every original member, size, mode and
SHA-256. It contains complete `native/`, `reference/`, `build/`, `resource/`,
probe records and the exact selected source/reader files. The complete build
includes aggregate and partitioned HIA, all objects, native tools, static ELF,
link request, compiler/linker streams and original receipts. No existing test
or native failure is converted into a successful result.

## Restore and verify

From the repository root, choose a new directory:

```sh
compare_packet=evidence/rankn-i64-compare-recovered-20261212
compare_restored=/absolute/path/to/new-compare-recovery
python3.12 -B "$compare_packet/restore.py" --output "$compare_restored" \
  --report /absolute/path/to/archive-restore.json
python3.12 -B tests/rankn_i64_compare/replay.py \
  --native "$compare_restored/native" --reference "$compare_restored/reference" \
  --output /absolute/path/to/matrix-replay.json
python3.12 -B tests/rankn_i64_compare/replay_resources.py \
  --native "$compare_restored/resource" --reference "$compare_restored/reference" \
  --output /absolute/path/to/resource-replay.json
```

Omitting `--output` from `restore.py` still reads and hashes every complete
archived file. It does not merely compare the archive checksum. The actual
[restore result](archive-restore.json),
[restored matrix replay](restored-matrix-replay.json),
[restored resource replay](restored-resource-replay.json) and
[restored build verification](restored-build-review.json) accompany this packet.
The remaining source/build receipts and original Torch/native reports are
available as small JSON files beside this document.

## Scope

This is one bounded CPU I64-to-Bool comparison implementation and its exact
candidate qualification. It does not establish full PyTorch schema parity,
mixed/floating comparison promotion, arbitrary size domains, accelerator
execution, autograd completeness or whole-system acceptance. The original
complete 35-group default-runtime suite is not claimed to have been rerun here.
Any later integration changes the candidate identity and needs its own build
and execution evidence.
