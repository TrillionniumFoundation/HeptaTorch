# Portable exact-source Power collector: unified root-seed profile

This explicit successor selects the published unified root-seed profile for the existing finite I64 Tensor/Tensor power collector. It retains the complete original 37 recipes, three public forms per recipe, 111 primary calls, numerical and metadata comparisons, input-version checks, Owner checks, transport replay, stopped-process proof and failure retention.

The selected profile is `operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1`. Its producer package was published at commit `169082ef2a5984e5be0ee9ee2931680fa18f9ab4`. The previous a2bc profile and all previously published functional, controller and Actions packages remain fixed.

This package contains functional programs, a manual controller, complete inputs and static derivation/replay evidence. The actual Actions successor is a separate integration. It creates no actual-producer-selection.json and supplies no substitute successful CPU artifact.

## Complete source identity

The selected whole runtime is Git blob `86c827b0aca6be4d5d16339d5561e58e693a7b3c`, 14,699,158 bytes, SHA256 `a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12`. Its fixed counts are 4,230 functions, 43,460 blocks and 199,786 instructions. The producer keeps 53 compiled units, 44 original object comparisons, 22,463 external-call relocations and all original builder limits.

The selected build and input are `continuation/integrated_root_seed_profile_v1/build.py` and `input.json`, with blobs `65b261e0e5d5ca121a974bd6c77d16839705ff46` and `e76afc035407fe730a994985db8dc502dd8d6b36`. Their entire 118-file runtime closure is present. All fourteen Python client files are byte-for-byte the previous integrated power/Heaviside clients.

The original support reader correctly required 199,784 instructions for a2bc. Its successor keeps that equality strict and requires 199,786 for the root-seed profile. This precise count change is the only change inside the profile-read function. The other changed function is the functional preflight main, whose complete input-path literal now names the new namespace. The original CASE_PROFILE label stays `operator-inputs-gc-i64-tensor-power-v1`, preserving the source identity of the original case plan.

## Files and exact derivation

Functional programs and input live under:

`continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/`

Controller programs, input and review evidence live under:

`continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/`

The functional input contains 187 complete fixed runtime files, 90 Python files and 28,754,101 bytes, retaining all 174 previous functional runtime files. The controller contains 197 complete runtime files, 97 Python files and 29,106,989 bytes, retaining all 181 previous controller files. Its input itself is an additional checkout file, so the minimum current runtime checkout is 198 paths. The original 68 retained files remain a separate physical checkout domain.

The complete derivation records seven program routes, twelve exact literal replacements and both whole JSON input transitions. Every program is reversed to its complete published predecessor. Both predecessor inputs are recovered with their exact serialized bytes. Seventy of the 72 original top-level functions are unchanged, including all six native functions, all four reference functions, all ten functional parent functions and all 26 controller functions. Numerical, Owner, oracle-admission and stop-function bodies are unchanged.

`complete-derivation.json` is fixed at blob `a629ae79c83f8f4d59b1fa7e64270168240700b1`, 541364 bytes, SHA256 `4d411b096ed289fca3f13ed69d19051ce62c453c19882aea02086d868167c6d1`.

## Oracle and execution-domain contract

The exact CPU consumer remains `continuation/pytorch_portable_wheel_metadata_oracle_v1/consume_oracle.py`, blob `9b42bd25fcc8abe2531d15af534f15e9fa3424b2`, with original input `b9441cb0580a5f9f2abbd1f8a0ddcd1334469a1f`. Its nine positional run/read arguments remain:

```python
run_or_read_installation(
    repository, input_path, input_sha256,
    origin_path, origin_sha256,
    producer_checkout, artifact_root, artifact_archive, output,
)
```

