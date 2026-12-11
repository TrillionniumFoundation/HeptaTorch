# Actual native backward qualification

qualify_native.py extracts unchanged production transitive closures and adds only step/close transport. It does not stub gadd, incoming_gadd, storage or arithmetic. The parent closure has 37 production functions; the candidate has 43, including five new helpers and the existing fmaf.

The transport copies the complete fixture to a real mutbuf before calling back_softmax_group. It moves the resulting state backwards through memory into a 32-byte-prefixed response, preserving the complete state. Expected states are constructed from original fixtures plus actual official gradient words and first-write marks. Every other byte must remain unchanged.

Native result: 84/84 complete official states exact (parent 52/84), plus four native non-last-axis whole-state equivalence controls. Both images execute 88 complete frames. Candidate ELF: 94208 bytes; SHA256 8deb96e4d63ad851bc46e9d2ad79b3ca51b9cf835196dc7711e3c119b7216e05.

The evidence archive contains fixed parent/candidate sources, all 84 raw reference before/after states, requests/expected/responses, production units, ELF objects/images, link requests, subprocess receipts, fixed compiler/linker, build parser, official machine-code extracts and exact reference producers. Historical reference producers retain their original paths as provenance. The native replay accepts explicit workspace/reference/output.

After extracting qualification-v1.tar.gz to ROOT on Linux x86-64:

    python3 -I -B ROOT/HeptaTorch/tools/current_runtime/softmax_lastdim_backward_f32_native_qualification/qualify_native.py --workspace ROOT --reference ROOT/candidate-backward-broad-v1/report.json --output ROOT/new-native-replay

A new output directory is required. Native replay uses recorded official references and does not import PyTorch. Verify the archive and member identities in qualification-v1.json. The production source, fixed tools and reference provenance remain bound in the reports.

Official reference report: 0a04c9618b7f726f13ed3b75fe1533ce8e299e619542269d2ea648710d4f5f16.
Native report: ec1f9fdf5dc311ac41a5b08603034113896a643cdf23b5ae53f09b6b6eec4c73.

No complete runtime/autograd/NaN or final ancestry/cold-build claim is made here.
