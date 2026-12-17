#!/usr/bin/env python3
"""Freeze complete original3147 producer inputs and the actual new source files."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    original = ROOT/"tools/current_runtime/current_f64_sgd_nan_v1/inputs-lock.json"
    raw = original.read_bytes()
    lock = json.loads(raw)
    assert lock["schema"] == "heptatorch.current-f64-sgd-nan.whole-inputs.v1"
    files = dict(lock["files"])
    for rel,expected in files.items():
        assert pin((ROOT/rel).read_bytes()) == expected,rel
    for rel in ("tools/current_runtime/current_f64_sgd_nan_v1/inputs-lock.json",
                "tools/current_runtime/f64_unary_autograd_v1/emit.py",
                "tools/current_runtime/f64_binary_ad_v1/emit.py",
                "tools/current_runtime/f64_binary_ad_v1/compose.py",
                "tools/current_runtime/f64_binary_ad_v1/freeze_lock.py"):
        current = pin((ROOT/rel).read_bytes())
        assert rel not in files or files[rel] == current,rel
        files[rel] = current
    result = {"schema":"heptatorch.f64-binary-ad.whole-inputs.v1",
              "complete_parent_input_lock":pin(raw),"files":dict(sorted(files.items())),
              "actual_frozen_sources":True,"native_executed":False,"Torch_executed":False}
    target = HERE/"inputs-lock.json"
    encoded = (json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    if target.exists():
        assert target.read_bytes() == encoded,"existing freeze must be byte identical"
    else:
        with target.open("xb") as stream:
            stream.write(encoded)
    print(json.dumps({"status":"PASS_COMPLETE_INPUT_FREEZE","files":len(files),"lock":pin(encoded)}),flush=True)

if __name__ == "__main__":
    main()
