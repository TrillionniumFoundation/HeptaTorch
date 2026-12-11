# Softmin allocation and lifetime boundaries

This is a static argument about exact existing HIA bodies. It is not a result
from a new native Softmin process and does not claim measured intermediate
Storage references or successful OOM recovery.

## Forward order and graph identity

The actual fixed Torch implementation and the recorded dispatch traces execute
Neg before Softmax, including valid-input calls whose dimension is rejected.
The new forward body refreshes the input view before Neg allocates a descriptor.
It passes the original raw64 dimension unchanged into the original Softmax.
The old Softmax's own dimension validation, rank-zero handling, allocation,
output layout, Saved-result creation, and numeric loop are all unchanged.

There is no Softmin-specific record() call or graph84 node. Existing Neg records
graph6, and existing Softmax records graph20 with the hidden Neg as its parent.
No new public handle is created for Neg by this wrapper. Existing command
publication applies only to the returned Softmax result.

## Static graph-reference reasoning

record_body stores parent IDs in descriptor offsets 48 and 56. Its no-autograd
path returns before retaining the graph parents or creating Saved objects.
When autograd is enabled, it uses the original node_retain on the parent.
For graph20 the original output-Saved branch retains the Softmax result.
Graph6 does not add an input/output Saved requirement in this fixed parent.

node_retain and node_release operate the original descriptor offset208 count.
The Softmin wrapper does not acquire a separate graph reference and must not
call node_release on its hidden node. Such a release would consume a reference
owned by the newly recorded graph rather than discharge wrapper ownership.

The unchanged graph_collect_since distinguishes graph-node retention from
Tensor/Storage retention. It considers descriptor live state304, public count200,
graph count208, Saved count312, gradient88, and cache400 before queueing node
collection or releasing a tensor row. A graph retained by the Softmax edge may
therefore remain while an unneeded hidden Neg tensor row is reclaimed. No
manual Storage or Version reference adjustment is introduced.

The unchanged entry dispatcher calls the original requires-grad synchronization
and original queued graph collection after successful commands. These existing
mechanisms, and the original outer transaction, remain responsible for
no-autograd cleanup and atomic failures. This source layer makes no new claim
about actual process memory, allocation counts, or whole-Owner outcomes.

## Physical checks still required

Native qualification must use the exact frozen reference and verify hidden
parent graph semantics, complete Owner audits and final cleanup, no-grad
cleanup, released public input, released output with a live Saved alias,
Saved-output mutation, repeated backward, freed graph, and same-view mutation
followed by a new forward. Dimension failures must retain whole-Owner rollback.
A later resource fixture must separately force real failures while allocating
Neg and Softmax and prove same-graph recovery. Neither a source model nor Torch
reference success can replace these checks.

The existing Neg primitive creates a contiguous native temporary. Torch Neg
can retain other dense physical layouts. The final Softmax output and every
observable incoming/root/retained gradient layout must therefore be compared
on the actual candidate before qualification; this static source layer does
not assume that an unobserved temporary-layout difference is harmless.

## Complete frozen source identities

All rows below come from the entire fixed parent source
9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36.
The extension verifies that every original function except its renamed dispatcher
remains byte-identical. These full body identities are additional review anchors.

| Function | Complete bytes | SHA256 |
| --- | ---: | --- |
| entry | 20425 | 643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b |
| descriptor | 257 | 6d099df3c6e89788479ba289c0e252dc663a2e5f0efab1a2bdd25612c906772e |
| publish_tensor | 1732 | 70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227 |
| graph_collect_since | 8152 | 0ce7ac90003ece9dc86a1c3ac92fa14be860c3760740618281952fa66367acde |
| graph_node_release | 1523 | 59e9487845836bc1d1e7fafa6e7a1cd673953bc324380c47a9b476509e618bb3 |
| record_body | 16522 | e066db5ee1a0637b8573ee994f6ccca231b87613444bf1453a8ce51d2d3e7c0d |
| tensor_row_release | 775 | fd1aa276d8a64c3e1f5fb7cd3ac0b393f23f9b64e86b72b73a16e33d81c8544d |
| node_retain | 893 | f68a352fe796f8790a74e60d9ee95ef23cb235286d6933d4b1ed050d93f73e38 |
| node_release | 957 | e20100692a377aaf90beb95264fcdf1ec6483ed5322562558d9d2013fa9e132e |
| softmax | 6961 | ed3948a87d72f72ec47164e1cdd4c10236217b344d989cb1bc6a43e5544a4cf6 |
| half_neg_previous_unary | 2615 | 09906366bb96de7f684aeff157e1a0a4ff124559e66357548273c714b61bb851 |
