"""Declared native representation domain, independent of literal Torch outcomes."""
import math

MAX = (1 << 63) - 1
MIN = -(1 << 63)
UNSIGNED = (1 << 64) - 1


def valid_arguments(row):
    rank, dims = len(row["input"]["shape"]), row["dims"]
    return (rank >= 2 and len(dims) == 2 and all(-rank <= d < rank for d in dims)
            and dims[0] % rank != dims[1] % rank)


def classify(row, observed=None):
    """Classify scope; never predict a Tensor value or rewrite a Torch error."""
    shape, dims, k = row["input"]["shape"], row["dims"], row["k"]
    reasons = []
    if len(shape) > 64:
        reasons.append("source-rank")
    if any(n < 0 or n > 262144 for n in shape):
        reasons.append("source-dimension")
    if math.prod(shape) > 16777216:
        reasons.append("source-elements")
    if len(dims) > 64:
        reasons.append("wire-dimension-count")
    if k < MIN or k > MAX:
        reasons.append("wire-signed-k")
    valid = valid_arguments(row)
    if valid:
        output_shape = list(shape)
        if k % 2:
            first, second = (d % len(shape) for d in dims)
            output_shape[first], output_shape[second] = output_shape[second], output_shape[first]
        prefix = 1
        for size in output_shape:
            prefix *= size
            if prefix > UNSIGNED:
                reasons.append("unsigned-output-prefix")
                break
        if k % 4 == 0:
            step = 1
            for size in reversed(shape):
                if step > MAX:
                    reasons.append("signed-contiguous-stride")
                    break
                step *= max(size, 1)
    if observed is not None:
        if len(observed["shape"]) > 64:
            reasons.append("observed-output-rank")
        if any(n < 0 or n > 262144 for n in observed["shape"]):
            reasons.append("observed-output-dimension")
        if any(s < 0 or s > MAX for s in observed["strides"]):
            reasons.append("observed-output-stride")
        if observed["numel"] > 16777216:
            reasons.append("observed-output-elements")
    return dict(supported=not reasons, reasons=reasons, arguments_valid=valid,
        basis="declared native representation bounds; independent of actual Torch success or error")
