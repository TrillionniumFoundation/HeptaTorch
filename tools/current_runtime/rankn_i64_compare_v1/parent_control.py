#!/usr/bin/env python3
"""Observe the exact 1409 native parent's unknown-opcode-153 refusal."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SOURCE = "5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c"
PARENT_IMAGE = "c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5"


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
    report = dict(schema="heptatorch.rankn-i64-compare.parent-control.v1", status="FAIL",
                  native_executed=False, torch_executed=False, actions=[])
    active = None
    try:
        test_root = ROOT / "tests/rankn_tensor"
        protocol = ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py"
        paths = [Path(__file__).resolve(), protocol, protocol.with_name("owner_client.py")]
        paths += [test_root / name for name in ("qualify.py", "cases.py", "observer.py")]
        report["inputs"] = {str(p): sha(p.read_bytes()) for p in paths}
        qualify = module(test_root / "qualify.py", "rankn_compare_parent_control_support")
        wire = module(protocol, "rankn_compare_parent_control_wire")
        binder_path = HERE.parent / "rankn_i64_integrated1409_v1/build_binding.py"
        need(sha(binder_path.read_bytes()) == "9c8094e1c916bc6860a8f570081852dba57a20234ebadd2400cc54b72ba10410", "exact complete1409 cold build admission")
        report["inputs"][str(binder_path)] = sha(binder_path.read_bytes())
        binder = module(binder_path, "compare_parent1409_exact_binder")
        build = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
        need(build["source_sha256"] == PARENT_SOURCE and build["native_sha256"] == PARENT_IMAGE
             and build["functions"] == 1409, "exact 1409 parent source and image")
        report["build"] = build
        active = qualify.Test(wire, args.binary.resolve(), args.output / "native")
        report["native_executed"] = True
        left_raw = struct.pack("<2q", -3, 7)
        left_row = dict(dtype=2, shape=[1]*63+[2], strides=[2]*63+[1], offset=0,
                        storage_elements=2, physical_hex=left_raw.hex())
        right_raw = struct.pack("<q", 5)
        right_row = dict(dtype=2, shape=[], strides=[], offset=0,
                         storage_elements=1, physical_hex=right_raw.hex())
        left = active.one(active.create_command(left_row), label="rank64-i64-left")["value"]
        right = active.one(active.create_command(right_row), label="scalar-i64-right")["value"]
        for action in (1, 2, 3, 4, 5, 6):
            active.one((153, 1, action, left, right, 0, 0, 0), error=4,
                       label="unassigned153-action-"+str(action))
            report["actions"].append(dict(action=action, expected_status=4, actual_status=4,
                                           complete_owner_rollback=True))
        for label, handle, raw in (("left", left, left_raw), ("right", right, right_raw)):
            readback = active.one((147, 1, 3, handle), label=label+"-still-readable", readonly=True)
            need(readback["payload"] == raw, label+" unchanged after all refusals")
        active.release(left, "release-left")
        active.release(right, "release-right")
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
