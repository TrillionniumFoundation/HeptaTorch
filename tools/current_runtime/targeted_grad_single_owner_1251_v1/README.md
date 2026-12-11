# Targeted F32 gradients: single Owner ABI

The former command passed the same mutable Owner capability twice to five private functions. The fixed native compiler rejected that call. This increment collapses the redundant private Owner parameter and its control-flow arguments, while retaining the separate reply buffer in the public command.

The exact aggregate is `5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b`: 1251 functions, 16791 blocks and 59057 instructions. Six complete functions change; the other 1245 bodies are byte-identical. The generator checks all five private call sites and 119 mutable control-flow edges, and preserves the complete inverse to `65bb3b12…` and then the 30 inter-function LF bytes needed to restore `591b17f5…`. No cast, copied buffer or incorrect reply-buffer substitution is used.

## Actual validation

The original full parser, SSA and ABI checks passed. Actual compiler job `1a265f61e85-10ced-9bda` compiled all 25 original partitions successfully with the original 120-second unit budgets and 3600-second controller budget. The previously rejected `targeted_subset1251_08` produced a 369224-byte ELF object. The original failing execution and compiler-only wrong-context localization control remain in the evidence directory; that localization control was never an implementation.

The independent model job `1a265f810ce-10ced-9bee` completed successfully with the complete original 250 cases and 1000 rounds, unchanged comparison and unsupported-domain predicates, and the original 7200-second budget. The exact new candidate produced 507 successful numerical comparisons, 153 matching exception phases and 340 explicit unsupported rejections, with zero case failures. All 3177 stdout bytes, empty stderr and the authoritative successful terminal record are preserved. [Model completion](evidence/model/completion.json) binds the complete report and raw execution authority. Unsupported rejections are not reference-equivalent successes. The included V8 observer restores the entire previous V7 observer through seven explicit edits before admitting the exact new source. Earlier candidate results are not transferred.

## Bounded implementation and remaining work

This candidate handles a bounded F32 leaf-target subset. Intermediate targets and retained nonleaf hooks remain unimplemented. A complete 800-source seal, link, cold build, native runtime validation and complete PyTorch API acceptance are not established here. The default 800-function runtime is unchanged; internal function counts do not represent complete API closures.

This source increment includes every changed before/after body, the actual derivation generator, complete source and compiler reports and authoritative terminal/output records. The generator and compiler controllers retain their frozen original host input paths for exact provenance. Complete ancestor aggregates and original model records are being published in the separate hash-verified archive; this source increment does not claim an independently complete offline build package. [Root review](evidence/ROOT_REVIEW.json) records these boundaries.
