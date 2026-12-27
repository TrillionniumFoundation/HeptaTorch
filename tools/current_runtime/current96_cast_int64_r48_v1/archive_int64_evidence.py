#!/usr/bin/env python3
"""Bind and archive both newly executed final-client int64 matrices."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tarfile
import zipfile

sys.dont_write_bytecode = True


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(path):
    require(path.is_file() and not path.is_symlink(), "regular evidence file: " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": digest}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def normalize(info):
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mtime = 0
    info.mode = 0o644
    return info


def verify_result(path, cases, client, native, qualifier):
    result = json.loads(path.read_bytes())
    require(result["status"] == "PASS" and result["cases"] == cases
            and result["passed"] == cases and result["failed"] == 0,
            "complete passed result: " + str(path))
    require(len(result["rows"]) == cases
            and all(row["passed"] is True for row in result["rows"]),
            "complete case population: " + str(path))
    require(result["native_executed"] is True and result["torch_executed"] is False,
            "actual native execution and independent reference")
    require(result["client_files"] == client, "complete final client identity")
    require(result["native"] == native and result["qualifier"] == qualifier,
            "native and qualifier identities")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--matching-run", type=Path, required=True)
    parser.add_argument("--canonical-run", type=Path, required=True)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--boundary-evidence", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path,
                        help="fresh result root; defaults to this package")
    args = parser.parse_args()
    args.boundary_evidence = args.boundary_evidence.resolve(strict=True)
    package = Path(__file__).resolve().parent
    repo = package.parents[2]
    evidence_root = args.evidence_root.absolute() if args.evidence_root else package
    destination = evidence_root / "qualification/int64"
    summary_path = evidence_root / "INT64_QUALIFICATION.json"
    require(not destination.exists() and not summary_path.exists(), "fresh evidence destination")
    spec_path = package / "SPEC.json"
    spec = json.loads(spec_path.read_bytes())
    spec_pin, apply_pin = pin(spec_path), pin(package / "apply.py")
    native = pin(args.native)
    require(native == spec["native_after"], "final composed native identity")
    assembly_index = json.loads((args.assembly / "ASSEMBLED_FILES.json").read_bytes())
    require(assembly_index == spec["after"], "complete final assembly index")
    for key, directory in (("source82", "source82"), ("client14", "client14"),
                           ("canonical_client14", "canonical-client14")):
        root = args.assembly / directory
        members = sorted(p for p in root.rglob("*") if p.is_file() or p.is_symlink())
        require({p.relative_to(root).as_posix(): pin(p) for p in members}
                == spec["after"][key], "complete actual assembly membership: " + key)
    binding_path = package.parent / "native_build_binding_r48.py"
    loader = importlib.util.spec_from_file_location("final_int64_binding", binding_path)
    binding_module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(binding_module)
    binding = binding_module.check_unit_binding(args.assembly, args.native)
    matrix_qualifier = pin(repo / "tests/current96_int64_rankn_r48_v1/run.py")
    boundary_qualifier = pin(repo / "tests/current96_int64_rankn_r48_v1/boundaries.py")
    files, wire_index, results = [], {}, {}
    expected_names = {"frames.jsonl", "requests.frames.bin", "responses.frames.bin",
                      "stderr.bin", "stdout-after-responses.bin", "transport.json"}
    for client, run, group in (("matching", args.matching_run, "client14"),
                               ("canonical", args.canonical_run, "canonical_client14")):
        run = run.resolve(strict=True)
        result_path = run / "RESULT.json"
        verify_result(result_path, 1260, spec["after"][group], native, matrix_qualifier)
        boundary_path = args.boundary_evidence / ("I64_BOUNDARIES_" + client.upper() + ".json")
        verify_result(boundary_path, 31, spec["after"][group], native, boundary_qualifier)
        groups = sorted((run / "wire").iterdir())
        require(len(groups) == 35, "complete 35 layout sessions per client")
        for session in groups:
            require(session.is_dir() and not session.is_symlink(), "regular session directory")
            members = sorted(session.iterdir())
            require({p.name for p in members} == expected_names, "complete session transport evidence")
            transport = json.loads((session / "transport.json").read_bytes())
            require(type(transport["exit_code"]) is int and transport["exit_code"] == 0
                    and transport["error"] is None and transport["cleanup_errors"] == []
                    and transport["clean_eof"] is True and transport["process_stopped"] is True,
                    "clean native process receipt")
            require(transport["binary_before"] == transport["binary_after"] == native
                    and transport["attempted_frames"] == transport["completed_frames"] > 0
                    and transport["automatic_request_retry"] is False,
                    "unchanged native executable and complete frames")
            aliases = {"stderr.bin": "stderr", "stdout-after-responses.bin": "stdout_after_responses"}
            for file in members:
                identity = pin(file)
                if file.name != "transport.json":
                    require(identity == transport[aliases.get(file.name, file.name)],
                            "transport member identity: " + str(file))
                if file.name in aliases:
                    require(identity["bytes"] == 0, "empty native error/unframed output")
                name = client + "/" + file.relative_to(run).as_posix()
                wire_index[name] = identity
                files.append((name, file))
        results[client] = {"matrix": result_path, "boundaries": boundary_path,
                           "group": group}
    require(len(wire_index) == 420, "complete 70 native sessions and 420 wire files")
    boundary_index_path = args.boundary_evidence / "NATIVE_TRACE_FILES.json"
    boundary_archive = args.boundary_evidence / "NATIVE_TRACES.zip"
    boundary_index = json.loads(boundary_index_path.read_bytes())
    with zipfile.ZipFile(boundary_archive) as check:
        names = check.namelist()
        require(len(names) == len(set(names)) == len(boundary_index)
                and set(names) == set(boundary_index), "complete existing boundary archive membership")
        for name in names:
            with check.open(name) as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            require({"bytes": check.getinfo(name).file_size, "sha256": digest} == boundary_index[name],
                    "existing boundary archive member identity")
    destination.mkdir(parents=True)
    for client, result in results.items():
        output = destination / client
        output.mkdir()
        for key, filename in (("matrix", "RESULT.json"), ("boundaries", "BOUNDARIES.json")):
            shutil.copyfile(result[key], output / filename)
            require(pin(result[key]) == pin(output / filename), "exact copied result")
    (destination / "UNIT_BINDING.json").write_bytes(encode(binding))
    archive = destination / "wire-traces.tar.gz"
    with tarfile.open(archive, "w:gz", compresslevel=3) as output:
        for name, file in files:
            output.add(file, arcname=name, recursive=False, filter=normalize)
    observed = set()
    with tarfile.open(archive, "r|gz") as check:
        for member in check:
            require(member.isfile() and member.name in wire_index and member.name not in observed,
                    "unique regular archive member")
            with check.extractfile(member) as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            require({"bytes": member.size, "sha256": digest} == wire_index[member.name],
                    "complete archived wire identity")
            observed.add(member.name)
    require(observed == set(wire_index), "complete archive readback")
    (destination / "WIRE_INDEX.json").write_bytes(encode(wire_index))
    summary = {
        "schema": "heptatorch.final-composed-int64-evidence.r48.v1",
        "status": "PASS_SCOPED_FINAL_COMPOSED_CLIENTS",
        "cases": 2582, "passed": 2582, "failed": 0,
        "matrix_cases_per_client": 1260, "boundary_cases_per_client": 31,
        "new_native_executions": True, "lost_executor_results_reused": False,
        "original_component_results_reused": False,
        "composition_apply": apply_pin, "composition_spec": spec_pin,
        "native": native, "unit_binding": pin(destination / "UNIT_BINDING.json"),
        "unit_binding_validator": pin(binding_path),
        "qualifiers": {"matrix": matrix_qualifier, "boundaries": boundary_qualifier},
        "clients": {client: {
            "complete_client_files": spec["after"][result["group"]],
            "matrix_file": "qualification/int64/" + client + "/RESULT.json",
            "matrix_identity": pin(destination / client / "RESULT.json"),
            "boundary_file": "qualification/int64/" + client + "/BOUNDARIES.json",
            "boundary_identity": pin(destination / client / "BOUNDARIES.json"),
        } for client, result in results.items()},
        "matrix_wire_files": len(wire_index), "matrix_wire_archive": pin(archive),
        "boundary_wire_archive": {"path": str(boundary_archive.relative_to(repo)),
                                  **pin(boundary_archive)},
        "boundary_wire_index": {"path": str(boundary_index_path.relative_to(repo)),
                                **pin(boundary_index_path)},
        "reference": "independent broadcast indexing, signed modular laws, and rejection contracts",
        "torch_executed": False, "full_PyTorch_qualification": False,
    }
    require(pin(spec_path) == spec_pin and pin(package / "apply.py") == apply_pin
            and pin(args.native) == native, "unchanged authority while archiving")
    summary_path.write_bytes(encode(summary))
    print(json.dumps({"status": summary["status"], "cases": summary["cases"],
                      "wire_files": len(wire_index), "archive": pin(archive)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
