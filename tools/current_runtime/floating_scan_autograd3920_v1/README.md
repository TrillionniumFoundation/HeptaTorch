# Cumulative scan autograd with complete leaf-view state

The 3,920-function source extends the exact storage-growth3845 runtime with F32/F64 scan backward paths, Saved preflight, gradient ownership and public hooks. All 72 common function bodies and 18 private math bodies have passed the original HIA compiler: 90 functions, 644 blocks, 3,726 instructions, maximum SSA slot 631 under the original 2,047 bound. The standalone object is 342,120 bytes with SHA-256 `c966dceecb908dfc05fd266d1f507f9c48edf0906b41d172e9b2b938e6a218e2`.

Complete source: 12,840,896 bytes, SHA-256 `ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588`. Fifteen original bodies are explicit hooks; 3,830 other parent bodies remain byte-identical. Thirty-seven original-body derivations have complete inverses, and the whole 3845 parent recovers byte-for-byte. Complete grammar, arity, signature/effect, call-DAG and SSA checks passed.

The leaf-view validator uses original rank-0-to-64 geometry, Hold and Owner checks, and additionally verifies view flags, metadata, incoming references, root Storage/Version/dtype/incarnation, root lifetime, untracked root history, version snapshot and gradient binding. The public requires-grad and retains-grad query hooks support validated high-rank leaves while retaining the original public-node fallback.

Qualification remains source and standalone module only. Paired full-runtime linking and all 480 frozen native comparison cases are pending. The retained800 projection has eight explicit hook changes and 792 parent bodies unchanged. Original 31-module, per-unit, 32,768 external-call, 16 MiB image and time budgets are unchanged. No full-PyTorch rewrite gate is closed by this report.
