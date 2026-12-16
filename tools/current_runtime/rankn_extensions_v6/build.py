#!/usr/bin/env python3
"""Build all eleven cumulative native HIA stages with complete predecessor inverses."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name('derive.py')
_spec = importlib.util.spec_from_file_location('hia_extensions_v6_builder_derivation', _path)
_derivation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derivation)
_derivation.execute(globals())
