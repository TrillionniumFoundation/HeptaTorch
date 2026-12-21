_TRANSPOSE_WARNED = set()
_TRANSPOSE_WARNING_LOCK = threading.Lock()


def _warn_transpose_once(key, message):
    with _TRANSPOSE_WARNING_LOCK:
        if key not in _TRANSPOSE_WARNED:
            warnings.warn(message, UserWarning, stacklevel=3)
            _TRANSPOSE_WARNED.add(key)


