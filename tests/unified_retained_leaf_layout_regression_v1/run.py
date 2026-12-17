#!/usr/bin/env python3
"""Execute all731 unchanged logical_not cases on the actual2699 image."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("common2699_native731_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
globals().update(adapter.native_module())
if __name__ == "__main__":
    main()
