#!/usr/bin/env python3
"""Run fresh locked-oracle native scan axis qualification."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVER = HERE.parent / "qualify_integral_axis_recovery.py"
EXPECTED = "e819027aadbe08b05587eb39750d9744c08b8194165b000ff5766c06c7268a31"
if hashlib.sha256(DRIVER.read_bytes()).hexdigest() != EXPECTED:
    raise ValueError("recovered axis qualifier driver digest mismatch")
spec = importlib.util.spec_from_file_location("recovered_scan_qualifier", DRIVER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
if __name__ == "__main__":
    module.main("scan", __file__)
