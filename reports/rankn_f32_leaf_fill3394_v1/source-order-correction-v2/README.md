# Correct exact changed-function comparison

The original source CI run 50275690221 failed because the checker compared the changed functions in original source order (admit, lookup) against the edit transaction order (lookup, admit). Its actual production composer had already produced the complete pinned 11,128,797-byte source and verified all 3391 unchanged bodies, all 3393 original signatures and the complete original function order.

Only the changed-name predicate now compares the exact set. The independent full function-order predicate, exact added helper, every body/ABI/source pin, original source limits, typed checks, call graph checks, and all later partition gates remain intact. The workflow changes only its complete checker identity. The root independently restored and scanned the whole 3393/3394 sources and verified the original failure, one accepted complete source and four structural refusals.

All six complete original failure-phase reports and the official run, jobs, artifacts and job log are retained here. The original failure is not reclassified. This correction still requires fresh actual Python CI; it does not qualify native execution, numerical results or the full PyTorch rewrite.
