#!/usr/bin/env python3
"""Independent joint2350 negative gate through a whole frozen-source inverse."""
import importlib.util as _importlib_util
from pathlib import Path as _Path

_here = _Path(__file__).resolve().parent
_spec = _importlib_util.spec_from_file_location("triangle_overlap_complete_gate_derivation", _here / "derive.py")
_driver = _importlib_util.module_from_spec(_spec)
_spec.loader.exec_module(_driver)
_driver.install(globals(), "negative")
