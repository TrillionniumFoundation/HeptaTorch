# Private-import authority successor for the existing portable Power collector

This is an explicit SOURCE-only successor of the existing portable root-seed Power functional collector, manual controller and Actions launcher. It selects the fixed private-import producer, consumer and acquisition authority. It creates no producer selection and no GitHub workflow, and it does not activate a run.

## What changes

The functional, controller and launcher code now use these separate namespaces:

- `continuation/i64_tensor_power_v1/portable-private-import-functional-v1/`
- `continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/`
- `continuation/i64_tensor_power_v1/portable-private-import-actions-v1/`

The functional input binds producer `d649840933d8334e7faee9e35b6328d4d2ea5978` and producer input `411ce82094d1bba20a6b6cadcca00aa598fc5cc4` together with consumer `8e2f00a3b96960d4c5bd74cbebd21f9613371277`, consumer input `dd2faa43470f90edf634f1100146e6b63f27bf53` and common `25b4e00a48eea22b06d83030c3d609793e1d5f9a`. The original bootstrap still requires exact equality between those roles and the consumer's producer roles. The launcher now requires the exact stopped checkout status `PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT`; the producer input has 25 complete files and its checkout has 27 files.

The predecessor reference scan resolved every truthy Torch `__file__` as an ordinary physical path. The frozen `torch.classes` and `torch.ops` objects have owner-class filename sentinels, so that scan is incompatible with the verified private-import authority. The correction changes only the complete final scan in `reference.main`: it loads the fixed original `ba97397e078780006005dcb1ecfd90f7d44bac8d` probe from the full functional closure, proves that the probe equals the selected consumer's producer probe, and calls its unchanged `imported_origins(torch, installed, report)` function.

That original function validates the registered object, exported owner object, exact class, class sentinel, absent physical loader origin, all three frozen physical owner files and every remaining ordinary private file path. It does not accept a namespace merely because its name is familiar. The original numerical loops, comparisons, installed interpreter, before/after file identities, environment equality, failure retention and cleanup remain intact. The original report keeps `imported_torch_modules` and also retains the complete synthetic/owner-origin evidence.

The six superseded intermediate execution/input files and their complete derivation are retained under `before-private-origin-scan-v1/`. They are historical source material only. No qualification is transferred from that intermediate structural review.

## Unchanged workload and execution boundary

The original complete 37 I64 Tensor/Tensor recipes and method/function/operator forms still require 111 calls. The integrated86 source profile, all 14 client identities, the original native values/shape/stride/dtype/version comparisons, Owner release gates, complete transport, stopped process trees, failure paths and full readback requirements are unchanged.

Only the existing reference child is site-enabled. The ordinary parents, SOURCE/profile readers, native worker and preflights retain their original CPython 3.12 `-I -S -B` requirements. The reference uses the real installed interpreter with the original `-I -B` command.

No HIA source, protocol population, memory population, numerical population or tool limit changes in this package.

## Complete dependency declarations

| Layer | Original descriptors retained | Current files | Python files | Declared whole bytes |
| --- | ---: | ---: | ---: | ---: |
| Functional | 187 | 207 | 106 | 29,407,080 |
| Controller | 197 | 220 | 115 | 29,880,040 |
| Actions launcher | 208 | 239 | 126 | 30,449,388 |

Each input is reconstructed as an exact path union with complete four-field identities. All original descriptors remain present. The 68 retained files remain fixed to commit `fbacd3681ba12533e41ee1aba2cfc664490a526b`, tree `60bdafdc7482e1fbdfa37f2077446ba664e59023`, totaling 17,070,606 bytes.

The author verifies the small changed programs, exact predecessor programs/inputs, necessary authority interfaces and complete descriptor unions. This is not a replay of every 30 MB runtime body. Runtime admission still performs its original complete physical reads and Python compilation.

## Limits and time budgets

All original per-stage limits remain unchanged. The functional run/read caps are 7,800/4,200 seconds; the portable consumer run and separate initial full read are 4,200/2,400 seconds. The controller remains 18,900 seconds with its original 30-second stopping grace.

The actual Actions budget remains 7 + 24 + 6 + 316 + 1 + 5 = 359 minutes within a 360-minute job. The old 357-minute manual-controller ledger is retained only as the original historical field; it is not used to reduce the actual 24-minute acquisition step. Complete budget objects remain equal where the original program requires equality.

All 415 emission roles, 239 priorities, their order and the shared 2 MiB console bound are unchanged. The extra import-origin fields live in the existing reference report. No duration or output-size fit is claimed before an actual run.

## Future invocation

The unchanged launcher CLI is:

```text
python3.12 -I -S -B workflow.py --mode acquire|retained|preflight|execute|emit \
  --repository ROOT --input ROOT/continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow-input.json \
  --input-sha256 a3ebc8d61aa43a5db7a85faa6a7a0478e54320907a68175cee7f62b5418a2182
```

The exact controller, preflight and functional argument lists and all final pins are in `HANDOFF.json`. A later workflow must preserve job `portable-pytorch-source-oracle`, the actual public context, independent directories, acquisition-only credentials, all original supervision and complete stopped reads.

The only future selection path is `continuation/i64_tensor_power_v1/portable-private-import-actions-v1/actual-producer-selection.json`. No file is supplied at that path. A real successful producer request and full metadata/ZIP/content verification are required. This package neither downloads an artifact nor fabricates an origin or installed oracle.

## Review and qualification

The final author entry is `replay_review.js`, API `Function(entryRaw)()(IO,H)`. It independently reconstructs the three complete inputs, checks 13 full source literal replacements and 129 JSON field operations in both directions, checks all 99 top-level definitions and all retained intermediate images, and validates the selected live probe and nine-argument portable reader interfaces. Its complete sealed result is 5,573 checks over 55 complete UTF8 files totaling 3,738,660 bytes.

No CPython, Torch, native HIA, download, acquisition, functional execution, workflow activation or ref mutation was performed for this source package. Every actual qualification remains pending. The independent peer is recorded separately in READY when available.
