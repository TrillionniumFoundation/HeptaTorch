#!/usr/bin/env python3
"""Small offline PAX fixture and corruption controls for the evidence splitter."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PACKAGER = HERE / "package_evidence_v1.py"
SPLITTER = HERE / "split_evidence_v1.py"


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    files = output / "original-inputs"
    files.mkdir()
    payload = files / "name:with-colon.bin"
    payload.write_bytes(random.Random(49017).randbytes(6000))
    payload.chmod(0o750)
    (files / "empty-directory").mkdir(mode=0o700)
    (files / "empty-file").write_bytes(b"")
    (files / "link").symlink_to("name:with-colon.bin")
    processes = []

    def run(name, argv, expected_code=0):
        directory = output / "processes" / name
        directory.mkdir(parents=True)
        environment = dict(os.environ)
        environment.pop("GITHUB_OUTPUT", None)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", *map(str, argv)],
                                stdin=subprocess.DEVNULL, capture_output=True, env=environment, timeout=30)
        (directory / "stdout.bin").write_bytes(result.stdout)
        (directory / "stderr.bin").write_bytes(result.stderr)
        record = dict(name=name, argv=[str(x) for x in argv], exit_code=result.returncode,
                      stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"))
        dump(directory / "process.json", record)
        processes.append(record)
        assert result.returncode == expected_code, (name, result.returncode, result.stderr.decode())
        if expected_code == 0:
            assert result.stderr == b"", (name, result.stderr)
        return result

    archive = output / "original.tar.gz"
    run("original-packager", [PACKAGER, "--root", files, "--output", archive])
    source_paths = dict(archive=archive, manifest=Path(str(archive) + ".manifest.jsonl.gz"),
                        verification=Path(str(archive) + ".verification.json"))
    original = {key: identity(path) for key, path in source_paths.items()}
    positive = output / "positive"
    run("positive-split", [SPLITTER, "--archive", archive, "--output", positive, "--part-bytes", 1024])
    report = json.loads((positive / "report.json").read_bytes())
    assert report["status"] == "PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY"
    assert 1 < report["part_count"] <= 8
    joined = bytearray()
    manifest = (positive / "split-manifest.json").read_bytes()
    for row in report["parts"]:
        directory = positive / row["directory"]
        assert {p.name for p in directory.iterdir()} == {
            row["filename"], "original.manifest.jsonl.gz", "original.verification.json", "split-manifest.json"}
        assert (directory / "split-manifest.json").read_bytes() == manifest
        assert identity(directory / "original.manifest.jsonl.gz") == original["manifest"]
        assert identity(directory / "original.verification.json") == original["verification"]
        assert identity(directory / row["filename"]) == {key: row[key] for key in ("bytes", "sha256")}
        assert row["offset"] == len(joined)
        joined.extend((directory / row["filename"]).read_bytes())
    assert bytes(joined) == archive.read_bytes()
    refusals = {}
    original_spec = importlib.util.spec_from_file_location("original_pax_fixture_inventory", PACKAGER)
    original_module = importlib.util.module_from_spec(original_spec)
    original_spec.loader.exec_module(original_module)
    tree_before = original_module.inventory(files, [])
    invalid_output = files / "rejected-output"
    rejected = run("output-inside-original-tree", [SPLITTER, "--archive", archive,
                   "--output", invalid_output, "--part-bytes", 1024], 1)
    assert b"split output must remain outside the original evidence input tree" in rejected.stderr
    assert not invalid_output.exists() and original_module.inventory(files, []) == tree_before
    refusals["output-inside-original-tree"] = dict(original_raw_tree_bytes_modes_links_unchanged=True,
                                                  invalid_output_created=False)

    def corrupt_source(role):
        directory = output / ("corrupt-" + role)
        directory.mkdir()
        copies = {key: directory / path.name for key, path in source_paths.items()}
        for key, path in source_paths.items():
            shutil.copy2(path, copies[key])
        if role == "verification":
            value = json.loads(copies[role].read_bytes())
            value["status"] = "FAIL_EVIDENCE_TAR_PACKAGING"
            dump(copies[role], value)
            message = "original complete packager PASS is required"
        else:
            raw = copies[role].read_bytes()
            copies[role].write_bytes(raw[:10] + bytes([raw[10] ^ 1]) + raw[11:])
            message = "original " + role + " identity differs from the complete packaging verification"
        before = {key: identity(path) for key, path in copies.items()}
        destination = directory / "split"
        result = run("corrupt-" + role, [SPLITTER, "--archive", copies["archive"], "--output", destination,
                     "--part-bytes", 1024], 1)
        failed = json.loads((destination / "report.json").read_bytes())
        assert failed["status"] == "FAIL_COMPLETE_EVIDENCE_SPLIT"
        assert failed["original_inputs_deleted"] is False and failed["original_inputs_unchanged_after_failure"] is True
        assert message.encode() in result.stderr
        assert before == {key: identity(path) for key, path in copies.items()}
        refusals[role] = dict(expected_reason=message, originals_retained_unchanged=True,
                              failure_report=identity(destination / "report.json"))

    for role in ("archive", "manifest", "verification"):
        corrupt_source(role)
    too_many = output / "too-many-parts"
    result = run("too-many-parts", [SPLITTER, "--archive", archive, "--output", too_many, "--part-bytes", 256], 1)
    assert b"the complete archive must fit at most eight raw parts" in result.stderr
    failed = json.loads((too_many / "report.json").read_bytes())
    assert failed["original_inputs_unchanged_after_failure"] is True
    refusals["more-than-eight-parts"] = dict(failure_report=identity(too_many / "report.json"), originals_retained_unchanged=True)
    damaged = output / "damaged-output"
    shutil.copytree(positive, damaged)
    first = report["parts"][0]
    path = damaged / first["directory"] / first["filename"]
    raw = path.read_bytes()
    path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    spec = importlib.util.spec_from_file_location("independent_split_output_control", SPLITTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        module.verify_parts(damaged, report["parts"], original["archive"], 1024)
    except ValueError as error:
        assert str(error) == "complete raw part identity mismatch: 1"
        refusals["changed-output-part"] = dict(expected_reason=str(error), positive_outputs_modified=False)
    else:
        raise AssertionError("changed raw output part was accepted")
    assert original == {key: identity(path) for key, path in source_paths.items()}
    assert module.verify_parts(positive, report["parts"], original["archive"], 1024) == report["complete_reassembly"]
    result = dict(schema="heptatorch.evidence-split.offline-fixture.v1",
        status="PASS_SMALL_ORIGINAL_PAX_AND_SIX_CORRUPTION_LIMIT_CONTROLS",
        source_files=original, part_count=report["part_count"], part_bytes_limit=1024,
        four_exact_members_per_part=True, all_part_manifests_identical=True,
        concatenated_bytes_equal_original_archive=True, original_packager_executed=True,
        original_inputs_unchanged=True, colon_name_empty_entries_and_symlink_preserved_in_PAX=True,
        corruption_controls=refusals, positive_report=identity(positive / "report.json"),
        process_records=processes, source_code={str(p): identity(p) for p in (PACKAGER, SPLITTER, Path(__file__))},
        native_or_Torch_executed=False, numerical_qualification_added=False)
    dump(output / "report.json", result)
    print(json.dumps(dict(status=result["status"], part_count=result["part_count"],
                         source_archive=original["archive"], controls=list(refusals)), sort_keys=True))


if __name__ == "__main__":
    main()
