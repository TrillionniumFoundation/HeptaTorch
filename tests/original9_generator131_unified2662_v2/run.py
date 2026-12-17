#!/usr/bin/env python3
"""Run the whole original131 coordinator on the independently admitted2662 image."""
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
import importlib.util as _guard_importlib
import hashlib as _guard_hashlib
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_raw=_guard_path.read_bytes()
if _guard_hashlib.sha256(_guard_raw).hexdigest()!='7ad257e4d45362a212bc05f70eae345b52331191638c5f05b8fdab8a7fd256e7':raise ValueError('complete unchanged source-inverse guard')
_guard_spec=_guard_importlib.spec_from_file_location('generator2662_complete_source_guard',_guard_path)
_guard=_guard_importlib.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(_guard)
_SOURCE_INVERSE=_guard.verify(HERE)

def main():
    path = HERE / "coordinator.py"
    raw = path.read_bytes()
    helper = types.ModuleType("generator2662_complete_original_outer_derivation")
    helper.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    helper.need(path.read_bytes() == raw, "whole coordinator source unchanged during load")
    return helper.execute()

if __name__ == "__main__":
    raise SystemExit(main())
