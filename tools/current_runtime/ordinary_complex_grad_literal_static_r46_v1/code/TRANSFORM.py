"""Exact canonical complex literal factory admission; no HIA changes."""
OLD = b"    if requires_grad and dtype not in (float32, float64):\n"
NEW = b"    if requires_grad and dtype not in (float32, float64, complex64, complex128):\n"
def transform(raw):
    if raw.count(OLD)!=1 or NEW in raw:raise ValueError("exact original literal guard")
    return raw.replace(OLD,NEW,1)
def inverse(raw):
    if raw.count(NEW)!=1 or OLD in raw:raise ValueError("exact new literal guard")
    return raw.replace(NEW,OLD,1)
