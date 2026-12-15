#!/usr/bin/env python3
"""Execute a completely reversible strict2322 derivation of the frozen AD gate."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("derive.py")
_spec = importlib.util.spec_from_file_location("triangle_integrated_autograd_derivation", _path)
_deriver = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_deriver)
_source, INTEGRATED_DERIVATION = _deriver.derive('resources.py')
exec(compile(_source, str(Path(__file__).resolve().with_name("derived-" + 'resources.py')), "exec"), globals())
