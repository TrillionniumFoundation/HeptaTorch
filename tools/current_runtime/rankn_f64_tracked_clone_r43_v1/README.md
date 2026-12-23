# Owning F64 rank-N CloneBackward0

This is a qualified, reversible increment over the published V31 V6 runtime. It connects the ordinary Python `Tensor.clone()` call to a genuine native kind-17 CloneBackward0 family for owning tracked F64 tensors of rank 5 through 64. The existing low-rank, F32, Half and BF16 function bodies remain available through their original paths.

The qualified image is 15,200,256 bytes, SHA-256 `1573bdbda0bc3020c974d0982f0008e0d300f5f874cbb3572fd4f9809e58ba06`. Its complete source is 13,282,636 bytes, SHA-256 `214beb88bae60089b88adacbb180d9a1f2508a4076548a46ba9ac1de97c8a8ca`. The manifest is 8,177 bytes, SHA-256 `6c1a6cfbfd7f2f9b264b3e6201d7b55ca5089085227c642d8900ff6f476cc1bf`.

## Actual qualification

The original sixteen cases are frozen in `reference16/plan.json`. The complete shared observer and independently executed PyTorch 2.15.0+cpu reference have not changed between the failed baseline and the successful image.

| Product | Original Clone16 | Lifetime | Exact wire replay |
| --- | ---: | ---: | ---: |
| Published V31 V6 baseline | 0/16 | 16/16 | 16/16 |
| Clone V4 | 0/16 | 16/16 | 16/16 |
| Clone V6 | 0/16 | 16/16 | 16/16 |
| Clone V7 | 0/16 | 16/16 | 16/16 |
| Clone V8 | **16/16** | **16/16** | **16/16** |

All ten existing public regression groups also passed on this exact V8 image and the fourteen-module candidate client: the original low-rank 100, its exact replay, twelve malformed controls, query16, no-grad20, 38 public-client tests, 34 mode tests, three low-rank diagnostics, live32, and lifetime14. These groups retain their complete original controllers and expectations.

The sixteen new cases cover rank 5 and rank 64, clone depths one through four, released public leaf/intermediate wrappers, input mutation before and after the first backward, and repeated backward without retaining the graph. Both explicit backward seeds are compared. Observations include logical and physical Storage bytes, absolute geometry, dtype and gradient metadata, genuine CloneBackward0, Version changes, current/held gradient identities and Storage relationships. Release, stale-handle checks, audits and complete protocol replay remain part of each case.

The actual Torch reference records that clone input mutation does not invalidate backward and that repeated non-retained backward succeeds for these clone graphs. It also records the leaf gradient Version and the replacement of retained clone gradients. The implementation follows these observations; the native output was not used to construct numerical expectations.

## Native and client changes

Fifteen original complete functions are changed and twelve functions are added. The remaining 3,968 original function bodies and every original function ABI are byte-identical. The clone keeps its genuine kind-17 identity, owner census, Storage/Version validation and gradient ownership. It uses eight-byte F64 copying and the existing native gradient operations.

The new reserved-field validator mechanically preserves all sixty ordered checked reads and all fifty-five zero predicates from the original typed clone structure. The five read-but-not-predicated fields are still read in their original order. The original Half validator is unchanged.

`composition/INDEX.json` records both complete bodies and their SHA-256 pins, original and target module owners, two unchanged-body moves and the changed audit-function move. Its absolute paths record the original execution location; complete payloads are mirrored in the adjacent `before`, `after` and `unchanged-moves` directories. It is a V31 V6 delta. When composing over a later runtime, preserve any later computed-Mul and held-release branches and qualify the resulting image again.

The Python delta adds only `rankn=self._rankn` to the existing native clone wrapper. All other bytes of that module and all thirteen other modules are preserved. `frontend/apply.py` and `frontend/reverse.py` provide complete forward and inverse bindings. The candidate after-index is `be5c392bb404573d82a14b0b038a44b68600365d9529ab4d516626e4f2b20f27`; this package does not promote a new default image or replace the production client.

