"""Recompute unchanged limits, actual objects and full source inverse of the DAG build."""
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
    new = root / "cold-v2/native"
    old_build_raw = read(old / "build.json")
    assert pin(old_build_raw) == {"bytes": 49168, "sha256": "8938f1ac0fc6792ad0a23a2ae1d426518723b7735d3d0cdbfd066d9181916e7e"}
    old_build = json.loads(old_build_raw)
    new_build_raw = read(new / "build.json")
    assert pin(new_build_raw) == {"bytes": 49355, "sha256": "3e60531f3eb132d103ff08984d4f880426fd4a7d1b921698e6ca32c2f4301e32"}
    build = json.loads(new_build_raw)
    source = json.loads(read(root / "materialized-v3/report.json"))
    assert build["status"] == old_build["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert not build["objects_reused"] and build["all_inputs_unchanged"]
    assert build["limits"] == old_build["limits"] == source["limits"] and len(build["limits"]) == 14
    assert build["functions"] == source["functions"] == 3805 and old_build["functions"] == 3804
    runtime = read(new / "runtime.hepta")
    previous_runtime = read(old / "runtime.hepta")
    assert pin(previous_runtime) == {"bytes":12227040,"sha256":"0bbd358364a455984d73e8300c478c696668fd368a6cc52eabf7ec93ce9d10fe"}
    assert pin(runtime) == source["runtime"] == {"bytes":12231362,"sha256":"88b452663375c0975022e7e7f630ea49cf744b68500fdaab1a0110a09a9d5eda"}
    assert len(source["moves"]) == 0 and len(source["modified"]) == 4 and len(source["added"]) == 1
    delta = root / "materialized-v3/delta"
    inverse = runtime
    for name in reversed(source["added"]):
        body=read(delta/"added"/(name+".hepta"));assert inverse.endswith(body);inverse=inverse[:-len(body)]
    for name in reversed(source["modified"]):
        body=read(delta/"after"/(name+".hepta"));before=read(delta/"before"/(name+".hepta"))
        assert inverse.count(body)==1;inverse=inverse.replace(body,before,1)
    assert inverse == previous_runtime
    changed={"scan3920v1_03","scan3920v1_04","scan3920v1_18"}
    prior_inputs=json.loads(read(root/"cold-v2/inputs-before.json"))["inputs"]
    after_inputs=json.loads(read(root/"cold-v2/inputs-after.json"))
    assert len(prior_inputs)==37 and after_inputs["all_unchanged"] and after_inputs["inputs"]==prior_inputs
    for row in prior_inputs:
        path=Path(row["path"])
        assert read(path)==path.read_bytes() and physical(path)==row["physical"]
        assert pin(path.read_bytes())=={key:row[key] for key in ("bytes","sha256")}
    builder_path=next(Path(p) for p in build["inputs"] if p.endswith("/build.py"))
    builder_raw=read(builder_path)
    assert pin(builder_raw)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
    B=types.ModuleType("frozen_dag_builder");B.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),B.__dict__)
    definitions=B.parse_source(runtime)["definitions"]
    for name in source["added"]:assert definitions.pop(name)==read(delta/"added"/(name+".hepta"))
    for name in source["modified"]:assert definitions[name]==read(delta/"after"/(name+".hepta"));definitions[name]=read(delta/"before"/(name+".hepta"))
    assert definitions==B.parse_source(previous_runtime)["definitions"]
    unit_inverse={r["unit"]:r for r in json.loads(read(delta/"whole-unit-inverse.json"))}
    assert set(unit_inverse)==changed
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
        else:
            row=unit_inverse[name]
            assert row["after_sha256"]==pin(src)["sha256"] and row["before_sha256"]==pin(old_src)["sha256"]
            assert bytes.fromhex(row["old_prefix_hex"])+b"".join(definitions[n] for n in row["old_order"])==old_src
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
    assert total_calls == source["external_calls"] == 32257 <= 32768
    image = read(new / "heptatorch")
    assert pin(image) == {"bytes": 14159872, "sha256": "2cdb42d0cd1d3d72b188a27c592c0ad06c2bcbf2bc5601a4c56677c6323d6dda"}
    assert len(image) <= build["limits"]["image_bytes"]
    for path, row in inputs.items():
        p = Path(path)
        assert physical(p) == row["physical"] and pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_REDUCTION_DAG_RESOURCE_AND_SOURCE_PRODUCT_INVERSE", "runtime": pin(runtime),
              "moves": source["moves"], "unchanged_old_function_bodies": 3800, "modified": source["modified"], "added": source["added"], "whole_runtime_inverse": True, "whole_unit_inverse": True, "functions": 3805,
              "changed_units": sorted(changed), "unchanged_complete_units_and_objects": 28,
              "units": units, "external_calls": total_calls, "external_call_limit": 32768,
              "stack": stack, "limits": build["limits"], "image": pin(image),
              "original_builder_inputs_bound_by_complete_bytes_before_and_after": build["all_inputs_unchanged"],
              "independent_prelaunch_physical_ledger_for_cold": True, "prelaunch_input_count": 37,
              "physical_scope": "Actual37-input prelaunch and post-cold ledgers, rechecked here with all complete products; no inferred historical physical identity.",
              "inputs": inputs, "all_current_inputs_physically_unchanged": True,
              "new_compiler_execution": False, "new_native_execution": False, "Torch_executed": False,
              "default_promoted": False, "source33_qualified": False, "original35_qualified": False,
              "full_rewrite_complete": False}
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    with (args.output / "report.json").open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"status": report["status"], "units": 31, "unchanged": 28,
                      "external_calls": total_calls, "inputs": len(inputs), "report": pin(raw)}))


if __name__ == "__main__":
    main()
