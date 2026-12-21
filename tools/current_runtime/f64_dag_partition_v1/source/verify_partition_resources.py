"""Recompute the unchanged-limit resource census of the completed partition build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--baseline-native", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = {}

    def physical(path):
        s = path.lstat()
        assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
        return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

    def read(path):
        path = Path(path)
        before = physical(path)
        raw = path.read_bytes()
        assert before == physical(path)
        row = {"physical": before, **pin(raw)}
        assert str(path) not in inputs or row == inputs[str(path)]
        inputs[str(path)] = row
        return raw

    read(Path(__file__).resolve())
    root = args.root.resolve(strict=True)
    old = args.baseline_native.resolve(strict=True)
    new = root / "partition-cold-v1/native"
    old_build_raw = read(old / "build.json")
    assert pin(old_build_raw) == {"bytes": 48749, "sha256": "d8b90dbe217fe4b6a991a2df54ecd7cd0dea707d40e75f512b0c2830ae85c79e"}
    old_build = json.loads(old_build_raw)
    new_build_raw = read(new / "build.json")
    assert pin(new_build_raw) == {"bytes": 48731, "sha256": "07d6471845016546a65ee6a39cc9eeaa827fe5de81db7fe3449d47dd2075d904"}
    build = json.loads(new_build_raw)
    source = json.loads(read(root / "partition-v4/report.json"))
    assert build["status"] == old_build["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert not build["objects_reused"] and build["all_inputs_unchanged"]
    assert build["limits"] == old_build["limits"] == source["limits"] and len(build["limits"]) == 14
    assert build["functions"] == old_build["functions"] == source["functions"] == 3788
    runtime = read(new / "runtime.hepta")
    assert runtime == read(old / "runtime.hepta")
    assert pin(runtime) == source["runtime"] == {"bytes": 12123516, "sha256": "a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5"}
    assert len(source["moves"]) == 21 and not source["modified"] and not source["added"]
    changed = {m[key] for m in source["moves"] for key in ("from", "to")}
    assert len(changed) == 8
    inspector_path = next(Path(p) for p in build["inputs"] if p.endswith("/inspect_stack.py"))
    inspector_raw = read(inspector_path)
    assert pin(inspector_raw) == {"bytes": 4962, "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}
    inspector = types.ModuleType("frozen_partition_stack_inspector")
    exec(compile(inspector_raw, str(inspector_path), "exec"), inspector.__dict__)
    expected = {u["unit"]: u for u in source["units"]}
    views, units = [], []
    total_calls = 0
    assert len(build["units"]) == len(old_build["units"]) == len(expected) == 31
    for entry, previous in zip(build["units"], old_build["units"]):
        name = entry["name"]
        assert name == previous["name"]
        src, obj = read(new / (name + ".hepta")), read(new / (name + ".o"))
        old_src, old_obj = read(old / (name + ".hepta")), read(old / (name + ".o"))
        assert pin(src)["sha256"] == entry["source_sha256"] == expected[name]["sha256"]
        assert pin(obj)["sha256"] == entry["object_sha256"]
        assert pin(old_src)["sha256"] == previous["source_sha256"]
        assert pin(old_obj)["sha256"] == previous["object_sha256"]
        assert (src != old_src) == (name in changed)
        if name not in changed:
            assert obj == old_obj
        view = inspector.inspect(src, obj)
        assert view["function_count"] == expected[name]["signatures"] <= build["limits"]["functions"]
        assert len(src) <= build["limits"]["source_bytes"] and len(obj) <= build["limits"]["object_bytes"]
        assert expected[name]["blocks"] <= build["limits"]["blocks"]
        assert expected[name]["instructions"] <= build["limits"]["instructions"]
        table = struct.unpack_from("<Q", obj, 40)[0]
        count = struct.unpack_from("<H", obj, 60)[0]
        sections = [struct.unpack_from("<IIQQQQIIQQ", obj, table + 64 * i) for i in range(count)]
        relocations = [s for s in sections if s[1] == 4]
        assert len(relocations) == 1 and relocations[0][9] == 24 and relocations[0][5] % 24 == 0
        calls = relocations[0][5] // 24
        assert calls == expected[name]["external_calls"]
        total_calls += calls
        views.append(view)
        units.append({"name": name, "changed_unit": name in changed, "source": pin(src), "object": pin(obj),
                      "previous_source": pin(old_src), "previous_object": pin(old_obj),
                      "unchanged_object_bytes": obj == old_obj, "external_call_relocations": calls,
                      "signatures": view["function_count"], "instructions": expected[name]["instructions"],
                      "blocks": expected[name]["blocks"]})
    stack = inspector.longest(views)
    assert {k: stack[k] for k in build["stack"]} == build["stack"]
    assert stack["maximum_path_bytes"] <= build["limits"]["stack_path_bytes"]
    assert stack["required_stack_bytes"] <= build["limits"]["stack_bytes"]
    assert total_calls == source["external_calls"] == 32002 <= 32768
    image = read(new / "heptatorch")
    assert pin(image) == {"bytes": 14049280, "sha256": "4931f731ddd0b12f139c3f7ef3e5546efb35aaa0d448570801095f6931200d8c"}
    assert len(image) <= build["limits"]["image_bytes"]
    for path, row in inputs.items():
        p = Path(path)
        assert physical(p) == row["physical"] and pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_PARTITION_RESOURCE_AND_UNCHANGED_PRODUCT_READBACK", "runtime": pin(runtime),
              "moves": source["moves"], "all_core_function_bodies_unchanged": True, "functions": 3788,
              "changed_units": sorted(changed), "unchanged_complete_units_and_objects": 23,
              "units": units, "external_calls": total_calls, "external_call_limit": 32768,
              "stack": stack, "limits": build["limits"], "image": pin(image),
              "original_builder_inputs_bound_by_complete_bytes_before_and_after": build["all_inputs_unchanged"],
              "independent_prelaunch_physical_ledger_for_cold": False,
              "physical_scope": "Current independent whole product inspection before/after, not a retrospectively inferred prelaunch physical identity.",
              "inputs": inputs, "all_current_inputs_physically_unchanged": True,
              "new_compiler_execution": False, "new_native_execution": False, "Torch_executed": False,
              "default_promoted": False, "source33_qualified": False, "original35_qualified": False,
              "full_rewrite_complete": False}
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    with (args.output / "report.json").open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"status": report["status"], "units": 31, "unchanged": 23,
                      "external_calls": total_calls, "inputs": len(inputs), "report": pin(raw)}))


if __name__ == "__main__":
    main()
