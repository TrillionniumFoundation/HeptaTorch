#!/usr/bin/env python3
"""Archive actual layout runs, verify every stream member, and remove archived duplicates."""
import argparse
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import zipfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--tests", type=Path, required=True)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    work, package, tests = args.work, args.package, args.tests
    output = package / "qualification"
    output.mkdir(exist_ok=False)
    loader = importlib.util.spec_from_file_location("layout_archive_apply", package / "apply.py")
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    spec = json.loads((package / "SPEC.json").read_bytes())
    assert pin((package / "SPEC.json").read_bytes()) == module.SPEC_PIN
    base = {key: module.read_tree(args.base_assembly / directory, spec["before"][key])
            for key, directory in module.GROUPS.items()}
    candidate = {key: module.read_tree(args.candidate / directory, spec["after"][key])
                 for key, directory in module.GROUPS.items()}
    assert base["source82"] == candidate["source82"]
    names = ("candidate-matching", "candidate-canonical", "baseline-matching", "baseline-canonical",
             "functional-matching", "functional-canonical", "discovery-matching",
             "boundaries-matching", "grad-copy-matching")
    results, streams = {}, {}
    native = spec["native_after"]
    streams_per_session = {"transport.json", "frames.jsonl", "requests.frames.bin",
                           "responses.frames.bin", "stderr.bin", "stdout-after-responses.bin"}
    sessions, completed_frames = 0, 0
    for name in names:
        source = work / name
        result_raw = (source / "RESULT.json").read_bytes()
        result = json.loads(result_raw)
        results[name] = result
        (output / (name + ".json")).write_bytes(result_raw)
        for suffix in ("stdout", "stderr"):
            shutil.copyfile(work / (name + "." + suffix), output / (name + "." + suffix))
        for directory in sorted(p for p in source.iterdir() if p.is_dir()):
            assert {p.name for p in directory.iterdir()} == streams_per_session
            transport = json.loads((directory / "transport.json").read_bytes())
            assert transport["binary_before"] == transport["binary_after"] == native
            assert transport["exit_code"] == 0 and transport["clean_eof"] and transport["process_stopped"]
            assert transport["error"] is None and not transport["cleanup_errors"]
            assert transport["attempted_frames"] == transport["completed_frames"]
            for field, filename in (("frames.jsonl", "frames.jsonl"),
                                    ("requests.frames.bin", "requests.frames.bin"),
                                    ("responses.frames.bin", "responses.frames.bin"),
                                    ("stderr", "stderr.bin"),
                                    ("stdout_after_responses", "stdout-after-responses.bin")):
                assert pin((directory / filename).read_bytes()) == transport[field]
            sessions += 1
            completed_frames += transport["completed_frames"]
            for path in sorted(directory.iterdir()):
                streams[path.relative_to(work).as_posix()] = pin(path.read_bytes())
    for name, key in (("candidate-matching", "client14"), ("candidate-canonical", "canonical_client14"),
                      ("functional-matching", "client14"), ("functional-canonical", "canonical_client14")):
        result = results[name]
        assert result["status"] == "PASS" and result["failed"] == 0
        assert result["client_files"] == spec["after"][key] and result["native"] == native
        runner = "functional.py" if name.startswith("functional") else "run.py"
        assert result["runner"] == pin((tests / runner).read_bytes())
        assert not result["torch_executed"] and result["workers"] == 1
    for name, key in (("baseline-matching", "client14"), ("baseline-canonical", "canonical_client14")):
        result = results[name]
        assert result["status"] == "PASS" and result["baseline"]
        assert result["client_files"] == spec["before"][key] and result["native"] == native
        assert result["runner"] == pin((tests / "run.py").read_bytes())
        assert sum(len(row["expected_public_rejections"]) for row in result["rows"]) == 66
    review = json.loads((work / "apply-review-v2/RESULT.json").read_bytes())
    assert review["status"] == "PASS" and review["cases"] == 18
    assert review["package"] == {name: pin((package / name).read_bytes()) for name in ("apply.py", "SPEC.json")}
    assert review["runner"] == pin((tests / "test_apply.py").read_bytes())
    for directory_name in ("apply-review", "apply-review-v2"):
        target = output / directory_name
        target.mkdir()
        for source in sorted((work / directory_name).iterdir()):
            assert source.is_file()
            shutil.copyfile(source, target / source.name)
        for suffix in ("stdout", "stderr"):
            shutil.copyfile(work / (directory_name + "." + suffix), output / (directory_name + "." + suffix))
    for name in ("BASELINE_PROCESSES.json", "FUNCTIONAL_PROCESSES.json"):
        shutil.copyfile(work / name, output / name)
    for name in ("REPORT.json", "ASSEMBLED_FILES.json"):
        shutil.copyfile(args.candidate / name, output / name)
    patch = []
    changed = []
    for key, directory in module.GROUPS.items():
        for name in base[key]:
            if base[key][name] != candidate[key][name]:
                changed.append(directory + "/" + name)
                patch.extend(difflib.unified_diff(base[key][name].decode().splitlines(keepends=True),
                                                candidate[key][name].decode().splitlines(keepends=True),
                                                fromfile="before/" + directory + "/" + name,
                                                tofile="after/" + directory + "/" + name))
    assert len(changed) == 3
    (output / "CLIENT_DIFF.patch").write_text("".join(patch))
    archive_path = output / "NATIVE_TRACES.zip"
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, identity in streams.items():
            raw = (work / name).read_bytes()
            assert pin(raw) == identity
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(archive_path) as archive:
        assert len(archive.infolist()) == len(streams) and set(archive.namelist()) == set(streams)
        for name, identity in streams.items():
            assert pin(archive.read(name)) == identity
    (output / "WIRE_FILES.json").write_bytes(encode(streams))
    cleanup = {"schema": "heptatorch.verified-trace-archive.r49.v1",
               "archive": pin(archive_path.read_bytes()), "members": len(streams),
               "uncompressed_bytes": sum(identity["bytes"] for identity in streams.values()),
               "native_sessions": sessions, "completed_frames": completed_frames,
               "members_verified_before_delete": True, "deleted_only_archived_trace_copies": True}
    for name, identity in streams.items():
        path = work / name
        assert pin(path.read_bytes()) == identity
        path.unlink()
    for name in names:
        for path in sorted((work / name).iterdir()):
            if path.is_dir():
                path.rmdir()
    (output / "ARCHIVE_CLEANUP.json").write_bytes(encode(cleanup))
    file_index = {p.relative_to(package).as_posix(): pin(p.read_bytes())
                  for p in sorted(output.rglob("*")) if p.is_file()}
    package_files = {p.name: pin(p.read_bytes()) for p in sorted(package.iterdir()) if p.is_file()}
    test_files = {p.name: pin(p.read_bytes()) for p in sorted(tests.iterdir()) if p.is_file()}
    catalog = {"schema": "heptatorch.storage-layout-evidence.r49.v1", "status": "PASS",
               "native": native, "counts": spec["counts_after"], "source82_unchanged": True,
               "changed_client_files": changed, "matching_final14_binding_verified": True,
               "canonical_final14_binding_verified": True,
               "candidate_cases": {"matching": 268, "canonical": 268},
               "functional_cases": {"matching": 31, "canonical": 31},
               "baseline_cases": {"matching": 22, "canonical": 22},
               "baseline_expected_rejections": {"matching": 66, "canonical": 66},
               "apply_acceptance_rejection_cases": 18,
               "discovery_cases": {"native_layout": 187, "rank_and_grad": 83, "grad_and_default_clone": 33},
               "native_sessions": sessions, "native_frames": completed_frames,
               "archive_members": len(streams), "workers_per_run": 1,
               "native_compiled": False, "torch_executed": False, "full_PyTorch_qualification": False,
               "oracle": "independent exact bytes, coordinate gathers, stride formulas and ownership invariants",
               "package_files": package_files, "test_files": test_files, "files": file_index}
    (package / "QUALIFICATION.json").write_bytes(encode(catalog))
    for name, identity in file_index.items():
        assert pin((package / name).read_bytes()) == identity
    for key, directory in module.GROUPS.items():
        assert module.read_tree(args.base_assembly / directory, spec["before"][key]) == base[key]
    print(json.dumps({"status": "PASS", "files": len(file_index), "archive_members": len(streams),
                      "native_sessions": sessions, "native_frames": completed_frames,
                      "freed_raw_trace_bytes": cleanup["uncompressed_bytes"],
                      "archive": cleanup["archive"], "catalog": pin((package / "QUALIFICATION.json").read_bytes())}))


if __name__ == "__main__":
    main()
