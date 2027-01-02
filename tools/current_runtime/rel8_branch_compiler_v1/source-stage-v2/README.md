# rel8 v2: complete export-table separation

The original compiler allows 256 exports in 48-byte records beginning at 1502736. Its complete table ends at 1515024. Version 1 placed new layout state inside that existing table. This v2 changes only the three new scratch addresses to 1515024, 1515032 and 1515040. The complete new state ends at 2055712, inside the unchanged 2097152-byte workspace.

The complete authoring inverse, original generator and all 34 fixed upstream files are included. Actual strict authoring interpretation passes 124 finite layout cases and rejects 11 real source mutants, including exact restoration of the faulty v1 offsets. Every fixture preserves all 256 original export records through layout, emission, patching and external relocation construction. This finite result is not a universal compiler qualification.

The original source gate actually passed as session 91479: CPU 21.980076 seconds, wall 23.935519274993567 seconds, exit 0, both stream EOFs. The original 60 CPU / 90 wall / 2 GiB source budget, both complete source partitions, all original 128 ABIs and 121 unchanged old function bodies are preserved. The candidate has 134 functions, 1702 blocks and 8753 operations.

Version 1 native attempt 45859 actually failed and produced no image. Its complete observed terminal is preserved in the separate failure delivery; full child build/report bytes were not retrieved before the temporary filesystem reset. The source overlap is independently proved but is not claimed to be the observed child failure cause. No original native identity is retried. New v2 native bootstrap and subsequent full-runtime qualification remain separate actual identities and deliveries.
