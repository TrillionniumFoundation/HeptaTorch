# Native rank-N I64 dimension-list reductions

This gate executes opcode **152** in the complete **1,407-function HIA runtime**
and compares `sum`, `amin` and `amax` with actual official CPU PyTorch
`2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The
[finite protocol](../../tools/current_runtime/rankn_i64_multi_reduce_v1/PROTOCOL.md)
defines signed dimension lists, duplicate rejection, empty-list/all-axis
semantics, scalar behavior, both keepdim forms and unchanged geometry bounds.

## Actual complete result

| Observation | Actual result |
| --- | ---: |
| Independently captured physical Torch inputs | 489 |
| Valid-axis reduction selections | 47,694 |
| Successful exact native matrix outputs | 45,342 |
| Expected selected-empty-axis extrema errors | 2,352 |
| Additional invalid/duplicate-axis errors | 660 |
| Native numeric frames / clean native processes | 16,247 / 489 |
| Complete physical output checks | 45,342 |
| Input/output alias lifecycle cases | 4 |
| Original framed request / response bytes | 16,284,600 / 34,332,616 |
| Complete Owner observations / unique compressed Owner files | 14,357 / 7,343 |
| Whole-Owner bytes compared across numeric refusals | 2,105,460,288 |
| Whole-Owner bytes compared across read-only frames | 347,414,928 |

The [native receipt](evidence/native-report.json) and separate
[reference receipt](evidence/reference-report.json) retain exact identities and
counts. Numeric qualification executes the actual native ELF and imports no
Torch or HIA model. Torch runs separately in the fixed interpreter, with its
shared oracle lock held by the collector. The original producer sources,
process command/environment/exit, stdout, stderr, observations and transfer
records are archived.

The unchanged physical recipe source supplies six layouts for every rank
0–64: dense, gapped, permuted, zero-stride broadcast, overlapping and singleton.
The corpus also includes 64 empty-rank fixtures, 22 edge vectors, seven edge
scalars and six multiple-empty-axis fixtures. Patterns cover negative values,
I64 extrema and wrapping sums. Dimension selections include empty lists,
complete positive/reversed/negative lists, odd/even subsets, endpoint and middle
axes, mixed signs, all nonempty subsets for ranks at most four, axes 31/32 and
the full 64-bit mask. Duplicate aliases such as `0/-rank`, out-of-range signed
axes, `INT64_MIN` and `INT64_MAX` are refused.

[qualify.py](qualify.py) creates every exact physical input, issues all selected
operations and queries/reads each successful output. It captures a complete
Owner after each batch of at most eight simultaneous outputs. Every result's
shape, strides, offset, version, logical bytes and full physical Storage bytes
must equal the actual Torch result. Tensor, Storage and Version identities must
be fresh relative to the input and every other live result. Complete input-owned
regions remain byte-identical through every batch and at the end of the case.

Four dense cases at ranks 0, 5, 32 and 64 release an input's original handle and
reduce through a surviving alias; they also alias an output, release its base
and read the surviving alias. Every case releases all public Tensors and
high-rank geometry holds. Each refused packet retains the same complete Owner
bytes, length and committed mapping pointer.

## Independent numerical and physical replay

[replay.py](replay.py) uses a separately frozen frame/geometry decoder. Its
mathematical definition enumerates each output coordinate, then the Cartesian
product of selected input coordinates; it does not mirror the runtime's
input-scan/mask algorithm. It performs unbounded integer sum followed by a
modulo-2^64 conversion and signed extrema. All actual Torch outputs and domain
refusals must first agree with this definition.

The reader then checks every original request/response, exact live handles,
request-local references, dtype and geometry, all logical reads, physical
result snapshots and alias groups. It verifies that every expected successful
selection appears in the captured result records, that every failed selection
has the independently derived error, and that complete Owner snapshots prove
rollback and input stability. The [independent receipt](evidence/independent-replay.json)
covers all **16,247 frames**, **45,342 physical outputs** and **3,012 refusals**.
This is readback of original execution evidence, not a second native run.

## Separate protocol and allocation controls

[controls.py](controls.py) and [controls_replay.py](controls_replay.py) leave the
numeric producer frozen. Their actual run covers **66 frames**, **53 refused
transactions**, two clean native processes and **37,048,272** complete Owner
bytes compared across failures:

- 20 header, dimension-count and payload-span refusals;
- nine invalid/self-reference input-handle refusals;
- 15 wrong-dtype refusals, checked before an invalid signed axis;
- four late-failure transactions after allocations or releases;
- a successful input-creation/reduction/query/read request-local chain;
- two real result-allocation refusals under an observed address-space limit;
- two empty-extrema refusals before data allocation and one output-count refusal;
- a small referenced reduction and complete cleanup after allocation failures.

The resource child records its actual **56 MiB soft/hard `RLIMIT_AS`** after its
first native response. A legal empty input of shape `[0,4096,4096]` owns only
16 physical bytes. Sum over `[0]`, with either keepdim value, requires a fresh
**128 MiB** result and returns allocation status `3` under that limit. Both
failures retain the exact committed Owner. The same process then completes a
small fixed-reference reduction. This demonstrates small-operation recovery;
it does not claim that retrying the same large request succeeds.

The first resource fixture used shape `[0,16777216]`, exceeding opcode 147's
unchanged per-axis bound `262144`; construction correctly returned shape status
`2`. Its original source, streams, Owner records and failure receipt are kept
under `native/controls-initial-geometry-refusal/`. The fixture was changed to
the legal rank-three shape above. No runtime code or limit changed, and the
failed setup is excluded from successful control counts.

The [control receipt](evidence/controls-report.json) and independent
[control replay](evidence/controls-replay.json) remain separate from the numeric
receipt. The control reader derives the exact first failing command, including
valid prefixes, header precedence, duplicate normalization, dtype admission,
shape limits and the impossibility of a 128 MiB allocation under the captured
56 MiB limit. It verifies the entire original rollback and all subsequent
successful reads and releases.

## Exact build and source identity

| Artifact | SHA-256 |
| --- | --- |
| Complete 1,407-function HIA source | `3982f4113f63d8cec14c528a7de49788885bb3a0fbf02824e02aa2034c6b405a` |
| Executed ELF | `46a4e2dd9aa962bce2e74dbf0c645f786108a37e57811b6cc101fe24af0d39e6` |
| Fixed Torch observations | `1cb13213a885b6da0b81a79559c347f69f4f1451d8d009d7a2959e70eea07549` |

[build_binding.py](build_binding.py) checks the complete cold build: 27 fresh
objects, 28 actual compiler/linker processes, tool bytes, complete compiled
source and manifest, object bytes, linker input and final ELF. All processes
must have clean exit/EOF/stderr and every captured input must remain unchanged.
Complete cold products and the native tools are archived. This gate does not
claim an additional cold-build comparison or a broad inherited regression on
this exact image; integrated profiles publish their own build/regression data.

## Restore and reproduce

The [manifest](evidence/manifest.json) binds **9,581 original files**,
**256,877,490 uncompressed bytes** and the **16,140,744-byte**
[archive, part 00](evidence/actual-records.tar.xz.part00) , [part 01](evidence/actual-records.tar.xz.part01) and [part 02](evidence/actual-records.tar.xz.part02), SHA-256
`2da8376e35e6b98455065c0a7d411815d5637d2dede64e7d9b20d33d2e45ed74`.
It contains the complete primary reference/native/control records, initial
failed fixture, a clearly separate eight-case debug run, cold source/build/tool
records and producer scripts. The debug run cannot satisfy the full reader.

Use fresh output paths:

```sh
python3 -I -S -B tests/rankn_i64_multi_reduce/restore.py \
  --output /fresh/path/restored

