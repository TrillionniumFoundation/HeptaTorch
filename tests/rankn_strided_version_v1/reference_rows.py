#!/usr/bin/env python3
"""Entire original physical/identity actual reader with only new population binding."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("strided_version_rows_derivation", HERE / "derive.py")
_derive = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derive)
_source, derivation = _derive.build("reference_rows.py")
_namespace = dict(__name__="strided_version_reference_rows", __file__=str(HERE / "reference_rows.py"))
exec(compile(_source, str(HERE / "derived-population-reference-rows.py"), "exec"), _namespace)
for _name in ("SOURCE_NAMES", "derive", "read", "main", "canonical", "digest", "identity", "validate_snapshot", "need"):
    globals()[_name] = _namespace[_name]

if __name__ == "__main__":
    main()
