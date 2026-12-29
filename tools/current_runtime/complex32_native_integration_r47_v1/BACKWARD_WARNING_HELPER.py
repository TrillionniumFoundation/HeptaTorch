def _complex32_backward_warning_count(tensor, gradient):
    """Inspect the native unary cast/view route without emitting a warning.

    This admits one copy/cast and at most one view ending at a native leaf.
    The gradient allocation decision uses the actual leaf binding and strides.
    Unsupported graph shapes keep their existing behavior. Every graph lease
    created solely for this inspection is explicitly released before execution.
    """
    if not is_warn_always_enabled():
        with _TRANSPOSE_WARNING_LOCK:
            if "complex32-allocation" in _TRANSPOSE_WARNED:
                return 0
    session = tensor._session
    previous = set(session._grad_nodes.values())
    acquired = []
    try:
        output = _physical_backward_metadata(tensor, complex_output=True)
        if output is None or not output.requires_grad or gradient is None:
            return 0
        route = []
        node = tensor.grad_fn
        root = tensor if node is None else None
        for _ in range(3):
            if node is None:
                break
            if node not in previous and node not in acquired:
                acquired.append(node)
            if type(node) is AccumulateGrad:
                root = node.variable
                break
            if type(node) not in (ToCopyBackward0, CloneBackward0,
                                  PermuteBackward0, TransposeBackward0,
                                  AsStridedBackward0):
                return 0
            route.append(node)
            edges = node.next_functions
            for child, _ in edges:
                if child is not None and child not in previous and child not in acquired:
                    acquired.append(child)
            if len(edges) != 1 or edges[0][1] != 0 or edges[0][0] is None:
                return 0
            node = edges[0][0]
        if root is None or len(route) > 2:
            return 0
        copies = [n for n in route if type(n) in (ToCopyBackward0, CloneBackward0)]
        views = [n for n in route if type(n) in (PermuteBackward0, TransposeBackward0,
                                               AsStridedBackward0)]
        if len(copies) > 1 or len(views) > 1 or (copies and route[0] is not copies[0]):
            return 0
        leaf = _physical_backward_metadata(root, complex_output=True)
        if leaf is None or leaf.dtype is not complex32 or not leaf.is_leaf:
            return 0
        incoming = _physical_backward_metadata(gradient, complex_output=True)
        if incoming is None or incoming.shape != output.shape:
            return 0
        # Seed compatibility remains the native engine's decision. This reader
        # must not emit warnings for a rejected real/complex seed.
        complex_types = (complex32, complex64, complex128)
        if (incoming.dtype in complex_types) != (output.dtype in complex_types):
            return 0
        if incoming.dtype is not output.dtype:
            return 0
        first = root.grad is None
        shape, strides = tuple(incoming.shape), tuple(incoming.strides)
        dtype, fresh, count = incoming.dtype, False, 0
        for current in route:
            if type(current) in (ToCopyBackward0, CloneBackward0):
                if dtype is not leaf.dtype:
                    dtype, fresh, count = leaf.dtype, True, count + 1
            elif type(current) is PermuteBackward0:
                rank = len(shape)
                dims = tuple((d if d < 1 << 63 else d - (1 << 64)) % rank
                             for d in current._saved_dims)
                if len(dims) != rank or set(dims) != set(range(rank)):
                    return 0
                inverse = tuple(dims.index(i) for i in range(rank))
                shape = tuple(shape[i] for i in inverse)
                strides = tuple(strides[i] for i in inverse)
            elif type(current) is TransposeBackward0:
                rank = len(shape)
                dims = tuple((d if d < 1 << 63 else d - (1 << 64)) % rank
                             for d in (current._saved_dim0, current._saved_dim1))
                order = list(range(rank))
                order[dims[0]], order[dims[1]] = order[dims[1]], order[dims[0]]
                shape, strides = tuple(shape[i] for i in order), tuple(strides[i] for i in order)
            else:
                # The admitted AsStridedBackward scatters into a fresh root
                # storage, including empty shapes. No tensor values are read.
                shape = tuple(leaf.shape)
                stride, layout = 1, []
                for size in reversed(shape):
                    layout.append(stride)
                    stride *= max(size, 1)
                strides, fresh, count = tuple(reversed(layout)), True, count + 1
        if dtype is not complex32 or shape != tuple(leaf.shape):
            return 0
        compatible = (not math.prod(shape) or all(size <= 1 or a == b
                      for size, a, b in zip(shape, strides, leaf.strides)))
        if first and (not fresh or not compatible):
            count += 1
        return count
    except NativeError:
        # Preserve the original command 57 error and its native timing.
        return 0
    finally:
        for node in reversed(acquired):
            if session._grad_nodes.get(node._identity) is node:
                del session._grad_nodes[node._identity]
            if node._finalizer is not None and node._finalizer.alive:
                node._finalizer()
