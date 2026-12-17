"""Execute all836 numeric cases and all complete controls; physical reference stays blocked."""
import importlib.util
from pathlib import Path
import sys

path = Path(__file__).resolve().with_name("adapter.py")
spec = importlib.util.spec_from_file_location("float_noad_native_adapter_entry", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "all native assertions enabled")
    module, proof = adapter.derive_native()
    module.main()
