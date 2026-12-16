#!/usr/bin/env python3
"""Apply every original raw replay predicate to the cumulative2537 execution."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("derive.py")
_spec = importlib.util.spec_from_file_location("extensions2537_graph_profile", _path)
_profile = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_profile)
_profile.execute("replay", globals())
