# CPU spatial class-index CE/NLL source

This successor adds the first spatial domain to the corrected public-qualified3595 parent: CPU F32 inputs [N,C,d1] and [N,C,d1,d2], I64 class-index targets [N,d1] and [N,d1,d2], optional constant F32 class weights, ignore_index and none/mean/sum reduction. Cross entropy uses the existing complete log-softmax kernel on class axis 1. NLL directly selects class entries in logical N,C,spatial order; it does not construct one-hot targets or reshape the original class-first bytes into wrong rows.

The HIA emitter contains twelve normal tensor/mathematical functions. Six existing class-index entries are wrapped with whole original aliases. All 3,589 unrelated parent functions, generic graph/Saved checks, probability-target paths and arithmetic helpers remain byte identical. The complete source composer preserves the original dense parser, full SSA/call ABI/DAG, 2,047-slot and 16-block-argument limits, and whole parent/composer inverses. Nineteen concrete complete-source corruption controls are declared.

The forward reduction follows fixed PyTorch d0f2af8 LossNLL2d.cpp: eight F32 partial sums, batch then spatial order, ignore skip before all carry logic, a single unweighted integer-count conversion and one final mean division. Backward uses the same input class indexing, original incoming-gradient behavior and original saved-weight geometry.

Run the producer with Python -I -S -B compose.py --parent /absolute/current3595.hepta --output /new/source-directory. The producer accepts only the full 11,610,551-byte corrected parent SHA256 8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247 and its complete actual source proof.

This prepared package has not yet executed its complete source gate, native build or numerical reference. It confers no numerical qualification. Rank5+ and label smoothing remain outside this first spatial implementation. The original96 fixed reference and all old failures remain unchanged; the new image requires independent ordinary public validation. No child-process-memory observer is added.
