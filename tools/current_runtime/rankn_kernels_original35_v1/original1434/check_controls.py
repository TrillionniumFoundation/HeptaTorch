#!/usr/bin/env python3
"""Exercise source-adapter and fresh-output rejection paths; no native calls."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError("original35 adapter control: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--first-build", type=Path, required=True)
    parser.add_argument("--second-build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh evidence output")
    output.mkdir(parents=True)
    rows = []

    def process(name, script, arguments, expected_message=None):
        directory = output / name
        directory.mkdir()
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        (directory / "stdout.bin").write_bytes(result.stdout)
        (directory / "stderr.bin").write_bytes(result.stderr)
        row = dict(name=name, argv=command, exit_code=result.returncode,
                   stdout_bytes=len(result.stdout), stderr_bytes=len(result.stderr),
                   stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                   stderr_sha256=hashlib.sha256(result.stderr).hexdigest())
        if expected_message is None:
            need(result.returncode == 0 and not result.stderr, "clean unchanged adapter control")
            row["status"] = "PASS_UNCHANGED_SOURCE_ADAPTER"
        else:
            need(result.returncode != 0 and expected_message.encode() in result.stderr,
                 "the declared rejection actually executed: " + name)
            row.update(status="PASS_EXPECTED_REJECTION", expected_message=expected_message)
        (directory / "process.json").write_text(json.dumps(row, sort_keys=True, indent=2) + "\n")
        rows.append(row)

    process("unchanged-adapter", HERE / "verify.py", [])
    for name, relative, before, after, message in (
        ("changed-executed-controller", "run.py", b"original_groups=35", b"original_groups=34", "complete fixed source identity"),
        ("changed-original-controller", "original/run.py", b"original_groups=35", b"original_groups=34", "complete fixed source identity"),
        ("changed-inverse-manifest", "adapter-derivations.json", b'"original35_cases": 16365', b'"original35_cases": 16364', "complete fixed source identity"),
    ):
        copied = output / (name + "-source")
        shutil.copytree(HERE, copied)
        path = copied / relative
        raw = path.read_bytes()
        need(raw.count(before) == 1, "one declared damaged source byte region")
        path.write_bytes(raw.replace(before, after, 1))
        process(name, copied / "verify.py", [], message)
    common = ["--metadata", args.metadata, "--first-build", args.first_build, "--second-build", args.second_build]
    refused = output / "same-cold-refused-output"
    process("same-physical-cold-build", HERE / "check_local.py",
            ["--metadata", args.metadata, "--first-build", args.first_build, "--second-build", args.first_build, "--output", refused],
            "distinct physical cold build directories")
    need(not refused.exists(), "rejected duplicate cold subject created no evidence output")
    existing = output / "existing-output"
    existing.mkdir()
    marker = existing / "keep.bin"
    marker.write_bytes(b"previous user evidence\n")
    process("existing-local-output", HERE / "check_local.py", common + ["--output", existing], "fresh local source evidence directory")
    need(list(existing.iterdir()) == [marker] and marker.read_bytes() == b"previous user evidence\n",
         "existing output remained byte exact")
    predecessor = output / "wrong-predecessor"
    profile = predecessor / "candidate/tools/current_runtime/successor_admission/actual-profile.json"
    profile.parent.mkdir(parents=True)
    profile.write_text(json.dumps(dict(source_sha256="0" * 64, functions=1247, units=25)) + "\n")
    refused_stage = output / "refused-stage-output"
    process("wrong-staging-subject", HERE / "stage_predecessor.py", ["--predecessor", predecessor, "--output", refused_stage],
            "the fixed complete predecessor preparation")
    need(not refused_stage.exists(), "wrong predecessor cannot create staging output")
    report = dict(schema="heptatorch.rankn1434-original35.adapter-negative-controls.v1",
        status="PASS_ADAPTER_CONTROLS_ONLY", controls=rows, expected_rejections=6,
        unchanged_adapter_passes=1, native_executed=False, original35_qualified=False,
        numerical_qualification_transferred=False)
    need(len(rows) == 7 and sum(row["status"] == "PASS_EXPECTED_REJECTION" for row in rows) == 6,
         "all declared unchanged and negative controls executed")
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "expected_rejections", "unchanged_adapter_passes")}, sort_keys=True))


if __name__ == "__main__":
    main()
