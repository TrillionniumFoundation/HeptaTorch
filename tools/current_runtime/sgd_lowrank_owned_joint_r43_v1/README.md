# SGD and low-rank owned-gradient source checkpoint

This capsule contains the complete 60-file HIA source, a separate exact 14-module Python client, the fixed independent Torch references, and executable cold-build and native qualification entry points for image `07060e1ea1787c7f68e0f03b2345c1a35be6f06c0c6343de95b93d297c7bea34`.

The native increment provides exact F64 SGD dispatch at operation 61130 and capability query 61000 while preserving operation 60130 for gradient mode. It retains the current history/selection validation paths, restores low-rank self-multiplication to the general operator path, admits the verified F64 view geometry in the public query, reports the supported SumBackward0 identity, and transfers never-public implicit gradient views to private ownership after successful root retention. Eleven existing whole functions change and five functions are added. The unchanged `native_targeted_grad_context_alloc` function moves from unit 01 to unit 17; all original 934 ownership positions remain unchanged.

The package also contains the independently qualified three-function no-grad/binary grad_fn increment. It does not contain the later F32 partition, ordinary-view refresh, CopyBackward, or F64 selection increments.

## Reproduce

From a checkout containing the committed exact-toolchain archive:

```bash
python3.12 -I -S -B tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/run.py \
  --repository "$PWD" \
  --output /absolute/new/sgd-lowrank-qualification
```

Use an absent output directory. The entry reads and checks every public package member, restores all source bytes, restores the exact committed compiler and Image16 linker, and performs 42 fresh compilations and one link. It checks every object, the complete image/runtime/manifest/link request, the ELF call census, the complete dependency graph, and all 14 original limits. The image has 3,974 functions in 42 units and 32,449 external calls, leaving 319 calls below the existing limit. No historical parent build is run.

The final client is returned in `build/ARTIFACTS.json` and lives in `build/client14`. The 60-file source retains its original 13-module source-side client for exact ancestry; the explicitly restored final 14-module client is used for every native test. The repository's default client is not replaced.

The same image executes these separately reported scopes:

| Scope | Required result |
| --- | --- |
| Original F64 SGD cases | 82/82, 11,287 recorded frames |
| Original scalar64 protocol cases | 25/25 |
| Original mixed 52-case comparison | Six SGD cases pass; 46/52 overall, six original partition failures retained |
| Frozen no-grad matrix | 156/156 |
| Frozen binary grad_fn matrix | 64/64 |
| Low-rank self-multiplication | 48/48, both backward passes, held prior gradient aliases, full physical observations and terminal release |
| Fresh native replay of those 48 cases | 48 new processes, 4,000 identical request/response frames, 196 complete owner snapshots totaling 79,337,024 bytes |

The owner comparison includes all 84 descriptor words and all eight live tables. Every final state must retain only the expected descriptor pages. The original 82-case trace check validates journal integrity; only the separately named fresh replay starts new processes to replay the original frames and compare entire owner buffers.

The public entry reuses byte-exact independent Torch references from the original recorded Torch executions. Semantic workers, numerical observations, recursive comparisons, error expectations, and lifetime assertions remain unchanged. Root 52's process-result recording is corrected by taking the result dictionary from `execute("native")[1]`; the full old program and reversible one-site change are retained. Root 220 changes only reference execution/path bindings, with the complete original comparer and inverse supplied.

## Inspect or build source only

```bash
python3.12 -I -S -B tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/build.py \
  --repository "$PWD" --output /absolute/new/sgd-lowrank-build
```

Add `--restore-only` to restore without native execution. `inverse.py --source <build/candidate> --output <new-directory>` restores all 60 parent files with exact bytes and modes, then reapplies the bounded whole-function changes and verifies every current byte. `INVERSE_INPUTS.json` contains the complete declaration/order bindings, whole-function before/after sources, owner move, and both manifests. `SOURCE_INPUTS.json` contains the exact source, client, tool, object, and image identities.

The committed tool dependency remains `artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz`, SHA-256 `1cc9148d69bab714fc0698a0c1f6bbf840072ff1950cecf79415c5e9043b7059`. The standard-library scripts perform strict archive framing, member, hash, and file-identity checks.

## Scope and retained failures

The six unresolved original mixed cases are F32 split-by-size, F32 split-by-sections, F64 split-by-size, F64 split-by-sections, F64 decreasing split indices, and F64 transposed chunk gradient-version observations. Their original complete observations and comparisons remain visible. They are not counted as passing cases.

The earlier 18 failing original SGD cases, the original 15 low-rank query failures, the incorrect physical-address decoder attempt, the later correctly observed 15 internal-seed lifetime failures, and the source-capacity/DAG failures are retained in the evidence history. The corrected physical decoder uses the public handle's owner-table slot and then the row's descriptor index, never the slot as the descriptor ID.

This checkpoint does not claim full35 qualification, full PyTorch parity, or promotion of the default entry point. The original 154-case suite, original 192-case suite, and 2130/14 suite were not rerun on this image. Earlier 154-case failures remain historical failures.
