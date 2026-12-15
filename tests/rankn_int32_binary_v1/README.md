# Complete Int32 and I64 binary populations on native2375

This package adds a complete Int32 counterpart of the original
`tests/rankn_i64_default_binary` qualification. It executes the original I64
population again on the same newly built image. Source admission requires the
entire native2375 composition, every actual build artifact and both independent
cold builds through `tests/nested_options_int32_binary_v1/binding.py`.

Run [49638301032](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49638301032)
completed the original Int32 2,559-pair matrix and its complete raw/Owner replay,
then failed when the old trailing-zero geometry fixture expected construction
to succeed. The current native constructor rejects prefix-count overflow before
that trailing zero. This revision explicitly migrates that input-construction
expectation and requires a new complete twelve-stage execution. Whole-source
reconstruction is an authoring check; this revision has no numerical verdict yet.

## Preserved populations

| Population | Int32 | Original I64 |
| --- | ---: | ---: |
| Paired main input fixtures | 2,559 | 2,559 |
| Requested add/sub/mul matrix operations | 7,677 | 7,677 |
| Matrix ranks | 0–64 | 0–64 |
| Additional layout fixtures within that population | 158 | 158 |
| Complete native matrix/lifetime/resource processes | 82 | 82 |
| Explicit lifetime cases | 12 | 12 |
| Positive same-frame reference chains | 3 | 3 |
| Late failure transactions | 8 | 8 |
| Real allocation failures under the original 56 MiB limit | 3 | 3 |
| Same-process recovered add/sub/mul outputs | 3 | 3 |
| Separate original native geometry fixtures | 7 | 7 |
| Operator actions on the six constructible geometry fixtures | 18 | 18 |
| Complete input-construction refusal and Owner rollback checks | 1 | 1 |
| Separate actual Torch huge-empty construction fixtures | 6 | 6 |

The entire original I64 main matrix, independent arithmetic/raw-frame replay,
physical input/output ownership checks, all refusal/lifetime cases and real
resource test remain. Its complete qualifier changes only its explicit current
build admission and producer locations. All non-main I64 qualifier and geometry
functions remain byte-identical; the preflight checks every such complete body.

The Int32 matrix adds the previously supported I64 dtype to the wrong-dtype
inputs. Both operand orders, all three actions and ranks 0, 5 and 64 add
18 mixed-dtype refusals and three create frames. Its expected total is therefore
8,130 main frames and 386 rejected transactions, compared with the unchanged
original I64 totals of 8,109 and 368. Both retain 7,527 successful operations
including all lifetime, same-frame and resource recovery results, 25 read-only
transactions, 172 complete selected matrix captures and all 12 lifecycle
captures. These are required counts to be verified, not reported executions.

## Numerical width and full geometry

Only numerical words become signed Int32. The original extrema map from the
signed I64 endpoints to the corresponding signed Int32 endpoints; all remaining
words narrow modulo 2^32. The entire independent arithmetic reader uses a
32-bit value mask.

Protocol words, dimensions, strides, offsets, handles and descriptor fields
remain 64-bit. Maximum singleton strides remain 2^63−1. The preflight compares
every original operand's complete wire geometry with the new operand, allowing
only the dtype word to differ. It also checks every physical input word, every
pair id and alias relation, all 158 added layout fixtures and all six huge-empty
constructions. It imports no Torch and executes no native image.

The current Int32 output-layout difference count is measured from the complete
fresh actual reference and independently recomputed over every row. The old
I64 replay keeps its original exact 4,956 count.

## Real resource and boundary behavior

The resource limit remains **56 MiB RLIMIT_AS**, measured from the running
child's original `/proc/PID/limits` record. Both tiny sources broadcast to
16,777,216 elements. The result requires 64 MiB in Int32 and 128 MiB in I64.
All three actual native allocations must fail, retain the committed Owner,
and subsequently recover on small inputs in the same process. The integration
rereads the complete original request/response streams and identifies the
three real failures and three recovered operations.

All seven original native geometry fixtures remain, including the broadcast
count bound and huge empty layouts. Changing element width changes one byte
stride boundary: the original fixture labelled
`generic-needed-byte-2pow63` requires 2^62 bytes per stride in Int32 and is
required to succeed; the next original fixture still exceeds the signed byte
stride domain. Fixture names preserve the original population identifiers.

