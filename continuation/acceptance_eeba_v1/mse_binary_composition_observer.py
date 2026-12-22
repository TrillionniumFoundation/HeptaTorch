"""Bounded public MSE/binary composition observer, not an acceptance gate.

The caller must supply the already admitted Runtime from its existing
same-image installation/Owner supervisor. This module creates no Runtime,
process, reference interpreter, or qualification claim. No case in this file
has been executed by the source review that authored it.
"""
BASELINE_COMMIT = "eeba590b21b2badd9a9a4910f705be001a18fa6e"
BASELINE_SOURCE_SHA256 = "886e1b4b88c206ad83e5f44aa98ece60c64c7acc60bbaa1924ad8de38f0478c1"


def exercise_case(runtime, operation="add", reduction="mean", shared_parent=False):
    """Collect exact public words; propagate the original native exception.

    Run each operation in ("add", "sub", "mul") with each reduction in
    ("mean", "none", "sum"). shared_parent=True adds an x op x queue case.
    The external reference worker must use its original fixed provenance,
    AVX2/one-thread environment and the same operation/reduction.
    """
    if operation not in ("add", "sub", "mul"):
        raise ValueError("operation must be add, sub, or mul")
    if reduction not in ("mean", "none", "sum"):
        raise ValueError("reduction must be mean, none, or sum")
    if type(shared_parent) is not bool:
        raise TypeError("shared_parent must be a bool")
    owned = []
    identities = set()
    primary = None

    def own(value):
        if id(value) not in identities:
            identities.add(id(value))
            owned.append(value)
        return value

    def snapshot(value):
        if value is None:
            return None
        return dict(shape=list(value.shape), strides=list(value.stride()),
                    numel=value.numel(), requires_grad=value.requires_grad,
                    complete_f64_little_endian_bytes=value.to_bytes().hex())

    try:
        dtype = runtime.dtypes.float64
        x = own(runtime.tensor([1.5, -2.0], dtype=dtype,
                               requires_grad=True, shape=(2,)))
        y = x if shared_parent else own(runtime.tensor(
            [0.5, 3.0], dtype=dtype, requires_grad=True, shape=(2,)))
        target = own(runtime.tensor([1.0, -1.0], dtype=dtype,
                                    requires_grad=True, shape=(2,)))
        inputs = dict(x=snapshot(x), y=snapshot(y), target=snapshot(target))
        prediction = own(getattr(x, operation)(y))
        # Baseline source rejects kind 1/2/3 here. Do not turn that exception
        # into a successful numerical result.
        loss = own(runtime.mse_loss(prediction, target, reduction=reduction))
        seed = None
        if reduction == "none":
            seed = own(runtime.tensor([0.25, -0.5], dtype=dtype,
                                      requires_grad=False, shape=(2,)))
        loss.backward(seed)
        gradients = {}
        for name, tensor in (("x", x), ("y", y), ("target", target)):
            gradient = tensor.grad
            gradients[name] = snapshot(own(gradient)) if gradient is not None else None
        return dict(operation=operation, reduction=reduction,
                    shared_parent=shared_parent, inputs=inputs,
                    prediction=snapshot(prediction), loss=snapshot(loss),
                    seed=snapshot(seed), gradients=gradients,
                    numeric_qualified=False, full_PyTorch=False)
    except BaseException as error:
        primary = error
        raise
    finally:
        cleanup = None
        for tensor in reversed(owned):
            try:
                tensor.close()
            except BaseException as error:
                if primary is not None:
                    primary.add_note("MSE composition tensor cleanup: " + repr(error))
                elif cleanup is None:
                    cleanup = error
                else:
                    cleanup.add_note("additional tensor cleanup: " + repr(error))
        if primary is None and cleanup is not None:
            raise cleanup
