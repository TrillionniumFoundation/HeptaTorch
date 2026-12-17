# Common2711: overlapping direct-leaf clone qualification

The actual common2711 ELF passes the original eight-case diagnostic and the complete 300-case differential population, followed by complete raw replay of both executions. This closes the tested F32 direct-leaf clone rejection on overlapping and non-singleton zero strides. The production source and all 27 previously published source, reference, and gate files remain unchanged.

## Native behavior and scope

The existing `60020` clone entry now accepts valid nonnegative F32 direct-leaf geometry at ranks 5 through 64, with at most 256 logical elements. Preserve and contiguous clone modes create independent output storage and retain the original graph, Version, rollback, gradient clearing, and lifetime machinery. Overlapping leaves receive the contiguous leaf-gradient layout observed from the fixed Torch reference.

The `60025` retained-view entry keeps its original nonoverlapping domain. Every overlapping input is separately submitted to that entry and must still return the original status 7, restore the complete Owner, and release all remaining resources. Its overlap VJP is not inferred from clone behavior.

The source adds 12 native functions, including retained aliases, and changes four declared bodies. Full inverse restoration recovers the complete 2,699-function parent. The actual dependency closure, readonly closures, routes, call arities, and unchanged bodies are rechecked; five source-corruption controls are rejected.

## Exact artifact

| Artifact | Identity |
| --- | --- |
| Aggregate | 2,711 functions; 8,928,296 bytes; `d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53` |
| ELF | 10,346,496 bytes; `56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d` |
| Cold compilation | 52 fresh units, 53 native processes, 60 complete portable inputs, no reused objects |
| Native build report | `d00ee1b36bd6411ac91a1ca350ab3bcc2f0d49be81598abe50f9e650fa933469` |
| Complete cold and ancestor readback | `2b877ba57d99d45e54f8ea8d3f14d9db64ec3c7cd2b20347d77cb9d0a3f77971` |

The full binding reruns common2699, common2678, and common2671 admission. It verifies every new object, process stream, source input, composition record, and the actual observed execution lock. Existing build-only flags and the conservative `numerical_qualification: false` field in the original drivers are retained literally. This addendum records the bounded numerical result using the actual gate statuses, counts, and complete replay receipts.

## Actual results

| Population | Clone calls | Backward calls | Sessions | Frames | Owner observations | Replayed logical bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original diagnostic 8 | 8 | 32 | 16 | 240 | 320 | 223,687,680 |
| Complete fixed 300 | 300 | 1,200 | 600 | 9,000 | 12,000 | 8,388,288,000 |

Each population also checks one gradient clear and one retained-domain refusal per input. Backward calls include the original expected error after graph release. The full population checks 1,800 clone-prefix rollbacks, 300 clone stale-handle refusals, and 600 retained complete-Owner rollbacks. Every session finishes and every Owner is reclaimed. The pure reader reuses the full original numeric, physical-storage, shape/stride/offset, Version, graph, lifetime, protocol, and CAS predicates; it reads every member and all gzip EOFs.

The 300 inputs cover every rank from 5 through 64 and both clone modes. They include positive overlap, zero rows and columns, all-zero strides, cross-axis overlap, interleaved and gapped overlap, and exact 256-element boundaries. The native gate allocated 93,491,200 bytes before writing its final report, within the unchanged 128 MiB cap. The diagnostic allocated 6,807,552 bytes within its unchanged 24 MiB cap. Both used a fresh `/tmp` output with the original 900,000,000-byte startup requirement and 512 MiB running reserve.

The independent fixed Torch 2.15.0+cpu reference contains 300 clone calls and 1,200 backward calls. It uses AVX2 and one intra/inter-op thread. Before and after installation verification covers all 12,567 immutable members and 751,277,549 bytes, the original wheel identity, rewritten installed RECORD, actual mappings, and the complete captured producer inputs. The original eight-case reference is also read in full. No expected values were synthesized by the native harness.

## Preservation and reproduction

The original common2699 clone/release failures remain failures. The pre-recovery observer exit 137 has no successful complete report and is not labeled OOM. Recovery attempts v2 and v3 retain their literal missing-input failures. The original capsule restorers recovered the exact2662 capsule and2547 donor; v4 then completed the whole cold/ancestor readback. No previous execution was relabeled.

The machine-readable result is [native2711-v1.json](evidence/native2711-v1.json). It contains all native/pure report hashes, outer stdout/stderr EOF receipts, source pins, source-inverse details, resource measurements, and the reference identity. The complete cold build, both native populations, both pure replays, source-preflight failures, and observer attempts are being retained in `HeptaTorch_CloneOverlap2711_ColdNativeAndSourceReview_20261216.tar.gz`; its persistence receipt is published separately after complete Library readback. The earlier reference checkpoint remains bound by [reference300-persistence-v1.json](evidence/reference300-persistence-v1.json).

Run the unchanged `probe_successor.py` and `probe_replay.py` for the eight-case gate, or `run.py` and `replay.py` for all300, passing the actual new binary/build report, all three explicit ancestor build reports, the exact donor/source paths, and the original reference. Pure replay additionally requires the exact native report SHA256 and execution directory. The new independent hosted workflow `hia-common2711-clone-overlap-fresh.yml` reconstructs all four runtimes and captures fresh8/40 and300/1500 references before executing the same predicates. Its qualification is separate from this local result.

This result covers the fixed F32 direct-leaf overlap population and its preserved rejection/lifetime controls. It does not qualify other dtypes, arbitrary overlapping retained-view VJPs, CUDA, or a complete PyTorch rewrite.
