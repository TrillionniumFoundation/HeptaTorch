# Native F64 semantic regression population

`run.py` executes ten operations (`x+x`, distinct add, scalar add, subtraction, distinct multiplication, division, negation, square, absolute value, and actual `x*x`) at ranks zero through four with gradient recording enabled and disabled: **100 cases**.

Fixed dyadic inputs admit exact rational expected outputs and first derivatives. The runner compares complete output bytes and gradients, shape, graph flags, independent storage/version identities, unchanged input state, no-grad mutation/release survival and restored-mode backward. Every public handle is explicitly released and checked stale; native audits run before and after cleanup. All process endings, frames and executable identities must be clean.

The original R42 native image passes 50 cases and preserves 50 failures. The joint R43 repair passes all 100. Baseline failures remain in the evidence archive.

`replay.py` requires a completely passing observation report and re-executes every recorded frame in a fresh native process. It requires identical complete request and response streams, expected native error statuses, clean EOF and no cleanup errors. This establishes deterministic protocol reproduction, not numerical independence.

`review_negative.py` executes twelve controls covering shape mismatch, stale handles, unsupported commands, malformed envelopes, and atomic multi-command rollback. It checks the exact native refusal, surviving state, restored mode and subsequent allocation. Baseline and candidate both pass; their complete case observations agree.

All three programs accept `--client`, `--binary`, `--sha256` and `--output`. Replay also requires `--observations`. Use fresh output directories, `python3 -I -S -B`, and the exact published candidate image. The optional `--ops` filter is diagnostic; qualification uses the complete default population.

See [the native increment](../../tools/current_runtime/f64_semantics_joint_r43_v1/README.md) for source construction, fixed tool identities, original-suite results and qualification.
