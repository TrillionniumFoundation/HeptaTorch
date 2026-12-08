#!/usr/bin/env python3
"""Execute the pinned original nineteen-suite coordinator on the complete extension."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("adapter.py")
_spec = importlib.util.spec_from_file_location("extension_inherited_ci_adapter", _path)
_adapter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_adapter)
_module = _adapter.module("inherited_ci.py")
globals().update({name: value for name, value in vars(_module).items() if not name.startswith("__")})
