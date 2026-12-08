# Native execution evidence, 2026-12-08

This directory preserves the complete three Hardtanh/ReLU6 component run
directories and three independent audit run directories, including failures.
The archive has 3,493 regular files and 131 directories: 259,809,961 original
file bytes compressed to 1,909,952 bytes in one XZ part.

The recorded final native result is 919 HIA functions, 17 objects, two identical
cold builds, 852 required cases, 622 backwards, 38 runtime controls and 74
source-admission controls. The additional independent result is 176 cases and
96 retained-view-gradient comparisons on the same source and native ELF.
These finite results do not establish a complete PyTorch rewrite.

## Verify after cloning

Run from any directory, using the script's actual path:

~~~sh
python3 -I -B verify_archive.py
~~~

The script's default evidence directory is its own parent. No Torch package,
compiler, native execution, network access or original remote directory is
required. The full readback checks every archive member, the XZ checksum and
EOF, two builds' 34 source/object bindings, all 2,359 expected-byte index
entries, 31 CI watched inputs, 282 qualification input pins and the four
preserved failure outcomes. It validates recorded results; it does not rerun
numerical qualification. verification.json records the successful complete
readback, including an additional byte-for-byte comparison with all six
original raw directories. readback-job.json records the authoritative
successful exit and complete logs of that readback/transport job.

archive.json pins the archive part, manifest.json, and the two archive
tools. All of these files are required for offline verification. The large
manifest is an external index and must be published alongside the archive;
it is not embedded in the archive. receipt.json records the original
qualification outcomes and evidence identities. pack-report.json is the
earlier packaging-stage report; its not-yet-readback-verified status describes
that earlier stage, before the successful verification.json.

## Exact scope

The complete archived raw directories are:

- clamp-ci-v1: native 916 layout failure.
- clamp-ci-v2: first 919 source refused for a duplicate SSA name.
- clamp-ci-v3: final 919 native qualification PASS.
- audit/clamp-independent-witness: original retained-gradient getter error.
- audit/clamp-independent-witness-v2: huge-singleton layout failure.
- audit/clamp-independent-witness-v3: final independent audit PASS.

The archive also includes all three audit scripts, the independent review,
terminal job receipts, and 285 snapshotted inputs including the 275 pinned
transitive source inputs, compiler/linker and installation provenance. It
retains every generated source/object/ELF file, protocol stream, expected-byte
file, process result and partial failure record in those six directories.
The Python/Torch installation itself is not vendored.

The original README watched during CI is preserved under
inputs/development/tools/current_runtime/clamp_activations_f32/README.md,
with SHA256 8074f966352a7340b805357ccbad8604fe7cdfb586f95578b89053de4aaf5a78.
It is the historical draft; the component's published README documents the
final layout fix and final counts.

## Identities

- Final source: 04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb.
- Final native ELF: d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b.
- Complete compressed archive: 89c2459a4657bea0783ae48e927e4d3d0f5e66a74b44d90ca7a3e6423074304c.
- File manifest: 4e9d5e524552e1635507c8a69c7265bc35f677e5fe7f879adefafe03ec260003.

prepare_transport.py can regenerate bounded ASCII base64 transfer blocks
without changing any archive byte. Each block represents at most 49,152
binary bytes; read at most three blocks together when a tool's 262,144-byte
response limit includes metadata. transport-manifest.json preserves the
39-block transfer hashes and the expected Git blob SHA1 for the archive part.
The transfer blocks themselves are temporary and are not required to verify
the published archive.

## Public transport metadata

The public job summaries omit only the internal launch_nonce transport field
and explicitly record transport_fields_omitted. Complete original job records
are retained privately. All six numerical run directories, including failure
records, and all source, object, ELF and expected-byte artifacts are unchanged.
The only changed archive member relative to the prepublication copy is
metadata/terminal-jobs.json; no numerical outcome or input was altered.
