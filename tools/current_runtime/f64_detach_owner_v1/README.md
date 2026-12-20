# Native F64 detached-leaf owner repair

The low-rank detach path copied the source node's descriptor owner into a new
detached node. Re-enabling gradient tracking on the detached F64 tensor then
failed the native leaf geometry contract. The replacement changes only
`rankndetach3227_previous_detach`: after successful alias binding, an F64
detached descriptor names its own node as owner. Storage and Version sharing,
shape, strides, payload bytes, and the original input validation remain intact.

## Reproduce the native candidate

First produce a fresh basis through the existing public entry, from the
repository root:

```sh
make native3924-retain800-build \
  HT3924_RETAIN800_OUTPUT=/absolute/new/tracked-leaf3924
```

Use `/absolute/new/tracked-leaf3924/paired-native/native-first` as the basis.
It contains `build.json`, `manifest.json`, `runtime.hepta`, all 31 flat
unit sources and objects, and the pinned compiler/linker under `toolchain/`.
Its original image is
`c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf`.
The complete aggregate is at
`/absolute/new/tracked-leaf3924/tracked-leaf-v4/generated/aggregate.hepta`.
The complete 3924-function aggregate, when supplied, must have SHA-256
`64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5`.

From the repository root, choose a new output directory:

```sh
python3 -I -S -B tools/current_runtime/f64_detach_owner_v1/build_candidate.py \
  --basis /absolute/new/tracked-leaf3924/paired-native/native-first \
  --change tools/current_runtime/f64_detach_owner_v1 \
  --aggregate /absolute/new/tracked-leaf3924/tracked-leaf-v4/generated/aggregate.hepta \
  --output /absolute/new/f64-detach-owner
```

`--aggregate` is optional. When present, the builder verifies the complete
3924-function source, applies the same unique replacement, checks the whole
inverse, and verifies every projected function body against the full source.
It writes `sources/full-aggregate.hepta` and a corresponding source manifest.
Without that argument, the result is explicitly limited to the 3720-function
retained projection and its complete 31-unit native build.

The builder reads the repository's original pinned source parser and stack
inspector. It preserves all function signatures, exports, imports, unit order,
the fourteen existing resource limits and the external-call bound. Every unit
is compiled afresh; the thirty unchanged object files must reproduce exactly.
The linker receives all 31 newly compiled objects. The maximum decoded native
stack path remains 354,192 bytes. Complete input and process identities are
written to `report.json`; the executable is `<output>/heptatorch`.

The observed repaired image is 13,639,680 bytes with SHA-256
`428b2f5bc1ce0ecd73b79b511dc132bb1a0a73e58d1ba410ad12650225b0cbe5`.

## Canonical handle successor

`source-change-v2.json` retains the owner repair and also replaces
`leaf_requires_grad`. A valid in-frame reference must resolve to the descriptor's
canonical public handle before the F64/rank-N path returns its result. The old
path returned the request reference word itself for those dtypes/ranks. This
second replacement reads the canonical handle at descriptor offset 192 after
the existing public-node lookup succeeds; it preserves the existing tracking
validation and downstream implementation.

Select the cumulative two-function build explicitly:

```sh
python3 -I -S -B tools/current_runtime/f64_detach_owner_v1/build_candidate.py \
  --basis /absolute/new/tracked-leaf3924/paired-native/native-first \
  --change tools/current_runtime/f64_detach_owner_v1 \
  --change-spec source-change-v2.json \
  --aggregate /absolute/new/tracked-leaf3924/tracked-leaf-v4/generated/aggregate.hepta \
  --output /absolute/new/f64-canonical-handle
```

The default `--change-spec source-change.json` continues to reproduce the
one-function candidate. An `edits` list declares each function, unit, source
filenames, and before/after SHA-256 values. The builder checks the exact changed
function set, applies the complete inverse in the projection and full aggregate,
and cold-compiles every unit. Every unit outside the declared set must still
produce its original object bytes. The source, native image, toolchain,
fourteen resource limits, source manifest, and all 31 unit identities are fixed
by `baseline-contract.json`, whose whole SHA-256 is pinned in the builder. The
fresh basis build report is compared against those stable identities and is
recorded with its current bytes and SHA-256. Its machine-specific paths and
receipts need not equal those from an earlier execution. The builder reads all
31 original object files and verifies their full identities, then still
compiles all 31 units afresh. It checks each current source's byte count,
function declarations, blocks, blocks per function, instructions, parameters,
and results explicitly against the original limits. It also checks the object,
link, executable, and decoded stack limits.

The observed v2 image has SHA-256
`e713f2d794556e5cf3d522d7451adbc1860c77358d35baedd5071ba8beeec0b8`.
It is 13,639,680 bytes, with 29 unchanged objects, 31,903 external calls, and the
same 354,192-byte decoded maximum stack path. The unchanged 26-case and 21-case
public regression runners also pass on v2. These are scoped native build and
regression results; the v1 matrix result below records the original repair.

## Numerical scope

The unchanged 50-case detached-leaf matrix passes 24 cases on the predecessor
and 46 on this candidate. All 22 observed low-rank F64 failures are repaired;
the four pre-existing rank-5 gradient-query/backward failures remain recorded.
The matrix therefore remains **FAIL**, and no case is removed or relaxed.

Both the 26-case rank-N Python regression and the 21-case predecessor Tensor
regression pass on the candidate. Their existing runners accept this image:

```sh
python3 -I -S -B tests/f64_detach_leaf_v1/run.py \
  --binary /absolute/new/f64-detach-owner/heptatorch \
  --sha256 428b2f5bc1ce0ecd73b79b511dc132bb1a0a73e58d1ba410ad12650225b0cbe5 \
  --output /absolute/new/f64-detach-matrix
python3 -I -S -B tests/python_rankn_transport_v1/run.py \
  --binary /absolute/new/f64-detach-owner/heptatorch \
  --sha256 428b2f5bc1ce0ecd73b79b511dc132bb1a0a73e58d1ba410ad12650225b0cbe5 \
  --output /absolute/new/f64-detach-rankn26
python3 -I -S -B tests/python_rankn_transport_v1/legacy.py \
  --binary /absolute/new/f64-detach-owner/heptatorch \
  --sha256 428b2f5bc1ce0ecd73b79b511dc132bb1a0a73e58d1ba410ad12650225b0cbe5 \
  --output /absolute/new/f64-detach-legacy21
```

The build and these finite regressions do not transfer the predecessor's
physical admission or whole-runtime qualification. The public default remains
3844 and all seventeen complete subsystem contracts retain their existing
HOLD status.
