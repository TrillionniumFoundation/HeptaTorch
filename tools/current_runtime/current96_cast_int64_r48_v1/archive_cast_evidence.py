#!/usr/bin/env python3
"""Archive new final-client cast results with complete streamed trace verification."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin_file(path):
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matching-run", type=Path, required=True)
    parser.add_argument("--canonical-run", type=Path, required=True)
    parser.add_argument("--review-run", type=Path, required=True)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    destination = package / "qualification/cast"
    summary_file = package / "CAST_QUALIFICATION.json"
    require(not destination.exists() and not summary_file.exists(), "fresh cast evidence destination")
    spec_path = package / "SPEC.json"
    spec = json.loads(spec_path.read_bytes())
    current_apply = pin_file(package / "apply.py")
    current_spec = pin_file(spec_path)
    authorities = {}
    traces = []
    trace_index = {}
    reports = []
    for client, root in (("matching", args.matching_run), ("canonical", args.canonical_run)):
        root = root.resolve(strict=True)
        authority = json.loads((root / "ACTUAL_AUTHORITY.json").read_bytes())
        group = "client14" if client == "matching" else "canonical_client14"
        require(authority["status"] == "PASS" and authority["cases"] == 604
                and authority["passed"] == 604 and authority["failed"] == 0, "complete new cast suite")
        require(authority["composition_apply"] == current_apply
                and authority["composition_spec"] == current_spec, "current composition authority")
        require(authority["client_files"] == spec["after"][group], "complete final client authority")
        require(authority["native"] == spec["native_after"]
                and authority["native_executed"] is True, "native execution authority")
        require(authority["lost_executor_results_reused"] is False
                and authority["cast_only_results_reused"] is False, "new execution evidence only")
        for run in authority["runs"]:
            require(pin_file(root / run["name"] / "RESULT.json") == run["result_identity"],
                    "complete gate report identity")
        require(pin_file(root / "UNIT_BINDING.json") == authority["unit_binding_identity"],
                "native unit binding evidence identity")
        authorities[client] = authority
        for file in sorted(root.rglob("*")):
            require(not file.is_symlink(), "regular evidence tree")
            if not file.is_file():
                continue
            relative = Path(client) / file.relative_to(root)
            if "traces" in relative.parts:
                name = relative.as_posix()
                trace_index[name] = pin_file(file)
                traces.append((name, file))
            else:
                reports.append((relative, file))
    review_root = args.review_run.resolve(strict=True)
    review = json.loads((review_root / "RESULT.json").read_bytes())
    require(review["status"] == "PASS_INPUT_IDENTITY_REJECTION_REVIEW" and review["failed"] == 0,
            "new composition review passed")
    require(review["composition_apply"] == current_apply and review["composition_spec"] == current_spec,
            "current reviewed composition identity")
    require(review["lost_executor_results_reused"] is False, "new review execution evidence")
    expected_trace_names = {"frames.jsonl", "requests.frames.bin", "responses.frames.bin",
                            "stderr.bin", "stdout-after-responses.bin", "transport.json"}
    trace_groups = {}
    for name in trace_index:
        path = Path(name)
        trace_groups.setdefault(path.parent.as_posix(), set()).add(path.name)
    require(len(trace_groups) == 1208 and len(trace_index) == 7248,
            "complete 1208 native sessions and 7248 trace files")
    require(all(names == expected_trace_names for names in trace_groups.values()),
            "complete six-member native transport evidence per session")
    destination.mkdir(parents=True)
    for relative, source in reports:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        require(pin_file(source) == pin_file(target), "exact copied report")
    review_output = destination / "composition-review"
    review_output.mkdir()
    for source in sorted(review_root.iterdir()):
        if source.is_file() and not source.is_symlink():
            shutil.copyfile(source, review_output / source.name)
    archive = destination / "wire-traces.tar.gz"
    with tarfile.open(archive, "w:gz", compresslevel=3) as output:
        for name, source in traces:
            output.add(source, arcname=name, recursive=False, filter=normalize)
    with tarfile.open(archive, "r:gz") as check:
        members = check.getmembers()
        require(len(members) == len(trace_index), "complete trace member count")
        require({member.name for member in members} == set(trace_index), "complete trace membership")
        for member in members:
            require(member.isfile(), "regular archived trace")
            with check.extractfile(member) as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            require({"bytes": member.size, "sha256": digest} == trace_index[member.name],
                    "complete archived trace identity: " + member.name)
    (destination / "WIRE_INDEX.json").write_bytes(encode(trace_index))
    summary = {
        "schema": "heptatorch.final-composed-cast-evidence.r48.v2",
        "status": "PASS_SCOPED_FINAL_COMPOSED_CLIENTS",
        "cases": 1208, "passed": 1208, "failed": 0,
        "new_native_executions": True, "cast_only_results_reused": False,
        "lost_executor_results_reused": False,
        "composition_apply": current_apply, "composition_spec": current_spec,
        "native": spec["native_after"],
        "clients": {
            client: {"authority_file": "qualification/cast/" + client + "/ACTUAL_AUTHORITY.json",
                     "authority_identity": pin_file(destination / client / "ACTUAL_AUTHORITY.json"),
                     "cases": authority["cases"], "passed": authority["passed"], "failed": authority["failed"],
                     "complete_client_files": authority["client_files"]}
            for client, authority in authorities.items()
        },
        "composition_review": pin_file(review_output / "RESULT.json"),
        "wire_trace_files": len(trace_index), "wire_trace_archive": pin_file(archive),
        "active_grad_rank5_to_64_cast_implemented": False,
        "original_3043_matrix_executed": False, "full_PyTorch_qualification": False,
        "torch_executed": False,
    }
    require(pin_file(package / "apply.py") == current_apply and pin_file(spec_path) == current_spec,
            "composition authority unchanged while archiving")
    summary_file.write_bytes(encode(summary))
    print(json.dumps({"status": summary["status"], "cases": 1208,
                      "trace_files": len(trace_index), "archive": summary["wire_trace_archive"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
