# Gradient getter ownership review

The final candidate uses the published `grad_owned_f64_dag_r39_v1` function body, copied byte for byte from commit `d93fed2469548c99caad4ca81c94efc00f7d7a50`. The wire command remains opcode 91 with its original fields. The experimental word-2 flag implementation in the private working directory was not integrated.

| Route reached from gradient_get_public | Earlier behavior when the gradient was already public | Qualified behavior |
| --- | --- | --- |
| scanad3845_grad_get | Acquired one public reference | Acquires one public reference |
| ranknmmad3128_grad_get | Acquired one public reference | Acquires one public reference |
| ranknmmad3128_previous_gradient_get_public | publish_tensor reused the existing public reference | Published getter acquires one additional reference |
| Empty gradient | Returned zero | Returns zero |

The first publication changes the public count from zero to one on all nonempty routes. The upstream generic getter records the prior public count, calls the original publisher, checks that publication succeeded without an error, and calls the established acquire helper only when the prior count was nonzero. The existing bounded acquire helper reports an overflow through the native frame error channel.

The frontend reuses the upstream `TensorSession._release_owned_public_reference` method and `Tensor.grad` implementation. A cache miss transfers the returned reference to a new Python Tensor. A cache hit releases exactly the additional native reference while retaining the cached Python object's existing reference. The global `_wrap` method is unchanged.

Read-only descriptor traces from the earlier View v6 candidate established why this is necessary. The first leaf gradient had one native public reference after its first getter; its second getter increased that count to two while Python returned the same cached object. The observer retained and released that Python object once. Its remaining native public reference was real; collector changes were not used to erase it.

The separate collector repair addresses a different failure. A tracked F64 view held by a root could be validated while a sibling belonging to that root was still queued for collection. The unchanged validator correctly rejected the queued sibling. View v7 defers validation of the held view until the queue has drained. Four frozen release orders and the double-transpose backward counterexample then completed normally.

The eight additional wire controls cover float32 and float64, leaf and retained-transpose targets, and both first publication and already-public gradients. They verify:
- word 2 equal to one remains an invalid reserved field and returns status 7;
- a frame containing two valid getters followed by an invalid getter returns status 1 and exposes no trial results;
- the two trial acquisitions roll back, verified by three later successful getter acquisitions and exactly matching releases;
- a released public handle is revoked with status 1, and a later getter republishes a new generation;
- the native Tensor and Version counts return to the calibrated initialized arena state.

The 31 upstream protocol controls are native-only checks. The separate 122 unique observations in the Buffer, ownership, direct-view and repeated-gradient matrices use the pinned real PyTorch 2.15.0+cpu build. Neither group is described as a proof of full PyTorch compatibility.
