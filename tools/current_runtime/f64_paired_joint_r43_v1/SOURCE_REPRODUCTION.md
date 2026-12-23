# Exact R42 to combined R43 source and native build

`reproduce.py` and its adjacent `combined-inputs.json` reproduce the final combined source directly from the pinned R42 basis. The entry executes the already published, pinned nine-function producer, then applies the sibling and pair changes from complete HIA function bodies. It does not execute either legacy sibling or pair producer.

The entry requires unoptimized Python with `-I -S -B`, absolute normalized paths, unchanged regular-file inputs, and a fresh output directory outside every input. No source downloads or historical binary execution occur. The compiler and linker are supplied externally and checked against their original identities.

```sh
python3 -I -S -B reproduce.py \
  --repo /absolute/HeptaTorch \
  --basis /absolute/r42-nograd-source \
  --sibling /absolute/HeptaTorch/tools/current_runtime/f64_paired_joint_r43_v1/sibling \
  --pair /absolute/HeptaTorch/tools/current_runtime/f64_paired_joint_r43_v1/pair \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --client /absolute/original-client-root \
  --output /absolute/fresh-output
```

`--repo` supplies `tools/current_runtime/f64_semantics_joint_r43_v1`. The sibling and pair capsule paths may be relocated; their required relative members and complete byte identities are listed in `combined-inputs.json`. The client root must contain the pinned original fourteen-module `heptatorch/` package. Omitting `--client` skips the independent client derivation. `--source-only` skips compilation and linking.

The successful outputs are `source9/`, `source-sibling/`, final `source/`, optional final `client/`, and `native/`. The entry writes `reproduction.json` throughout execution and leaves a failure record if a check fails. It never executes the produced numerical runtime and never transfers historical qualification.

## Executed result

The entry completed at `/home/agent/r43-combined-reproduction-review` with 43 fresh compiler processes and one fresh linker process. The complete source has 3,968 functions, 43 units, and 32,179 external calls, leaving 589 under the unchanged 32,768 limit. All fourteen original compiler/linker limits remain enforced.

| Product | SHA-256 |
| --- | --- |
| Final aggregate | `0e8b4039224e1e887e9ddeb027fedb8d6f65ef5e0d0244f2ed6b15aedc09f644` |
| Final manifest | `aa3c3d64bbb39dbe742b55323d94211b83c7799da853f4ce09f863d1fc97d8b8` |
| Final native image | `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c` |
| Final fourteen-module index | `94f42402fa8b9d033575542d5573daf953ec83029817e83dc5ca0a12c5f84c0d` |

Every aggregate and original compilation unit is inverted byte for byte at each stage. The pair stage adds three functions and moves exactly four complete functions into one added unit. The sibling-owned backward body remains unchanged in the pair stage. Both sibling and pair manifests have complete byte inverses; an additional independent check recorded the nine-function manifest inverse to the pinned R42 manifest. The client has a complete fourteen-module inverse across both stages, and only `_native.py` and `_tensor.py` change.

Persistent execution records are `evidence/source-reproduction.json`, `evidence/reproduced-native-build.json`, and `evidence/source9-report.json`. `evidence/promotion-audit.json` binds the inspected repository files and records the separate first-stage manifest inverse. No additional numerical tests were run for this source/build audit.

## Remaining default-promotion requirement

At reviewed commit `c8f90e30c9e7c2213f5a69eea8a638000cd48207`, `make all` still selects the canonical 800-function, 15-unit profile. A separate `native-current-build` target selects the 3,844-function retained-800 profile. They are distinct targets.

The active qualification coordinator and admission reader bind the canonical source, image, manifest, original inventories, and source inverses. Admission of this combined image therefore requires an explicit reviewed successor profile and fresh execution of the inherited 35 groups / 16,365 cases, the separately linked Generator131 probes, and the additional 1,124-case / 1,175-session public-F64-view gate, preserving their original oracle, provenance, resource, ownership, error, and complete-stream checks. This combined build and the other agents' finite final-client populations do not replace those requirements. The old `db017...` / `9eed...` records describe a different source/image pair and cannot qualify this final image.

The full-acceptance ledger remains `HOLD`: eleven subsystem gates are in progress and six are open. It lists 2,590 native declarations and 688 derivative declarations. This increment does not close a full subsystem gate or the complete PyTorch rewrite.
