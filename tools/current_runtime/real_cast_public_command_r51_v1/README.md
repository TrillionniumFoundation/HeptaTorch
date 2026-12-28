# Public real-cast command and tensor publication

This increment connects the original clients' public opcode 60018 to the
existing low-rank retained-gradient conversion implementation. It fixes a real
dispatch gap: both original clients route tracked Float32/Float64 conversions
through 60018, so changing the separate opcode-108 dispatcher alone did not
make those public calls work.

## Native change

The patch changes one complete HIA function, `rankn_to_copy_command`. After the
original version, action, target, format, reserved-word and strict handle lookup
checks, it selects active Float32/Float64 sources of rank at most four and targets
5–8 or 13–17. That route calls the already validated
`cast_public_to_copy_r48_v1`. Other states retain the original rank-n backend,
arguments and command response. Both complete original client trees are
unconditionally unchanged.

A successful nonzero result is published before `rankn_created_result` performs
command cleanup. The original node is passed to that cleanup function; the
publisher's returned handle is not substituted for it. Error states and zero
results are never published. This ordering is necessary because an unpublished
temporary result is otherwise collected before the returned handle can be used.

The complete function preimage is 3,754 bytes, SHA-256
`4a89fc5fb8d30f30839643ac64e3a4692eec13e23d8a3b5f7851f0125329df32`.
Its replacement is 6,941 bytes, SHA-256
`8d7a34c4ee55630b632db58555544e7b7f287a43a330428506a093e522042ef0`.
It adds four blocks and 41 instructions. The original 714-byte
`rankn_mixed_compare_previous_command` body moves unchanged from unit 23 to its
sole caller in unit 24, keeping both units within the original 256-signature
limit. All other complete HIA function bodies and all aggregate interfaces are
preserved. The patch does not alter a conversion kernel or ownership predicate.

## Actual validation

| Image or gate | Observed result |
| --- | --- |
| Integrated `f3719a42…`, before public bridge | All 26 selected original diagnostics rejected `.to` with status 7. |
| First bridge `2d4cd026…`, before publication repair | The first original case failed with a revoked handle. Both failed client runs and the exact superseded source are retained. |
| Final command `0e30f0dd…` | Both original clients completed the 26 diagnostics: 24 strict original-reference matches and two remaining mutation differences. |
| Complete command model | 80,232 wire/descriptor states and 640 callee/address/lifetime states; all 22 negative controls detected. |
| Final source gate | 53.44 seconds under a 180-second wall limit and 2-GiB address-space limit; exit zero, empty stderr, all 110 input/output identities and exact inverse verified. |
| Actual cold build | 64 original compiler executions and one linker, 69.314 seconds, no reused objects, all original 14 limits unchanged. |

The two remaining original diagnostics are cases 2803 and 2804. Float64-to-
Float16 conversion and backward now run, but no-grad input/output `fill_` is
rejected by the separate live-graph ownership audit. Their 56 reported field
differences are retained. The command patch alone therefore does not claim a
passing original224 population. `run_original224.py` runs the exact frozen 224
case IDs against the original observations and strict comparer; it records its
actual process budget and result without substituting this 26-case diagnostic.

The cold image has SHA-256
`0e30f0dd3bfcadb3024e82a8666557f065fa18453554de595282ee0dc48b6393`,
is 16,723,968 bytes, and leaves 53,248 bytes under the original 16-MiB limit.
The source has 4,455 functions, 44,254 blocks and 210,743 instructions. The v5
source controller adds the full model gate and removes an inherited unreachable
client-edit branch. Its entire 82-source/28-client candidate is byte-identical
to the actual cold-built v4 candidate. That equivalence is checked and recorded.

The model executes both complete functions with the frozen HIA interpreter and
explicit callee stubs. It tests malformed wire records, strict lookup failure,
dispatch boundaries, unchanged old effectful calls, address distinction, error
results and publication ordering. Its complete compressed transcript is retained
and read back. Numeric kernels and actual Owner state require the separate
native executions; see [MODEL_SCOPE.md](MODEL_SCOPE.md).

## Reproduce

From the repository root, use an indexed complete parent containing the
published complex-source and real-source kernel increments:

```sh
python3 -I -S -B tools/current_runtime/real_cast_public_command_r51_v1/SOURCE.py \
  --base-assembly /absolute/path/to/parent/candidate \
  --base-index /absolute/path/to/parent/STATIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-public-command-source

python3 -I -S -B tests/highrank_half_r50/cold_build.py \
  --assembly /absolute/path/to/fresh-public-command-source/candidate \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-public-command-native

python3 -I -S -B tools/current_runtime/real_cast_public_command_r51_v1/run_original224.py \
  --basis /absolute/path/to/frozen-original-basis \
  --assembly /absolute/path/to/fresh-public-command-source/candidate \
  --build /absolute/path/to/fresh-public-command-native \
  --client matching \
  --output /absolute/path/to/fresh-original224-result
```

Repeat the last command with `--client canonical` and a separate fresh output.
The original basis can be restored through `tests/frozen_cast_r50.py
--restore-basis`. Python performs protocol, validation and observation work;
tensor numerics execute in the HIA native image. The native comparison does not
import PyTorch or NumPy as a numerical fallback.

## Evidence and limits

The evidence archives contain complete diagnostic reports and observations,
superseded failures, source/process records and all 65 cold-build records. Each
archive includes a member index and was fully read back. The cold physical
readback independently checked 265 recorded inputs and outputs, including every
compiler object, linker request and executable. Rebuildable objects are not
duplicated in the repository archives.

An intermediate, uncompiled attempt used invalid comparison spellings while its
static shape/count/SSA checks passed. It is preserved as a superseded attempt;
those checks alone do not establish instruction legality. The final complete
model and real compiler both execute the corrected comparison operations.

The original numerical/API runner records final cleanup audits but does not
claim complete Owner/wire qualification. This package does not qualify the
entire original3043 population or the full PyTorch contract registry.
