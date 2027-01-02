# F32 rank-N sum backward source candidate

This is an independently prepared source/client candidate. No backward VM or native application qualification is claimed.

Parent: the complete a79 113-file source package in ledger 50f656518442d9e0cc06097bd87381be92f5acbd. All 11 a79 forward function bodies stay byte-for-byte unchanged. The two changed original bodies and all 13 new private bodies are in generated-v1/COMPLETE_PATCH.json, with complete original/new bodies and exact edits.

The frozen constructor accepts --package PARENT_PACKAGE --entry PARENT_ENTRY --patch generated-v1/COMPLETE_PATCH.json --assembler CHECK_AND_ASSEMBLE_BACKWARD.v2.py --assembly-relation pinned-static-v2/COMPLETE_ASSEMBLY_RELATION.json --output NEW_DIRECTORY. It constructs all 113 files, checks the original parent and candidate ENTRY gates and records complete unit/runtime/profile/manifest/ENTRY inverses. The published constructor and assembler bytes must be used intact. The observed original 10 CPU / 15 wall / 256 MiB source gate passed; future executions require their own bounded identity.

The optional earlier static checker main additionally reads the original CHECK_AND_ASSEMBLE.v2.py and its fixed 7092-byte original parser at its historical path. This path dependency is not used by the constructor's assemble function. The static v1 failure and the exact v1-to-v2 checker relation are retained separately.

The candidate client is client-v1/client/heptatorch. Only _tensor.py adds the default tracked sum branch using opcode 63328 version 2. All other 15 files are unchanged. The full before/after client relation includes all original and new text; Polynomial composition should preserve the new tensor file and independently retain its scheduler file.

SOURCE_PACKAGE_CONTENTS.json records exact content for all 113 generated package files; physical identity is not inherited. Full source and client inverses, original bounded requests, terminal records and stdout/stderr are included. The original successful fixed Torch reference is a separate 12-case / 48-stage ledger, not a native result.
