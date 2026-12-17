"""Complete original controls body with a strict byte inverse."""
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bool_bitwise_full_source_derivation", HERE / "derive.py")
_derivation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derivation)
_original = _derivation.load("controls")
DERIVATION = _original.DERIVATION
s = getattr(_original, "s")
cases = getattr(_original, "cases")
operation = getattr(_original, "operation")
controls = getattr(_original, "controls")
resources = getattr(_original, "resources")
