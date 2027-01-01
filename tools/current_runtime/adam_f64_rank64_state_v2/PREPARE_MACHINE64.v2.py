#!/usr/bin/env python3
"""Create a distinct complete machine reader for the corrected F64 high-rank source."""
from pathlib import Path
import ast
import hashlib
import json
import os
import resource
import signal
import time
import types

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OLD = BASE / "machine38b5-mov32-v1"
OUT = ROOT / "machine64-v1"

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        assert f.write(raw) == len(raw)
    assert path.read_bytes() == raw
    return pin(raw)

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def constant(text, name):
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    return ast.literal_eval(node.value)

def main():
    start = time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    os.nice(max(0, 19 - os.nice(0)))
    signal.alarm(60)
    OUT.mkdir(exist_ok=False)
    original = (OLD / "PREPARE_MACHINE64.py").read_bytes()
    assert pin(original) == {"bytes": 9658, "sha256": "2be57885fe0ba1a6893f5b046cdae525151d9baed08099ae0023012fcef0f838"}
    edits = [
        ("distinct 38b5a8b2 Adam held-view native result", "distinct 8b83e0a1 F64 high-rank native result", 1),
        ("PACKAGE = ROOT / 'integration38b5-mov32-v1/package'", "PACKAGE = ROOT / 'root-f64-adam-rank64-v1/v2/source-v1/package'", 1),
        ("NATIVE = ROOT / 'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'", "NATIVE = ROOT / 'root-f64-adam-rank64-v1/v2/native-8b83e0a1-v2'", 1),
        ("'new 38b5a8b2 reader identity'", "'new 8b83e0a1 v2 reader identity'", 1),
        ("(118015, '9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3')", "(129472, '6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b')", 1),
        ("(214467, '471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5')", "(215980, '55c7c8e5924e6e7836a3d1d873413c078f9d6c164f6fb522ea13740c833958b8')", 1),
        ("(106816, '4ebf72ca78469505060a342732b0ede4cb1a731a762955e79f9d13a36df8ed7d')", "(107630, 'e5e294071ed345dd7132d96b45e39035dbb26c0cedb4f8818957db7d6bf08168')", 1),
        ("(16441344, '0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d')", "(16445440, '663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057')", 1),
        ("'blocks': 44504", "'blocks': 44506", 2),
        ("'instructions': 210332", "'instructions': 210363", 2),
        ('"blocks":44504', '"blocks":44506', 1),
        ('"instructions":210332', '"instructions":210363', 1),
        ("new38compactimage", "new8b83e0a1v2", 6),
        ("heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1", "heptatorch.8b83e0a1-f64-rank64-adam.new-local-original65-diagnostic.v2", 1),
    ]
    text = original.decode()
    for a, z, count in edits:
        assert text.count(a) == count and z not in text, a
        text = text.replace(a, z)
    inverse = text
    for a, z, count in reversed(edits):
        assert inverse.count(z) == count, z
        inverse = inverse.replace(z, a)
    assert inverse.encode() == original
    ast.parse(text)
    preparer = OUT / "PREPARE_MACHINE64.py"
    put(preparer, text.encode())
    basis = {
        "RUN_MACHINE64_LOCAL.py": (15821, "718e6f1aa547d78d290d36a329a85eb6af26033bdbd69c6651541b9e68e5b356"),
        "ENTRY.py": (11421, "2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc"),
        "ORIGINAL_MACHINE64_CONTROLLER.py": (43046, "c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345"),
        "ORIGINAL_SUPERVISED65.py": (21943, "127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"),
        "CHECK_COMPLETE_ORIGINAL_HEADER.py": (24974, "039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"),
    }
    for name, expected in basis.items():
        raw = (OLD / "basis" / name).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected
        put(OUT / "basis" / name, raw)
    put(OUT / "COMPLETE_PREPARER_INVERSE.json", enc({"before_complete_utf8": original.decode(), "after_complete_utf8": text, "before": pin(original), "after": pin(text.encode()), "edits": [{"before": a, "after": z, "count": n} for a, z, n in edits], "whole_forward_reverse": True, "machine_executed": False}))
    module = types.ModuleType("_new8b83e0a1_machine_preparer")
    module.__file__ = str(preparer)
    exec(compile(text, str(preparer), "exec"), module.__dict__)
    module.main()
    before_reader = (OLD / "controls/RUN_MACHINE64_LOCAL.py").read_text()
    after_reader = (OUT / "controls/RUN_MACHINE64_LOCAL.py").read_text()
    assert constant(before_reader, "BLOCK_SPEC") == constant(after_reader, "BLOCK_SPEC")
    assert constant(before_reader, "EXPECTED_LIMITS") == constant(after_reader, "EXPECTED_LIMITS")
    for name in ("ORIGINAL_MACHINE64_CONTROLLER.py", "ORIGINAL_SUPERVISED65.py", "CHECK_COMPLETE_ORIGINAL_HEADER.py"):
        assert (OLD / "controls" / name).read_bytes() == (OUT / "controls" / name).read_bytes()
    # Record complete positional line inverses to avoid ambiguous nested short replacements.
    a, z = before_reader.splitlines(keepends=True), after_reader.splitlines(keepends=True)
    assert len(a) == len(z)
    changes = [{"line_index": i, "before": left, "after": right} for i, (left, right) in enumerate(zip(a, z)) if left != right]
    restored = list(z)
    forward = list(a)
    for change in changes:
        i = change["line_index"]
        assert restored[i] == change["after"] and forward[i] == change["before"]
        restored[i], forward[i] = change["before"], change["after"]
    assert "".join(restored) == before_reader and "".join(forward) == after_reader
    put(OUT / "COMPLETE_PREVIOUS_READER_INVERSE.json", enc({"before_complete_utf8": before_reader, "after_complete_utf8": after_reader, "changes": changes, "whole_forward_reverse": True, "all_five_blocks_and_fourteen_limits_unchanged": True, "machine_executed": False}))
    wrapper = (BASE / "source/machine-fce3c16f-mov32-v1/RUN_MACHINE_ONCE.py").read_bytes()
    ast.parse(wrapper)
    put(OUT / "RUN_MACHINE_ONCE.py", wrapper)
    report = {"status": "PASS_FIXED_8B83_MACHINE_PREPARATION_ONLY", "reader": pin(after_reader.encode()), "wrapper": pin(wrapper), "machine_executed": False, "wall_seconds": time.monotonic() - start, "CPU_seconds": time.process_time(), "observed_CPU": list(resource.getrlimit(resource.RLIMIT_CPU)), "observed_AS": list(resource.getrlimit(resource.RLIMIT_AS)), "nice": os.nice(0), "original_machine_limits_unchanged": True}
    put(OUT / "PREPARATION_ADMISSION.json", enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
