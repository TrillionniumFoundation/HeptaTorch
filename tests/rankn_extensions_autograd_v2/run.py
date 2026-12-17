#!/usr/bin/env python3
"""Run one complete unchanged graph population on the exact 2455 native image."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("derive.py")
_spec = importlib.util.spec_from_file_location("extensions2455_graph_profile", _path)
_profile = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_profile)
_profile.execute("run", globals())
