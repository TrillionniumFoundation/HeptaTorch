# Ordinary F32 weighted NLL admit: existing dimension helper

This isolated owner19 change replaces one dimension-reading sequence in `classweight3471_admit` with the existing `capacity_f32_nll_dimensions_r46_v1` helper. It adds no helper, public API, import, export, or signature.

## Scope and preserved behavior

The original input admission and the original weight `valid_f32` success gate remain before the changed block. The existing input admission retains its ordinary F32 and bounded-rank contract, together with its original Long-target handling. The package includes all three actual callers and the complete input-admit, weight-guard, and transitive guard bodies used by the local proof.

The proof covers all eight blocks and all 15 ordered opaque events for arbitrary u64 values. The weight descriptor read stays first. The helper performs the original five dimension reads in order, including two independent reads of offset 96. No later rank value is cached or inferred from the entrance check. All original branches, checked operations, failures, and live values remain unchanged. The other seven blocks and all other 112 owner19 definitions retain their exact bytes.

The complete owner19 before/after files, one-function inverse, original transform, effect verifier, guard verifier, parser, and proofs are included. The source delta is -423 bytes and -9 IR instructions.

## Recorded two-object measurement

| Recorded quantity | Before | After | Difference |
| --- | ---: | ---: | ---: |
| owner19 executable section bytes | 459728 | 459312 | -416 |
| complete ELF object bytes | 567480 | 567040 | -440 |
| external relocations | 772 | 771 | -1 |
| target symbol bytes | 2528 | 2112 | -416 |
| existing helper symbol bytes | 757 | 757 | 0 |

Both original compiler processes completed successfully with empty stderr under the original resource limits. The package contains the measured ELF objects as compressed data with complete hashes and the full local source/measurement contract.

These are standalone owner19 object results. No linked-image size reduction, full 65-process cold build, runtime numerical behavior, or full PyTorch contract is established by this package. The running cumulative candidate is unchanged. Results from other isolated candidates are not added to these measurements.

## Local replay

From a repository checkout, run:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_weighted_nll_admit_static_r46_v1/replay_local_static.py --output /tmp/weighted-nll-admit-local-replay
```

The output directory must not already exist and must be outside this package. The command verifies every locked UTF-8 file and Git blob, reconstructs the exact whole-function and whole-owner inverses, replays the eight-block effect and caller/guard proofs, checks the original measurement-control transformations, and decodes the recorded ELF data to recompute the reported sizes and relocations. It writes `REPORT.json`. It does not invoke a compiler, linker, source admission, native program, Torch, or any recorded measurement controller.

The complete 82-source/14-client ancestor chains are referenced by their original pins. This local command does not restore or requalify those chains.

## Original failures and metadata

The original static producer failure caused by an internal variable-name collision is retained with its complete controller repair, request endpoints, original stdout/stderr, and all six durable-file pins. The inherited stdin FIFO-audit failure and its exact five controller/eight request repairs are also retained. The original six durable files remain fully bound in the private publication records.

Both measurement-control derivations are included: the prior FIFO controller to the weighted template (7 controller / 17 request / 3 launch changes), and that template to this admit measurement (5 / 20 / 3). All eleven measurement utility functions remain byte-identical across the latter derivation. Public metadata uses explicit reversible identity aliases; raw HIA, proof programs, numeric values, and recorded object bytes retain their original values.

The packaging producer itself is not a public executable dependency and is not replayed by this CLI. Full private packaging records and their original pins remain available to the repository maintainer. No scanner exceptions are used.
