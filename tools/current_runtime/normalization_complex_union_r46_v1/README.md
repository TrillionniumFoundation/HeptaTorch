# Normalization, Complex AD and high-rank F64: exact 18c union

This package reconstructs and qualifies native SHA-256 **18c2130be5bbe9b4411d7e5d1ccbbd42442d9c584f47d72a43c2384136130f7f**, 15,917,056 bytes. Its census is 4,171 whole functions, 46 native units, 64 source files, 21,568 ELF external calls and 14 active client modules. The actual public cold build used 47 compiler/linker processes and reproduced all 50 complete products.

## Actual results

| Gate | Actual public execution |
| --- | --- |
| Source reconstruction | Complete source64/client14, two stages, whole inverses and commuting query/client composition PASS |
| Cold build | 47 processes / 50 complete products; exact image PASS |
| Normalization | 494/494: 466 forward and 28 configuration cases |
| F32 | 333/333: consumers32, positions48, reductions32, partitions177, protocol30, stale14 |
| Complex AD | Original tracked scalar-multiply/full-sum 2/2 |
| Complex query matrix | Original 35 individual cases, 35/35 |
| Complex sum | Original 56/56 |
| Training | Original 8/8, checkpoint restart and replay |
| Composition | Original 52/52 |

These populations overlap; they are not a count of distinct supported operations. **Complex35 means 35 individual cases, not the original long 35-suite qualification.** That long 35-suite run is a separate ongoing task and remains pending in this frozen package. No result from the former f846 image is transferred.

The same exact 18c image also passed four independent original gates: F64 338 (all 338 and all 72 regression cases freshly executed), broad 2,130 numerical + 14 protocol, identity16 and Copy36. These four are archived qualifications from the structure controllers, not public reruns by this package. Broad retains all 23 phases, 358,756 compared fields, 2,134 sessions, 195,636 frames and 2,114 saved-frame replay cases. Identity16 has 1,016 fields, 1,950 frames, 80 audits and 16 replays, zero differences.

Private numeric qualification independently executed six populations on 18c: normalization494, F32333, Complex35/56 and training8/composition52. QUALIFICATION.json distinguishes their complete ten-group handoff, the four structure gates and the actual public executions.

## Source and dependencies

| Published parent | Actual main commit | Tools namespace |
| --- | --- | --- |
| Complete 4148 | 69a02b2bd445fe7c17d222e1ae22d384de5ba068 | tools/current_runtime/cumulative_union_4148_r46_v1 |
| Complex dense scalar AD | ff132e5ad3d0cee362e9bb671444cea1c356ce20 | tools/current_runtime/complex_dense_scalar_ad_r46_v1 |

Both matching artifacts/current_runtime namespaces are required. CONTRACT.json pins all 480 files in the four parent scopes. PARENT_PUBLICATIONS.json records their four Git tree identities; complete bytes and modes were independently read and trees recomputed. The source entry calls the unchanged published Complex reconstruction, which restores all complete 4148 archives. Parent payloads are reused rather than duplicated.

Stage 1 replaces two whole functions: f64partial_saved_failure_source_r46_v1 and r41_selfmul_saved_check. Stage 2 replaces six: classndlog3613_backward_exp, classndlog3613_eligible, classndlog3613_forward, classndlog3613_lane, native_softmax_exact_group and publicinspect_typed_body_v1. All before/after functions, affected unit prefixes, manifests and original proofs are included. The other 4,163 bodies are unchanged; no new function or unit is added relative to Complex. All existing owners, ABIs and 14 limits remain intact.

The three active client changes are _functional.py, _tensor.py and nn.py; the other 11 modules are unchanged. Complete base, union, normalization and merged files are included. Both query/client edit orders are actually computed and agree. Public node codes 20/21 identify normalization nodes without modifying the Complex Tensor class.

Public reconstruction reverses both source stages, reconstructs the complete Complex parent source64/client14, and independently rebuilds union64, normalization62 and highrank62 with all three client14 inverses. The published Complex entry retains its complete inverse to 4148.

## Reference and numerical boundaries

Normalization uses the complete frozen actual Torch 494 report. It does not rerun those 494 Torch cases; it freshly checks Torch build/CPU metadata and executes all native cases. The original comparison bytes match exactly: 45,614 bytes / b1381225f10a8b952a1002672e96c8be37fb000933d1d87046488d946735b10e. Public native execution contains 466 sessions, 63,813 wire frames and 1,711 owner/replay reads. Only the PLAN owner helper path is relocated, with a whole-byte inverse; worker, comparator, case order, data and policy are unchanged.

Complex35 uses complete frozen actual Torch observations. Complex2 executes fresh Torch controls. Complex56 retains its exact baseline/candidate/Torch controller. Training8 and composition52 execute actual Torch controls and complete replay. All native computation remains in HIA; Python is the API/transport, with no Torch or NumPy numerical fallback.

Normalization retains the fixed Torch CPU/AVX512 build. F32333 and Copy36 retain original avx2. F32333 uses the original 57 client generation's 14 modules, separately bound from the current active client14. Original tolerances, NaN/finite/Inf/signed-zero policies, deadlines, owner predicates and replay are not altered.

