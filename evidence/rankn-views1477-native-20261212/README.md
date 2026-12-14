# Genuine rank-N views: complete native records

This delivery qualifies the frozen 1,477-function HIA profile's CPU, no-autograd
`transpose` and `permute` implementation against its complete finite reference
population. It retains four separate original archives: the actual-PyTorch
matrix and cold build, literal protocol/resource controls, and literal
interoperability with existing native kernels, plus a separately collected
actual-PyTorch chained-view supplement. Every archive has been restored
into a fresh directory and independently replayed. The gzip bytes are preserved
exactly; parts are at most 8 MiB.

The implementation supports F32, Bool, I64, F64, F16 and BF16 with ranks 0–64.
Results are genuine views with fresh Tensor descriptors and private higher-rank
geometry, shared Storage/Version, and a retained original root. Identity
permutations, same-axis transposes, scalar inputs and empty inputs retain that
view behavior. The existing kernels1466 profile and default selection are
unchanged. This finite qualification does not close whole-PyTorch coverage.

## Completed populations

| Population | Native children | Frames | Whole-Owner observations | Cumulative observed bytes | Whole-Owner rollback bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complete actual-PyTorch matrix | 109 | 36,327 | 65,508 | 53,675,725,888 | 23,938,978,720 |
| Literal protocol, lifetime and resources | 13 | 426 | 678 | 574,871,904 | 116,737,008 |
| Literal existing-kernel interoperability | 1 | 217 | 252 | 181,276,608 | 25,906,752 |
| All three native executions | 123 | 36,970 | 66,438 | 54,431,874,400 | 24,081,622,480 |
| Additional actual-PyTorch chain matrix | 13 | 4,589 | 6,240 | 4,361,909,760 | 1,163,175,936 |

The byte totals count actual complete observations, including repeated bytes.
The archives retain those observations losslessly through the recorded 64 KiB
content-addressed Owner blocks, with each complete Owner's ordered block list,
length and SHA-256. Repeated observations share stored blocks; they remain
individually bound to their process, frame, address and complete contents.

### Main: actual PyTorch and fresh native build

The frozen actual PyTorch reference contains **1,732 detached nonview inputs
and 98,682 calls**, with **71,124 successful outputs and 27,558 recorded
exceptions**. Successful outputs were captured without detaching them. Every
output exposes `_is_view=True`, the input as its Python-object-identical and
TensorImpl-identical `_base`, and the input's Storage and Version.

The fresh native execution consumes that entire population. Each input's
successful views are held together. Public metadata, logical output bytes,
physical geometry, source bytes, shared Storage/Version, root identity and
retained-reference counts are bound to complete Owner memory. After the public
root reference is released, all views remain readable and root lookup is
refused. Releasing the final views reclaims the private root and geometry.
Every failed command checks exact transaction rollback.

The pure reader reconstructs requests independently, consumes all transport
records and Owner blocks, and checks EOF, exits, process identities, byte counts
and all eight owner tables. Three retained negative controls are rejected even
after their outer hashes are recomputed: another live Tensor substituted as
the reported root, an omitted executed observer source, and a changed per-frame
process identity. The original successful evidence remains unchanged.

The archive includes the complete fresh cold build and its exact source graph,
28 compiler requests and objects, linker input, native image, toolchain bytes,
29 process records, reference producers, main producers, raw native execution,
pure replay and actual negative-control bytes/rejections. The outer durable
launcher produced a **185-byte Python tar-extraction deprecation warning**;
`native-launch.stderr` retains it exactly. All four actual child stages exited
zero with empty stderr, as recorded inside the archive. Outer launcher status
and complete stdout/stderr pages are retained beside the archive.

### Controls: literal chains, protocol and resource recovery

The controls use independent literal values and geometry. They make no PyTorch
oracle claim. Six dtypes and ranks 0, 1, 4, 5, 63 and 64 produce 36 three-view
chains. Those chains check direct original-root retention, private geometry,
shared Storage/Version, stale public handles, surviving views after intermediate
release, exact late rollback and final reclamation.

The 83 protocol refusals cover command version/action/reserved words, bad or
wrong-kind handles, invalid axes, duplicate normalized axes, permutation count,
payload range and short payload, no-autograd admission, forward/back references,
validation precedence, and failures late in transactions that already created,
released or changed objects. The total population contains 167 refused
transactions and 6,254 successful literal views.

Twelve separate native children exercise six dtypes and both view actions under
an actual reduced `RLIMIT_AS`. Each valid request asks for 512 views. A baseline
query/read succeeds under the reduced limit; the bulk request returns resource
status 3 with identical whole-Owner pointer and bytes. Restoring the original
limit makes the **identical request succeed in the same PID**. The resulting
Owner allocation exceeds the complete restricted allocation headroom, and all
6,144 recovered bulk views are queried, physically inspected and reclaimed.
The archive retains original/restricted/restored limits, `/proc` status/maps,
page size, requests, responses and every Owner observation. No allocation
syscall trace was collected; these records establish the observed OS-limit
refusal/recovery behavior.