The unchanged fixture `trailing-zero-representable-C-strides` has four leading
262,144 dimensions followed by zero. Its prefix product reaches 2^72 before
zero is encountered. The entire current native wire and state geometry helpers
are matched to their fixed source bodies, and their identities are bound to the
complete current cold-built source. This input must be refused at construction
with status 2. The gate creates the valid scalar right operand first, then checks
every committed Owner byte, the complete surviving operand regions and values,
and reclamation of its Tensor, Storage and Version after the refusal. No binary
operation is reported for an input that was not constructed. The frozen original
fixture body and its former operation expectation remain in the derivation proof.

The six actual Torch huge-empty inputs are collected afresh without cloning or
layout conversion. The comparison requires that the same input is refused by
actual Torch and the current native constructor. Both dtypes therefore have one
matching input-construction refusal. The I64 operation comparison still requires
six matches, three shared refusals and six narrower-native-domain operations;
Int32 still requires nine matches, three shared refusals and three narrower
operations. All other geometry fixture bodies and predicates remain unchanged.
The complete transport is retained; this separate comparison does not claim an
independent semantic replay of the geometry transport.

## Source and execution admission

`source-edits.json` records 15 complete producer derivations or byte-identical
whole copies. It preserves all 14 original I64 package files and the complete
physical observer's single dtype-width addition. `sources.py` also reexecutes
the complete inherited unary observer/wire source admission. Twenty physical
Python files form the exact source census.

`preflight.py` compares every original geometry, numerical input word and
actual imported producer CodeType. Thirty-two changed-original/changed-derived
controls must be refused. It proves source properties only.

`build_binding.py` obtains all twelve original binary build fields from the
complete native2375 receiving reader with their actual current values. It
does not label the current image as the old 1383-function image.

`entry.py` executes complete native producers and pure readers. Every pure
entry inventories all original evidence files before and after reading;
all complete original and derived source files are retained with the result.
The original actual reference process, streams, provenance and complete
observations remain authoritative.

`execute.py` exposes:
`execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output)`.
For each dtype it runs six complete stages: main fresh reference, main native
matrix, main independent replay, fresh huge-empty reference, original native
geometry control, and original huge-empty receipt comparison. Only the four
actual native stages receive the image-execution flag.

The outer coordinator must verify the entire private Python installation,
all 11 pinned dependencies and all 12,567 official Torch wheel members before
and after these stages, retain every original process receipt and failed
stream, and recheck both complete cold builds. No earlier numerical result
is inherited by changing an image identifier.

## Run individual entries

From the repository root, first construct the complete native2375 application
and prepare the fixed private Python 3.12/Torch 2.15.0+cpu installation.

```sh
python3.12 -I -S -B tests/rankn_int32_binary_v1/preflight.py \
  --output /fresh/evidence/binary-source-preflight.json

python3.12 -I -S -B tests/rankn_int32_binary_v1/collect_reference.py \
  --python /private-reference/bin/python3.12 \
  --output /fresh/evidence/int32-reference

python3.12 -I -S -B tests/rankn_int32_binary_v1/entry.py \
  --dtype int32 --entry native \
  --binary /application/native/heptatorch \
  --build-report /application/native/build.json \
  --reference /fresh/evidence/int32-reference \
  --output /fresh/evidence/int32-native

python3.12 -I -S -B tests/rankn_int32_binary_v1/entry.py \
  --dtype int32 --entry replay \
  --binary /application/native/heptatorch \
  --build-report /application/native/build.json \
  --reference /fresh/evidence/int32-reference \
  --native /fresh/evidence/int32-native \
  --output /fresh/evidence/int32-replay
```

The complete twelve-stage coordinator is required for a package result. This
finite CPU add/sub/mul population does not qualify dtype promotion, alpha,
out/in-place variants, general autograd, GPU execution or full PyTorch API
compatibility. The original parent regression populations must still run on
any combined successor image. Existing 20 MiB triangular-recovery failures
are independent open blockers and are not closed by this package.
