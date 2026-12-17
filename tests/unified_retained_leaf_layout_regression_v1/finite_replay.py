#!/usr/bin/env python3
"""Replay all original786 finite calls and30 graph refusals on2699."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("common2699_pure786_30_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
globals().update(adapter.finite_replay_module())
if __name__ == "__main__":
    main()
