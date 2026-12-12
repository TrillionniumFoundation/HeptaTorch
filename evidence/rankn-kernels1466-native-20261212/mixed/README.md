# Complete mixed-operation native records

All 72 fixed chains passed actual native execution on the recovered complete
1466-function image and a separate archive-only reader. Expectations are
elementary signed64 wrapping arithmetic and explicit address enumeration.
This gate collects no Torch oracle and claims no complete PyTorch acceptance.

| Identity | SHA-256 |
| --- | --- |
| Complete HIA source | `d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180` |
| Actual native image | `aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0` |
| Live controller | `a08605ad1b5aee2c6e6151ab118b1c79235b2093ad61a60c19c2f2927a62d90c` |
| Independent reader | `9e1636260bdd4433436f198a78f5aed9f5de53642c12ab40c601b0f051b4665e` |

The [sibling integer/build package](../integer-build/README.md) retains the
complete 28-object cold build and its native toolchain, source and linker
transaction. Both controllers bind that exact build before checking records.

## Executed population

Ranks 0, 1, 4, 5, 63 and 64 each combine four unary actions with three bitwise
actions. Inputs have offset 1 with physical guards 101 and -102. A includes
the signed64 endpoints; B uses the fixed logical sequence
`[7, -8, 9, -10, 11, -12]` scattered through Fortran strides `[1, 2]` for the
first two nonscalar dimensions. Remaining dimensions are singletons.

One frame creates five inputs, joins `(A, B, A)` using cat or scalar stack,
then performs unary, bitwise with a high-bit mask, signed comparison,
last/first index selection and sum. It queries and reads all six results.
Two complete chains deliberately fail at the final invalid unary action or
reserved opcode 155; both restore the entire committed Owner mapping.
The successful case releases all five inputs, checks all six surviving
outputs, then releases those outputs and verifies that no public Tensor or
private geometry owner remains.

| Independently verified observation | Count |
| --- | ---: |
| Fixed cases / native processes | 72 / 6 |
| Complete request/response frames | 366 |
| Whole Owner observations | 504 |
| Raw Owner bytes checked | 342,870,912 |
| Rejected complete transactions | 144 |
| Exact rollback bytes checked | 95,940,864 |
| Derived operation results | 432 |
| Distinct fresh Tensor/Storage/Version groups | 792 |
| Output logical reads | 864 |

The reader imports neither the live controller nor a native launcher. It
checks every request byte, response, transport frame number, PID, byte count,
open-stdin flag, recorded EOF, public metadata and complete physical Owner.
Input storage including guards equals its creation payload and input Versions
remain zero. Every output-owned descriptor, Storage, Version and geometry byte
survives the input releases unchanged.

## Retained originals and restoration

`records.tar.gz.part-000` holds a 514421-byte gzip archive, SHA-256
`53269b425cc6f872f5f0eb6fb354bc1e4f00d3a0e06fb02aea71d283d54f53ab`.
Its manifest covers all 267 original files and 2480019 uncompressed file
bytes, including compressed whole Owner snapshots, full transport and the
original controller sources. No successful case is selected out.

```sh
python3.12 -I -S -B evidence/rankn-kernels1466-native-20261212/mixed/verify.py \
  --restore /absolute/new-mixed-records
python3.12 -I -S -B tests/rankn_kernels_v1/mixed_replay.py \
  --native /absolute/new-mixed-records/records/kernels-mixed-recovered-v1 \
  --binary /absolute/restored-build/native/heptatorch \
  --build-report /absolute/restored-build/native/build.json \
  --output /absolute/new-mixed-replay.json
```

The binary and build-report paths must refer to the complete bound build;
the reader checks those bytes without executing the binary. Full restoration
was performed, followed by another complete pure replay of the restored
records. `restored-replay.json` is identical to the original pure-reader
result. These are new executions after the executor reset, with no numerical
qualification transferred from a different image.
