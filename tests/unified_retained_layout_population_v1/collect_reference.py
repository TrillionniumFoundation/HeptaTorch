#!/usr/bin/env python3
"""Retain the complete original actual-process supervisor for the fresh240 reference."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("layout240_collector_derivation", HERE / "derive.py")
derivation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(derivation)
raw = derivation.original(derivation.OLD + "collect_reference.py")
scope = dict(__name__="layout240_original_collector", __file__=str(Path(__file__).resolve()))
exec(compile(raw, str(HERE / "derived-process-capture.py"), "exec", dont_inherit=True, optimize=0), scope)
main = scope["main"]

if __name__ == "__main__":
    main()
