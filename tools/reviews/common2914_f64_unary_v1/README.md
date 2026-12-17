# Exact 2914 F64 unary source review

Read-only review of the complete 9,503,602-byte source with SHA256 78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e. The attached file retains every selected full function body and its identity.

The top unary F64 requires-grad admission remains limited to internal operations 12 through 15. Internal neg 6 reaches wide_neg_tensor through the complete legacy unary chain; its nonzero requires-grad branch calls terror(5). Internal square 16 reaches opt_in_f64_unary through half_sign_previous_unary.f64u_select; its nonzero requires-grad branch also calls terror(5). The f64ad_node_valid unary nonleaf branch still permits only 12 through 15. These are source findings, not new native observations or numerical qualification. No runtime source, gate, expected status or reference was modified.
