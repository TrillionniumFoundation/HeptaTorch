#!/usr/bin/env python3
"""Pinned native command132 projection for the new recovery implementation."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVER = HERE.parent / "integral_axis_extension.py"
DRIVER_SHA256 = "634452f073713d288914c6c75cdc5cec441857a655ad68a833098b1733bc4771"
if hashlib.sha256(DRIVER.read_bytes()).hexdigest() != DRIVER_SHA256:
    raise ValueError("axis projection driver digest mismatch")
spec = importlib.util.spec_from_file_location("axis_extension_132", DRIVER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
component = module.Component(HERE)
body = module.body
source_contract = component.source_contract
source_pin_report = component.source_pin_report
project = component.project
main = component.main

if __name__ == "__main__":
    main()
