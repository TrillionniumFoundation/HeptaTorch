"""Exact global warning API and once-site selection; numerical methods are unchanged."""
CONTROL="_WARN_ALWAYS = False\n_WARN_ALWAYS_LOCK = threading.Lock()\n\n\ndef set_warn_always(b: bool, /) -> None:\n    \"\"\"Control repetition at the client's existing warning sites.\"\"\"\n    global _WARN_ALWAYS\n    if type(b) is not bool:\n        cls = type(b)\n        name = type.__dict__[\"__name__\"].__get__(cls)\n        flags = type.__dict__[\"__flags__\"].__get__(cls)\n        if flags & (1 << 8) or not flags & (1 << 9):\n            module = type.__dict__[\"__module__\"].__get__(cls)\n            if module != \"builtins\":\n                name = module + \".\" + name\n        raise RuntimeError(\"setWarnOnlyOnce expects a bool, but got \" + name)\n    with _WARN_ALWAYS_LOCK:\n        _WARN_ALWAYS = b\n\n\ndef is_warn_always_enabled() -> bool:\n    \"\"\"Return the process-wide warning repetition setting.\"\"\"\n    with _WARN_ALWAYS_LOCK:\n        return _WARN_ALWAYS\n\n\n".encode()
OLD_TRANSPOSE="def _warn_transpose_once(key, message):\n    with _TRANSPOSE_WARNING_LOCK:\n        if key not in _TRANSPOSE_WARNED:\n            warnings.warn(message, UserWarning, stacklevel=3)\n            _TRANSPOSE_WARNED.add(key)\n".encode()
NEW_TRANSPOSE="def _warn_transpose_once(key, message):\n    if not is_warn_always_enabled():\n        with _TRANSPOSE_WARNING_LOCK:\n            if key in _TRANSPOSE_WARNED:\n                return\n            _TRANSPOSE_WARNED.add(key)\n    warnings.warn(message, UserWarning, stacklevel=3)\n".encode()
OLD_SCALAR="def _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return False\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    return True\n".encode()
NEW_SCALAR="def _warn_scalar_requires_grad_once():\n    global _SCALAR_REQUIRES_GRAD_WARNED\n    if is_warn_always_enabled():\n        return True\n    with _SCALAR_REQUIRES_GRAD_WARNING_LOCK:\n        if _SCALAR_REQUIRES_GRAD_WARNED:\n            return False\n        _SCALAR_REQUIRES_GRAD_WARNED = True\n    return True\n".encode()
EXPORTS="from ._tensor import set_warn_always, is_warn_always_enabled\n__all__ += [\"set_warn_always\", \"is_warn_always_enabled\"]\n".encode()

ANCHOR=b"_TRANSPOSE_WARNED = set()\n"
def splice(raw,before,after):
    if raw.count(before)!=1:raise ValueError("whole unique warning region")
    return raw.replace(before,after,1)
def transform_tensor(raw):
    if b"def set_warn_always(" in raw or b"def is_warn_always_enabled(" in raw or b"_WARN_ALWAYS =" in raw:
        raise ValueError("global warning control already present")
    raw=splice(raw,OLD_TRANSPOSE,NEW_TRANSPOSE)
    raw=splice(raw,OLD_SCALAR,NEW_SCALAR)
    return splice(raw,ANCHOR,CONTROL+ANCHOR)
def inverse_tensor(raw):
    raw=splice(raw,CONTROL+ANCHOR,ANCHOR)
    raw=splice(raw,NEW_SCALAR,OLD_SCALAR)
    return splice(raw,NEW_TRANSPOSE,OLD_TRANSPOSE)
def transform_init(raw):
    if b"set_warn_always" in raw or b"is_warn_always_enabled" in raw:raise ValueError("warning exports already present")
    return raw+EXPORTS
def inverse_init(raw):
    if not raw.endswith(EXPORTS) or raw.count(EXPORTS)!=1:raise ValueError("whole warning exports")
    return raw[:-len(EXPORTS)]
def transform(tensor,init):return transform_tensor(tensor),transform_init(init)
def inverse(tensor,init):return inverse_tensor(tensor),inverse_init(init)