## Source and cold-build reproduction

Use unoptimized Python with `-I -S -B`, absolute paths and absent output directories. The required full source basis has runtime SHA-256 `412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b` and manifest SHA-256 `eb5a82a33daeda007ce5380044f0e7ad0c2d1cea239031e8108970f2fdda0490`.

Apply the final static package:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_tracked_clone_r43_v1/static-v8/apply.py \
  --basis /absolute/v31-v6-source \
  --output /absolute/new-clone-source
```

Use the same command with `--reverse` and the new source as basis to restore all forty-seven original source files. The complete static package is pinned by `static-v8/INPUTS.json`. The development generator that reproduces this package is `generate_v8.py`; earlier generators are retained as history.

The existing original builder compiles all forty-three units and links once using the fixed compiler and linker. `cold_v2.py` additionally runs the exact source transform in both directions under the original owned-descendant supervisor. Its CLI is `--repository --basis --source --package --output --native-output`; the fixed tools are expected at `<repository>/build/pinned-tools/`. It does not treat a successful build as runtime qualification.

Cold validation covered the forty-seven-file forward and reverse trees, all cold source copies, objects, tool snapshots, linker input and original output streams. The complete qualification reports and lossless raw execution archive are published. `artifacts/current_runtime/rankn_f64_tracked_clone_r43_v1/complete-r2/INDEX.json` binds the 4,227,896-byte archive and its complete 6,014,033-byte member manifest. The unchanged restorer recovered all 6,042 selected original files and 1,151 directories; every restored file was compared byte for byte with its original, with modes checked and the original files' nine physical identity fields unchanged. The independent readback reconstructed the link request from the forty-three actual object files and reran the original ELF stack inspector. There are 3,995 functions, 43 units and 32,616 external call sites, with 152 call sites remaining under the unchanged 32,768 limit. The maximum stack path is 405,424 bytes. No build limit was raised.

Run the frozen native qualification:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_tracked_clone_r43_v1/reference16/run_owned.py \
  --repository /absolute/repository \
  --client /absolute/candidate-client-parent \
  --binary /absolute/native/heptatorch \
  --expected-image-sha256 1573bdbda0bc3020c974d0982f0008e0d300f5f874cbb3572fd4f9809e58ba06 \
  --output /absolute/new-clone16-output
```

The client argument is the parent of the `heptatorch` module directory. Frontend apply/reverse instead take a module directory as `--basis` and a new parent directory as `--output`.

## Preserved limitations and history

This increment qualifies owning tracked F64 leaf/clone graphs and explicit gradients. It does not claim qualification for a live view as clone input, implicit scalar backward, no-grad clone publication, memory-format keyword behavior, arbitrary rank-N operations, or full PyTorch replacement. Existing native resource and geometry limits remain in force; the frozen population uses six-element tensors and depths through four.

All failed candidates are retained, including the original dispatch refusal, compiler/parser failures, the command-argument gate, the Half-only shape comparison mistakenly inherited by the first F64 structure, and the old public-result publisher refusal. Diagnostic interpretation operated only on copies of a privately owned native process's snapshots; it did not write native memory or substitute for native qualification.

The initial publication index retains its historical pending-archive state. The complete supplement is now under `artifacts/current_runtime/rankn_f64_tracked_clone_r43_v1/complete-r2/`, with `TRANSFER.json`, `VERIFICATION.json`, the full manifest in lossless gzip form, `RESTORE.py`, and `evidence.tar.xz`. Use the unchanged restorer with `--archive` and a fresh absolute output directory; its earlier `--index` attempt failed on the system temporary-file quota and remains preserved. Deduplication retains every selected original file and empty directory through the full member manifest. The original PyTorch installation and published V6 baseline ELF remain explicitly pinned external resources. `COMPLETE_ROOT_REVIEW.json` binds the independently read terminal result and publication inputs. The qualified runtime scope remains the owning tracked F64 rank-N Clone V8 scope documented above.
