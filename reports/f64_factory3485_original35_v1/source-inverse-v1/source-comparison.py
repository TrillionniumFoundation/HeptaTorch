#!/usr/bin/env python3
"""Compare every canonical800 function with the fixed full3485 candidate."""
import hashlib
import json
import stat
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT = Path("/workspace/scratch/c10d27f434b9/portable3478-int64-argument-v2/repository/tools/current_runtime/typed_overlap_training3478_int64_argument_v1/out/aggregate.hepta")
PINS = {
    "original/tests/common2019_sum_f32_v1/source_binding.py": (15008, "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"),
    "original/tests/common2019_sum_f32_v1/source-delta.json": (139545, "7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"),
    "original/tools/current_runtime/source/runtime.hepta": (2664217, "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),
    "original/tools/current_runtime/successor_image16_v1/source_inverse.py": (3375, None),
    "factory/source.py": (15231, "ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956"),
}
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def need(ok, message):
    if not ok:
        raise ValueError(message)
def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))
def identity(path):
    s = path.lstat()
    return {k: getattr(s, k) for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}
def physical(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
    before = identity(path)
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "regular single-link source")
    raw = path.read_bytes()
    need(before == identity(path) and before["st_size"] == len(raw), "whole stable source read")
    if expected:
        size, digest = expected
        need(len(raw) == size and (digest is None or sha(raw) == digest), "fixed complete source identity: " + str(path))
    return raw, dict(**pin(raw), physical=before)
def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "original enabled Python -I -S -B")
    output = ROOT / "comparison-v1"
    output.mkdir()
    contents, inputs = {}, {}
    for relative, expected in PINS.items():
        raw, row = physical(ROOT / relative, expected)
        contents[relative] = raw
        inputs[str(ROOT / relative)] = row
    parent, row = physical(PARENT, (11523263, "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"))
    inputs[str(PARENT)] = row
    parser = module(ROOT / "original/tests/common2019_sum_f32_v1/source_binding.py", contents["original/tests/common2019_sum_f32_v1/source_binding.py"], "complete_original_body_parser")
    factory = module(ROOT / "factory/source.py", contents["factory/source.py"], "fixed_full3485_source_producer")
    current_raw, factory_proof = factory.transform(parent)
    need(pin(current_raw) == dict(bytes=11574785, sha256="97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"), "fixed complete full3485 bytes")
    original_raw = contents["original/tools/current_runtime/source/runtime.hepta"]
    current_header, current = parser.functions(current_raw, 3485)
    old_header, old = parser.functions(original_raw, 800)
    missing = sorted(set(old) - set(current))
    need(not missing, "all original function declarations retained")
    changed = {n:dict(before=pin(old[n]), after=pin(current[n])) for n in old if current[n] != old[n]}
    added = {n:pin(b) for n,b in current.items() if n not in old}
    unchanged = {n:pin(b) for n,b in old.items() if current[n] == b}
    delta = json.loads(contents["original/tests/common2019_sum_f32_v1/source-delta.json"])
    core = delta["unchanged_numerical_core"]
    need(len(core) == 68, "original fixed numerical core population")
    core_rows = {n:dict(original=pin(old[n]), actual=pin(current[n]), expected_sha256=digest,
        original_pin_equal=sha(old[n]) == digest, complete_body_equal=current[n] == old[n]) for n,digest in core.items()}
    restored = old_header + b"".join(old[n] if n in changed else current[n] for n in old)
    forward = current_header + b"".join(current[n] if n in changed or n in added else old[n] for n in current)
    need(restored == original_raw and forward == current_raw, "whole canonical inverse and full candidate roundtrip")
    for spelling, row in inputs.items():
        need(physical(Path(spelling))[1] == row, "every physical input unchanged")
    report = dict(schema="heptatorch.full3485-canonical800.comparison.v1",
        status="PASS_FULL_TEXTUAL_COMPARISON_ONLY", original=pin(original_raw), source=pin(current_raw),
        original_functions=800, functions=3485, changed_count=len(changed), added_count=len(added),
        unchanged_count=len(unchanged), changed=changed, added=added, unchanged=unchanged,
        removed=missing, original_header_hex=old_header.hex(), current_header_hex=current_header.hex(),
        original_order=list(old), current_order=list(current), numerical_core=core_rows,
        changed_original_numerical_core=[n for n,r in core_rows.items() if not r["complete_body_equal"]],
        all_68_original_numerical_body_pins_valid=all(r["original_pin_equal"] for r in core_rows.values()),
        whole_source_inverse_exact=True, whole_forward_roundtrip_exact=True, factory_source_proof=factory_proof,
        inputs=inputs, source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    (output / "report.json").write_bytes(encoded(report))
    (output / "aggregate3485.hepta").write_bytes(current_raw)
    print(json.dumps({k:report[k] for k in ("status", "source", "changed_count", "added_count", "unchanged_count", "changed_original_numerical_core", "all_68_original_numerical_body_pins_valid")}, sort_keys=True), flush=True)
if __name__ == "__main__":
    main()
