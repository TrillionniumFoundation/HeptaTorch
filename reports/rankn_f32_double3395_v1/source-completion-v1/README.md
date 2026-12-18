# Completion of the F32 double3395 source admission

The actual source producer succeeded on job 1a2879d81df-774e-453f and emitted 11,117,974 bytes with SHA256 efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890. The outer verifier then failed because its extra preservation check used ranknf32nonleaf_vjp_word instead of the existing ranknf32nonleafmath_vjp_word. The original outer failed status, complete streams, request and source artifacts remain preserved.

This separate completion verifier reads the already completed source process and every original input again. Its complete inverse retains all previous admission predicates, corrects that function name, and replaces producer execution with exact request/terminal/full-stream validation. It does not rerun or relabel the failed outer job. Native and numerical qualification remain pending.
