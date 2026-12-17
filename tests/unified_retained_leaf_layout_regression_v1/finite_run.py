#!/usr/bin/env python3
"""Execute the complete262-input786-call finite population on2699."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("common2699_native786_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
globals().update(adapter.finite_native_module())
if __name__ == "__main__":
    main()
