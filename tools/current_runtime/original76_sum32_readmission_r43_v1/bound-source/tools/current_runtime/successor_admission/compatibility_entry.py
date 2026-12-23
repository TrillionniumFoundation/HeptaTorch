"""Explicit actual-successor entry for unchanged historical observer imports.

This generated entry occupies the old import location only inside a newly
prepared observer repository. It delegates to the physical successor runtime;
it never identifies an actual successor as a historical source or native ELF.
The historical implementation is preserved as separate immutable source data.
"""
from pathlib import Path
import types


def _runtime(bind):
    repository = Path(__file__).resolve().parents[3]
    path = repository / "tools/current_runtime/successor_admission/runtime.py"
    raw = bind(path)
    value = types.ModuleType("explicit_successor_observer_compatibility_runtime")
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def actual_source(bind):
    return _runtime(bind).actual_source(bind)


def restore_observer(relative, actual, bind):
    return _runtime(bind).restore_observer(relative, actual, bind)
