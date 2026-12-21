# Bounded native complex `Tensor.fill_`

This increment adds actual HIA writes for complex64 and complex128 tensors and a single Python `Tensor.fill_` method. It uses the frozen `60f747ef…` / `a3694c00…` source and native baseline, including the existing same-dtype complex views and bounded two-level F64 binary support. The Python baseline is the complete published `8cefcdd0…` alpha/neg client. All its previous methods and the other ten binding files remain unchanged.

## Implemented domain

The target must be an already admitted, public complex64 or complex128 tensor with no gradient tracking, rank 0–4 and at most 256 logical elements. This includes dense, transposed, permuted, offset, gapped, overlapping and stride-zero views, and empty views. The limit is on the target's logical element count. Existing storage and version handles remain shared with the target's aliases.

Python accepts a numeric scalar and returns the same Tensor object. The new method currently rejects non-complex target dtypes. This does not claim the complete PyTorch `fill_` API, complex autograd, cross-dtype views, tensor-valued fill arguments or arbitrary owner-state correctness.

The native command is `(3, 60124, handle, real_word, imag_word, 0, 0, 0)`. Complex64 uses two 32-bit lane words; complex128 uses two 64-bit words. The implementation checks the complete target geometry and version capacity, preflights every element address, writes both lanes using the unchanged word-width-limited store, then increments the shared version exactly once. Empty targets run zero address/write iterations and still increment the version once. A successful response returns the existing canonical public handle without acquiring another reference.

Only the `command` and `complex_command_refusal_v1` entry prefixes change; their complete former block suffixes remain byte-identical. Two helpers are added in units 20 and 28. Unit 03, which was close to its instruction limit, is unchanged. The original 14 limits, old one-word fill path, dtype guards, error markers, storage/version routines and all other 3,784 old runtime functions remain unchanged. External calls are 31,979 / 32,768.

## Actual results

| Run | Result |
| --- | --- |
| Fixed Torch 2.15.0+cpu reference | 44 cases captured; 48 successful fills and 8 TypeError observations |
| New transport on the old a369 native image | 8 / 44 comparisons passed; all 48 expected successful fill calls were rejected with native status 7 |
| New native image against the same reference | 44 / 44 passed; 5,334 exact checks and 42,528 compared raw value bytes |
| Additional ordinary native boundary controls | 21 / 21 passed; 360 checks |
| New cold build | 31 compilers and one linker completed with exit 0 and empty stderr |
| Offline replay | All old and new requests and observations were consumed and reproduced; no process launch is permitted by the replay transport |

The 65 new native sessions contain 1,819 complete request/response frames. Including the old baseline, the archive preserves 109 sessions and 3,157 frames. Every actual session ended with clean EOF and exit 0. Numeric parity is strict raw-word equality, including the recorded signed zeros, subnormal values, infinities and NaNs; no ULP or tolerance adjustment is used.

The boundary controls separately cover both dtypes' same-frame literal → fill → values → release path, writes followed by a later rejected command in the same frame, reserved fields, complex64 high lane bits, count 257, real/integral/AD target rejection, and preservation of old complex unary/AD refusals. They check input observations, version, follow-up ordinary use, audits and releases. These 21 controls use the native contract and explicit paired-word expectations; they are not extra Torch observations.

The Torch capture binds the actual interpreter, Torch initializer and extension hashes and records the complete finite worker, plan, environment observation, process receipt and streams. The entire installed Torch distribution is not included or qualified. No new reference execution is needed by the public reader.

## Reproduce and inspect

From this directory, with a new output directory:

```sh
python -I -S -B verify.py --restore /absolute/new/output --replay
```

This verifies every public file, fully decodes the single XZ/CRC64 archive, restores every original byte and mode with new physical identity records, rebuilds all 33 candidate source/manifest products from the complete baseline, checks all 31 objects and the full linker request/image/stack report, checks the complete Python inverse, and replays every stored native frame. The old 36 comparison failures remain failures and are checked as such.

Add `--cold` for a new build using the archived original builder, compiler, linker and stack inspector. The new image and every object must equal the archived build bytes. Add `--native` to execute the fixed 44-case capture/comparison and 21 boundary cases on the selected image. These options do not run Torch or any historical qualification gate.

The complete runtime is `a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5`. The 14,049,280-byte ELF is `461d80c3eaa3eb0d217dd4576985b8fc2a0c665a8f60aa6ba0acd32c6ed0bd7c`. The new complete `_tensor.py` is `ba96a5fd4e7b8b023f3e7ab59129e694a03f1d63a81798c369d6250f23ed07b8`.

## Preserved unsuccessful preparation

The first comparison reader incorrectly compared access time as part of whole `stat` equality and rejected before any numeric comparison. Its source and failure are retained. The successor checks the original seven non-access-time physical identity fields; the comparison policy is unchanged.

The first cold launcher attempted a space check on its not-yet-created output parent. It failed before starting any compiler or linker. Its complete source, input ledger and failure remain; the successor creates the new isolated parent before checking free space.

Three later offline replay control initializations failed at directory creation because `/workspace` was full. None launched a reader or native process. The observed tool-result transcription is preserved and is explicitly distinguished from original process-stream files, which were never created. The successful replays use separate `/tmp` output roots.

No default backend, source33, original35, cross-dtype AD or global-owner qualification is changed by this package.
