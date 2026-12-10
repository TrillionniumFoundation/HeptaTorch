# Actual independent cold builds of integrated1036

The original source-control and full source-projection processes exited0, then
both native cold builds and both complete physical build admissions passed.
Each build contains1,036 functions and22 native objects. All46 native compiler
and linker processes exited normally. Every source unit, object and executable
was compared as complete bytes; the outputs have distinct physical file identities.

The common source SHA-256 is
`97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105`.
Both native images have SHA-256
`f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56`.
`qualification.json` retains the complete original pair report and receipt hashes.

The lossless archive retains all738 actual generated files and111,806,973
uncompressed bytes, including source-input snapshots, both complete source
proofs, both original build directories, source/object/ELF files, process
arguments and complete stdout/stderr. Every archive entry's bytes and mode were
read back and compared to its original physical file.

The archive is21,002,656 bytes, SHA-256
`cbd8d5ed1a5d26be72b46b7a3dcaff3cb3bea8d3c1cbd79e81ee00150a94bad6`.
Reconstruct its three ordered binary parts with the existing checked assembler:

```sh
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/integrated_logsigmoid_f32/evidence/two-cold-20261210/multipart.json \
  --output /tmp/integrated1036-two-cold.tar.xz
```

This evidence establishes the complete source admission and independent cold
builds. Strict numerical matrices, resource tests, physical replay and canonical
compatibility have their own required results.
