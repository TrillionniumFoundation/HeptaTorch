# F32 binary1525: complete cold and ordinary native records

This checkpoint publishes the native HIA implementation and the complete original
cold-build, native execution and retained-byte replay files. The native matrix
passed 496 fixed recipes and 1,488 add/sub/mul calls. Its finite scope covers every
rank 0 through 64 with same-dtype CPU F32 inputs and exact unit alpha.

## Actual subject and observed result

| Item | Fixed identity or count |
| --- | --- |
| HIA source | `d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593` |
| Native ELF | `eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d` |
| Complete cold report | `a31394b4b9bc683c2e5c89b829c2857f7ab9313f0b1c6adfd4a5cbe9f76a843f` |
| HIA functions / objects / actual build processes | 1,525 / 29 / 30 |
| Actual native report | `9aa68bdd974fc2ce377f96d8658a6ac88d962db90113d3555157073d03156269` |
| Complete retained-byte replay report | `dbb86e8fbee76aaaf4178ddfae7261b1d76c768574c2143ee073830df42dcde0` |
| Native children / frames / whole Owner observations | 31 / 3,503 / 3,472 |
| Complete logical reads | 3,968 |
| Accumulated original Owner bytes | 2,427,011,328 |

The complete source inverse preserves all 1,511 parent definitions and every
original source byte. Only the parent dispatcher is replaced. All other 1,510
parent bodies remain exact; fourteen HIA definitions add F32 storage width and
the established output-layout selection to the existing checked broadcasting
loops. Each successful output owns independent Tensor, Storage and Version
identities, survives release of its inputs, and is finally reclaimed.

Native and replay controllers passed with exit zero, complete output streams and
empty stderr. The replay reconstructs the wire bytes independently and reads all
original Owner blocks. It shares the Cartesian semantic checker with the native
controller; it is not a second independent numerical oracle. The raw records
preserve every check and result, including all successful input-immutability,
output-identity and lifetime observations.

## Complete original archive

The three `native/records.tar.gz.part-*` files concatenate to the exact original
17,271,405-byte gzip, SHA-256
`7a0ca7f626c8699349c800a70b3eeebef94682cecbdb3589b2e012b70eb0427b`.
The archive contains 11,613 original files, totaling 68,947,547 bytes, plus its
complete member manifest. The external compressed manifest decompresses to the
same original manifest bytes. Every member name, size, mode and SHA-256 was
checked by `tests/rankn_f32_binary/verify_archive.py`; its actual process and
output are retained alongside this document.

Archive roots are:

- `cold/`: complete source composition, source admission, partitioning, all 29
  compiler inputs and object streams, 30 process receipts, toolchain binaries,
  literal linker request and final image.
- `execution/`: all original native and pure processes, complete request/response
  streams, 496 case records and lossless whole-Owner block storage.
- `smoke/`: the preceding nine-case ordinary check, kept as a separate attempt.
- `repository/`: the exact 38 source and test-dependency files used by the run.
- `parent1511/`: the complete frozen parent aggregate.
- `preparation-failures/`: the first preparation's observed exit 137, before any
  native compilation or numerical execution. Its cause remains unconfirmed.

```bash
python -I -S -B tests/rankn_f32_binary/verify_archive.py \
  --archive-directory evidence/rankn-f32-binary1525-native-20261212/native \
  --output /absolute/archive-verification.json
```

An optional `--restore /absolute/new-directory` restores the verified original
files to a new directory. This reader never starts native code or PyTorch.
Archive byte validation is distinct from a fresh numerical replay. The original
successful replay is included; this checkpoint does not claim an additional
replay executed from the restored archive.

## Second independent cold build

A subsequent complete source composition, partition and 29-object compilation
finished successfully in a new directory. All 30 actual compiler/linker
processes completed, with no object reuse. The complete ELF and every object
match the first cold build byte for byte. The outer process exited zero with
complete streams and empty stderr; the strict build reader passed separately.

The `second-cold/` directory contains its original build and source-admission
reports, captured outer process and streams, the complete member manifest and
two archive parts. Concatenating those parts reproduces the original
8,575,832-byte gzip, SHA-256
`6edb1407b7494cbedb36ba7446bd5fb2fe8e84efd72f2050d26df2ce50e401c5`.
All 133 original files / 47,920,417 bytes were checked against that manifest.
This is a second actual compilation; it executes no tensor program or PyTorch
and grants no additional numerical qualification.

## Reference and qualification boundary

The separate pinned actual PyTorch producer completed all 496 recipes / 1,488
operations with exit zero and complete streams. The authoritative job-status and
original stream observations are preserved in
`reference-completion-observation.json`. Its complete seven-file reference
collection and independent reader are still a separate publication gate.
Native/reference physical-layout agreement is therefore not claimed here.

The original35/F64 qualification on this 1,525-function image is also separate.
The finite result does not establish every IEEE exceptional value, dtype
promotion, scalar alpha, autograd, device backend or public API contract. The
complete PyTorch rewrite remains HOLD: 0/2,590 native contracts, 0/688 derivative
contracts and 0/17 complete subsystems. Canonical800 remains the default.
