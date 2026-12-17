# Integrated native rounding and mixed-dtype joins

`build.py` composes the native rank-N rounding and join-promotion packages on
either exact common2019 or exact chain2414. It optionally adds the legacy F64
trunc signaling-NaN repair. The default remains common2019 plus the two rank-N
extensions: 2,035 functions. Selecting chain2414 and the legacy repair produces
2,431 functions without removing the chained AsStrided implementation.

All tensor operations execute in the compiled HIA ELF. Python composes source,
invokes the pinned native compiler/linker, and runs independent test drivers.

## Exact sources and native images

| Profile | Functions | Complete aggregate SHA256 | Native ELF SHA256 |
|---|---:|---|---|
| common2019 base | 2,019 | `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6` | Existing base is checked by its original build records |
| common2019 + rounding + join | 2,035 | `f6e1717ea1c350e843e800a4283362e6fcb73a3d99375fad1894b7f673cbedc2` | `10f8f5001a0d4f67c67c0fa7c97de98c5431a4a37547e402a0ce5baefcc5d8b3` |
| chain2414 base | 2,414 | `140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7` | `862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80` |
| chain2414 + rounding + join + legacy F64 repair | 2,431 | `dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d` | `2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2` |

The 2,035-function build compiled 37 units. The 2,431-function build compiled
44 units and linked a 9,195,520-byte ELF. No previously compiled objects were
reused. Common2019 uses the original input32 linker; chain2414 uses the existing
image16 portable builder, retaining its complete original compiler, object,
stack, ABI and process checks.

The actual local build records are:

- `/workspace/scratch/d5c0a953b5f8/extensions2035-build-v2/build.json`
- `/workspace/scratch/d5c0a953b5f8/extensions2035-build-v2/native/build.json`
- `/workspace/scratch/d5c0a953b5f8/chain2414-build-v2/report.json`
- `/workspace/scratch/d5c0a953b5f8/extensions2431-build-v1/build.json`
- `/workspace/scratch/d5c0a953b5f8/extensions2431-build-v1/native/build.json`

Each extension directory inside a build contains `aggregate.hepta` and a
`source-admission.json` proving the complete byte inverse to its preceding
source. The final aggregate is also at the build root; the executable is
`native/heptatorch`.

## Build commands

Use a new output directory for every attempt. The default 2,035-function route
accepts the exact common2019 source or reconstructs it when `--parent` is omitted:

```sh
python -I -S -B tools/current_runtime/rankn_extensions_v1/build.py \
  --parent /absolute/path/to/common2019/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/input32/stack-linker-session \
  --output /absolute/path/to/new-common-build
```

The integrated 2,431-function route is:

```sh
python -I -S -B tools/current_runtime/rankn_extensions_v1/build.py \
  --base chain2414 --legacy-f64-rounding \
  --parent /absolute/path/to/chain2414/composed/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/image16/stack-linker-session \
  --output /absolute/path/to/new-chain-build
```

The completed 2,431-function build used the exact parent at
`/workspace/scratch/d5c0a953b5f8/chain2414-build-v2/composed/aggregate.hepta`, the
compiler at
`/workspace/scratch/d5c0a953b5f8/toolchain/hepta-stack-budget/native/stack-module-compiler`,
and the image16 linker at
`/workspace/scratch/d5c0a953b5f8/chain2414-build-v2/native-first/toolchain/stack-linker-session`.

If chain2414's `--parent` is omitted, also provide `--linker` for its original
parent reconstruction. The builder delegates to the original paired chain2414
builder and requires its exact source, native image, function census and paired
product identity before composing the extensions. A source-only chain2414 run
requires its exact supplied parent; use `--source-only` and omit all native tools.
Omitting `--legacy-f64-rounding` on chain2414 produces 2,430 functions. Enabling
that flag on common2019 produces 2,036 functions.

## Executed scope

The following unchanged numerical and ownership predicates passed on the exact
2,431-function image above:

| Gate | Actual executed coverage | Local report |
|---|---|---|
| Rank-N F32/F64 rounding and inherited unary | 322 cases, 12 retained views, 2,004 calls, 134,256 elements; 78 protocol refusals, 336 stale-input rollbacks and six allocation refusals | `/workspace/scratch/d5c0a953b5f8/rounding-combined2431-native-tests/report.json` |
| Rank-N mixed-dtype cat/stack | 658 actual-Torch cases: 591 successes and 67 domain refusals; 37 protocol/rollback controls, six output-lifetime cases, six allocation failures and six recoveries | `/workspace/scratch/d5c0a953b5f8/join-promotion-integrated2431-v1/report.json` |
| Legacy F64 trunc/floor/ceil/frac | 92 cases, 368 calls, 68,960 elements; 12 protocol refusals and 92 stale-input rollbacks | `/workspace/scratch/d5c0a953b5f8/f64-rounding-nan2431-tests/report.json` |

The same rank-N rounding and join gates also passed on the 2,035-function image.
The result joiner rechecks the complete source and executable and requires each
suite to name those same bytes. It also requires the legacy suite whenever that
repair is included in the build:

```sh
python -I -S -B tools/current_runtime/rankn_extensions_v1/check_results.py \
  --build /absolute/path/to/new-chain-build/build.json \
  --rounding /absolute/path/to/rounding-native/report.json \
  --join /absolute/path/to/join-native/report.json \
  --legacy-f64 /absolute/path/to/legacy-f64-native/report.json \
  --output /absolute/path/to/new-same-image.json
```

The committed results are
[`common2035.json`](../../../tests/rankn_extensions_v1/results/common2035.json)
and [`chain2431.json`](../../../tests/rankn_extensions_v1/results/chain2431.json).
The `HIA rank-N extensions on one cold native image` GitHub workflow reconstructs
both bases without a supplied local parent, builds the native tools and
application, installs the SHA-pinned CPU wheel in a private environment,
collects new observations, executes these suites, and preserves the raw build
and test records as Actions artifacts. Its result is independent of the local
records above; adding the workflow does not establish a successful hosted run.

The fixed oracle is actual Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one thread. The tests
compare exact bytes and metadata, preserve full native streams and Owner
observations, and check transaction rollback and output independence.

These gates establish their stated finite CPU contracts. The join extension is
noAD, supports the six existing dtypes and caps output rank at 64. This README
does not transfer the original chain2414 autograd qualification to the new
image; the unchanged chain and direct-view gates require their own execution on
the new image. No default executable, full-PyTorch closure claim or performance
claim is established by this build package.
