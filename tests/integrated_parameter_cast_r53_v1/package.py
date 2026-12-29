#!/usr/bin/env python3
"""Preserve complete Parameter cast source, fresh build, baseline and native records."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
TOOLS = REPOSITORY / "tools/current_runtime/integrated_parameter_cast_r53_v1"
FAILED_CASES = {"float16_strided", "bfloat16_strided", "float32_control_source0", "float32_control_source1"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source", "cold", "qualification", "before", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--intermediate-source", type=Path, action="append", default=[])
    args = parser.parse_args()
    inputs = {name: getattr(args, name).resolve(strict=True)
              for name in ("source", "cold", "qualification", "before")}
    inputs.update({"intermediate-source-" + str(i).zfill(2): path.resolve(strict=True)
                   for i, path in enumerate(args.intermediate_source)})
    output = args.output.resolve()
    need(not output.exists() and all(not output.is_relative_to(p) for p in inputs.values()),
         "fresh separate complete archive destination")
    files, paths = {}, {}
    for group, directory in inputs.items():
        for path in sorted(directory.rglob("*")):
            need(not path.is_symlink(), "retained input must not be a symbolic link")
            if path.is_file():
                name = group + "/" + path.relative_to(directory).as_posix()
                need(name not in files, "unique complete retained file")
                paths[name], files[name] = path, path.read_bytes()
    source = json.loads(files["source/REPORT.json"])
    cold = json.loads(files["cold/COLD_PROCESS.json"])
    qualification = json.loads(files["qualification/REPORT.json"])
    before = json.loads(files["before/REPORT.json"])
    need(source["status"] == "PASS_INTEGRATED_PARAMETER_CAST_SOURCE_ONLY"
         and source["all110_exact_inverse"] and source["all_operand_bindings_passed"]
         and cold["status"] == "PASS_INTEGRATED_PARAMETER_CAST_COLD_ONLY",
         "complete current source and fresh native qualification")
    native = pin(files["cold/native/heptatorch"])
    source_index = pin(files["source/SOURCE_INDEX.json"])
    need(native == cold["native"] == qualification["native"]
         and source_index == cold["source_index"] == qualification["source_index"],
         "all successor evidence binds one exact source tree and image")
    need(qualification["status"] == "PASS" and qualification["passed"] == qualification["total"] == 66
         and qualification["all_inputs_unchanged"] and qualification["full680_executed"] is False,
         "all original 33 Parameter cases per client, with separate regression scope")
    need(before["native"] == {"bytes": 16773120, "sha256": "0ab903cf3efe08534ee336da88c91c6f8396fef063c1ae918224cde560d4ccb2"}
         and before["suite"] == "parameter33" and before["status"] == "FAIL"
         and before["all_inputs_unchanged"], "actual frozen typed-image Parameter baseline")
    comparisons = []
    for role in ("canonical-client14", "client14"):
        old = json.loads(files["before/" + role + "/report.json"])
        new = json.loads(files["qualification/parameter33/" + role + "/report.json"])
        need(old["passed"] == 29 and old["total"] == 33 and new["passed"] == new["total"] == 33
             and old["runner"] == new["runner"] and old["cases"] != new["cases"],
             "original complete 29/33 failure and current 33/33 success")
        need(files["before/" + role + "/plan.json"] == files["qualification/parameter33/" + role + "/plan.json"],
             "identical original ordered 33-case plan bytes")
        failures = [r for r in old["cases"] if r["status"] != "PASS"]
        need({r["case"]["name"] for r in failures} == FAILED_CASES
             and all(r["owner_audit_after_failure"] is True for r in failures),
             "all four original failures and successful failure-time owner audits retained")
        comparisons.append({"role": role, "before": {k: old[k] for k in ("status", "passed", "total", "frames")},
                            "after": {k: new[k] for k in ("status", "passed", "total", "frames")},
                            "original_failures": failures, "plan_bytes_equal": True,
                            "client_bytes_equal": old["sources"] == new["sources"],
                            "historical_outcome_reclassified": False,
                            "successor_also_contains_highcomplex_changes": True})
    dependencies = json.loads((TOOLS / "DEPENDENCIES.json").read_bytes())
    frozen = json.loads((HERE / "FROZEN_INPUTS.json").read_bytes())
    recipes = set(dependencies["files"]) | set(frozen["files"])
    recipes.update(p.relative_to(REPOSITORY).as_posix() for p in TOOLS.rglob("*") if p.is_file())
    recipes.update(p.relative_to(REPOSITORY).as_posix() for p in HERE.rglob("*")
                   if p.is_file() and "evidence" not in p.relative_to(HERE).parts)
    for name in sorted(recipes):
        path = REPOSITORY / name
        key = "controllers/" + name
        paths[key], files[key] = path, path.read_bytes()
    output.mkdir(parents=True)
    archive = output / "COMPLETE_RECORDS.tar.xz"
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
         "all original bytes unchanged through complete archive readback")
    index = {"schema": "heptatorch.integrated-parameter-cast.complete-records.r53.v1",
             "archive": pin(archive.read_bytes()), "files": {name: pin(raw) for name, raw in sorted(files.items())},
             "native": native, "source_index": source_index, "complete_members": len(files),
             "decoded_bytes": sum(len(raw) for raw in files.values()), "all_members_read_back": True,
             "all_original_inputs_unchanged": True, "parameter_comparisons": comparisons,
             "qualification": {k: qualification[k] for k in ("status", "passed", "total", "native_frame_pairs")},
             "original_failures_preserved": True, "full680_qualified": False,
             "full_pytorch_rewrite_complete": False}
    raw = encode(index)
    compressed = gzip.compress(raw, mtime=0)
    (output / "COMPLETE_INDEX.json.gz").write_bytes(compressed)
    need(gzip.decompress((output / "COMPLETE_INDEX.json.gz").read_bytes()) == raw, "full member index readback")
    receipt = {k: v for k, v in index.items() if k != "files"}
    receipt["index"] = {"compressed": pin(compressed), "uncompressed": pin(raw)}
    (output / "COMPLETE_RECORDS.json").write_bytes(encode(receipt))
    print(json.dumps({k: receipt[k] for k in ("archive", "native", "source_index", "complete_members", "decoded_bytes", "qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
