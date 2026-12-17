# One-command rank-N HIA build

`build.py` constructs a complete runtime from a selected source profile, partitions
every HIA function, compiles every object with the pinned native compiler and
links a fresh Linux x86-64 executable. It uses the existing portable partitioner
and builder; it never copies or reuses previously compiled objects.

`make rankn-profiles` prints the registered profiles as JSON, including the
current default, complete source and native image identities, function/object
counts and last rank-N protocol opcode. It creates no build directory and does
not execute native code. The equivalent command is:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_current/build.py --list-profiles
```

## Build

The current training candidate is available as `--profile clone_view2774`.
Its complete readable HIA snapshot is included in the checkout, and its original
composition and parent inverse are rerun before compilation. It uses the pinned
Image16 linker, SHA-256
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
See [the complete source profile](../clone_view2774_v1/README.md) for the build
command, source and executable identities, and actual finite runtime scope.

Run from the repository root with CPython 3.12, assertions enabled, the two fixed
native tools, and an output directory that does not yet exist:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile integrated1409 \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-rankn-build
```

| Native tool | Required SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

The command preserves the portable builder's existing source, object, linker,
stack and 120-second per-tool limits. A missing dependency, incorrect input
hash, compiler refusal, timeout, link failure or unexpected image returns a
nonzero exit status. Failed output is retained for diagnosis; a retry must use a
new output directory.

## Check source without compiling

```sh
python3.12 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile integrated1409 \
  --check-only \
  --output /absolute/path/to/new-rankn-source-check
```

This reconstructs and checks the complete source and all partitions. Neither
native tool is needed or invoked. The result is
`SOURCE_CHECKED_NATIVE_NOT_RUN`; it creates no executable and is not a native
build or numerical test.

## Check every registered source profile

```sh
make test-rankn-source RANKN_SOURCE_TEST_OUTPUT=/absolute/path/to/new-source-tests
```

This runs the real source-only build command for every registered profile and
checks complete source identities, function/object populations and absence of a
native executable. The source check follows the outer HIA command/fallback
chain, requiring every registered rank-N opcode to reach its intended handler
and retaining the original legacy dispatcher. It also exercises refusal of an
existing output directory, an unknown profile and an unrecognized native tool;
the existing output must remain unchanged and the wrong tool must not run.
The newer frozen profiles also bind their complete partition manifests and
source admission fields; their profile mutation and dispatch mutation controls
must be rejected.

The result is `PASS_SOURCE_PROFILES_ONLY`. Original child-process streams and
exit records remain in the output directory. The command does not execute HIA
instructions or qualify numerical, ownership or allocation behavior. Those
runtime gates remain mandatory when a profile is integrated or promoted.

## Outputs

| Path under the selected output directory | Contents |
| --- | --- |
| `composed/aggregate.hepta` | Complete HIA source reconstructed by the selected composer |
| `composed/source-admission.json` | Original complete-source and parent-inverse checks |
| `source/manifest.json`, `source/units/` | Complete ordered source partitions |
| `native/build.json` | Actual source checks, fresh compile/link results and final image identity |
| `native/heptatorch` | Fresh executable, present only after a successful cold build |

Compiler inputs, objects, tool snapshots and process records remain under
`native/` as provided by the existing builder. No additional evidence archive is
created. The final JSON line prints the selected profile, source/image hashes,
build-report path and executable path.

## Profiles and scope

The latest composed candidates are available through the same entry point:

| Profile | Complete HIA functions | Fresh objects | Included additions |
| --- | ---: | ---: | --- |
| `clone_view2774` | 2,774 | 53 | Complete current training source, retained typed clone/view chains, mixed dense layouts, and ordered graph collection; requires the Image16 linker |
| `shape_views1498` | 1,498 | 28 | rank-N permutation/index views and singleton-axis views through opcode 161 |
| `indexing1511` | 1,511 | 29 | shape views, gather (162) and typed fill (163) in one image |
| `f32_binary1525` | 1,525 | 29 | the indexing1511 image plus F32 broadcast add/sub/mul (164) |
| `f64_binary1539` | 1,539 | 29 | F32 and F64 broadcast add/sub/mul (164, 165) |
| `f32_division1531` | 1,531 | 29 | F32 binary1525 plus native true division (167) |
| `f64_division1545` | 1,545 | 29 | F64 binary1539 plus native true division (166) |
| `float_arithmetic1551` | 1,551 | 29 | F32 and F64 add/sub/mul/true division on one image (164–167) |
| `float_unary1557` | 1,557 | 29 | F64 division1545 plus F32/F64 neg/abs/sign (169, 170) |
| `float_core1563` | 1,563 | 30 | F32/F64 add/sub/mul/div and neg/abs/sign together, with both complete parent inverses |
| `float_compare1577` | 1,577 | 30 | float-core1563 plus F32/F64 eq/ne/lt/le/gt/ge with independently owned Bool outputs |

For example:

```sh
make rankn-runtime RANKN_PROFILE=float_core1563 \
  RANKN_COMPILER=/absolute/path/to/stack-module-compiler \
  RANKN_LINKER=/absolute/path/to/stack-linker-session \
  RANKN_OUTPUT=/absolute/path/to/new-float-core-build
```

