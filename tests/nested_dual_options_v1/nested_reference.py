#!/usr/bin/env python3
"""Run the entire coupled88 producer with explicit actual two-view nested gradients."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("nested_training.py")
_spec = importlib.util.spec_from_file_location("nested2330_training_source_adapter", _path)
_helper = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_helper)
_original, _proof = _helper.module("nested_reference.py", __file__)
for _name, _value in _original.__dict__.items():
    if not _name.startswith("__"):
        globals()[_name] = _value
if __name__ == "__main__":
    _helper.invoke("nested_reference.py", _original, _proof, __file__)
