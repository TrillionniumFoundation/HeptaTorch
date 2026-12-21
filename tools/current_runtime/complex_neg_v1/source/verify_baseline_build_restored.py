"""Independently read every output and request of the completed HIA cold build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--native", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--input-remap", nargs=2, metavar=("ORIGINAL", "RESTORED"))
    args = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    native = args.native.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = {}

    def identity(path):
        s = path.lstat()
        assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
        return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

    def read(path):
        path = Path(path)
        if args.input_remap and path.is_relative_to(Path(args.input_remap[0])):
            path = Path(args.input_remap[1]) / path.relative_to(Path(args.input_remap[0]))
        before = identity(path)
        data = path.read_bytes()
        assert before == identity(path)
        row = {"physical": before, **pin(data)}
        assert str(path) not in inputs or inputs[str(path)] == row
        inputs[str(path)] = row
        return data

    read(Path(__file__).resolve())
    raw_report = read(native / "build.json")
    build = json.loads(raw_report)
    assert build["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert build["all_inputs_unchanged"] and not build["objects_reused"]
    assert not build["runtime_qualified"] and not build["torch_executed"]
    assert build["functions"] == build["complete_core_bodies_matched"] == 3776
    assert build["source_sha256"] == "cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764"
    assert build["manifest_sha256"] == "77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01"
    if args.input_remap:
        assert all(Path(p).is_relative_to(Path(args.input_remap[0])) for p in build["inputs"])
    for path, expected in build["inputs"].items():
        assert pin(read(Path(path))) == expected
    manifest_bytes = read(native / "manifest.json")
    manifest = json.loads(manifest_bytes)
    runtime = read(native / "runtime.hepta")
    assert pin(manifest_bytes)["sha256"] == build["manifest_sha256"]
    assert pin(runtime)["sha256"] == build["source_sha256"]
    assert len(build["units"]) == len(manifest["units"]) == build["units_planned"] == 31
    assert len(build["processes"]) == 32
    assert [p["name"] for p in build["processes"]] == [u["name"] for u in build["units"]] + ["link"]
    source_root = next(Path(p).parent for p in build["inputs"] if p.endswith("/source/manifest.json"))
    assert manifest_bytes == read(source_root / "manifest.json")
    assert runtime == read(source_root / "runtime.hepta")
    objects = []
    products = {"runtime.hepta": pin(runtime), "manifest.json": pin(manifest_bytes), "build.json": pin(raw_report)}
    processes = []
    for unit, entry, process in zip(build["units"], manifest["units"], build["processes"]):
        name = unit["name"]
        assert name == entry["name"] == process["name"]
        source = read(native / (name + ".hepta"))
        assert source == read(source_root / entry["path"])
        assert pin(source)["sha256"] == entry["sha256"] == unit["source_sha256"] == process["input_sha256"]
        assert len(source) == process["input_bytes"]
        obj = read(native / (name + ".o"))
        assert pin(obj)["sha256"] == unit["object_sha256"] == process["stdout_sha256"]
        assert len(obj) == unit["object_bytes"] == process["stdout_bytes"]
        assert obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62)
        assert len(obj) <= build["limits"]["object_bytes"]
        if "expected_object_sha256" in entry:
            assert pin(obj)["sha256"] == entry["expected_object_sha256"]
        stderr = read(native / (name + ".stderr"))
        assert not stderr and pin(stderr)["sha256"] == process["stderr_sha256"]
        assert process["started"] and process["exit_code"] == unit["compiler_exit"] == 0
        assert process["stdout_EOF"] and process["stderr_EOF"]
        assert process["stderr_bytes"] == unit["compiler_stderr_bytes"] == 0
        objects.append(obj)
        products[name + ".hepta"] = pin(source)
        products[name + ".o"] = pin(obj)
        processes.append({"name": name, "request": pin(source), "stdout": pin(obj), "stderr": pin(stderr), "exit_code": 0, "both_EOF": True})
    request = b"HIACGS01" + struct.pack("<3Q", 31, 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    assert request == read(native / "link.request.bin")
    link = build["processes"][-1]
    assert len(request) == link["input_bytes"] <= build["limits"]["link_bytes"]
    assert pin(request)["sha256"] == link["input_sha256"]
    image = read(native / "heptatorch")
    assert pin(image) == {"bytes": 13983744, "sha256": "4de6e917abca1e8b339dd472034342b2e2d6c18e12ebad04943dea745430057c"}
    assert len(image) == link["stdout_bytes"] == build["native_bytes"] <= build["limits"]["image_bytes"]
    assert pin(image)["sha256"] == link["stdout_sha256"] == build["native_sha256"]
    assert image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", image, 16) == (2, 62)
    assert (native / "heptatorch").stat().st_mode & 0o100
    stderr = read(native / "link.stderr")
    assert not stderr and pin(stderr)["sha256"] == link["stderr_sha256"]
    assert link["started"] and link["exit_code"] == build["link_exit"] == 0 and link["stderr_bytes"] == 0
    assert link["stdout_EOF"] and link["stderr_EOF"]
    processes.append({"name": "link", "request": pin(request), "stdout": pin(image), "stderr": pin(stderr), "exit_code": 0, "both_EOF": True})
    products["heptatorch"] = pin(image)
    assert len(products) == 66
    for name, field in [("stack-module-compiler", "compiler_sha256"), ("stack-linker-session", "linker_sha256")]:
        snapshot = read(native / "toolchain" / name)
        assert pin(snapshot)["sha256"] == build[field]
        source_path = next(Path(p) for p in build["inputs"] if p.endswith("/toolchain/" + name))
        assert snapshot == read(source_path)
    for path, row in inputs.items():
        p = Path(path)
        assert identity(p) == row["physical"] and pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_COMPLETE_COLD_BUILD_PRODUCT_READBACK", "build": pin(raw_report),
              "products": products, "product_count": 66, "processes": processes, "process_count": 32,
              "all_complete_inputs_unchanged": True, "inputs": inputs,
              "original_to_restored_input_remap": args.input_remap,
              "historical_physical_identity_transferred": False,
              "entire_link_request_reconstructed": True, "new_native_execution": False,
              "new_compiler_execution": False, "new_Torch_execution": False,
              "default_promoted": False, "full_rewrite_complete": False}
    output = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    with (args.output / "report.json").open("xb") as f:
        f.write(output)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"status": report["status"], "products": 66, "processes": 32, "inputs": len(inputs), "report": pin(output)}))


if __name__ == "__main__":
    main()