### Interoperability: views consumed by existing kernels

The 36 groups create 72 genuine views, then release the original root's public
handle and intermediate view before running existing kernels. All six dtypes
exercise copy (147), index-select (154) and concatenation/scalar stacking (156).
I64 additionally exercises all-reduce (148), explicit and default-layout binary
operations (149–150), dimension and dimension-list reductions (151–152),
comparisons (153), unary operations (157) and bitwise operations (158).

The **330 results** are checked by independent literal shape/stride and signed
64-bit arithmetic expectations. Each result has fresh Tensor/Storage/Version
identities and the expected physical layout. Source and retained-root bytes
remain unchanged. A late failing command rolls back the entire output-producing
frame in each group. Derived results survive release of all input views and
indices; their final release reclaims all remaining owners. These are literal
interoperability checks, with no PyTorch oracle claim.

### Chains: actual PyTorch root flattening, mutation and release

The separate actual PyTorch reference contains **208 inputs, 1,040 genuine view
calls and 208 in-place fills**, spanning six dtypes and ranks 0, 1, 4, 5 and 64.
It includes scalar and empty inputs, identity permutations, channels-last
layouts, overlapping strides and noncanonical Bool storage bytes. Every output
is retained as the actual returned view. Five views per input exercise
transpose, permutation, identity, a descendant transpose and a new descendant
after releasing Python references to the root and a parent view. The reference
captures raw physical and logical bytes, geometry, shared Storage/Version and
the Python-object-identical original `_base`; 208 complete weak-reference
lifetimes produce 1,664 callbacks after all references are released.

The full native chain matrix uses the same frozen 1,477-function image. It
checks all 1,040 views against that reference, binds query identities to complete
physical Owner memory, verifies 208 shared-Version mutations and reclaims all
eight Owner tables. Releasing a public root or intermediate view leaves retained
descendants readable. The original root remains the base throughout; its
diagnostic handle does not grant public lookup. There are 416 direct permission
refusals on internally retained roots and 1,664 total stale-handle refusals,
each with complete transaction rollback. The pure reader independently
reconstructs every request and verifies all 4,589 frames, 6,240 complete Owner
observations, 5,200 logical reads, process identities, streams and EOF.

For the fill step, native execution temporarily creates an existing opcode-147
detached alias of rank at most four whose physical address set is independently
proved equal to the original fixture, then invokes existing opcode-100 typed
fill. The alias is released immediately. This establishes shared-Storage and
shared-Version interoperability with that existing fill route; it does **not**
qualify a direct rank-N `fill_` API. Both native and pure readers verify the
address-set equality and the exact actual-PyTorch storage changes.

The successful chain native execution ran on the separate local executor
`26e4fc14ef0b`, using all 92 exact cold-build files restored from the already
published `main` archive. Its original smoke run, full run and both independent
pure replays exited zero with empty stderr. All are retained. The archive also
preserves an earlier reader-entry rejection caused by a stale declared reader
pin, two remote `launch_unknown` records, and the subsequent read-only evidence
that their job directories, output directory and service units were absent.
Those remote launch attempts are not credited as executions. The updated
reader declares the actual, unchanged main-reader identity. The smoke's 18
inputs are retained separately and are not added to the full 208-input census.

## Archive inventory and identities

| Bundle | Original files | Original file bytes | Preserved gzip bytes | Parts |
| --- | ---: | ---: | ---: | ---: |
| `main` | 27,903 | 276,478,212 | 40,647,312 | 5 |
| `controls` | 1,186 | 15,630,313 | 1,044,259 | 1 |
| `interop` | 817 | 2,192,347 | 857,607 | 1 |
| `chains` | 8,952 | 16,589,836 | 5,957,609 | 1 |

| Identity | SHA-256 |
| --- | --- |
| Complete HIA source | `6ca6dac2d4faf1a5c9728aff19d7f3158f5368608dad188be9014e1b146491ac` |
| Partition manifest | `96389fbc86fce323e55dc0a3cf801ea5695cbc6f71b86caee20191c3773f6fca` |
| Native ELF | `f31fca2deb4c2b948af39411b4ca1e1cafb6868f6d69be0070fc20c13980ec53` |
| Complete cold build report | `8b8bf9f95f31e80ce5d04c9a005c97d1cdacc7e119d3f1ed877f6f10564e0fac` |
| Main original gzip | `572bce1242ddccdd7e4e7942a16d5a507ee0912d655880755560359c38187b23` |
| Controls original gzip | `0091487d26baf088e5719c08e5ab9bbf4a93be566d6201c2cc320a5d4fbb78bb` |
| Interoperability original gzip | `8d0541351e90aba885e2ca8b5e7208dc34da95623a653c01e361db80caa79040` |
| Chains original gzip | `4c3fd61b62ce9c7f48a782130fbdbb48b8430695170bd60a33b86a054ab70763` |
| Chains actual-PyTorch original gzip | `1c5d81cf78b35f43b60708f6107eefac1bacf86eaccee0cd4e5aa8a915772541` |

