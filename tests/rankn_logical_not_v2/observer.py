"""Use the complete frozen mixed noAD/graph Owner observer without any body change."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/observer.py"
ORIGINAL_SHA256 = "6f9d08d103ba8e7efb5916dba1a1212b7ec284b6383ef4e49815460196a634f1"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen mixed graph and noAD Owner observer")
spec = importlib.util.spec_from_file_location("logical_binary_original_complete_union_observer", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
Memory, source_witness = original.Memory, original.source_witness
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, all_original_bytes_unchanged=True,
                  inherited=original.DERIVATION)

def source_paths():
    return (Path(__file__).resolve(), *original.source_paths())
