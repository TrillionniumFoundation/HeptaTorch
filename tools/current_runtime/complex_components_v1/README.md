# Bounded complex component views

This increment implements native `Tensor.real` and `Tensor.imag` views for the bounded, untracked complex tensor domain. It preserves the a3c complex fill implementation and the prior same-dtype complex view implementation. The component has a real dtype but shares the original Storage and Version. Its strides are doubled and its byte offset selects the real or imaginary lane. Creating a component does not copy tensor data.

The final implementation passed the frozen 50-case component population and the existing 44 + 21 fill populations. These are 115 native sessions and 4,383 complete request/response frames. Every native process reached a clean EOF with exit code zero. The 50 component cases include eight prefixes taken from an existing, fixed Torch24 capture and 42 independent analytical, boundary, lifecycle, and rejection cases. They are not described as 50 newly captured Torch comparisons.

## Exact source and product

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Original runtime | 12,123,516 | `a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5` |
| Final runtime | 12,170,705 | `abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439` |
| Final manifest | 6,103 | `a7d2094ee5e19577fd391e28e4e32cd3d818a63f0834a52af87d193f95ee8def` |
| Final ELF | 14,102,528 | `829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92` |
| Original build receipt | 48,990 | `428a167a6433c86450424840ac0f396bba41d5e8fe4f8631763595b6e03a8fe0` |
| Frozen component matrix | 346,164 | `70ea705cbb2fd9fa28972443ff4092ec1cea2e2c80d62af42f9fab2a719bbc73` |
| Component Python client | 43,177 | `3c9656047bea6ef364e6bf87908867afe2bb90808bde1e92ffc5a9b7fd41cc5a` |

The complete runtime contains 3,794 functions: nine old function bodies change, six are added, and all other 3,779 original bodies remain identical. Seven units change and 24 remain identical. All 31 units and the runtime and manifest have complete inverse checks. The resulting 32,129 external calls remain within the original 32,768 limit. All 14 original producer limits are retained. The cold build ran 31 compilers and one linker, reused no object, and retained all 66 products. Re-reading all objects with the original stack inspector reproduces the build's stack calculation, including the 368,000-byte required stack bound.

## Supported storage behavior

The selected domain is complex64 or complex128, rank zero through four, at most 256 elements, and no autograd history. Native opcode 3 / kind 60125 uses lane selector zero or one. The request keeps normal reference resolution, so a constructor, component creation, and parent release can occur in one frame.

The implementation introduces a positive component descriptor relation using view tag 5. It checks the complex root, corresponding real dtype, bounded geometry, shared storage/version binding, root lifetime, and the component's untracked state. The original same-dtype view guard is retained for its original domain. The generic owner representation is not declared valid merely because the tag is present.

The fixture checks direct and derived components from transposed, offset, overlapping, and empty complex views. It checks exact shared Storage/Version identities, raw lane bytes, offsets and strides, root and intermediate public release, component and root writes, single version increments, failed-frame rollback, subsequent successful use, the 256 boundary, and rejection at 257 elements. Derived real transpose uses existing native consumers after the full component predicate succeeds. Existing native fill performs its original address preflight and version bump.

Component `requires_grad_(True)` is deliberately rejected with status 5 before mutation. `requires_grad_(False)` checks the component relation and returns without changing its state. The existing Torch24 capture contains later-autograd behavior that is outside this increment. Birth without autograd is not treated as proof that all later operations are compatible. Complex autograd, component autograd, and a general cross-dtype view theorem remain open.

The Python delta adds only `Tensor.real` and `Tensor.imag` properties to the exact ba96 fill client. The whole-file inverse removes precisely those two properties; all remaining AST and all ten other binding files are unchanged. ROOT's separate real `fill_` client successor is not substituted into these frozen runs.

## Preserved failures and final results

| Stage | Actual result | Complete frames |
| --- | --- | ---: |
| Initial baseline invocation | Rejected the literal placeholder matrix pin; no native launched | 0 |
| Correct old a3c / 461d baseline | 2 / 50 passed; 48 original failures retained | 348 |
| Source/cold v1 | 29 compilers succeeded; unit 28 refused with exit 2; no ELF | n/a |
| Separate unit 28 diagnostic | Alpha-renamed new symbols compiled; original failed diagnostic retained | n/a |
| Source/cold v2 and matrix | 32 tools succeeded; 11 / 50 passed, 39 failures retained | 1,728 |
| Final v3 component population | 50 / 50 passed, 4,818 executed checks | 2,564 |
| Existing fill44 | 44 / 44 captured and matched the fixed Torch reference, 5,334 comparisons | 1,338 |
| Existing fill21 | 21 / 21 passed, 360 checks | 481 |

The v3 repair preserves the frozen matrix. It connects tag 5 to the original real fill/view admission through the full component validator, permits the bounded axis fields used by an existing real transpose, and validates the public selector's exact 0/1 request format before lookup. No expected numerical value, error code, case count, or original limit was changed.

## Reproduce the publication

Run from an existing working directory with a fresh destination:

```sh
python -I -S -B verify.py --restore /absolute/new/components-review --replay
```

This verifies every public file, decodes the complete archive, restores every original byte and mode under a new physical identity, and records that identity. It checks the original input registration records, all source products, the original cold objects/link request/ELF and stack report, and all whole-file inverses. It then regenerates the frozen 50-case fixture from the exact original finite Torch report and analytical model. Finally it replays all requests, responses, and observations for the old failed population, failed v2 population, final component population, and fill65 regression. The original failed populations must still fail with their original results. Offline replay forbids process launches in its transport.

The public reader's default and `--replay` modes do not execute native code, compile code, or capture Torch again. `--cold` explicitly requests a new original-limit 32-tool build and compares all 31 objects and the ELF. `--native` explicitly requests the same final component50 and fill65 populations using the restored image, or the new image when combined with `--cold`. No historical qualification workload is invoked.

The archive contains 2,815 complete files totaling 394,768,064 logical bytes, represented by 1,487 complete content-addressed blobs. Its 19,471,652-byte XZ uses CRC64 and a single stream. Full source, fixture, producer, process streams, terminal receipts, native frame streams, build products, finite Torch observations, failed iterations, and historical physical ledgers are retained. The public reader creates new physical ledgers; it never claims a restored inode is an old inode. The complete Torch installation is not part of this packet.

This is a bounded functional increment. Source33, original35, default-runtime admission, general owner correctness, general cross-dtype autograd, and full PyTorch equivalence remain unqualified. No default runtime is changed by this packet.