Each `archive.json` binds the complete archive and file manifest. The main
manifest is stored as `manifest.json.gz`: its exact 7,238,370 original JSON
bytes decompress from 2,258,128 retained gzip bytes. Both identities are
recorded. Controls and interoperability retain their original plaintext v2
manifests and original verifier. Every original member has a path, mode, byte
count and SHA-256. No archive member is replaced by a summary or an external
download link.

The literal controls and interoperability archives also preserve their first packaging attempt's
script, durable job records and TypeError. That attempt produced its first
archive and failed while printing a duplicate `kind` keyword, before restore.
A new packaging script and new output directories completed all restoration
and pure replay steps. Executed native/controller bytes were unchanged.

## Verify, restore and independently replay

From the repository root, verify every part, original gzip, manifest and
original member of `main`, `controls` and `interop` without executing a native
binary or importing PyTorch:

```sh
python -I -S -B evidence/rankn-views1477-native-20261212/verify.py
```

Restore those three complete archives into a **new** directory:

```sh
python -I -S -B evidence/rankn-views1477-native-20261212/verify.py \
  --restore /tmp/views1477-restored
```

Run the archived main reader against the restored cold build, reference and
native traffic. The output report path must be new:

```sh
python -I -S -B \
  /tmp/views1477-restored/main/records/views1477/main/producer/tests/rankn_views/native_replay.py \
  --execution /tmp/views1477-restored/main/records/views1477/main \
  --reference /tmp/views1477-restored/main/records/views1477/reference-package/views-v3/reference \
  --build-report /tmp/views1477-restored/main/records/views1477/cold/native/build.json \
  --output /tmp/views1477-main-replay.json
```

The two archived supplementary readers bind the same restored cold image:

```sh
python -I -S -B \
  /tmp/views1477-restored/controls/original/repository/tests/rankn_views/controls_replay.py \
  --execution /tmp/views1477-restored/controls/original/execution \
  --build-report /tmp/views1477-restored/main/records/views1477/cold/native/build.json \
  --output /tmp/views1477-controls-replay.json

python -I -S -B \
  /tmp/views1477-restored/interop/original/repository/tests/rankn_views/interop_replay.py \
  --execution /tmp/views1477-restored/interop/original/execution \
  --build-report /tmp/views1477-restored/main/records/views1477/cold/native/build.json \
  --output /tmp/views1477-interop-replay.json
```

The main and supplementary recovery reports record successful fresh restores
and pure replay on the durable execution host. Supplementary restored reports
equal every field of their original pure reports; the main restored report has
the same exact SHA-256 as its original pure report. Local transfer verification
then checks all archive members again. The commands above replay recorded
bytes; they do not claim a new native or Torch execution.

Restore the complete chain supplement, its original 19-file actual-PyTorch
reference and the shared cold-build files, then rerun both the archived smoke
reader and the complete 208-input reader in a **new** directory:

```sh
python -I -S -B tests/rankn_views/verify_chain_archive.py \
  --package evidence/rankn-views1477-native-20261212/chains \
  --published-main evidence/rankn-views1477-native-20261212/main \
  --output /tmp/views1477-chains-restored
```

This verifies each complete compressed stream and original file before replay,
preserves all 8,952 chain records and all 92 shared cold-build files, and requires
both newly produced pure reports to equal every field of their originals. The
retained [chain recovery report](chains/recovery-report.json) records that full
restore and replay, with its actual child streams and process records beside it.
The original actual-PyTorch gzip is retained byte for byte inside the chain
archive. No new native or Torch process is launched by this verification command.

## Qualification boundary

The main Torch population starts from detached nonview fixtures. It establishes
genuine base identity for that complete population. Existing-view-to-view root
flattening is additionally covered by literal native controls and the separate,
complete 208-input actual-PyTorch chain supplement described above. Autograd, other devices,
sparse/quantized/complex tensors, negative strides, encoded large-empty-offset
ABI cases, a direct rank-N fill API and whole-PyTorch feature coverage remain
outside this profile.

Earlier native records lost in a transient executor reset are not counted in
this delivery. All counts and identities above refer to the new durable native
run, its complete original bytes and the retained restoration/replay results.
The frozen source profile remains byte-identical. The earlier three-population
scope and its original boundary statements remain recorded unchanged in
[qualification.json](qualification.json); the subsequent actual-Torch chain
closure and its precise fill-route boundary are recorded separately in
[chains/qualification.json](chains/qualification.json).
