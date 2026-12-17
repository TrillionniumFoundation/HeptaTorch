"""Explicit successor inputs for actual Torch on the domain excluding INT64_MIN."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gcd_lcm_complete_original_inputs", HERE / "cases.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
ACTIONS = {1: "gcd", 2: "lcm"}
digest, c_strides = original.digest, original.c_strides
MIN, MASK = original.MIN, original.MASK


def cases():
    """Keep original layouts; one explicit value substitution excludes the upstream trap."""
    selected = []
    ranks = (0, 1, 2, 4, 5, 16, 32, 63, 64)
    for row in original.cases():
        mode = row["mode"]
        if not (row["id"].startswith("extra-gcd-lcm-") or
                row["rank"] in ranks and (row["pattern"] == "mixed" or
                mode.startswith("empty") or mode == "incompatible" or
                row["id"] in ("r05-dense-wrap", "r64-permuted-wrap"))):
            continue
        current = dict(row, id="extra-gcd-safe-" + row["id"], original_case_id=row["id"])
        for side in ("left", "right"):
            operand = dict(row[side])
            raw = bytes.fromhex(operand["physical_hex"])
            words = [int.from_bytes(raw[i:i+8], "little", signed=True) for i in range(0, len(raw), 8)]
            adjusted = [MIN + 1 if value == MIN else value for value in words]
            assert MIN not in adjusted
            operand["physical_hex"] = b"".join((value & MASK).to_bytes(8, "little") for value in adjusted).hex()
            current[side] = operand
        current["reference_domain"] = "all physical I64 inputs except INT64_MIN"
        current["input_substitution"] = "INT64_MIN to INT64_MIN+1 only; shapes, strides, offsets and relations unchanged"
        selected.append(current)
    assert selected and len({r["id"] for r in selected}) == len(selected)
    return selected
