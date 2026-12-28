# Integral-leaf gradients, backward diagnostics and graph request composition

This is the complete SOURCE composition on the repaired `0ebe6356…` parent. Its actual source index is `ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243`.

## Product changes

- `gradient_get_public` admits the existing narrow integral dtype codes 9–12 to the no-gradient query route, retaining the public handle resolver, rank interval 5–64 and zero gradient/requires/binding/error guards. Exactly one complete HIA function changes, adding six instructions.
- Both complete tensor clients include the published post-forward diagnostics and status-5 correction. The physical backward query uses the half-only restriction for status 2.
- The graph-owned request method keeps the session lock and closed-session cleanup while relying on the existing per-frame graph synchronization. Both orders of the complete diagnostic/graph composition produce identical full modules. The other 26 client files stay byte-identical.

## Actual SOURCE result

The actual run exited zero in **80.5262597539986 seconds** under the original observed **180-second / 2-GiB** profile. It checked all original 64 units, 14 limits, ABIs, imports/exports, ordered calls and the complete dependency graph.

The resulting aggregate has **4,459 functions, 44,324 blocks, 211,201 instructions and 25,193 external calls**. All 4,459 aggregate and 4,487 unit function instances pass the original SSA-2047 and complete CFG checks. The aggregate runtime is **15,647,368 bytes**, SHA-256 `bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff`.

The complete original Owner and adjoint models were replayed with the exact changed baseline identities. Their full semantic records remain equal. The complete getter model reproduces all **4,640 states and three rejected mutations**. The client replay reproduces **160 original cases, 480 backward calls per client, all 1,428 original error fields and 216 incremental field corrections per client**. The unchanged graph model passes **40 comparisons and four rejected mutations**.

The getter model uses its declared external callee contracts; the diagnostic and graph models use their declared modeled transport. Native cold compilation and semantic regression for this new combination remain distinct gates. The earlier `afcab5cd…` cold result belongs to the unmodified `0ebe6356…` source.

## Portable complete inputs

`portable-parent/` contains all **110 original parent files / 32,814,725 original bytes**, including the complete aggregate runtime, all 64 units, the builder and both complete clients. The original source-index bytes are retained. Nine ordered base64 parts carry one complete zlib archive, with transport, compressed, decoded and per-member identities.

`controls/` contains the entire frozen control closure and published component source/models. `actual-source/` and `actual-execution/` preserve original raw records; timestamps and integer fields are not reserialized. `ARCHIVE_SCOPE.json` identifies the large generated inverse/CFG/SSA/model proof files retained at their original pinned locations. A fresh complete SOURCE replay produces these proof files again.

Verify the checked-out package without launching a compiler or native image:

```sh
python3 -I -S -B tools/current_runtime/integral_leaf_diagnostics_graph_source_r47_v1/READ_PACKAGE.py
```

Create a fresh independent input directory:

```sh
python3 -I -S -B tools/current_runtime/integral_leaf_diagnostics_graph_source_r47_v1/READ_PACKAGE.py --materialize /tmp/heptatorch-integral-source
```

The reader returns the exact fresh SOURCE CLI using that directory. The frozen historical operator configuration retains its original paths as execution evidence. A new SOURCE execution needs a new observed resource record; materialization alone is an input verification.

The first input-preparation attempt ended at its 60-second alarm after 88 complete files. Its original controller, inputs and terminal observation remain under `failures/`. The create-only continuation verified all existing bytes and completed all 110 inputs in 0.9531856109970249 seconds. The product SOURCE gate then passed on its first execution.
