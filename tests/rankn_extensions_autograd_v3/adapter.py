"""The complete frozen graph adapter bound to the exact 2506 profile."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("derive.py")
_spec = importlib.util.spec_from_file_location("extensions2506_graph_profile", _path)
_profile = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_profile)
_profile.execute("adapter", globals())
