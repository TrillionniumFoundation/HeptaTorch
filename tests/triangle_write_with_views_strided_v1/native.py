#!/usr/bin/env python3
"""Run a complete frozen strided216 gate with strict joint2350 admission."""
import importlib.util as _importlib_util
from pathlib import Path as _Path

_here = _Path(__file__).resolve().parent
_spec = _importlib_util.spec_from_file_location("strided2350_complete_gate_derivation", _here / "derive.py")
_driver = _importlib_util.module_from_spec(_spec)
_spec.loader.exec_module(_driver)
_driver.install(globals(), "native")
