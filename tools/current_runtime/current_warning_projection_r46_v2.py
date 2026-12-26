"""Preserve later exports while replaying the frozen global-warning inverse."""
import hashlib
from pathlib import Path

LEGACY = (1348, "675266d5514a13352d27b454cedde4c7d4c9e0e0d86eb7631f588edc1ea3f265")
WARNING_EXPORTS = (
    b"from ._tensor import set_warn_always, is_warn_always_enabled\n"
    b'__all__ += ["set_warn_always", "is_warn_always_enabled"]\n'
)
IS_NONZERO_EXPORTS = (
    b"\nfrom ._functional_ops import is_nonzero\n"
    b'__all__ += ["is_nonzero"]\n'
)

def prior_warning_source(tensor, init, package):
    """Validate the complete current files through the unchanged old contract."""
    if init.count(WARNING_EXPORTS) != 1:
        raise ValueError("one complete global-warning export block is required")
    if init.endswith(WARNING_EXPORTS):
        tail = b""
    elif init.endswith(WARNING_EXPORTS + IS_NONZERO_EXPORTS):
        if init.count(IS_NONZERO_EXPORTS) != 1:
            raise ValueError("one complete is_nonzero export block is required")
        tail = IS_NONZERO_EXPORTS
    else:
        raise ValueError("unreviewed exports after the global-warning block")
    legacy_init = init[:-len(tail)] if tail else init
    if legacy_init + tail != init or not legacy_init.endswith(WARNING_EXPORTS):
        raise ValueError("complete current initializer decomposition")
    path = Path(package) / "code/CURRENT_WARNING_PROJECTION.py"
    code = path.read_bytes()
    if (len(code), hashlib.sha256(code).hexdigest()) != LEGACY:
        raise ValueError("unchanged original warning projection")
    module = {}
    exec(compile(code, str(path), "exec"), module)
    before, facts = module["prior_warning_source"](tensor, legacy_init, package)
    prior_init = legacy_init[:-len(WARNING_EXPORTS)] + tail
    restored = (prior_init[:-len(tail)] if tail else prior_init) + WARNING_EXPORTS + tail
    if restored != init:
        raise ValueError("whole current initializer forward and inverse")
    facts["whole_current_init_roundtrip"] = True
    facts["trailing_export_projection"] = {
        "names": ["is_nonzero"] if tail else [],
        "bytes": len(tail),
        "sha256": hashlib.sha256(tail).hexdigest(),
        "retained_in_prior_init": prior_init.endswith(tail) if tail else True,
    }
    return before, facts
