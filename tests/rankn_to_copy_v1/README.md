# Exact native `to(copy=True)` qualification

The standalone 2,442-function image passed the complete fixed gate: 1,738 actual
Torch conversions, 1,614,518 compared elements, 54 protocol/rollback/legacy
refusal controls, 6 independent-output lifetime cases, and 6 genuine allocation
failures followed by 6 successful recoveries. The run used 57 clean native
sessions, 5,345 request frames and 5,396 complete Owner observations. Refusals
compared 46,135,584 committed Owner bytes for exact rollback.

## Accepted identities

| Artifact | SHA256 |
| --- | --- |
| Complete parent2431 source | `dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d` |
| Complete accepted2442 source | `a78c10e760231ed16f912df530206c0bccb9840c32a3652c445193eb1470a6b8` |
| Complete accepted native ELF | `348732c039cb75308bf15199643edfc8ee2180a2a94dcab5bbdfe3eb3914b0fe` |
| All actual Torch observations | `ca60f310ce3001cc4728f609db466f0e3e63283ad28a4571d70db35f8f70ebd3` |
| Fixed complete input matrix | `514ea93dcbab0e9e01306feb69acfa471fe95be497ca389c02923a95fa493df9` |

The native image is 9,224,192 bytes and was built from 44 freshly compiled units.
Its complete source is 7,610,422 bytes. No native object was reused. The build is
recorded at `/workspace/scratch/d5c0a953b5f8/to-copy2442-build-v3`; the complete
accepted gate is `/workspace/scratch/d5c0a953b5f8/to-copy2442-tests-v4/report.json`.
The actual reference is `/workspace/scratch/d5c0a953b5f8/to-copy-reference-v2`.

The unchanged complete gate also passed on the cumulative 2,455-function image
containing readonly-view validation and argmin/argmax before this copy extension.
That run is `/workspace/scratch/d5c0a953b5f8/to-copy2455-tests-v1/report.json` and
uses the same actual reference, predicates and controls.

| Cumulative artifact | SHA256 |
| --- | --- |
| Complete parent2444 source | `5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09` |
| Complete accepted2455 source | `b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e` |
| Complete accepted2455 ELF | `f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb` |

## Fixed numerical population

| Population | Conversions |
| --- | ---: |
| Every ordered dtype pair, both formats, five basic layouts | 360 |
| Every pair and format on scalar inputs | 72 |
| Every pair and format at rank64 | 72 |
| Every pair and format on three empty shapes | 216 |
| Every pair and format on 4D/5D channels-last layouts | 144 |
| Fractional, rounding, overflow and nonfinite raw-word boundaries | 72 |
| Every rank from0 through64 in both formats | 130 |
| Singleton axes with extreme legal strides | 48 |
| NaN vector prefixes and scalar tails across six layouts | 600 |
| Every 16-bit input word, both small floating dtypes, every target and format | 24 |
| **Total** | **1,738** |

The six public dtypes are Bool, I64, F16, BF16, F32 and F64. Layouts include
contiguous, gapped, permuted, zero-stride, overlapping, partially contiguous and
channels-last inputs. The exhaustive population comprises 1,572,864 elements.
Every case checks actual dtype, shape, strides, offset, complete physical and
logical bytes, unchanged source ownership, fresh Tensor/Storage/Version and
complete cleanup. There is no tolerance or NaN-payload waiver.

`reference.py` runs actual `Tensor.to` with `copy=True` under the pinned official
Torch `2.15.0+cpu` build, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with
`ATEN_CPU_CAPABILITY=avx2` and one intra/inter-op thread. The collector checks
the three inherited official loaded-member SHA256 pins before and after
execution and retains `/proc/self/maps`, complete process streams, raw inputs,
raw outputs and producer snapshots. It does not claim complete installation or
whole-wheel custody from those three loaded-member checks alone.

## Running the gate

First build the image with
[`rankn_to_copy_v1/build.py`](../../tools/current_runtime/rankn_to_copy_v1/build.py).
Create a fresh actual-Torch reference directory:

```sh
python3 -I -S -B tests/rankn_to_copy_v1/collect_reference.py \
  --python /absolute/path/to/pinned-torch/bin/python \
  --output /new/absolute/reference-directory
```

Then run the complete native gate against that image:

```sh
python3 -I -S -B tests/rankn_to_copy_v1/run.py \
  --binary /absolute/build/native/heptatorch \
  --build-report /absolute/build/native/build.json \
  --source-sha256 a78c10e760231ed16f912df530206c0bccb9840c32a3652c445193eb1470a6b8 \
  --parent-source /absolute/path/to/2431/aggregate.hepta \
  --reference /absolute/reference-directory \
  --output /new/absolute/qualification-directory
```

For a cumulative parent, supply its explicit `--parent-sha256` and the actual
complete successor `--source-sha256`. Binding recomposes the whole successor
from that exact parent and validates every original compiler input, object,
compiler/linker process stream, linker request and executable. The numerical
predicates and actual-reference population remain unchanged.

## Preserved unsuccessful attempts

All three unsuccessful gate attempts remain distinct from the accepted result:

1. `to-copy2442-tests-v1` stopped after 598 passing cases. It identified the
   F64-to-BF16 contiguous vector16 NaN prefix; the new converter was repaired and
   120 targeted actual-reference cases were added before qualification.
2. `to-copy2442-tests-v2` stopped after 628 passing cases. It identified that
   F16-to-F32's special NaN tail belongs only to a jointly contiguous whole copy,
   including rank-zero scalar copies. The new fill dispatcher was repaired.
3. `to-copy2442-tests-v3` passed all 1,738 numerical cases and all protocol and
   lifetime cases. Its original allocation fixture requested 134,217,728 logical
   elements, exceeding the inherited 16,777,216-element input limit, and correctly
   received status2 during input construction. The fixture was corrected to the
   admitted maximum. The native source stayed unchanged. The final complete v4
   gate observes status3 from six real output-allocation failures under the
   unchanged 24 MiB process limit, complete rollback and successful recovery.

These are native differential tests of this bounded CPU extension. The report
keeps `full_pytorch_rewrite_complete` false and does not change the default runtime.

## Saved evidence

[`evidence/result-v1.json`](evidence/result-v1.json) records both accepted images,
counts, unsuccessful attempts and archive identities. The binary archives are
retained as private Library execution checkpoints, outside public Git history:

- `HeptaTorch_ToCopy_Transcripts_20261216.tar.gz` contains both actual-reference
  collections, both accepted native runs, all three unsuccessful native runs,
  complete request/response streams, Owner snapshots, producer snapshots,
  original failed-case records and complete candidate source receipts.
- `HeptaTorch_ToCopy_NativeBuild_20261216.tar.gz` contains the entire accepted
  standalone cold-build tree, including all 44 objects, complete compiler/linker
  streams, linker input, native tools and executable.

Each archive includes a complete member-size/SHA256 manifest. The public receipt
records exact byte sizes and hashes without private Library identifiers. The
public source and tests reproduce the runs using explicit build and reference
directories; neither test execution nor its readers require an archive inside Git.
