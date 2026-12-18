# Single-gradient F64 add and subtract: complete source admission

This checkpoint implements the same-shape, rank 0–4, at most 256-element leaf domain when exactly one operand requires gradients. The complete source contains 3,400 HIA functions. It replaces only `binary`, `f64binaryad_node_valid`, and `f64binaryad_backward`; the other 3,397 complete functions and function order are unchanged from source `fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4`.

Addition sends the seed to the requested leaf through the existing complete `add_right` block. Left-only subtraction uses that same positive path without allocating a negated seed. Right-only subtraction negates the seed and enters the existing complete `sub_right` computed-leaf block, preserving its initial-gradient copy and Version behavior. Both-gradient addition/subtraction blocks and their operation order are unchanged. Division, multiplication, Saved layout, saved checks, release rules, and constant-leaf admission are unchanged.

The actual source-only process exited zero. It executed the original complete parser, all 3,400 SSA checks, complete external-call ABI and DAG checks, full input rereads, complete per-function inverses, and whole-parent byte reconstruction. The source is 11,157,158 bytes with SHA256 `b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e`. The compressed source and all producer inputs are included. The original admission utilities retain their exact bytes.

This checkpoint has no new native or Torch execution. Independent paired cold builds and fixed215/original-observer numerical validation are still required. Existing source and runtime qualifications remain bound to their original identities; the default runtime and global qualification are unchanged.