## Run from a complete checkout

Use absolute paths, fresh outputs outside the checkout, the complete parent scopes, and exact compiler/linker/interpreter identities. The entries fail preflight if an expected dependency is missing. They do not fetch or substitute numerical backends.

```sh
repo_dir=/absolute/path/to/HeptaTorch
output_root=/absolute/path/to/fresh-union18c-run
package_dir="$repo_dir/tools/current_runtime/normalization_complex_union_r46_v1"
compiler_path=/absolute/path/to/stack-module-compiler
linker_path=/absolute/path/to/stack-linker-session
native_python=/absolute/path/to/native/python3.12
torch_python=/absolute/path/to/oracle/python3.12
torch_package=/absolute/path/to/oracle/site-packages/torch
mkdir "$output_root"

python3 -I -B -S "$package_dir/reconstruct.py" \
  --repository "$repo_dir" --output "$output_root/source" \
  --source-inputs-sha256 a2d8afff449e405a60992e326125b802408b41193b96fbe7cc7eb43ef83cac70

python3 -I -B -S "$package_dir/build.py" \
  --source "$output_root/source/candidate" \
  --client14 "$output_root/source/client14" \
  --compiler "$compiler_path" --linker "$linker_path" \
  --output "$output_root/cold" \
  --source-inputs-sha256 a2d8afff449e405a60992e326125b802408b41193b96fbe7cc7eb43ef83cac70

python3 -I -B -S "$package_dir/run_normalization.py" \
  --source-directory "$output_root/source" \
  --native "$output_root/cold/native/heptatorch" \
  --torch-python "$torch_python" --torch-package "$torch_package" \
  --output "$output_root/normalization494" \
  --execution-inputs-sha256 5ff78a39414c9bd0508242ab682d2fc109876c28167954593fbf2b031ac90032

python3 -I -B -S "$package_dir/run_f32.py" \
  --source-directory "$output_root/source" \
  --native "$output_root/cold/native/heptatorch" \
  --torch-python "$torch_python" --torch-package "$torch_package" \
  --output "$output_root/f32-333" \
  --execution-inputs-sha256 04fc55950a0497054b6f723f083031b6dc5bdc7a498c0367abd9a92df43f83a7

python3 -I -B -S "$package_dir/run_core.py" \
  --source-directory "$output_root/source" \
  --native "$output_root/cold/native/heptatorch" \
  --python "$native_python" \
  --torch-python "$torch_python" --torch-package "$torch_package" \
  --torch-source "$torch_package/optim/sgd.py" \
  --output "$output_root/core" \
  --execution-inputs-sha256 65b85b796d0d42f6851dd4afadd379205b3168b55e68215b949405fb24ffaf73
```

These named indices are byte-identical to those used in the actual public runs. Final INPUTS.json additionally pins all package files; entries also support --inputs-sha256 for that final complete index. The exact executed argv and actual machine paths are recorded in QUALIFICATION.json. The actual outer interpreter was /usr/bin/python3; original native API and oracle interpreters remain separately pinned.

## Complete evidence and failure retention

```sh
python3 -I -B -S "$package_dir/materialize_evidence.py" \
  --repository "$repo_dir" --output "$output_root/evidence" \
  --archives-sha256 ce81b40442a39673146d5ed9d18ae3338f262289554a3bdc4d1736f92c0e9d5d
```

The UTF-8 base64 parts hold at most 524,288 decoded bytes each. Every encoded part, decoded part, whole archive and original member has exact size/SHA-256; every member also has its original mode. Both archives were actually restored to a fresh output. The final seal independently reread all 58236 files / 899530563 uncompressed bytes and modes; EVIDENCE_RESTORE.json records the authoritative result.

The private archive contains the complete frozen numeric union and four-gate structure trees, original bindings, source stages, cold products, gate frames, owner observations, replays, failures and captured H authorities. All 37,499 files / 574,167,287 bytes in the numeric evidence index are included. The structure index overlaps that set and is not added as a separate disjoint total.

The public archive contains complete source/parent receipts, cold products and every actual public gate's complete execution evidence and H stdout/stderr. Duplicate reconstructed source/client copies and previously archived parent trees are omitted from this archive; exact reconstruction still requires their complete pinned published inputs.

The first union source failure remains unchanged with its exit-one authority and full stderr. The original normalization 0/494 and 467/494 reports are copied unchanged. Their full frames, owner/replay records and cold products remain in normalization_modules_r46_v1, published at b957aef4fcb4571dc28654e3d01b525e4b26c567. FAILURE_HISTORY.json pins that complete package and its archive manifest. Earlier 4148/Complex failures remain in the complete parent archives. No failure is reclassified as PASS.

The package proves the fixed populations and transformations described above. It does not prove all normalization inputs, all Complex AD operators or the long original 35-suite run. No result is transferred to another image and no default profile is promoted. The whole production registries remain 0/2,590 native, 0/688 derivative and 0/17 subsystem at this checkpoint. A complete PyTorch rewrite is not claimed.
