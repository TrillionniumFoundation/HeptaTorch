"""Full physical-reference native gate using the explicit 28 MiB pressure profile."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_pressure_v2_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

if __name__ == "__main__":
    adapter.c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "all original assertions enabled")
    module, _ = adapter.derive_native(False)
    module.main()
