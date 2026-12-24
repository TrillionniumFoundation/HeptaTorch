def hardsigmoid(input, inplace=False):
    """Apply native F32 Hardsigmoid and its saved-input backward graph."""
    tensor = _input(input, "hardsigmoid")
    if inplace:
        raise NotImplementedError("hardsigmoid inplace requires native mutation support")
    return tensor._unary(65543)