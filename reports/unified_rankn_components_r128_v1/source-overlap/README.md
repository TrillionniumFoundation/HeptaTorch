# Exact shared-gradient, detach, and nonleaf component comparison

This package compares five completed, fully pinned HIA sources. It does not build a combined image or transfer numerical qualification. The readonly desktop source-comparison job `1a2864d4a2c-774e-367b` completed with authoritative exit 0 and complete 4,891-byte stdout / empty stderr.

## Exact source lineage

| Source | Formal parent | Added functions | Changed original functions |
| --- | --- | ---: | ---: |
| 3227 AVX2 HA | 3216 AVX2 HA | 11 | 3 |
| Shared gradients 3236 | 3227 through exact 3230 v2 | 9 | 5 |
| Detach 3232 | 3227 | 5 | 3 |
| F64 nonleaf 3268 | 3216 through 3238, 3241, and 3257 | 52 | 13 |

All five complete sources are parsed and reconstructed byte for byte, counted, compared, and reread unchanged. The report records the full byte count and SHA256 of each source and each changed or added function. There are no colliding new names. These component names account for 66 additions, 19 distinct modified original 3227 functions, and 3,208 unchanged originals: 3,293 functions before any separate GC scan repair. These are source accounting results, not a produced or qualified combined image.

The 3227 producer applies fill8 and partial3 before appending tanh5. The older 3216 source appends tanh5 immediately after baseline3211. The eleven 3227 additions therefore are not a trailing suffix of the 3216-to-3227 comparison. An inverse must use each source's real function order and header; a combined producer's own newly appended suffix may still be checked strictly.

## Five direct overlaps

| Functions | Required preservation |
| --- | --- |
| `command_argument` | Keep native opcode 3 / argument position 2, detach opcode 19 / argument position 1, and the original opcode 32 / positions 1–2. Chain complete aliases without introducing a call cycle. |
| `int64mm2962_publish` | Keep native opcode 3 publication, detach opcode 19 candidate/plain/fresh publication, and original opcode 32 publication. |
| `partial_command` | Keep the outer prefix/double rejection and use the complete qualified 3227 partial body as its previous alias. |
| `u1524_rankn_fill_lookup` | Keep the outer rejection before the older lookup can produce a different status. Use the complete 3227 fill lookup as the previous alias. |
| `u1524_rankn_fill_admit` | Keep the outer rejection and complete 3227 fill admission fallback. |

Every renamed fallback needs a whole-body inverse. Every merged source needs complete parent reconstruction, native call arity/DAG checks, independent cold builds, and its own runtime evidence. Source equivalence does not qualify a different image.

## Indirect acceptance changes

The complete 38-function readonly fill/detach closure is frozen against the native input/node/any expansion: none of its bodies or call edges changes in 3268 or 3232. Shared gradients change two bodies inside it, `ranknmmad3128_basic` and `ranknmmad3128_binding`. The remaining matmul/input predicates still require their own gradient-binding count to be zero. Cross-component cases must observe shared-gradient aliases, independent geometry holds, Storage/Version lifetime, post-backward release, and actual accumulation order on the new image.

A further path is not covered simply by preserving the three rejection guards. The native node predicate accepts a direct matmul held by another graph. A held direct matmul can have `contains(prefix/double)==0`, while the previous 3227 partial-backward body calls the expanded node predicate. Test partial backward with retain 0 and 1 on this held root and then operate on its child graph, or leave this combination unqualified.

## Shared-gradient stable-boundary review

Seven whole original contracts match the exact 3230 source. The current composer, kernel, and command derivations reverse completely to the preceding versions. The selected high-rank leaf path calls gradient assignment, then the original `finish_command` once when state error is zero, then the old/new binding census, then the original response formatter. Other command paths retain their original finish sequence.

The first shared-gradient candidate checked the old gradient before queued GC ran. A last unbound private gradient was still live with its queue flag set, so that candidate rejected two real replacement cases. The revised boundary preserves collection order and strict scratch/queue checks. The source review does not independently replace the separate shared16/original24 native and fixed-reference qualification.

## Concrete held-input GC scan defect

The complete 3232 `ranknmmad3128_held_plain_input` body calls `ranknmmad3128_selected` on every later descriptor without first testing the live field at offset 304. That selected predicate calls `rankn_previous_valid`, which writes status 1 on a dead descriptor.

The failing detach boundary case has a fully valid rank2 plain B at descriptor2 with incoming count1. The complete before Owner is 699,024 bytes, SHA256 `a71cd42d6bee487545170da7378fe456b74ce5d46ae3257ed527b54d7a836774`. A readonly decode tied to five exact native address-function bodies verifies descriptor3 live, descriptor4 (old output) dead, and descriptor7 (new output) live with B as a parent. The first dead scanned index is4. This connects the observed status1 to the unguarded scan; it is not a stale B handle.

The original compressed Owner and source are hash-checked and reread unchanged. The complete diagnostic stdout is retained here. Its final status lookup encountered a transport deadline, so this package does not claim an independently retrieved authoritative terminal for that diagnostic. The source comparison's authoritative terminal is available. No Owner bytes are edited, no native test is rerun, and no new runtime qualification is claimed.

The proposed narrow successor guards live304 at the scan callsite and otherwise keeps the old scan and live-node behavior. Its source, cold build, and actual boundary40 qualification belong to a separate component scope.
