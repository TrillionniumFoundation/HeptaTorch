#!/usr/bin/env python3
"""Read complete cold-build records without executing a compiler, linker or image."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import runpy
import struct
import sys
import tarfile
import types


HERE = Path(__file__).absolute().parent
SOURCE = runpy.run_path(str(HERE / "SOURCE.py"))
need, pin, parse = (SOURCE[name] for name in ("need", "pin", "parse"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--evidence", type=Path, default=HERE / "evidence/typed_owner_v3")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -S -B with assertions enabled")
    need(args.output is None or not args.output.exists(), "fresh readback output required")
    index = parse((args.evidence / "NATIVE_BUILD_INDEX.json").read_bytes())
    raw_archive = (args.evidence / "COMPLETE_NATIVE_BUILD.tar.xz").read_bytes()
    need(pin(raw_archive) == index["archive"], "complete archive identity")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw_archive), mode="r:xz") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and str(path) == member.name
                 and not path.is_absolute() and ".." not in path.parts and "\\" not in member.name
                 and member.name in index["files"] and member.name not in files
                 and member.size == index["files"][member.name]["bytes"], "ordinary complete member")
            raw = archive.extractfile(member).read()
            need(pin(raw) == index["files"][member.name], "complete archive member identity")
            files[member.name] = raw
    need(set(files) == set(index["files"]), "all complete records retained")
    build = parse(files["native/build.json"])
    outer = parse(files["process/BUILD_PROCESS.json"])
    manifest = parse(files["native/manifest.json"])
    bindings = index["input_bindings"]
    need(len(bindings) == 70 and set(bindings) == set(build["inputs"]), "all seventy actual inputs")
    for original, member in bindings.items():
        need(pin(files[member]) == build["inputs"][original], "exact original input bytes")
    builder_path, = [p for p in bindings if p.endswith("/tools/current_runtime/build.py")]
    inspector_path, = [p for p in bindings if p.endswith("/tools/stack_budget/inspect_stack.py")]
    builder = SOURCE["load_builder"](files[bindings[builder_path]], Path(builder_path))
    inspector_raw = files[bindings[inspector_path]]
    need(pin(inspector_raw)["sha256"] == "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
         "exact original stack inspector")
    inspector = types.ModuleType("_original_stack_reader")
    exec(compile(inspector_raw, inspector_path, "exec"), inspector.__dict__)
    need(build["status"] == outer["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["limits"] == builder.LIMITS == SOURCE["LIMITS"] and build["all_inputs_unchanged"]
         and build["objects_reused"] is False and build["runtime_qualified"] is False,
         "actual original 64-unit, fourteen-limit cold build")
    need(len(outer["processes"]) == 1, "complete outer cold-build process")
    process = outer["processes"][0]
    command = process["command"]
    source_root = Path(command[command.index("--source-root") + 1])
    def bound(path, expected=None):
        need(str(path) in bindings, "unrecorded source input")
        raw = files[bindings[str(path)]]
        need(expected is None or pin(raw)["sha256"] == expected, "original source identity")
        return raw
    runtime, units, summary = builder.check_sources(manifest, source_root, bound)
    need(len(units) == 64 and runtime == files["native/runtime.hepta"]
         and all(build[key] == value for key, value in summary.items()), "recomputed full physical source summary")
    need(len(build["units"]) == 64 and len(build["processes"]) == 65, "all sixty-five native tool processes")
    objects, views = [], []
    for (entry, raw, parsed), row, child in zip(units, build["units"], build["processes"]):
        name = entry["name"]
        obj = files["native/" + name + ".o"]
        need(name == row["name"] == child["name"] and raw == files["native/" + name + ".hepta"]
             and pin(raw) == {"bytes": child["input_bytes"], "sha256": child["input_sha256"]}
             and row["source_sha256"] == child["input_sha256"], "complete actual compiler input")
        need(pin(obj) == {"bytes": row["object_bytes"], "sha256": row["object_sha256"]}
             == {"bytes": child["stdout_bytes"], "sha256": child["stdout_sha256"]}
             and len(obj) <= builder.LIMITS["object_bytes"] and obj[:6] == b"\x7fELF\x02\x01"
             and struct.unpack_from("<HH", obj, 16) == (1, 62), "complete x86-64 relocatable compiler output")
        need(all(row[key] == parsed[key] for key in ("functions", "blocks", "instructions")), "physical unit counts")
        views.append(inspector.inspect(raw, obj))
        objects.append(obj)
    budget = inspector.longest(views)
    stack = {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
    need(stack == build["stack"] and stack["maximum_path_bytes"] <= builder.LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"] <= builder.LIMITS["stack_bytes"], "machine-decoded complete stack budget")
    request = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    link = build["processes"][-1]
    need(link["name"] == "link" and request == files["native/link.request.bin"]
         and len(request) <= builder.LIMITS["link_bytes"]
         and pin(request) == {"bytes": link["input_bytes"], "sha256": link["input_sha256"]},
         "exact complete ordered sixty-four-object linker request")
    image = files["native/heptatorch"]
    need(pin(image) == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]}
         == {"bytes": link["stdout_bytes"], "sha256": link["stdout_sha256"]}
         and len(image) <= builder.LIMITS["image_bytes"] and image[:6] == b"\x7fELF\x02\x01"
         and struct.unpack_from("<HH", image, 16) == (2, 62), "complete linked x86-64 executable")
    for child in build["processes"]:
        stderr = files["native/" + child["name"] + ".stderr"]
        need(child["started"] and child["exit_code"] == 0 and child["stdout_EOF"] and child["stderr_EOF"]
             and not child.get("timed_out") and stderr == b""
             and pin(stderr) == {"bytes": child["stderr_bytes"], "sha256": child["stderr_sha256"]},
             "every compiler/linker process reached a clean complete terminal state")
    need(process["exit_code"] == 0 and not process["timed_out"] and process["environment"] == {}
         and process["wall_limit_seconds"] == 600 and process["address_space_limit_bytes"] == 4294967296,
         "original outer process limits")
    for stream in ("stdout", "stderr"):
        need(pin(files["process/cold-build." + stream])
             == {key: process[stream][key] for key in ("bytes", "sha256")}, "complete outer process stream")
    need(files["process/cold-build.stderr"] == b"", "clean outer stderr")
    result = {"status": "PASS_COMPLETE_NATIVE_BUILD_READBACK", "archive": index["archive"],
              "archive_files": len(files), "all70_inputs_verified": True, "all64_units_verified": True,
              "all65_processes_verified": True, "complete_linker_input_reconstructed": True,
              "native": pin(image), "runtime": pin(runtime), "limits": builder.LIMITS, "stack": stack,
              "compiler_executed": False, "linker_executed": False, "native_executed": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    if args.output:
        SOURCE["write"](args.output, result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
