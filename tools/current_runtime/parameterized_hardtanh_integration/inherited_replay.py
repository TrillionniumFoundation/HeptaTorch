#!/usr/bin/env python3
"""Execute the pinned inherited observer with complete 906-source admission."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("adapter.py")
_spec = importlib.util.spec_from_file_location("extension_inherited_replay_adapter", _path)
_adapter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_adapter)
_module = _adapter.module("inherited_replay.py")
globals().update({name: value for name, value in vars(_module).items() if not name.startswith("__")})

if __name__ == "__main__":
    main()
