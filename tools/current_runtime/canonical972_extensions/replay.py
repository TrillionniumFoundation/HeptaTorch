#!/usr/bin/env python3
"""Execute all eight complete existing Half view and activation matrices."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("adapter.py")
_spec = importlib.util.spec_from_file_location("extension_additional_replay_adapter", _path)
_adapter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_adapter)
_module = _adapter.module("replay.py")
globals().update({name: value for name, value in vars(_module).items() if not name.startswith("__")})

if __name__ == "__main__":
    main()
