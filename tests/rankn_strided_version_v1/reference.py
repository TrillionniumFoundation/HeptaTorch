#!/usr/bin/env python3
"""Actual fixed Torch collector for the independently frozen shared-Version60."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("strided_version_reference_derivation", HERE / "derive.py")
_derive = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derive)
_source, derivation = _derive.build("reference.py")
_namespace = dict(__name__="strided_version_actual_reference", __file__=str(HERE / "reference.py"))
exec(compile(_source, str(HERE / "derived-population-reference.py"), "exec"), _namespace)
for _name in ("SOURCE_NAMES", "derive", "coverage", "main"):
    globals()[_name] = _namespace[_name]

if __name__ == "__main__":
    main()
