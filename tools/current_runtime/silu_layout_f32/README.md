# SiLU F32 owned-contribution layout successor

This separate native source changes two function bodies of the preserved 1015-function SiLU implementation. Graph 69 now uses the existing grad-first TensorIterator contribution-layout helper, and its contribution target is reserved before backward. The forward and derivative word kernels, the selector, all other graph operations, and all 1015 function boundaries remain intact.

The original strict820 run completed 816 cases, then failed the first explicit finite cancellation case: shape (33,3), input strides (0,1), incoming strides (1,33), input zero (exact derivative 0.5), and incoming values repeating 1e20, 2, -1e20, 6, -8. The first root gradient was native +0 versus Torch 4. Its H process exited 1. All original11 provenance checks, 12567 installed members before and after, and native normal exit with complete EOF were observed. This history remains a failed run.

The source projector requires the entire old source SHA and reverses both complete changed bodies before reconstructing every byte. It then preserves the original full source chain through 1009 and original800. Sixteen corrupt complete-source controls include removing either hook, changing either graph, changing the existing helper, and changing the preserved numerical kernels.

Numeric qualification is pending. The successor must execute all820 original rows and all772 first backwards on its own actual two-cold image. The original finite tolerance remains 2e-7 + 2e-6*abs(reference). A separately declared stronger zero classification requires identical signed-zero bits whenever either value is zero. Old numerical failures or passes are never transferred.

Lifecycle, allocation-failure rollback/recovery, a complete independent physical reader, full PyTorch declarations, and system-wide qualification are separate gates. This directory does not claim the full PyTorch rewrite is complete.
