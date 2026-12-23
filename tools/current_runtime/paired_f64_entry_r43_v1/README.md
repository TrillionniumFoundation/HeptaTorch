# Paired F64 source60 direct build

This entry restores the complete frozen paired F64 source and runs one fresh native build. The source capsule contains exactly 60 files: the complete runtime, all 42 compilation units, the original source checker/builder and stack inspector, and the qualified 13-module ACK client with its input index.

## Build

From an existing HeptaTorch checkout containing the committed toolchain archive:

```sh
python3 -I -S -B tools/current_runtime/paired_f64_entry_r43_v1/build.py \
  --repository "$PWD" \
  --output "$PWD/build/paired-f64-r43"
```

The output directory must be new. The entry verifies the complete source capsule, restores the exact committed compiler and Image16 linker, runs the original whole-source checker, then runs the unchanged cold qualification driver. The native build uses 42 compiler processes and one linker process. It preserves all 14 limits and checks the actual ELF external-call census of 32,396, leaving 372 calls under the 32,768 limit. Every compiled object, the linked image, runtime, manifest and complete link request must match the fixed expected bytes.

The successful machine-readable result is `OUTPUT/ARTIFACTS.json`. Its `binary` and `client` fields identify the exact image and isolated client directory. The image is `OUTPUT/cold-qualification-v1/cold1/heptatorch`; the client is `OUTPUT/candidate/client`. The source is `OUTPUT/candidate`.

To restore the same complete source without executing native tools, add `--restore-only`. An optional `--inputs-sha256` binds the exact published entry index. Both modes verify the package membership and all file bytes.

## Fixed source and tools

The aggregate contains 3,969 HIA functions in the existing 42-unit layout. The full source60 occupies 26,994,982 bytes and is represented by 28 base64 chunks of one deterministic XZ-compressed USTAR archive. No historical parent build is run.

Expected linked image:

- Bytes: 15,073,280.
- SHA-256: `b5e1f0eded3db4fcc508caad20c828ec5d94275fb078d1fe01977f9bbb2393e1`.
- Runtime SHA-256: `dd0bd789310b9f7024eb33324f00d13a6e2e48440eac38ecda8f0922196cc7f5`.

The exact compiler and linker are restored by the unmodified public `rankn_f64_entry_r41_v1/restore_tools.py` implementation, included here as `restore_tools.py`. Its source identity and the committed archive identity are in `SOURCE_INPUTS.json`. The archive is `artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz`. The tool restore verifies all four archive members and writes only the two fixed tools. Every source, tool, input and accepted output is checked with its complete bytes and nine stable filesystem fields.

## Qualification boundaries

The entry performs source restoration and native build verification. It does not execute semantic regressions or promote the repository default entry.

The frozen source has separate actual qualifications for the unchanged original layout16, boundary24 with complete 84-word descriptors/eight tables/raw owner replay, the original192 and original2130 plus14 protocol controls. The original154 remains **142 PASS / 12 FAIL** because twelve prior unsupported-operation assertions now succeed. Those failures are retained. A separate derived32 program uses the independently captured original actual Torch4 and new actual Torch8 to qualify the exact new admissions, with every other numerical and error predicate preserved; the other122 original cases remain unchanged. This distinction is retained in the paired handoff and must remain visible in downstream qualification.

The capsule supplies its own frozen ACK13 under the new output directory. The current repository default client has 14 modules, including `_functional_partition.py`; this entry does not replace it. Qualification of that live client, full35, default promotion, and broader paired nonleaf error side effects are separate tasks.
