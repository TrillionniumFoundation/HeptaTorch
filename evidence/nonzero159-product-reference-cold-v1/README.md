# Nonzero159: product sources, fixed reference and independent cold build

This increment publishes all 26 product files and all 39 fixed-reference files for CPU I64 `nonzero(as_tuple=False)`. The complete 1,451-function HIA aggregate and native execution were published in the [producer/native increment](../rankn-i64-nonzero1451-producer-native-v1/README.md).

| Stage | Actual result | Evidence |
| --- | --- | --- |
| Product source | Complete source and parent inverse; fixed parser, SSA and partition checks | [Source report](source/report.json) |
| Own cold build | 28 fresh objects; 29 successful compiler/linker processes; 6,098,944-byte ELF | [Full build report](cold/build.json) |
| Fixed reference source | All 39 frozen files and original derivations | [Source report](reference-source/report.json) |
| Fixed Torch reference | 6,756 successes; 11 custody checks and all 12,567 installed members preserved | [Actual report](reference/report.json) |
| Full observation census | All 17 snapshot fields and original values retained; 492 output geometry classes | [Census](reference-census/report.json) |

The reference is fixed to PyTorch 2.15.0 commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` and the recorded 2.15.0+cpu wheel. The observation stream contains 71,662,347 bytes, SHA-256 `9b5b6f1ed9a20b5de212eea02be0b460b1fdc08aeff87f708b9cd77981a755cc`. The HIA source SHA-256 is `8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d`; its own ELF SHA-256 is `5fe7348be109c0f8c54cf5ae6449ec5b1a430211730cdfde4705e642f2dd148e`.

The review files retain complete original H requests, terminal records and output streams. Prior reference SOURCE transport uncertainty remains in history; same-key reconciliation is not a second execution. This publication reruns no source, reference, build or numerical qualification.

The [65-file manifest](complete65-manifest.json) binds all sources. Product files live under `tools/current_runtime/rankn_i64_nonzero_v1` and reference files under `tools/current_runtime/rankn_i64_nonzero_reference_v1`. Physical modes are recorded separately from Git 100644.

The original observation stream, installed wheel tree, native ELF and objects, and native request/response/Owner records remain external and are identified by their original evidence. This increment is not a complete offline copy of those datasets. The finite CPU I64, no-AD, `as_tuple=False` qualification does not complete an upstream schema or promote the canonical default. Independent pure replay has its own source and execution record.
