# Qualified F64 clone chains on one native image

The new native implementation closes the observed second-clone refusal for the tested scalar and two-element F64 cases. Both public clone entries now support the tested two- and three-edge chains, propagate gradients through every edge, preserve retained gradients, and keep the graph alive when public parents are released first.

The old strict2725 image returned status 7 for four second-clone requests. Those complete failure observations and their raw replay remain preserved. The new image passed all 12 chain cases and the unchanged original two single-clone cases, each followed by a complete replay of the recorded native frames and Owner bytes.

## Actual results

| Population | Cases | Backwards | Allocated-prefix rollbacks | Frames | Owner reads |
| --- | ---: | ---: | ---: | ---: | ---: |
| New clone chains | 12 | 36 | 134 | 2,466 | 6,476 |
| Original single-clone gate | 2 | 6 | 16 | 294 | 778 |
| Same native image total | 14 | 42 | 150 | 2,760 | 7,254 |

The two populations used separately collected actual Torch references. The chain population has 48 observed backward/clear events; the original population has eight. Each reference process used the fixed Torch 2.15.0+cpu build, AVX2 dispatch and one thread. The original complete loaded-member hashes, process maps, source capture, streams and gzip EOF checks remain in the readers. This package does not claim a fresh read of the entire installed wheel or every installed file.

For the chain population, scalar cases use implicit seeds and vector cases use externally held explicit seeds. The cases cover depths two and three, with no retained nonleaf gradients, only the root retained, or every clone retained. Every case performs three backwards with `retain_graph=False`, clearing gradient bindings before the third. Expected data, layouts, Version values and object identity relationships come directly from the actual observations.

## Graph and ownership checks

The new gate checks every clone's actual op17 descriptor and parent index, independent Storage and Version, public visibility, incoming graph references, gradient bindings and retained flags. It reuses the original complete 84-word descriptor and eight-table Owner model byte for byte.

Each clone allocation, each backward, each clear and each graph-node release is followed by an unknown-command prefix test. Every such transaction must return the original refusal status and restore all observed Owner bytes. Public parents are then released before their children, with full table and reference-count checks after each operation. Old published gradients and explicit seeds remain independently readable after graph release; all declared objects must be reclaimed at the end. The pure readers reproduce every recorded result and stream exactly.

The original two-case gate uses a binding-only adapter. Its nine source files, including its numerical engine, Owner model, reference reader and native/replay driver, remain unchanged. The adapter performs the entire original cold-artifact read and additionally binds the observed successor source, ELF and complete cold reports.

## Exact artifacts

- Complete source: 9,002,237 bytes, SHA256 `116b521a347bafadfec06b800b54023117ded0d8373d8aba1b4107321f762e32`.
- Native ELF: 10,420,224 bytes, SHA256 `9599528824a4dd0a989108619718a00d5e7f8d8cac8d3acb8c6e79bb0106a441`.
- Native build: 53 fresh compilation units and 54 complete compiler/linker processes, with no reused objects.
- New-chain native report: SHA256 `42b69db8ad61d52da1487469241a2380b6eb1f4f40f99e4e8ad6282f16b33ae6`.
- The complete compact result and physical report identities are in [native2733-v1.json](evidence/native2733-v1.json). The complete native build report and producer freezes are adjacent.

The cold build took 36.04 seconds and allocated 84,549,632 bytes. The new native and replay stages took 28.25 and 31.52 seconds; the original two-case stages took 17.92 and 21.36 seconds. Each bounded stage retained the original startup requirements of 900,000,000 bytes free disk and 2 GiB available memory, with continuous reserves of 512 MiB disk and 2 GiB memory. All actual guards passed.

## Reproduction and scope

Use the production composer and cold builder in `tools/current_runtime/f64_clone_chain_v1`. The new driver accepts:

```sh
python3 -I -S -B tests/f64_clone_chain_v1/run.py \
  --mode native --binary /absolute/build/native/heptatorch \
  --build-report /absolute/build/native/build.json \
  --parent-source /absolute/strict2725/aggregate.hepta \
  --reference /absolute/fresh-chain-reference --output /fresh/native-output
```

Replay uses `--mode replay` with the same inputs and `--evidence /absolute/native-output`. The unchanged original population runs through `tests/f64_clone_chain_single_v1/run.py` with its own fresh two-case reference.

The observed execution lock records the actual completed cold build; it was not populated before the ELF existed. All 49 new-gate producer files and all 52 same-image single-gate producer files were checked before and after execution.

The qualified chain layouts are rank zero and rank one with shapes `[]` and `[2]`. This result does not grant qualification for higher ranks, deeper chains, view or arithmetic parents, empty or noncontiguous chain inputs, allocator exhaustion, higher-order differentiation, other dtypes, other devices, or a complete PyTorch rewrite. The native source admits a wider bounded leaf domain, but that source admission is kept separate from these executed numerical results.