The actual functions are `run` and `read_installation`. A successful installation run is followed by the separate complete initial read. Only that real readback and the complete original report can form the later oracle binding. The source commit remains `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; the declared CPU build version remains `2.15.0+cpu.frozen31a77fc9`. A real successful new CPU producer artifact is required for future selection and execution.

The only site-enabled process is the original Torch reference child, launched with `-I -B`. It imports the fixed producer definitions through bootstrap but does not call profile_read or read_source. Every complete HIA profile read occurs in the functional parent or native driver after the unchanged site=False bootstrap, under `-I -S -B`. No flags are synthesized and no producer SOURCE assertion is removed.

The actual consumer job stays `portable-pytorch-source-oracle`. The controller requires the ten original real GitHub context fields and forwards the original twelve public current-context variables where required. The native and reference children retain their original environment contracts. The existing parent-only portable-reader boundary is unchanged.

## Functional API

The actual parent functions retain seven positional arguments:

```python
run_or_read_complete(
    repository, input_path, input_sha256,
    oracle_binding_path, oracle_binding_sha256,
    profile_root, output,
)
```

The actual functions are `run` and `read_complete`. Native `run_native` and `read_native` retain:

```python
run_or_read_native(
    repository, input_path, input_sha256,
    profile_root, request_path, reference_output, output,
)
```

The profile reader retains four positional arguments plus the explicit profile keyword:

```python
read_profile(
    repository, input_path, input_sha256, profile_root,
    profile="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1",
)
```

The complete schemas and return structures are unchanged. The functional input SHA256 is `4445fc86dfabb18cd4e06660bb87acb2f6b942b6c463406b94401ce96634805d`.

## Manual controller and preflight

Run from the real current repository directory using actual CPython 3.12. All path placeholders below must refer to real independently acquired inputs and the exact current output roots enforced by the original controller.

```text
python3.12 -I -S -B continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/preflight.py
  --repository ROOT
  --input ROOT/continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/workflow-input.json
  --input-sha256 46d9f3add0d06339d3c739b9735d5dc2390efd4514d9c7b2983920a665d5532d
  --producer-checkout PRODUCER
  --retained-root RETAINED
  --artifact-root EXTRACTED
  --artifact-archive ARCHIVE
  --origin ORIGIN
  --origin-sha256 ORIGIN_SHA256
  --output PREFLIGHT_OUTPUT
```

```text
python3.12 -I -S -B continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/controller.py
  --mode execute
  --repository ROOT
  --input ROOT/continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/workflow-input.json
  --input-sha256 46d9f3add0d06339d3c739b9735d5dc2390efd4514d9c7b2983920a665d5532d
  --origin ORIGIN
  --origin-sha256 ORIGIN_SHA256
  --producer-checkout PRODUCER
  --artifact-root EXTRACTED
  --artifact-archive ARCHIVE
  --retained-root RETAINED
  --output CONTROLLER_OUTPUT
```

Internal run/monitor/branch modes, the emit mode, disjoint current run/attempt roots, two independently supervised preparation processes, separate complete initial installation readback, both functional phases and all original complete stopped readers are retained. The old 23 emission roles and single 2 MiB console bound are unchanged.

## Deadline accounting

All original inner phase caps remain unchanged:

| Phase | Seconds |
|---|---:|
| Complete HIA profile preparation | 4,200 |
| Portable CPU installation run | 4,200 |
| Separate initial complete portable read | 2,400 |
| Original functional run | 7,800 |
| Original complete functional read | 4,200 |

The preparation branch envelopes remain 4,320 and 6,720 seconds; the controller remains 18,900 seconds with its original 30-second grace. Original per-reference and per-native children remain 600 seconds. All profile/compiler/tool/report limits remain fixed by their original inputs.

The old manual input's 357-minute ledger is preserved as historical evidence. The already published actual metadata Actions contract supersedes that outer ledger: checkout 7, acquisition 24, preflight 6, controller 316, emission 1 and upload 5 minutes, totaling **359 within the unchanged 360-minute job cap**. Future Actions integration must retain that exact contract. This component does not create a workflow or revert acquisition to the older 20-minute allowance.

## Sealed static review and current qualification

`replay_review.js` loads the complete fixed reviewer and compares its entire pretty-printed result, including the final newline, with `complete-hosted-review.json`:

```javascript
await Function(entryRaw)()(IO, H)
```

The author executed the reviewer and then executed its independently fetched sealed entry. Both produced exactly the same complete finding: **2,208 checks, 207 logical whole inputs, 32,164,600 bytes, 205 distinct blobs**. All 197 current runtime files were read completely. The 2,227,036-byte original wheel catalogue was reconstructed from its four fixed physical parts and checked against all three complete identities; no direct large-blob fetch was used. Retained68 descriptors were compared in full, while their bodies were not reread during this component review.

This is source and interface evidence. Current CPython, HIA compilation, Torch, native numerical, artifact-selection and consumer-installation qualification remain pending. The original exact comparisons and failure gates determine future success on the newly built 86c827 image; no ancestor result is transferred.
