# Current96 signed integer scalar increment

This increment corrects the Python scalar ABI conversion for int8, int16, and int32 in the two storage clients. The HIA source, native tensor operations, and fixed native program retain their exact identities.

## Implemented behavior

Constructor conversion, full, fill, and fill under no_grad now validate the source scalar before integer truncation. This preserves the frozen reference's boundary behavior for fractions below the minimum, fractions below the upper exclusive limit, NaN, infinity, and large Python integers. Constructor and fill retain their distinct host integer bounds, exception types, and target type names. All int64 paths remain byte-identical outside the shared function signature and constructor keyword plumbing; int64 uses its previous conversion branch.

The readable changed files are in the package's clients/canonical/heptatorch/_tensor.py and clients/matching/heptatorch/_tensor.py. CLIENT28_FORWARD_INVERSE.json preserves both complete preimages, complete endpoints, and all four exact edits per file.

## Actual observations

Every row below used native 411b8f25b2f357812911436dfede34ebfdfdaec619e53b1c0655548a6e4edfaa, 16,453,632 bytes. Both complete client trees are pinned separately.

| Population | Canonical | Matching | Recorded outcome |
| --- | --- | --- | --- |
| Signed integer scalar boundaries | 1,464/1,464 | 1,464/1,464 | Actual native exit 0 |
| Previous signed scalar observations | 1,020/1,464 | 1,020/1,464 | Original exit 1 preserved; all 444 differences repaired |
| Half precision boundaries | 444/444 | 444/444 | Actual native exit 0; previous 444 retained |
| Original fill population | 480/680 | 480/680 | 960 assertions matched per client; 200 unsupported; original exit 1 preserved |

The 1,464-case population is fixed: 61 scalars × three dtypes × two shapes (scalar and length-three) × four operations. It includes 33 integers, 24 floating-point bit patterns, two signed quiet NaNs, and two booleans. The collector reads every complete native report, artifact, Owner observation, and independent wire replay. It verifies the complete client forward/inverse transformation and unchanged source/native identities. The 200 unsupported fill cases remain complex32 plus four float8 dtypes.

The original 680 native processes each retain a 300-second, 4-GiB budget; the half444 and signed1464 processes each retain 600 seconds and 4 GiB. The frozen Torch reference remains independently identified by its full report and actual process records. It is not loaded by the public assembly entry.

## Reconstruct the exact client and source

Use CPython 3.12 or newer and fresh output directories:

~~~bash
python3 -I -S -B tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py \
  --output /absolute/path/to/base
python3 -I -S -B tools/current_runtime/ordinary_current96_storage_dtypes_r46_v1/apply.py \
  --base-assembly /absolute/path/to/base \
  --output /absolute/path/to/storage
python3 -I -S -B tools/current_runtime/ordinary_current96_signed_scalar_r46_v1/apply.py \
  --base-assembly /absolute/path/to/storage \
  --output /absolute/path/to/signed-scalar
~~~

The three declared assembly budgets are respectively 3,000 seconds/4 GiB, 1,200 seconds/4 GiB, and 120 seconds/2 GiB. CI uses those same process limits and preserves each stage's stdout, stderr, and complete result. No compiler, linker, native process, or Torch process executes in this default three-stage assembly.

The signed scalar entry checks the exact package membership, manifest, all 82 source identities, both distinct 14-client input/output trees, every client edit and its inverse, all original fourteen compiler limits, and the original typed 64-unit source checks. It creates source82, client14, canonical-client14, records, ASSEMBLED_FILES.json, and REPORT.json. All 28 recorded proof files are restored byte-for-byte from bounded compressed parts.

The actual public entry completed with exit 0, 182 bytes of stdout, empty stderr, and all 110 output files equal to the checked expectations. Its complete output report is 1,672 bytes with SHA-256 4f85159fde3e25d1fc66758b6ad99d0727debf73e3e1abaf91da436a1f20012e. See [the execution record](../validation/current96-signed-scalar-r46/ASSEMBLY.json).

## Native build and remaining qualification

The [storage package](r46-current96-storage-dtypes.md) retains the optional original compiler/linker path. A separate actual invocation of that published package has reproduced native 411b8f25… with all 64 compiler processes and the linker successful, no object reuse, the original fourteen limits, and the original source identity. Its complete 106,399-byte build record is preserved in this package's published_storage_cold/BUILD.json record.

The signed scalar package leaves source counts at 4,415 functions, 44,827 blocks, 210,217 instructions, and 24,254 external calls. It does not transfer results to the concurrently developed Mish or high-rank images. SOURCE12 still applies to the previously admitted base and the full subsystem contract registry remains 0/17. The remaining dtype cases and same-image broader regressions continue as separate work.
