# Native CopyBackwards public name and node identity

This component connects the existing native F32 copy-backward node to its public `CopyBackwards` class. The class reports `torch::autograd::CopyBackwards` from `name()`, matching the locked actual PyTorch installation.

## Source change

The parent is [the CopyBackward checkpoint at 9ec08d62](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9ec08d62de48cb82d334b270e2db43c790e09dfe).

The HIA function `publicinspect_typed_body_v1` recognizes the already validated F32 history kind 63323 and returns public class 12 with that provenance. Its existing dtype, rank, birth and epoch checks remain in place. The change adds six instructions in the existing `scan3920v1_27` unit and no external calls. All 3,984 function positions, existing import/export signatures and all 14 build limits are retained. The producer checks a complete forward transformation and inverse of every one of the 60 parent files.

The 13-module public client changes only `_tensor.py`: the class declaration, its precise name and its dispatch entry. The complete before/after module and two exact edits are included in the evidence archive. Node identity continues to use the existing immutable native identity and cache.

The native image is 15,122,432 bytes, SHA-256 `0e4c834da40254ecec9d7d1382a44ee74f81d8e3db4216f41db75602a2342a11`. The source and actual ELF external call counts are both 32,563, below the unchanged 32,768 limit.

## Actual qualification

| Check | Result |
| --- | --- |
| Unchanged original CopyBackward cases | 22 / 22 |
| New public name and identity matrix | 36 / 36 |
| Independent public entry matrix | 36 / 36 |
| Original baseline on the same 36 cases | 0 / 36; all failures preserved |
| Original cold build | 43 native processes succeeded |
| Public cold build | 43 native processes succeeded; all 42 objects and the final image identical |

The 36 cases cross scalar, empty and rank 1–4 tensors with untracked, nonleaf and self-copy destinations and leaf/multiplication sources. Each checks exact values, geometry, version, gradient flags and leaf state against actual PyTorch 2.15.0+cpu under the repository's locked AVX2 oracle.

The cases also check the first node's class and name, repeated getter identity, replacement after a second copy, the held old node, identity after a `no_grad` copy, exact leaf gradients and identity after backward. Before and after first and post-backward node queries, the complete native owner memory is compared byte for byte. Every case requires a successful native audit and clean process EOF.

The original 22-case controller retains its original reference, native probe, comparison loop and owner/replay helpers. Its recorded binding-only derivation admits this exact source proof, cold report and client. Its complete comparisons and native report are included.

## Reproduce

Restore the parent through `tools/current_runtime/copy_backward_checkpoint_r43_v1`, then supply the parent's complete 60-file candidate:

```bash
python3 -I -B -S build.py \
  --parent /absolute/path/to/copy-build/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-copy-node-build \
  --inputs-sha256 31ecef33eecd2560d5f9a786a224bd4726e74c0dfc63530ad6822700ceb6123c
```

Compiler and linker bytes must match `EXPECTED.json`. The entry produces the complete 13-module client and rebuilds all native objects.

Run the public matrix using the locked Torch Python:

```bash
/absolute/path/to/torch-python -I -B tests/run_copy_gradfn.py \
  --suite copy \
  --binary /absolute/path/to/fresh-copy-node-build/native/heptatorch \
  --bindings /absolute/path/to/fresh-copy-node-build/source/client \
  --output /absolute/path/to/fresh-copy-node-tests \
  --inputs-sha256 f684b1127150ca5e14a4500a555dab9c42a11107a241c74735971fc58eb0a2a3
```

The runner binds the complete expected-image manifest, worker, owner observer, oracle lock and all public client modules. The worker repeats the numerical and whole-memory comparisons in an actual native process for every case.

## Evidence and integration

`evidence/packed/INDEX.json` binds 309 complete members, including the whole function/unit inverses, function census, client inverse, original 36 failures, direct and public matrix reports and complete query-memory snapshots, original 22 reports and frozen control/reference inputs. The archive is 4,966,400 bytes before compression and 814,223 gzip bytes. Decode the Base64 parts in order and validate each part, the complete gzip and tar, then every member. Raw wire directories remain recorded operator artifacts.

Same-image composition with the F32 partition/refresh, SGD and F64 partition components needs separate qualification. F64 tracked-source copy, CopySlices, `next_functions` and full API/device/backend parity remain integration obligations. The default runtime is not promoted by this component.
