"""Reuse the entire original protocol source contract after the complete weighted source inverse."""
import importlib.util
from pathlib import Path
def verify(raw):
    path=Path(__file__).resolve().parent/"source_bridge.py"
    s=importlib.util.spec_from_file_location("weighted_complete_protocol_bridge",path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m.verify(raw,"protocol_contract")
