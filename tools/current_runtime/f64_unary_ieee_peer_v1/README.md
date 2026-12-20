# F64 ReLU / sqrt: frozen IEEE and lifecycle peer checks

The new ffb9 native image agrees with the fixed Torch 2.15.0 CPU reference in all six normal-return cases. The two saved-output mutation cases expose one remaining difference each: both runtimes reject backward after the output's version changes, but Torch has already retained the original seed in output.grad; HIA leaves output.grad absent.

The complete comparison therefore remains **6 / 8, FAIL_TORCH_FAILURE_PREFIX_PARITY**. The native observer's independent analytic/lifecycle checks pass 8 / 8, as do the reference observer's checks. Those separate results do not imply complete Torch equivalence.

## Fixed actual executions

| Item | Actual identity or count |
| --- | --- |
| Native image | 13,869,056 bytes; SHA256 ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3 |
| Projected source | 11,946,902 bytes; SHA256 049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1 |
| Existing cold-build receipt | 48,605 bytes; SHA256 63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796 |
| Fixed matrix | 9,931 bytes; SHA256 e8d7bb9f5a9b14757f2d740e519433d1e732b710b01ea366d0c1c1e0d9055086 |
| Native actual | 8 sessions; 168 analytic/lifecycle checks; 600 complete frames; 0.3645535 seconds; actual exit 0 |
| Reference actual | Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; 8 cases; 140 checks; actual exit 0 |
| Independent comparison | 1,381 checks; 84 paired tensor observations; 2,600 paired raw bytes |
| Original H records | 15 reference files and 80 native files; 1,290,085 logical bytes, all preserved |

The native controller reread all 31 object files and their 31 source units, the complete projected source, manifest, existing build report, executable, and test inputs. It checked every one of the existing 32 tool-process outcomes and the unchanged 14 resource limits. It did not perform another cold build or claim a strict pair. Full physical identities before and after remain in the original reports.

## Frozen cases and results

| Case | Actual outcome |
| --- | --- |
| ReLU signed zero, two backward calls | Exact matching values and signs; input gradients accumulate; retained output gradients contain the original seeds |
| Sqrt negative and signed-zero inputs, two backward calls | Exact matching NaN payloads, infinity signs, signed zeros, finite gradients, and unchanged seed bytes |
| ReLU of a transpose, parent public handle released | Forward strides, leaf gradients, and retained gradient strides match |
| Sqrt of a transpose, parent public handle released | Forward strides and complete gradients match |
| Nested ReLU, intermediate public handle released | Both backward calls match |
| Nested sqrt, intermediate public handle released | Both backward calls match |
| ReLU output alias mutated under no-grad | Both reject the saved version; HIA output.grad is absent and Torch output.grad is [1, 2] |
| Sqrt output alias mutated under no-grad | Same retained-gradient failure-prefix difference |

All values are transported as fixed little-endian binary64 bytes. A rational conversion would discard negative zero, so the new matrix freezes both raw bytes and float.hex values. NaN payload differences would be retained and reported separately from classification; this run has none. The comparison never uses a finite isclose check to accept a NaN, infinity, or signed-zero mismatch.

The native mutation adapter is bound to the complete, byte-equal actual HIA bodies rankn_half_arithmetic_previous_command, u1524_rankn_fill_command, and u1524_rankn_fill_tensor. It sends the existing command (201, 1, 1, alias_handle, raw_7_f64_word, 1, 0, 0). The full bodies, explicit no-grad value, actual version increments, raw responses, and source pin are saved. This is a narrow test adapter binding, not a whole command-domain proof.

The two failed prefixes remain intact. Native status 6 is the actual recorded rejection. Reference RuntimeError text is retained. Leaf gradients stay absent in both. No rollback assumption is used, and the report does not replace these observations with summaries.

## Complete portable recovery

Run from a clean checkout with an ordinary Python 3 interpreter:

    python3 -I -S -B tools/current_runtime/f64_unary_ieee_peer_v1/recover_all.py --output /absolute/fresh-directory

This command reconstructs every H original and the full local preparation/first-review snapshot, checking all compressed transport bytes, decoded bytes, complete members, SHA256, modes, and path safety. Restored files receive new physical identities; old H identities remain historical records.

The verifier then replays the unchanged native observer against every recorded response. It uses the archived encoder/parser, reproduces all 600 complete request frames byte for byte, consumes every response, repeats all observations and analytic checks, and validates the original clean EOF / exit 0 terminals. Only replay stack locations differ; the complete original exception tracebacks remain preserved. It independently recomputes the Torch comparison and requires the same two failure-prefix differences.

A successful recovery exit means the archived evidence and its comparison were reproduced. It does **not** convert the comparison's 6 / 8 result into 8 / 8. The replay starts neither an ELF nor Torch.

The external ELF, 31 build objects, complete source, and full Torch installation are pinned by the actual records but are not duplicated in this finite peer packet. This packet restores all observation inputs and records. It does not claim a self-contained native toolchain or a qualified installed-distribution reference. The separate finite oracle lock is recorded and is not the original35 strict lock.

The original seven-case unary test and expectations are unchanged. The previously frozen peer-eight matrix is also unchanged. Earlier local extraction/observer preparation and the first successful independent replay are retained; their source changes are explicit. No HIA function, default runtime, original GuardVM, API gate, or preflight stage is changed by this namespace.

Source33, original35, global ownership, the default runtime, and the full PyTorch rewrite remain unqualified by this packet.
