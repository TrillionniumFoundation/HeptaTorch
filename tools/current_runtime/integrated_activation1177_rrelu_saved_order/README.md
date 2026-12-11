# RReLU Saved creation order

The original final1177 native RReLU run failed its first case after a successful forward and Saved-noise getter. The unchanged binary_saved_audit requires each private saved Tensor generation to be earlier than its consumer. The old forward created output generation 4 before noise generation 5. This layer creates the no-gradient noise Tensor first and the output Tensor second. It preserves the numeric loop, RNG helpers, Saved audit, reference and Version rules, allocator, collector, and transaction code.

Exactly one of 1177 complete functions changes. The full candidate is 8f45be4f6194ed03ea720bd9555b0b9481eb7a0b846816a829fd27a18984d166; its exact parent is 9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36. Both complete source directions and all original function order are checked.

The source model executes actual HIA entry, descriptor creation, allocation, collection, Saved getters and audits within the captured Owner capacity. It reproduces seven original native response/Owner pairs and retains the original audit failure. Explicit bounded byte operations implement host memory access, read borrowing, and copying; the diagnostic interpreter has a declared one-million-block allowance per function. OS allocation, capacity growth, native compilation and native execution are separate requirements. The eight semantic controls retain their complete changed source and must fail both production source gates and the real-HIA semantic checks.

Use preflight.py with the complete sealed parent and a fresh output directory. A source/model PASS does not qualify this candidate's native runtime and does not complete the PyTorch rewrite.
