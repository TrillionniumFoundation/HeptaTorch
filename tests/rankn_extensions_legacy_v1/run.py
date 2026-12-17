#!/usr/bin/env python3
"""Run a whole original Bool27 or Integral24 group and full Owner replay on exact2506."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("derive.py")
_spec = importlib.util.spec_from_file_location("extensions2506_complete_legacy_profile", _path)
_profile = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_profile)
_profile.execute("run", globals())
