# Current96 signed integer scalar conversion

This package applies the reviewed scalar conversion change to the storage dtype assembly published in commit `99879b14c8fe0b96a5cc1aed7d348ee239c39657`. It updates `heptatorch/_tensor.py` in both client trees. The 82 source files and the native program stay byte-for-byte identical.

## Behavior

For int8, int16, and int32, constructor, full, and fill now check the original scalar before integer truncation. Out-of-range values, NaN, infinity, and Python integers outside the appropriate host scalar range raise the observed exception type and exact message. Constructor and fill use their separately observed scalar type names and host integer limits. Python here encodes the scalar ABI; native tensor storage, fill, view behavior, versioning, and no_grad behavior continue to execute in HIA.

The canonical and matching clients were independently executed on native `411b8f25b2f357812911436dfede34ebfdfdaec619e53b1c0655548a6e4edfaa`. Each matched all 1,464 fixed signed-integer boundary observations: 61 scalar values × 3 dtypes × 2 shapes × 4 operations. The previous 1,020 matches were retained and the 444 observed differences were repaired. Each also retained 444/444 half boundary matches and 480 matches / 960 original assertions in the original 680-case fill population. The remaining 200 unsupported original cases are complex32 and the four float8 dtypes. The original all680 processes retain exit code 1.

## Apply

First reconstruct the SOURCE12 base with `ordinary_hia_current96_entry_r46_v1`, then apply `ordinary_current96_storage_dtypes_r46_v1` as documented in `docs/r46-current96-storage-dtypes.md`. With that storage assembly as the input:

```bash
python3 -I -S -B tools/current_runtime/ordinary_current96_signed_scalar_r46_v1/apply.py \
  --base-assembly /absolute/path/to/storage-assembly \
  --output /absolute/path/to/new-signed-scalar-assembly
```

The declared assembly budget is 120 seconds and 2 GiB. The entry validates every package member, the complete 82-source and both 14-client memberships, all original 14 compiler limits, the original typed 64-unit builder, and the exact forward and inverse client edits. It writes fresh source82, client14, canonical-client14, records, ASSEMBLED_FILES.json, and REPORT.json. It restores complete recorded reports from verified compressed parts; it does not execute their native programs. `clients/` contains the two readable changed Python files.

## Evidence and scope

The records preserve the complete fixed reference, the complete six updated native reports, both previous 1,020/1,464 reports, the controller binding inverse, and actual request/exit/witness/stdout/stderr/stdin evidence. The original resources and failures remain recorded. Source-native identity is 16,453,632 bytes with the SHA-256 above. No new SOURCE admission or full PyTorch contract qualification follows from this scalar increment. This package does not include the separately running Mish or high-rank candidates.
