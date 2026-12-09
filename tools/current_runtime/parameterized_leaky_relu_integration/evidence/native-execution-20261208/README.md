# Completed 933-function / 32-matrix execution and independent readback

The original shared-image gate completed with **SCOPED_PASS** and a durable zero
exit. Both cold builds contain the same 17 objects. All 32 matrices, the separate
216-case broadcast witness, 582-case generic view-gradient witness, and complete
140-session owner witness used the recorded final source and ELF.

| Identity | SHA-256 |
| --- | --- |
| Final HIA source | 54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10 |
| Native ELF | 955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284 |
| Complete original run report | 6581fda1f8cdcbb913f2534befcb6efcf31183807800ec15d710430ef2ec27ca |
| Complete independent readback report | 7acec7bb9c1fd0d53922457d713e257a1ef9d7de1c2853ae576409d7d806ab36 |
| Lossless readback evidence archive | eb4a760340e58c11a221e78b9893d706a8279ee7b5213cc61ca660fcc68801bc |

## Actual independent checks

The independent reader completed with a durable zero exit. Its complete report
is [independent-readback-report.json](independent-readback-report.json).

- The 32 -> 31 -> 30 -> 29 -> 27 -> 19 report chain and actual child report hashes.
- Two cold builds, all 17 source/object identities, and the same final ELF.
- All 64 coordinator processes and 128 complete stdout/stderr streams.
- All 398 captured native transports and 654,103 request/response frames.
- Every frozen request and retained reference byte for the 9,672 LeakyReLU,
  216 broadcast and 582 generic-gradient cases.
- The original 140-session owner Replay, including physical owner records,
  mappings, resource actions, EOF, and all eleven strict custody checks.
- All 51,275 original raw files, totaling 1,310,409,199 bytes, and 64,272 bound
  files reopened and checked at the end.

The original old31 numerical predicates were not all rerun by this reader.
The LeakyReLU and generic captures do not save every live /proc owner image.
Their captured-byte predicates and the precise remaining on-site-only assertions
are enumerated in [selected-numerical-replays.json](selected-numerical-replays.json).
The 140-session owner witness has complete physical replay.

## Complete published payload

The 1,983,956-byte [readback-evidence.tar.xz](readback-evidence.tar.xz) preserves
85 complete regular members, including:

- The original full 128,019-byte run.json, its complete inherited reports,
  original terminal/logs, and all four new suite reports.
- Every file in the completed v4 independent readback output directory, including
  the full 12,667,390-byte raw manifest and 18,761,230-byte bound-input manifest.
- All seven source files for each of the four frozen reader versions.
- Original v1-v3 failure reports, their complete terminal streams and source
  snapshots, followed by the successful v4 terminal record.

[The manifest](evidence-archive-manifest.json) records every member's full SHA256,
size and mode. The portable archive verifier was actually run successfully on
the remote host and again on the publication host. It checks every member, one
complete XZ stream, and a zero-only TAR tail. The complete verification receipt
is [evidence-archive-verification.json](evidence-archive-verification.json).

The three failed reader attempts remain failures. They exposed the retained
observer's nested source identity, the absence of schema keys in older reports,
and the original19 process receipts embedded in suite entries. The successful
reader admits these exact original layouts and still requires all source/ELF
identities, 64 complete process receipts, and all corresponding bytes.

## Verify the published bytes

From the repository root, with standard-library Python:

```sh
python3 -I -B tools/current_runtime/parameterized_leaky_relu_integration/validation/verify_evidence_archive.py \
  tools/current_runtime/parameterized_leaky_relu_integration/evidence/native-execution-20261208/readback-evidence.tar.xz \
  --expected-sha256 eb4a760340e58c11a221e78b9893d706a8279ee7b5213cc61ca660fcc68801bc \
  --expected-run-sha256 6581fda1f8cdcbb913f2534befcb6efcf31183807800ec15d710430ef2ec27ca \
  --expected-readback-sha256 7acec7bb9c1fd0d53922457d713e257a1ef9d7de1c2853ae576409d7d806ab36
```

This command performs no extraction, native execution, Torch execution, or
compiler execution. It verifies the complete published evidence bytes and
their internal identities. The original numeric execution-directory reader is
[verify_full32.py](../../validation/verify_full32.py); its exact seven-file
frozen identity is [reader-source-manifest.json](reader-source-manifest.json).

## Scope retained

The original 1.31 GB native execution tree remains at its recorded location:
`/home/qq/heptatorch-cbbf7222-20261208/native933-full32-final-v1`.
This published evidence archive contains its complete manifests and reports;
it does not contain that original physical raw tree.

The original independent report therefore keeps complete_archive_verified=false.
The publication receipt keeps complete_original_execution_archive_published=false.
Canonical35/F64 qualification has its own reports. canonical35_plus1124_credit,
canonical_credit and full_pytorch_rewrite_complete remain false here.
