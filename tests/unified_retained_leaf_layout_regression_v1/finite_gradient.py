#!/usr/bin/env python3
"""Execute all10 original F32 graph inputs and30 strict refusals on2699."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("common2699_native30_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
globals().update(adapter.finite_gradient_module())
if __name__ == "__main__":
    main()
