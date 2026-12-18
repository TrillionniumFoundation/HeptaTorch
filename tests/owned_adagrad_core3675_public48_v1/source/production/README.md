# Complete shared core3675 with corrected spatial log-softmax source

This source combines the existing complete core3670 with the three arithmetic function replacements and five helpers from the corrected N-D3618 source. Every other complete core3670 function body is unchanged. The six original component stages retain their exact predecessors: Saved3595, the two NaN corrections, N-D class-index CE/NLL, L1, Adagrad, and typed metadata with cumsum. MSE is not included.

The new composer executes the complete original core3670 composer and the complete corrected N-D3618 producer. It preserves the original five shared-core controls, nineteen inherited N-D controls, sixteen new N-D controls, and three final integration controls. The final 3675 aggregate is directly reversed byte-for-byte to all ten endpoints: Saved3595, NaN3595, N-D3613, L1-3602, Adagrad3633, cumsum3604, metadata3607, prior core3646, prior core3670, and corrected N-D3618. The complete original dense parser, SSA checks, call ABI and module DAG checks are applied to the final source.

The source-only entry uses the same complete Saved3595 input:

```sh
python3 -I -S -B tools/current_runtime/combined_core3675_v4/compose.py \
  --parent build/weighted-rmsprop-saved3595-source/aggregate.hepta \
  --output build/combined-core3675-source
```

`basis-core3670/` contains all 53 unchanged production source files from commit `cf529091715ada0e37ba7e3ddd93c83af5d00138`. `basis-nd3618/` contains all 22 unchanged mathematical source files from commit `0a6545ea0fb1ef1b71701b364efc5c1212d94da4`. Both complete source populations and their internal manifests are pinned. The new source manifest includes all 87 files needed by the complete production builder.

The original capacity-aware partition adapter is unchanged. It retains all aggregate bytes, complete function bodies, original topological order, complete outer source checks, eight frozen builders and every original limit. It accepts at most 32,768 external call sites, matching the original linker's before-add capacity check. It chooses the smallest number of legal source units that meets this limit, then the lowest external-call count at that unit count. Source call counts remain distinct from actual linked-object relocation counts.

To check the complete build-source inverses without compiling:

```sh
python3 -I -S -B tools/current_runtime/combined_core3675_v4/verify_build.py
```

The unchanged eight-builder root for a later paired build is `tools/current_runtime/combined_core3675_v4/basis-core3670/frozen-builder`. `build.py` and `resource_build.py` retain complete reversible derivations from their core3670 predecessors, and execute all six inherited builder inverse checks plus the two new inverse checks. The original supervisor, resource implementation, compiler/linker pins, source and object bounds, image and stack limits, 1200-second phase budgets, and 3600-second resource budget remain unchanged. Both builds must be fresh, all complete products and modes must match, and every original process and resource predicate must pass.

This package grants source qualification only. The original core3670 link failure and N-D3613 numerical comparison failure remain preserved. A successful donor build or numerical test does not qualify this combined image. Its paired build and the unchanged public reference matrices require their own actual results. The original 14-field/Owner qualification remains open.
