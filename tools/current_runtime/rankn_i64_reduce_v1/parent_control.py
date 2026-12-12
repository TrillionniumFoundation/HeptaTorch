#!/usr/bin/env python3
"""Observe the exact1347 native parent's unknown-opcode148 refusal."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SOURCE = "085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e"
PARENT_IMAGE = "5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.rankn-i64-reduce.parent-control.v1", status="FAIL",
                  native_executed=False, torch_executed=False, actions=[])
    active = None
    try:
        test_root = ROOT / "tests/rankn_tensor"
        protocol = ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py"
        paths = [Path(__file__).resolve(), protocol, protocol.with_name("owner_client.py")]
        paths += [test_root / name for name in ("qualify.py", "cases.py", "observer.py")]
        report["inputs"] = {str(p): sha(p.read_bytes()) for p in paths}
        qualify = module(test_root / "qualify.py", "rankn_parent_control_support")
        wire = module(protocol, "rankn_parent_control_wire")
        build = qualify.bind_build(args.build_report.resolve(), args.binary.resolve())
        need(build["source_sha256"] == PARENT_SOURCE and build["native_sha256"] == PARENT_IMAGE
             and build["functions"] == 1347, "exact1347 parent source and image")
        report["build"] = build
        active = qualify.Test(wire, args.binary.resolve(), args.output / "native")
        report["native_executed"] = True
        raw = struct.pack("<2q", -3, 7)
        row = dict(dtype=2, shape=[1]*63+[2], strides=[2]*63+[1], offset=0,
                   storage_elements=2, physical_hex=raw.hex())
        handle = active.one(active.create_command(row), label="rank64-i64-input")["value"]
        for action in (1, 2, 3, 4):
            active.one((148, 1, action, handle), error=4, label="unassigned148-action"+str(action))
            report["actions"].append(dict(action=action, expected_status=4, actual_status=4,
                                           complete_owner_rollback=True))
        readback = active.one((147, 1, 3, handle), label="input-still-readable", readonly=True)
        need(readback["payload"] == raw, "input values unchanged after all refusals")
        active.release(handle, "release-input")
        active.finish()
        report.update(status="PASS_PARENT_OPCODE_ABSENCE", frames=active.session.frames,
                      rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes)
        active = None
        for path, digest in report["inputs"].items():
            need(sha(Path(path).read_bytes()) == digest, "executed inputs unchanged")
        report["inputs_unchanged"] = True
    except BaseException as error:
        if active is not None:
            report["child_exit_after_failure"] = active.failure()
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "build")}, sort_keys=True))
    if report["status"] != "PASS_PARENT_OPCODE_ABSENCE":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
