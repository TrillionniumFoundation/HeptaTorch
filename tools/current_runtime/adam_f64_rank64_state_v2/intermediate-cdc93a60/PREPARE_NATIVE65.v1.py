#!/usr/bin/env python3
"""Bind the unchanged native65 controller to the fixed cdc93a60 source."""
from pathlib import Path
import hashlib
import json
import types

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def put(path, body):
    with path.open("xb") as stream:
        assert stream.write(body) == len(body)
    assert path.read_bytes() == body
    return pin(body)

def main():
    original = (BASE / "integration38b5-mov32-v1/RUN_COMPACT_NATIVE65_ONCE.py").read_bytes()
    assert pin(original) == {"bytes": 12205, "sha256": "58f008a64b75194778c4eeebbfdf3a03b9e946f41f382a9ee9bb96ef835fe470"}
    source = {"bytes": 15869038, "sha256": "cdc93a60c521a67538d0eb94a35866df618cd2c4c1337afd4efd02122a7a3564"}
    profile = {"bytes": 129472, "sha256": "8199c16bd1651c013efb5e7d9c230a1b2162eb650b0f4d2d463c4f57425d9241"}
    package = ROOT / "source-v1/package"
    assert pin((package / "PROFILE.json").read_bytes()) == profile
    assert pin((package / "source82/tools/current_runtime/source/runtime.hepta").read_bytes()) == source
    compact = lambda x: json.dumps(x, separators=(",", ":"))
    edits = [
        ('PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1/package")', 'PACKAGE=Path(' + json.dumps(str(package)) + ')', 1),
        ('OUT=Path(__file__).resolve().parent/"native38b5a8b2-mov32-local-v1"', 'OUT=Path(__file__).resolve().parent/"native-cdc93a60-v1"', 1),
        ('EXPECTED_PROFILE={"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}', 'EXPECTED_PROFILE=' + compact(profile), 1),
        ('SOURCE={"bytes":15866790,"sha256":"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}', 'SOURCE=' + compact(source), 1),
        ('{"blocks":44504,"functions":4540,"instructions":210332,"units_planned":64}', '{"blocks":44506,"functions":4540,"instructions":210360,"units_planned":64}', 2),
        ('exact38b5a8b2 three-body Adam held-view root runtime', 'exactcdc93a60 F64 rank64 Adam typed-state runtime', 1),
        ('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1', 'heptatorch.cdc93a60-f64-rank64-adam.new-local-original65-diagnostic.v1', 1),
    ]
    text = original.decode()
    for before, after, count in edits:
        assert text.count(before) == count, before
        text = text.replace(before, after)
    restored = text
    for before, after, count in reversed(edits):
        assert restored.count(after) == count, after
        restored = restored.replace(after, before)
    assert restored.encode() == original
    target = ROOT / "RUN_NATIVE65_ONCE.v1.py"
    control = put(target, text.encode())
    module = types.ModuleType("_fixed_native65_input_reader")
    module.__file__ = str(target)
    exec(compile(text, str(target), "exec"), module.__dict__)
    manifest, watched = module.inspect_inputs()
    assert manifest["original14_limits"] == module.LIMITS
    assert len(watched) == 116
    relation = {
        "schema": "heptatorch.adam-f64-rank64.native65-complete-control-inverse.v1",
        "before": pin(original), "after": control,
        "before_complete_utf8": original.decode(), "after_complete_utf8": text,
        "edits": [{"before": a, "after": z, "count": n} for a, z, n in edits],
        "full_forward_and_inverse": True,
        "original14_limits": module.LIMITS,
        "original65_build_algorithm_unchanged": True,
        "fixed_full116_inputs": watched,
        "native_executed": False,
        "source": source, "profile": profile,
    }
    put(ROOT / "COMPLETE_NATIVE65_CONTROL_RELATION.json", (json.dumps(relation, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"control": control, "inputs": len(watched), "source": source, "profile": profile, "whole_inverse": True}))

if __name__ == "__main__":
    main()
