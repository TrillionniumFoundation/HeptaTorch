def _normalization_f32(input, dim, dtype, operation, name, _stacklevel=3):
    from ._tensor import float32, float64, _integer
    from ._grad_mode import is_grad_enabled

    tensor = _input(input, name)
    if dim is None:
        import warnings
        warnings.warn(
            f"Implicit dimension choice for {name} has been deprecated. "
            "Change the call to include dim=X as an argument.",
            stacklevel=_stacklevel,
        )
        rank = tensor.dim()
        dim = 0 if rank in (0, 1, 3) else 1
    dimension = _integer(dim, "dim")
    if dtype is not None and dtype not in (float32, float64):
        raise NotImplementedError("native normalization currently supports float32 output")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        metadata = tensor.metadata()
        if tensor._rankn or metadata.dtype not in (float32, float64) or len(metadata.shape) > 4:
            raise NotImplementedError("native normalization currently supports float32 rank 0..4")
        bound = max(1, len(metadata.shape))
        if not -bound <= dimension < bound:
            raise IndexError(
                f"Dimension out of range (expected to be in range of [{-bound}, {bound - 1}], "
                f"but got {dimension})"
            )
        if dtype is not None and dtype is not metadata.dtype:
            # Tensor values and their derivatives remain entirely in HIA.
            # Softmin negates the original dtype before its conversion.
            temporaries = []
            try:
                if not is_grad_enabled() and metadata.requires_grad:
                    detached = tensor.detach()
                    temporaries.append(detached)
                    handle = session._handle(detached)
                if operation == 65563:
                    negative = session._wrap(session.native.command(3, 6, handle))
                    temporaries.append(negative)
                    handle = session._handle(negative)
                converted = session._wrap(session.native.command(3, 64162, handle))
                temporaries.append(converted)
                result = session._wrap(session.native.command(
                    21, 20 if operation == 65563 else operation,
                    session._handle(converted), dimension))
                result._native_normalization_cast_backward = True
                return result
            finally:
                for temporary in reversed(temporaries):
                    temporary.release()
        if operation == 65563:
            return session._wrap(session.native.command(
                140, handle, dimension, int(is_grad_enabled())))
        detached = None
        try:
            if not is_grad_enabled() and metadata.requires_grad:
                detached = tensor.detach()
                handle = session._handle(detached)
            return session._wrap(session.native.command(
                21, operation, handle, dimension))
        finally:
            if detached is not None:
                detached.release()
