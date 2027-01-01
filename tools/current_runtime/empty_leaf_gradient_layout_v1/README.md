# Empty leaf-gradient layout repair

The public 220 backward path previously allocated a contiguous gradient for an empty typed view. The fixed PyTorch reference preserves the leaf tensor's strides. This explicit candidate changes the complete `te220_tensor` body after the original admission check: an empty validated base uses the existing `leaflayout2849_allocate`; a nonempty base retains the original `te_output` path. Allocation status, fill, errors and the external ABI retain their original behavior.

## Complete source package

The parent is the complete 113-file package published with checkpoint 156, runtime `6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd`. The new candidate is `8762b923955b76eae48e37dbdaa1eb378cc63f4c5894d45a40dd51bc7a8ddb60`, 15,675,715 bytes. All 4,483 function names and signatures remain; 4,482 bodies and 63 of 64 units are identical. The only source members changed are runtime, unit 09 and manifest. The source has 44,391 blocks and 210,020 instructions.

[APPLY_SOURCE.py](APPLY_SOURCE.py) takes `--parent`, `--entry` and a fresh `--output`. It checks the full parent, applies one exact body substitution, checks full function/unit/runtime inverses, creates the complete 113-file candidate and invokes the original all-64-unit checker. The candidate entry changes only its exact profile pin. Both crossed parent/candidate profiles must be rejected. The new complete execution passed in 7.253583105 seconds; all 14 original limits are unchanged. Complete before/after source bodies, changed unit, profile, manifest, entry and relation are under [candidate-v2](candidate-v2/SOURCE_RELATION.json).

The [parent restoration](recovery-v1/EXACT113_RESTORATION_REPORT.json) and [six original input restoration](ORIGINAL_SIX_RESTORATION_REPORT.json) record new physical file identities after executor replacement. The six original case archives remain the checkpoint 154 inputs. No missing historical HIA report is reconstructed. The original fixed PyTorch report is retained byte-for-byte as [ORIGINAL_TORCH_REFERENCE.json](ORIGINAL_TORCH_REFERENCE.json).

## New actual executions

| Case | Fixture | Result | Child CPU seconds | Complete original files |
| --- | --- | --- | ---: | ---: |
| 00 | Float16, rank 5, noncontiguous empty layout | Seven public frames and all 66 reference metadata fields pass | 35.297969 | 75 |
| 01 | Float16, rank 17, all-zero strides | Seven public frames and all 66 reference metadata fields pass | 54.312240 | 75 |
| 02 | Float16, rank 64 | Exit -9 after four complete frames; no final model report | 67.832075 | 45 |
| 03–05 | BFloat16, ranks 5/17/64 | New candidate execution pending | — | — |

Each completed case observes original backward and SGD, candidate backward, repeated backward, candidate SGD, and original/candidate invalid-seed refusal. The original source differs from the actual PyTorch reference in exactly the two gradient-stride fields after backward and after SGD. The candidate matches all 66 fields, including absolute tensor versions. Repeated backward preserves the gradient identity and strides and advances its version by one. Invalid seed returns the same status 7 and identical four buffers, result and call sequence, without reaching either allocator.

The actual workers execute all observed HIA bodies through the original source VM, with the two exact existing HIA rounding roots linked. Their bounds remain 90 CPU seconds, 120 worker wall seconds, 2 GiB address space, nice 19 and 20 million VM steps. The parent captures both stream EOFs, reaps the child and checks the process group has exited. These observations do not establish aggregate cgroup enforcement.

The complete case archives, indexed members, full traces, before/after buffers, request, streams and terminal are preserved under `actual-v2/case-00`, `case-01` and `case-02`. Root independently reassembled all eleven Git transport parts and checked the three whole ZIP identities. The rank-64 cause is unestablished; its failed record is retained unchanged and contributes no passing qualification. Source-VM checks do not replace fresh native compilation, machine execution, the Owner transaction, full SOURCE admission or a Core grant.

The observed controllers retain their original execution paths and fixed inputs. A relocated execution needs its own explicitly prepared paths, exact-byte checks and new identity. Source application itself accepts the three explicit path arguments above.
