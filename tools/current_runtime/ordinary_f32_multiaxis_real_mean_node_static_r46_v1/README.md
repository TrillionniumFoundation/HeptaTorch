# Genuine Mean static package: physical text shards

This storage-only edition restores the complete immutable 168-file publication-v2 before running that edition's original verifier. HIA source, typed effects, clients, four full parent inverses, recorded objects, every original failure, and all 14 limits retain their original bytes.

## Declared offline command

```sh
python3 -I -B -S replay_local_static.py --output OUTPUT_DIRECTORY
```

Use Python 3.11 or later and a fresh output directory outside this package. Only the standard library is used. The command verifies the complete physical manifest, joins any required UTF-8 pieces, and restores all 168 original files—including their original LOCK.json and replay_local_static.py—to:

```text
OUTPUT_DIRECTORY/logical-publication-v2
```

Every restored byte count, SHA256 and Git blob identity must equal the frozen original. The original verifier then runs unchanged. Its complete result must reproduce the original declared-CLI report byte for byte. The command writes that exact result to ORIGINAL_REPLAY_REPORT.json and its storage/replay result to REPORT.json.

The separately published 45-file remaining-owner evidence package keeps its original code and dependencies. Its existing command can use this restored base:

```sh
python3 -I -B -S PATH_TO_REMAINING_OWNER_PACKAGE/replay_local_static.py --output REMAINING_OUTPUT_DIRECTORY --base-package OUTPUT_DIRECTORY/logical-publication-v2
```

## Storage mapping

LOCK.json and PHYSICAL_FILES.json describe this physical edition. storage-v3/LOGICAL_LAYOUT.json records every original logical member and its complete physical mapping. Original members are split only when the complete Git create-blob JSON request exceeds the 16 MiB request budget; piece boundaries preserve strict UTF-8. Physical pieces are rejoined without changing the logical file or its limit.

The original LOCK, runner and README are retained under storage-v3. The complete runner forward/inverse record explains the storage adapter and preserves the original validation program. FILES.json and SOURCE_INDEX.json retain the original logical package records and are interpreted after restoration.

No compiler, linker, source admission, cold build, native runtime, Torch or GC test is run. The original package still records only the two owner15/27 compiler measurements and its original failed compilation; the remaining two owners are a separate evidence increment. Neither result is a linked-image or behavioral qualification. See storage-v3/ORIGINAL_README.md for the original scope and precise remaining limitations.
