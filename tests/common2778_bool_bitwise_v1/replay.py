#!/usr/bin/env python3
"""Purely replay every original465 numerical, physical and resource predicate."""
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().parent / "derive.py"
spec = importlib.util.spec_from_file_location("common2778_bool_pure_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
adapter.execute_pure(globals())
