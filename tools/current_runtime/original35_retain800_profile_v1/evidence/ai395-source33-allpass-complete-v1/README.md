# Complete original 33 source gates, actual PASS

This packet preserves 313 complete original records (102,369,213 bytes), including the original failed v2 invocation, the full v3 source and actual result, all 33 stage records, the independent 12,567-member reference-copy index, and all 10 changed candidate files. All 18,797 unchanged candidate files are explicitly catalogued with full bytes/SHA/mode identities rather than duplicated here. The catalogue describes the exact original source-gate population; the later F64 reference locator is retained in the separate full F64 failure packet.

Run `python -I -S -B restore.py --output /absolute/new/output` to reconstruct and independently read every original tar member. The original archive/index and every part are pinned in transport-index.json. The reader checks bytes, SHA256, Git blob identity and mode for every file, then checks the complete 33 stage reports and copied reference population. The complete prior reader and its whole inverse are included.

This is source qualification only. Original 35 groups / 16,365 cases and F64 1,124 cases / 1,175 sessions retain their original numerical gates. No numerical PASS or full PyTorch rewrite closure is asserted.
