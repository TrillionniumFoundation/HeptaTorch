# Native floating argmin/argmax139: actual850 evidence

This archive records the first actual cold build and native qualification on the ROG host. The pinned848 parent is unchanged. New850 source adds the explicit139 wrapper, pure IEEE comparator, and reversible shared-axis transition. Original132/136 sources and refusal gates are unchanged.

The complete float matrix passed 2400 cases: 2200 matching I64 outputs and 200 expected empty-axis refusals. It includes 480 F32 ordinary cases, 480 F32 requires-grad cases, and 480 each F64/F16/BF16. There are 280 empty outputs and 52 full-owner-preserving control refusals. All11 original oracle provenance checks passed.

Ten actual RLIMIT_AS shortages passed: both modes for four dtypes, plus both F32 requires-grad cases. Every shortage returned status3 with byte-identical complete owner state. The identical request succeeded after limit restoration; live descriptors, Storage, Version and handle counts were measured and all outputs reclaimed.

The raw build, objects, ELF, request/response frames, owner snapshots, locked-Torch probe and parent139 unknown-command observations are inside evidence.tar.xz, indexed by manifest.json. Every archived member was read back and hashed. Source-only admission controls are labelled separately.

Legacy full regression runs are ongoing in a separate directory and receive no credit in this initial commit. Subsequent evidence will report their actual terminal outcomes, including any harness failures. This is a finite native feature closure, not full PyTorch compatibility.
