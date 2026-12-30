# Compose graph inspection and the versioned copy entry

`tools/current_runtime/r54_copy_matching_client_v1/client14/` contains the complete 14-module client composition for the next integrated validation. It retains the matching inspection client's graph-boundary, epoch and failure bookkeeping and applies the copy-protocol version selection in `Tensor.to`.

The new `_tensor.py` is 199,374 bytes with SHA256 `05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd`. The single copy-call change selects version 2 for `metadata.requires_grad` and version 1 otherwise. The entire `Tensor.to` AST equals the separately prepared corrected copy client. Every other byte of the current matching Tensor module is retained, and all 13 other client modules are byte-identical between both input branches and the composition.

The generator reads all 28 complete parent files and checks their endpoints again. It independently reconstructs the merged file by applying the 10 graph-client changes to the copy-corrected branch, then reverses every whole source hunk back to that branch. Reversing the single copy call recovers the complete matching branch. The complete proof and generator are included.

This is an exact source composition. It has not yet run on H or acquired SOURCE or native behavioral qualification. The existing copy/phase64 image build and the ongoing matching SOURCE run retain their own client identities. The new client must be bound explicitly to the same native image and source acceptance before integration can pass.
