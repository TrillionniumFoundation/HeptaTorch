# Image16 native linker: source construction and cold builds

The new linker increases the application image limit to16 MiB and uses a32 MiB work mapping. The32 MiB input limit and8 MiB application stack are unchanged. The expanded bitmap moves from3 MiB to16 MiB so it cannot overwrite inherited metadata within the first16 MiB. The exact nine SSA edits and complete original-source inverse are retained.

The fixed original bootstrap prefix is still reproduced with its original16 MiB work mapping. The new entropy filter uses the enlarged32 MiB work mapping and its own native SHA.

Two fresh native builds used the fixed compiler rebuilt from source. The complete cold-pair reader compared all440 actual artifacts, full input snapshots and the stdout/stderr of eight real processes. The native linker is450560 bytes with SHA-25663ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.

This receipt qualifies the source construction and reproducible tool build only. Linking a real application beyond the old8 MiB bound, protocol boundary controls, and application execution are separate pending gates in this phase. This change does not activate a new default runtime or claim full PyTorch compatibility.
