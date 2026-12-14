"""Explicit inherited constructor boundaries discovered before unary execution.

All 570 original inputs remain in cases.py and the actual Torch reference.
These six empty-tensor recipes are refused by unchanged opcode147 with status2.
They are exercised separately in the controls gate and are OPEN compatibility
differences, never credited as unary execution or complete PyTorch support.
"""
CONSTRUCTION_BOUNDARIES = tuple(f"f{bits}-huge-empty{number}" for bits in (32, 64) for number in range(3))
REFERENCE_CASES = 570
NATIVE_CASES = 564
NATIVE_CALLS = 1692