These entries bind the exact existing standalone profile JSON, composer,
complete HIA source, partition manifest and native image. They use the original
partition names and prefixes, so the complete manifest and ELF must reproduce
the standalone builder's fixed identities. The unified command requires the
same full parent inverse; indexing1511, float_arithmetic1551 and float_core1563 also retain the
complete second-parent inverse. It rereads all inherited and direct composition inputs after the
build. The profile source gate follows every inherited opcode from 147 onward,
preserves the reserved 155 gap, and rejects altered profile bytes, shadowed
outer opcodes, wrong handlers and skipped inherited routes.

The comparison profile uses two branches in one outer dispatcher. Source
admission checks its complete opcode tests, argument forwarding, handler calls,
return values and inherited fallback against the explicit paired-dispatch
template. Both dtype routes remain required; altered first handlers, corrupted
forwarded opcodes and inverted second predicates are refused.

The exact numerical and lifecycle scopes are documented with
[shape views](../rankn_shape_views_v1/README.md),
[combined indexing](../rankn_indexing1511_v1/README.md), and
[F32 binary](../rankn_f32_binary_v1/README.md),
[shared F32/F64 arithmetic](../rankn_float_arithmetic_v1/README.md), and
[floating unary operations](../rankn_float_unary_v1/README.md). The
[combined floating core](../rankn_float_core_v1/README.md) has separately executed
all five original families on its own cold-built image.
Each selected image still requires its own runtime gates, including the
original35 successor suite before canonical promotion.

The explicit `join1454` profile adds rank-N cat/stack. `kernels1466` combines
join, I64 unary and bitwise operations with the complete index_select1434
parent: 1,466 HIA functions and 28 fresh objects. The original seven profiles retain their
complete source-only route and negative-control gate. See the
[combined profile](../rankn_kernels_v1/README.md) and
[retained actual evidence](../../../evidence/rankn-kernels1466-native-20261212/README.md).
The default remains integrated1409; source-only checks confer no numerical
qualification.


The `i64_unary1440` profile adds opcode 157 for I64 `neg`, `abs`, `sign`
and `bitwise_not`. The separate `i64_bitwise1440` profile adds opcode 158 for
I64 `bitwise_and`, `bitwise_or` and `bitwise_xor` with rank-N broadcasting.
Each extends the complete index-select1434 source, contains 1440 HIA
functions and builds 28 fresh objects. Select either with `--profile` or
`RANKN_PROFILE`. Their explicit `rankn_opcodes` lists preserve the intentional
gaps between inherited opcode 154 and the new operation; the source checker
follows those exact registered routes.

Both profiles support CPU I64 tensors without gradients, checked rank-N
geometry and fresh output ownership. Their exact protocols are documented in
[unary](../rankn_i64_unary_v1/PROTOCOL.md) and
[bitwise](../rankn_i64_bitwise_v1/PROTOCOL.md). Complete original cold-build,
fixed Torch, native-frame, physical snapshot and independent-reader records
are retained in the [integer qualification archive](../../../evidence/rankn-integer-kernels-20261212/README.md).
Their two runtime qualifications remain separate; this registry does not
transfer original35 or complete PyTorch acceptance to either image.

The `index_select1434` profile adds opcode 154 `index_select` to the complete
comparison profile, retaining all rank-N opcodes 147 through 153. It selects
from the supported no-gradient CPU tensor dtypes using rank-zero or rank-one
I64 indices, with a fresh contiguous result. Select it explicitly with
`--profile index_select1434` or
`make rankn-runtime RANKN_PROFILE=index_select1434`. The source contains 1,434
HIA functions and produces 27 fresh native objects. See
[the operation protocol](../rankn_index_select_v1/PROTOCOL.md) for the exact
supported dtypes, rank and allocation bounds, and validation evidence.

The `compare1421` profile adds the six I64-to-Bool comparisons to the complete
1409 runtime. Select it with `--profile compare1421` or
`make rankn-runtime RANKN_PROFILE=compare1421`. Its exact source, native image,
numerical matrix and allocation/recovery results are documented in
[the comparison profile](../rankn_i64_compare_v1/README.md).

The current default profile is `integrated1409`. It combines the complete
rank-N I64 dimension-list reductions with the huge-empty default-layout repair:

| Field | Fixed value |
| --- | --- |
| HIA functions | 1,409 |
| Fresh native objects | 27 |
| Complete source SHA-256 | `5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c` |
| Expected native SHA-256 | `c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5` |

The `PROFILES` table in `build.py` binds each profile to its exact composer,
complete source, partition names, function/object counts and native image. A
new complete profile receives its own entry after its composer and cold-build
identities are known. Set `CURRENT_PROFILE` to the reviewed profile when
promoting it, and update the Makefile's `RANKN_PROFILE` default at the same time;
preserve explicit older profile
names for reproducibility. The command never infers a profile from whichever
directory happens to be newest.

`--repo-root` can select a repository explicitly when testing this entry point
before installation; normal in-repository use infers the root from the script.

Build success is `PASS_NATIVE_BUILD_ONLY`. The command does not execute the
resulting runtime, produce a PyTorch reference or transfer predecessor runtime
qualification. The existing numerical, protocol, ownership, resource and full
upstream acceptance gates remain separate.

