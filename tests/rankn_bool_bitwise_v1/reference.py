"""Complete original reference body with a strict byte inverse."""
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bool_bitwise_full_source_derivation", HERE / "derive.py")
_derivation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derivation)
_original = _derivation.load("reference")
DERIVATION = _original.DERIVATION
collect = getattr(_original, "collect")
main = getattr(_original, "main")

if __name__ == "__main__":
    main()
