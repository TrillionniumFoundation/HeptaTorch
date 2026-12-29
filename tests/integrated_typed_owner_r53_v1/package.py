#!/usr/bin/env python3
"""Retain the complete successor source, fresh build and all finite native records."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source", "cold", "typed", "parameter", "ordinary", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--initial-typed", type=Path, required=True)
    args = parser.parse_args()
    inputs = {name: getattr(args, name).resolve(strict=True)
              for name in ("source", "cold", "typed", "parameter", "ordinary")}
    inputs["initial-typed"] = args.initial_typed.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists() and all(not output.is_relative_to(p) for p in inputs.values()), "fresh separate package")
    files, paths = {}, {}
    for group, directory in inputs.items():
        for path in sorted(directory.rglob("*")):
            need(not path.is_symlink(), "ordinary retained file required")
            if path.is_file():
                name = group + "/" + path.relative_to(directory).as_posix()
                need(name not in files, "unique retained path")
                paths[name], files[name] = path, path.read_bytes()
    source = json.loads(files["source/REPORT.json"])
    cold = json.loads(files["cold/COLD_PROCESS.json"])
    typed = json.loads(files["typed/REPORT.json"])
    parameter = json.loads(files["parameter/REPORT.json"])
    ordinary = json.loads(files["ordinary/REPORT.json"])
    initial = json.loads(files["initial-typed/REPORT.json"])
    need(source["status"] == "PASS_INTEGRATED_TYPED_OWNER_SOURCE_ONLY"
         and cold["status"] == "PASS_INTEGRATED_TYPED_OWNER_COLD_ONLY", "actual complete source and cold qualification")
    native = pin(files["cold/native/heptatorch"])
    need(native == cold["native"] == typed["native"] == parameter["native"] == ordinary["native"],
         "all successor observations belong to one exact image")
    need(initial["native"] == native and initial["status"] == "FAIL" and initial["all_inputs_unchanged"],
         "preserved initial host-warning wrapper refusal on the same image")
    comparisons = []
    for role in ("canonical-client14", "client14"):
        first = json.loads(files["initial-typed/" + role + "/report.json"])
        final = json.loads(files["typed/" + role + "/report.json"])
        need(first["status"] == final["status"] == "PASS"
             and first["passed"] == final["passed"] == 38
             and first["runner"] == final["runner"] and first["sources"] == final["sources"],
             "both original typed-controller observations remain complete and unchanged")
        equal = []
        for row in first["cases"]:
            case = row["case"]["name"]
            equality = {name: files["initial-typed/" + role + "/" + case + "/" + name]
                        == files["typed/" + role + "/" + case + "/" + name]
                        for name in ("requests.frames.bin", "responses.frames.bin")}
            equal.append({"case": case, "equal": equality})
        comparisons.append({"role": role, "cases": equal,
                            "all_original_request_response_frames_equal": all(all(r["equal"].values()) for r in equal)})
    need(typed["status"] == "PASS" and all(r["passed"] == r["total"] == 38 for r in typed["roles"])
         and len(typed["roles"]) == 2 and typed["all_inputs_unchanged"], "both full typed-owner populations")
    need(parameter["all_inputs_unchanged"] and len(parameter["roles"]) == 2
         and all(r["total"] == 33 and r["complete_wire_readback"] for r in parameter["roles"]),
         "complete original Parameter population with failures preserved")
    need(ordinary["status"] == "PASS" and ordinary["passed"] == ordinary["total"] == 656
         and ordinary["all_inputs_unchanged"] and ordinary["full680_qualified"] is False
         and ordinary["page12_executed"] is False, "complete separate ordinary regression scope")
    repo = Path(__file__).resolve().parents[2]
    tools = repo / "tools/current_runtime/integrated_typed_owner_r53_v1"
    dependencies = json.loads((tools / "DEPENDENCIES.json").read_bytes())
    frozen = json.loads(Path(__file__).with_name("FROZEN_INPUTS.json").read_bytes())
    integration = json.loads((repo / "tests/integrated_compat_r53_v1/FROZEN_INPUTS.json").read_bytes())
    recipes = set(dependencies["files"]) | set(frozen["files"]) | set(integration["files"])
    recipes.update(p.relative_to(repo).as_posix() for p in tools.iterdir() if p.is_file())
    recipes.update(p.relative_to(repo).as_posix() for p in Path(__file__).parent.iterdir() if p.is_file())
    for name in sorted(recipes):
        path = repo / name
        key = "controllers/" + name
        paths[key], files[key] = path, path.read_bytes()
    output.mkdir(parents=True)
    archive = output / "COMPLETE_SUCCESSOR.tar.xz"
    with tarfile.open(archive, "w:xz", format=tarfile.USTAR_FORMAT) as writer:
        for name, raw in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.mode, info.mtime, info.size = 0o644, 0, len(raw)
            writer.addfile(info, io.BytesIO(raw))
    seen = set()
    with tarfile.open(archive, "r:xz") as reader:
        for member in reader:
            name = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and not name.is_absolute()
                 and ".." not in name.parts and str(name) == member.name
                 and member.name in files and member.name not in seen, "safe unique complete archive member")
            need(reader.extractfile(member).read() == files[member.name], "complete archive byte readback")
            seen.add(member.name)
    need(seen == set(files) and all(path.read_bytes() == files[name] for name, path in paths.items()),
         "all original bytes remained exact while archiving")
    index = {"schema": "heptatorch.integrated-typed-owner.complete-successor.r53.v1",
             "archive": pin(archive.read_bytes()), "files": {name: pin(raw) for name, raw in sorted(files.items())},
             "native": native, "source_index": pin(files["source/SOURCE_INDEX.json"]),
             "typed38": [{k: r[k] for k in ("role", "status", "passed", "total", "frames")} for r in typed["roles"]],
             "parameter33": [{k: r[k] for k in ("role", "status", "passed", "total", "frames")} for r in parameter["roles"]],
             "ordinary656": {k: ordinary[k] for k in ("status", "passed", "total", "native_frame_pairs")},
             "initial_host_warning_refusal_preserved": True, "initial_final_typed_comparisons": comparisons,
             "complete_members": len(files), "all_members_read_back": True,
             "all_original_inputs_unchanged": True, "page12_executed": False, "full680_qualified": False,
             "full_pytorch_rewrite_complete": False}
    raw = encode(index)
    compressed = gzip.compress(raw, mtime=0)
    (output / "COMPLETE_SUCCESSOR_INDEX.json.gz").write_bytes(compressed)
    need(gzip.decompress((output / "COMPLETE_SUCCESSOR_INDEX.json.gz").read_bytes()) == raw, "full member index readback")
    receipt = {k: v for k, v in index.items() if k != "files"}
    receipt["index"] = {"compressed": pin(compressed), "uncompressed": pin(raw)}
    (output / "COMPLETE_SUCCESSOR.json").write_bytes(encode(receipt))
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