python3 -I -S -B tests/rankn_i64_multi_reduce/replay.py \
  --native /fresh/path/restored/native/full \
  --reference /fresh/path/restored/reference \
  --output /fresh/path/numeric-replay.json

python3 -I -S -B tests/rankn_i64_multi_reduce/controls_replay.py \
  --native /fresh/path/restored/native/controls \
  --reference /fresh/path/restored/reference \
  --output /fresh/path/control-replay.json
```

The restorer verifies exact archive membership, normalized relative paths,
regular-file type, modes, lengths and every byte digest before making the
originals available. Native reproduction uses the
[complete build instructions](../../tools/current_runtime/rankn_i64_multi_reduce_v1/README.md)
and either the restored reference or a separately captured reference from the
exact fixed Torch environment:

```sh
python3 -I -S -B tests/rankn_i64_multi_reduce/qualify.py \
  --binary /path/to/build/heptatorch --build-report /path/to/build/build.json \
  --reference /path/to/fixed-reference --output /fresh/path/native

python3 -I -S -B tests/rankn_i64_multi_reduce/controls.py \
  --binary /path/to/build/heptatorch --build-report /path/to/build/build.json \
  --reference /path/to/fixed-reference --output /fresh/path/controls
```

The actual [restoration verification](evidence/restored-verification.json)
restores all 9,581 files, binds the restored cold tools/objects/ELF, and reruns
both independent readers on the restored records. Their reports are
byte-identical to the originals. Neither native nor Torch execution is counted
again for this readback.

This is finite CPU, no-gradient I64 dimension-list reduction qualification.
Floating/mixed dtypes, dtype overrides, out/in-place variants, autograd, devices
and full upstream operator/system parity remain separate. Full PyTorch rewrite
completion stays false, and no complete upstream declaration is registered by
this gate.
