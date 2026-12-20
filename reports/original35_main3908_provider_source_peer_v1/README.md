# Independent main3908 original35 candidate-provider source review

Status: PASS for the fixed provider source/API boundary, after preserving and correcting one confirmed source-interface defect. This does not qualify the full original35 suite or any new candidate workspace.

## Confirmed source defect and exact correction

The original candidate e935457c360abaef2df91494d4d44692c20506d7 called JSON canonicalization directly on the fixed source parser's import ABI map. The original parser returns three tuples of bytes per import, while the published plan contains three arrays of strings. The first complete published unit with imports is ordinal 2, main_callforward_3908_v1_01, with nine imports; the complete Owner has twenty-one. The old expression therefore cannot serialize these original bytes tokens using its unmodified json.dumps call. This is a source-derived finding; no Python failure was executed by this peer.

The fixed candidate bac61e805ff35c715fc19ddea1321b02bf91f70a adds one explicit json_import_abi helper and applies it at that one full-map comparison. It strictly accepts the original dict/three-tuples/bytes representation, decodes each complete token using strict ASCII, preserves all parameter/result/effect order, and compares every resulting ABI component to the published plan. Global canonicalization and all other candidate source remain exact. Both whole inverses and every intermediate identity in the two-edit ledger are checked. The four earlier static fixes and their entire original sources are also retained.

## Complete source interfaces reviewed

All eighteen complete inputs total 3,674,574 bytes. The review reads the actual public launcher source and its 563,079-byte original historical result, the complete fixed plan, original source builder, relocation reader, cold reader, common module, machine-stack inspector, recorded-native driver, and both complete source units used for the ABI boundary.

The six-field Plan constructor and direct verify_completed call match the original launcher. The eight actual phases, 64 objects, 132 complete cold products, 130 runtime children plus eight fresh linker children, and 65 compile/link process records per cold remain explicit. The exact plan counts 43,583 source call occurrences and 32,732 external calls under the unchanged strict 32,768 gate. The provider calls the original source, ELF and stack readers with their real argument and return shapes, reconstructs the complete HIACGS01 request from the original ordered object bytes, and returns the entire original decoded build report without manufacturing an800/15-object envelope.

The full historical actual public result remains original raw text. Large physical-identity JSON integer tokens are not reserialized or independently interpreted by this review. No historical workspace is substituted for the workspace that the provider must read when actually invoked.

## Reproduction and boundaries

The independent reviewer passes 594 source/metadata checks. The fresh loader reads twenty-one complete remote blobs, rebuilds all eighteen source inputs in declared order, and reproduces the entire 68,751-byte result byte for byte. The 79,028-byte complete fresh output is also retained.

Use ready.json's exact_entry with the complete replay.js text and a readBlobRaw(blob_sha) callback that returns the complete original UTF-8 string. No Python, compiler, linker, native runtime, Torch, original ELF decoder, ZIP or TAR was executed here. The new context/F64/application17 integration and future CPython preflight remain outside this peer. The separate65-object stack-probe requirement is neither waived nor qualified. Canonical800 remains unchanged and the full project/35-case qualification remains HOLD.

A local source-read mapper first looked for native_build.py in repository_inputs instead of its actual fixed_controller_inputs/local_inputs entry. The rejection and exact correction are retained; the source identity guard was kept and no production file changed.
