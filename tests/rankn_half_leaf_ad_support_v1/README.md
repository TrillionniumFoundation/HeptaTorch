# Half and BFloat16 leaf gradients on the in-place logical-not lineage

This successor adds direct low-rank Half/BFloat16 leaf gradient assignment, first-copy layout and repeated accumulation to the complete 2805-function parent. The generated source contains 2818 functions. Source proofs and independent cleanup review are in `tools/current_runtime/rankn_half_leaf_ad_support_v1`.

The independent H cold build compiled 54 fresh units and linked the recorded executable in 61.227 seconds. All 27 complete inputs remained unchanged. It reproduced the full source and ELF hashes observed on Primary; the earlier Primary raw archive was lost after the executor reset, as separately recorded under `tools/recovery/half_leaf2818_primary_custody_v1`.

All original 12 scalar/vector/holes diagnostic cases ran with the actual fresh H PyTorch 48-case reference. The complete original recipe population and all original numerical, rollback and resource predicates are preserved by full-source inverse derivations. F32 and F64 have zero observed gaps. Half/BFloat16 direct leaf backward and accumulation match all ten original gradient snapshot fields. The remaining 36 observed gaps are neg/square graph construction returning status 5. This is a diagnostic result, and does not qualify the full 48-case AD gate, the 13 original runtime groups, or a full PyTorch rewrite.

The original two unobserved cold launches and their exact-digest future fences remain recorded. Their historical execution state remains unknown. The file-launched cold v3 has authoritative success and complete durable streams. The fresh 12 diagnostic has a complete inner process record and full outer streams; its outer status query encountered an SSH failure at publication.
