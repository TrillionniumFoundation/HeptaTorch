#!/usr/bin/env python3
"""Check original packet transaction boundaries around F64 command58 execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--support", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    core = load(Path(__file__).with_name("native.py"), "f64_partial_control_support")
    need, pin = core.need, core.pin
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "isolated actual native controls")
    source = (options.build / "runtime.hepta").read_bytes(); native = (options.build / "heptatorch").read_bytes()
    build = json.loads((options.build / "build.json").read_bytes())
    need(pin(source)["sha256"] == core.SOURCE and pin(native)["sha256"] == core.NATIVE
         and build["source_sha256"] == core.SOURCE and build["native_sha256"] == core.NATIVE
         and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 3056,
         "exact actual complete source and image")
    wire, memory, lifetime, probe = [core.module(options.support, name) for name in ("protocol", "memory", "lifetime", "probe")]
    options.output.mkdir(parents=True, exist_ok=False)
    rows = []
    n = probe.Observer((options.build / "heptatorch").resolve(), options.output / "packet", wire, memory, lifetime)
    handles = []
    def add(handle):
        if handle and handle not in handles:
            handles.append(handle)
        return handle
    def tensor(shape, values, requires, dtype=4):
        h, _ = n.create(dict(dtype=dtype, shape=shape, values=values, requires=requires)); return add(h)
    try:
        a = tensor([2, 2], [0.] * 4, 1); b = tensor([2, 2], [1.] * 4, 0)
        initial = lifetime.capture(memory, n.after["bytes"])
        u = add(n.one((3, 12, a))["value"]); y = add(n.one((32, u, b))["value"])
        n.one((93, u)); n.one((93, y))
        seed = tensor([2, 2], [1.] * 4, 0); wrong = tensor([4], [1.] * 4, 0)
        marker = tensor([2, 2], [0.] * 4, 0)
        for name, commands, expected in [
            ("invalid-retain-before-effects", [(58, y, seed, 2)], 7),
            ("equal-numel-wrong-seed-shape", [(58, y, wrong, 1)], 2),
            ("success58-ordinary-failed-suffix-rolls-back", [(58, y, seed, 1), (57, y, seed, 2)], 7),
        ]:
            status, records = n.issue(wire.packet(commands), name)
            need(status == expected and not records, name)
            rows.append(dict(name=name, status="PASS", header_status=status, whole_owner_rollback=True))
        need(n.one((91, a))["value"] == 0 and n.one((91, u))["value"] == 0 and n.one((91, y))["value"] == 0,
             "all refused packets leave every gradient absent")
        alias = add(n.one((19, u))["value"])
        two = struct.unpack("<Q", struct.pack("<d", 2.))[0]
        n.one((201, 1, 1, alias, two, 0))
        status, records = n.issue(wire.packet([(57, y, seed, 1)]), "atomic57-saved-mismatch")
        need(status == 6 and not records, "old command57 still rolls back the complete Owner")
        rows.append(dict(name="atomic57-saved-mismatch", status="PASS", header_status=6, whole_owner_rollback=True))
        nine = struct.unpack("<Q", struct.pack("<d", 9.))[0]
        status, records = n.issue(wire.packet([(201, 1, 1, marker, nine, 0),
                                              (58, y, seed, 1), (57, y, seed, 2)]),
                                  "partial-error-commits-prefix-and-stops-suffix")
        need(status == 0 and [r["opcode"] for r in records] == [201, 58], "58 runtime error stops later input commands")
        need(records[1]["value"] == 6 and struct.unpack("<4Q", records[1]["payload"]) == (6, 1, 0, 12),
             "58 saved error is an exposed structured exception")
        marker_snapshot = n.tensor(marker)
        need(marker_snapshot["version"] == 1 and marker_snapshot["logical_hex"] == struct.pack("<4d", *([9.] * 4)).hex(),
             "completed prefix mutation commits")
        need(n.one((91, a))["value"] == 0, "failed exp never accumulates its leaf")
        ug = add(n.one((91, u))["value"]); yg = add(n.one((91, y))["value"])
        need(n.tensor(ug)["logical_hex"] == struct.pack("<4d", *([2.] * 4)).hex()
             and n.tensor(yg)["logical_hex"] == struct.pack("<4d", *([1.] * 4)).hex(),
             "retained output and failing-input hooks commit before the saved failure")
        rows.append(dict(name="partial-error-commits-prefix-and-stops-suffix", status="PASS", header_status=0,
                         runtime_error=6, response_records=2, input_records=3))
        while handles:
            n.one((41, handles.pop()))
        need(n.one((53,))["value"] == 1, "whole Owner audit after all F64 public releases")
        final = lifetime.finish(memory, n.after["bytes"], initial)
    finally:
        for h in reversed(handles):
            n.one((41, h))
        n.finish()
    f32 = probe.Observer((options.build / "heptatorch").resolve(), options.output / "f32-fallback", wire, memory, lifetime)
    handles = []
    try:
        a, _ = f32.create(dict(dtype=0, shape=[2], values=[0., 0.], requires=1)); handles.append(a)
        seed, _ = f32.create(dict(dtype=0, shape=[2], values=[1., 1.], requires=0)); handles.append(seed)
        f32_initial = lifetime.capture(memory, f32.after["bytes"])
        u = f32.one((3, 12, a))["value"]; handles.append(u)
        result = f32.one((58, u, seed, 0))
        need(result["value"] == 0 and struct.unpack("<4Q", result["payload"]) == (0, 2, 1, 0),
             "existing F32 command58 retains its execution contract")
        gradient = f32.one((91, a))["value"]; handles.append(gradient)
        snapshot = f32.tensor(gradient)
        need(snapshot["dtype"] == 0 and snapshot["logical_hex"] == struct.pack("<2f", 1., 1.).hex(),
             "unchanged existing F32 gradient")
        while handles:
            f32.one((41, handles.pop()))
        need(f32.one((53,))["value"] == 1, "whole Owner audit after F32 fallback")
        f32_final = lifetime.finish(memory, f32.after["bytes"], f32_initial)
        rows.append(dict(name="original-f32-partial-fallback", status="PASS", payload=[0, 2, 1, 0]))
    finally:
        for h in reversed(handles):
            f32.one((41, h))
        f32.finish()
    report = dict(schema="heptatorch.f64-partial-matmul.packet-controls.v1", status="PASS", cases=len(rows), rows=rows,
                  frames=len(n.frames) + len(f32.frames), complete_owner_endpoints=2 * (len(n.frames) + len(f32.frames)),
                  source=pin(source), native=pin(native), f64_final_lifetime=final, f32_final_lifetime=f32_final,
                  native_executed=True, full_pytorch_rewrite_complete=False)
    (options.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "frames", "complete_owner_endpoints")}), flush=True)


if __name__ == "__main__":
    main()
