# ELU, CELU and SELU: portable HIA source

This directory restores and rebuilds the standalone native image qualified against the frozen 410-case ordinary F32 ELU/CELU/SELU population.

- Native image: `16670720` bytes, SHA-256 `e4cdaecf6ae3cb23adb62bc573a8f178dcecbc96429485fc64a7024a2c859919`.
- Complete current input: 82 source files and 14 active client files.
- Native source: 4,328 functions in 64 compilation units, with 23,823 external calls.
- Cold build: 64 compiler processes and one linker process.
- Original image limit: 16,777,216 bytes; remaining space: 106,496 bytes.
- Actual qualification: 410/410, including 410 Owner checks and 410 fresh wire replays.

This is a bounded implementation and qualification result. It does not establish completion of the full PyTorch rewrite or transfer results from any other native image.

## Changes relative to the preserved cb9 source

The package contains four changed complete HIA functions. Every other function, every existing function owner and typed ABI, the original source verifier, compiler, linker and all 14 build limits remain unchanged.

| Function | Purpose |
| --- | --- |
| `publicinspect_typed_body_v1` | Exposes the real existing ELU/SELU and CELU graph nodes through the public graph inspection protocol. |
| `native_parameterized_elu_backward_word` | Preserves the reference branch behavior for unordered F32 inputs. |
| `native_f32_selu_backward_word` | Preserves the corresponding SELU backward branch behavior. |
| `native_celu_backward_word` | Corrects the unordered-input branch and uses the existing precise F32 exponential helper for positive scaled arguments. |

The CELU import is added to its existing owner unit with its real typed signature. The original module dependency edges remain intact. No native owner is moved and no limit is increased.

Two complete active client files change: `heptatorch/_tensor.py` and `heptatorch/nn.py`. They add the public graph node types and module representation behavior. The other 12 active client files are byte-identical to cb9. Full current and prior client files are included.

## Restore

Run the scripts from this repository directory or supply their relative repository paths. Output directories must be fresh and must be outside this sealed namespace.

```sh
python3 -I -B -S restore_source.py --output elu-restored
python3 -I -B -S verify_source.py --root elu-restored --output elu-verified
```

Restoration verifies exact namespace membership, every shard, the complete compressed and decoded extents, every content blob, all file bytes and declared modes. It rejects missing, extra or changed files.

Verification invokes the original source builder's source checks, including its module dependency gate and unchanged limits. It checks complete function ownership and typed ABIs, the precise four native changes and the precise two active client changes.

Three complete parent source/client trees are preserved: `nan`, `interface` and `cb9`. Verification reconstructs each parent from the current source using complete function bodies and original module framing. It also actually runs the three original stage reconstruction programs, in their original current-to-parent relationships, and compares all 82 source files and all 14 client files for each result. Those original programs and their full relative-path delta packages are included.

## Rebuild the qualified image

The original Linux x86-64 HIA compiler and linker are included. Source restoration and cold building need Python's standard library; they do not require Torch.

```sh
python3 -I -B -S REBUILD_SOURCE.py --output elu-cold --build-native
```

To reuse an already restored source tree while still creating a fresh verification and cold-build output:

```sh
python3 -I -B -S REBUILD_SOURCE.py --root elu-restored --output elu-cold-from-restored --build-native
```

The rebuild performs all 65 original child processes without object reuse. It checks every rebuilt object and the native executable against the corresponding qualified byte length and SHA-256. It also independently reconstructs the full linker request and verifies the real ELF relocation count of 23,823. A successful source check alone is never reported as successful native compilation or behavioral qualification.

The original 14 limits are recorded in `SOURCE_PROOF.public.json` and the restored `PACKAGE.json`. The rebuilt executable is written under the chosen output directory's `cold` directory.

## Fixed qualification and preserved history

The fixed population contains 162 ELU, 162 CELU and 86 SELU cases. The original plans, workers, Torch observations, comparers, CPU policy and Owner/replay machinery were retained. The original comparer requires exact F32 words, including signed zero and NaN payloads, and exact metadata, graph identity observations, module representation and exception class. Full exception messages and tracebacks are retained in the historical records; the 410-case comparer does not claim exact message-text qualification.

The recorded progression is preserved:

| Stage | Passed | Owner checks | Fresh wire replays |
| --- | ---: | ---: | ---: |
| Original baseline | 63/410 | 410 | 410 |
| Interface plus unordered-input repairs | 406/410 | 410 | 410 |
| Final positive-exponential repair | 410/410 | 410 | 410 |

All earlier passing cases remain passing. The original three comparisons were recomputed from the existing observations, and all case records and original/fresh wire files were read again without executing Torch or native behavior again.

The history also retains the undeclared-import source rejection, the duplicate-SSA native compilation rejection, the SSH launch failure and the separately retired unobserved launch. The retired launch's historical execution outcome remains unknown; it is not counted as a successful or failed behavioral test.

`QUALIFICATION.public.json` binds the exact current native image to the final result and to the original stage evidence hashes. It is an evidence index. The source scripts rebuild source and native products; they do not execute or regenerate the 410-case qualification or its Torch reference.

## Package contents and publication boundary

- `NAMESPACE.json` fixes the complete public directory membership.
- `BUNDLE.json` and the numbered JSON shards contain the complete source, active client, parent snapshots, original stage inverse packages and original toolchain.
- `SOURCE_PROOF.public.json` records function changes, owners, capacities and unchanged limits.
- `COLD_PROOF.public.json` records every qualified cold product.
- `QUALIFICATION.public.json` records the exact-image qualification and retained stage history.
- `changes/` contains complete native and active-client unified differences.

All decoded textual source members are checked for private absolute paths and network literals before publication. Complete historical observations and raw process records are maintained separately from this source namespace. This directory is sealed after its exact-membership manifest is produced; subsequent evidence belongs in a separate sibling namespace.
