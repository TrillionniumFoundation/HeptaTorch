# Saved6 prefix 3445: isolated 63-object source profile

This profile preserves all sixty core groups from the fixed Int64 3439 plan, reproduces their complete unit bytes, adds one six-function core unit, and uses the separately frozen Saved6 Owner. It does not change the original profile.

## Exact inputs and result

- Aggregate: 11,342,766 bytes, SHA-256 `79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932`, 3,445 functions.
- Parent: 11,299,969 bytes, SHA-256 `9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51`, 3,439 functions.
- Exact append: six helpers, 42,797 bytes, SHA-256 `058a6abb3f30adc148bb9e8127506a840be24b2697aa7859eef1cb6f4a917777`.
- Owner: 26,483 bytes, SHA-256 `09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19`.
- RNG: original 23,515 bytes, SHA-256 `7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865`.

The aggregate is exactly the entire fixed parent followed by the complete helper fragment. All 3,439 original definitions, names, order, bodies and ABIs remain unchanged. All four original retained-error7 helpers and the original F32 graph/run/execute bodies are bound to the parent. The Owner uses the three already frozen edits; its ten function ABIs and all nine other complete definitions remain unchanged.

## Unit and budget result

The unit order is RNG, original core units `legacy202_3434_v1_00` through `legacy202_3434_v1_59`, the new `legacy202_3434_v1_60`, and Owner. The historical prefix is retained only as a module name so the sixty existing core units remain byte-for-byte identical. The isolated profile name is `saved6-prefix-3445-v1`.

The new unit is 45890 bytes, with 6 functions, 36 signatures, 90 blocks and 493 instructions. It has 30 imports. All 63 units were emitted and parsed in hosted JavaScript; all 3,861 imported ABI/effect records resolve to unique providers and the full module dependency graph is acyclic. The total is 3,473 native definitions and 3,456 global exports. Two cold builds plan 126 compiler processes and 2 linker processes, 128 children in total; these are not observed execution counts.

Complete source-call counting gives 38,827 calls and 32,249 calls to other units. The latter is 519 below the original 32,768 gate, which still requires a strict `< 32768`. This is a source prediction; no actual ELF relocation measurement is claimed.

All original limits remain: 64 objects; 1 MiB source and object limits; 256 signatures, 2,560 blocks and 8,192 instructions per unit; 256 blocks per function; 16 parameters and 3 results; original link/image and stack limits. The packing thresholds remain 65 local functions, 1,000 blocks and 3,600 instructions. Maximum emitted source size is 305241 bytes; maximum signatures 217. Object, link-image and stack sizes require the actual compiler/linker gates.

## Portable CLI

Run from the repository root with a physically stable aggregate file assembled from the fixed source parts. `--rng` is explicit because the inherited partitioner default points at the older shared support directory. Output directories must be fresh.

```sh
python3 tools/current_runtime/saved6_prefix_partition3445_v1/partition_portable.py \
  --runtime /absolute/path/aggregate.hepta \
  --rng tools/current_runtime/saved6_prefix_partition3445_v1/rng03.hepta \
  --owners tools/current_runtime/saved6_prefix_partition3445_v1/owners.hepta \
  --name saved6-prefix-3445-v1 \
  --prefix legacy202_3434_v1 \
  --output /absolute/path/fresh-partition

python3 tools/current_runtime/saved6_prefix_partition3445_v1/build_portable.py \
  --manifest /absolute/path/fresh-partition/manifest.json \
  --source-root /absolute/path/fresh-partition \
  --check-only \
  --output /absolute/path/fresh-source-check

python3 tools/current_runtime/saved6_prefix_partition3445_v1/build_portable.py \
  --manifest /absolute/path/fresh-partition/manifest.json \
  --source-root /absolute/path/fresh-partition \
  --compiler /absolute/path/original-pinned-compiler \
  --linker /absolute/path/original-pinned-image16-linker \
  --output /absolute/path/fresh-native-build
```

These are prepared invocation examples, not executed commands. The native controller is responsible for two independent cold builds and all original object, image, stack and process checks. Do not pass an older 62-unit build to `--expected-build`: that option still requires the exact same aggregate, units and native tool identities.

## Reproduction and source differences

`fixed-inputs.json` binds every complete input to a Git blob, byte count and SHA-256, including all four parent parts. Use the original independently bound identity function, then call:

```js
const replay = new Function("return (" + replaySource + ");")();
const result = await replay(fixedInputs, readBlobRawString, identity);
```

`readBlobRawString(blobSha)` must return the complete raw UTF-8 blob text. No network or repository mutation is performed by the replay function itself. `result.output` contains the entire plan, manifest, portable files, new unit, derivations and review report. The replay uses the entire unchanged original parser function; it reproduces every old unit before checking the new profile.

The partitioner has twelve exact source replacements for the new plan pin, profile/source identities, group and census values. The builder has exactly one replacement: the Owner support SHA. The original parser, all resource limits, native tool pins, EOF/input stability checks, expected-build comparison, process execution, stack inspection and failure reporting remain byte-for-byte intact. `derivations.json` records each complete before/after text, offset, whole-file identities, global inverse and coordinate inverse.

## Qualification boundary

The first hosted source generation completed 212,894 checks. Status is `SOURCE_PLAN_NATIVE_PENDING`, qualification `HOLD`. Python, the HIA VM, compiler, linker, native executable and Torch were not executed for this profile. Existing successes and failures are preserved as evidence for their own fixed sources; none is transferred to this candidate. There are no new fixtures or modified expected outputs in this package.
