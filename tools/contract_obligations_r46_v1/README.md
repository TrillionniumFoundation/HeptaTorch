# Frozen PyTorch contract obligations

This tool inventories every frozen native declaration, derivative declaration and subsystem gate against the complete published fa36 HIA source and public Python client. It does not execute a tensor runtime or register acceptance verifiers.

The full ledger remains **0/2590 native, 0/688 derivative, 0/17 subsystems; HOLD**. The published 3,050 behavioral cases retain their bounded package scope. A matching Python or HIA name is a source candidate, not proof of a dispatcher route, overload implementation or full contract.

## Inputs

`LOCK.json` binds the five repository inputs by complete bytes, SHA-256 and Git blob identity, and binds the restored package index and metadata. All 82 source files and all 14 client files are read and checked before analysis. The source manifest binds the aggregate and each of the 64 units.

The source package is published at commit `5d8df0e05c6b1ab62f889910bfc29494302a4ff9`. Its portable cold-build entry and reconstruction instructions are in [the source CI directory](../ci/ordinary_f32_tanhshrink_elu_shrink_softsign_rebuild_r46_v1/README.md). After that gate reconstructs the package, pass its `restored` directory here.

```sh
python3 -I -B -S tools/contract_obligations_r46_v1/build.py \
  --repository /path/to/HeptaTorch \
  --package /path/to/source-ci-output/restored \
  --output /path/to/new-obligation-snapshot
```

The output directory must be new. No network access, PyTorch import, native execution or registry mutation is performed.

## Output

- `snapshot/CONTRACTS.json` points to ordered, byte-bound shards containing all 3,295 records. Each retains its complete original record and exact declaration or gate identity.
- Native and derivative records parse overloads, positional and keyword arguments, defaults, optional/list types, alias annotations, mutation and out arguments. Remaining semantic obligations stay explicit.
- `snapshot/SOURCE_CATALOG.json` indexes complete source files, unit-qualified HIA definitions, Python AST definitions and statically resolved export bindings. It points to bounded JSON shards for definitions and call sites.
- `snapshot/SUMMARY.json` reports inventory counts without changing qualification.
- `VALIDATION.json` records parser, rebinding, source-pin and lossless-inventory validation.

HIA definitions retain their owner unit; identical names in different units remain separate. Python imports, assignments, conditional bindings and cyclic aliases are handled conservatively. Calls are AST or HIA source observations. Module and class suite definitions are indexed; nested function and lambda bindings remain unresolved. Dynamic method binding and dispatcher semantics remain unproven.

This inventory supplies concrete work items for the rewrite. Full qualification still requires the independent, exact-contract verifiers specified by the existing acceptance engine. The engine and all original denominators are unchanged.
