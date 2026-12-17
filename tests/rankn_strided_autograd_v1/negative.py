#!/usr/bin/env python3
"""Reject isolated changed case bytes and counters without changing any original evidence."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("strided60015_original_pure_reader", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
native, s = replay.native, replay.s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256"):
        parser.add_argument("--" + name, required=True)
    options = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "negative reader uses Python -I -S -B with assertions enabled")
    root = options.native.resolve(strict=True)
    reader_sources = {str(path.resolve()): native.reader.identity(path) for path in
        (Path(__file__), HERE / "replay.py", replay.ORIGINAL, HERE.parent / "rankn_views/owner_cas.py")}
    original = replay.inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    s.need(report["status"] == "PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088", "successful original native run")
    build = native.bind(options.runtime.resolve(strict=True), options.build_report.resolve(strict=True),
                        options.source_sha256, options.native_sha256)
    s.need(build == report["build"] == report["post_execution_build"], "complete actual original image and both builds")
    recipes = native.cases.cases()
    reference = native.reader.read(options.reference, recipes)[1]
    s.need(reference == report["reference"], "complete original actual Torch reference")
    options.output.mkdir(parents=True, exist_ok=False)
    results = []
    for label in ("changed-case-observation", "changed-report-count"):
        directory = options.output / label
        directory.mkdir()
        copied = directory / "private-native-copy"
        copied.mkdir()
        for relative, expected in original.items():
            source = root / relative; destination = copied / relative
            raw = source.read_bytes()
            s.need(dict(bytes=len(raw), sha256=s.sha(raw)) == expected, "every original byte unchanged during private copying")
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(raw)
            s.need(native.reader.identity(destination) == expected, "complete independent private copy before intentional change")
        changed_report = json.loads((copied / "report.json").read_bytes())
        if label == "changed-case-observation":
            path = copied / "cases.jsonl.gz"
            with gzip.open(path, "rb") as stream:
                first = json.loads(stream.readline())
                remainder = stream.read()
            target = first["backward"][0]["after"]["leaf_gradient"]
            old = target["physical_hex"]
            s.need(len(old) >= 2, "original first gradient has literal raw data")
            target["physical_hex"] = ("01" if old[:2] != "01" else "00") + old[2:]
            path.write_bytes(gzip.compress(native.cases.canonical(first) + b"\n" + remainder, compresslevel=3, mtime=0))
            # Rebind only the container identity so rejection reaches the
            # unchanged raw-Owner numerical predicate, not an earlier file hash.
            changed_report["complete_cases"] = native.reader.identity(path)
            expected_changes = {"cases.jsonl.gz", "report.json"}
            expected_reason = "every original full Owner graph, numerical and identity observation replays exactly"
        else:
            s.need(changed_report["counts"]["backward_success"] == 8352, "original fixed backward counter")
            changed_report["counts"]["backward_success"] = 8351
            expected_changes = {"report.json"}
            expected_reason = "complete fixed population and report counters before any raw replay"
        (copied / "report.json").write_text(json.dumps(changed_report, sort_keys=True, indent=2) + "\n")
        modified = replay.inventory(copied)
        s.need(set(modified) == set(original), "entire independent file census unchanged by control")
        changes = {name for name in original if original[name] != modified[name]}
        s.need(changes == expected_changes, "only the predeclared isolated evidence bytes changed")
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"), "--native", str(copied),
            "--runtime", str(options.runtime.resolve(strict=True)), "--build-report", str(options.build_report.resolve(strict=True)),
            "--reference", str(options.reference.resolve(strict=True)), "--source-sha256", options.source_sha256,
            "--native-sha256", options.native_sha256, "--output", str(directory / "rejected-reader-output")]
        process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 timeout=1800, check=False)
        (directory / "stdout.bin").write_bytes(process.stdout)
        (directory / "stderr.bin").write_bytes(process.stderr)
        s.need(process.returncode == 1 and expected_reason in process.stderr.decode()
               and not (directory / "rejected-reader-output/report.json").exists(),
               ("unchanged pure reader rejected at the declared actual predicate", label, process.returncode, process.stderr.decode()))
        s.need(replay.inventory(copied) == modified and replay.inventory(root) == original,
               "complete original evidence and the isolated control tree unchanged by pure reading")
        results.append(dict(control=label, status="PASS_CHANGED_EVIDENCE_REJECTED", changed_files=sorted(changes),
            unchanged_files=len(original)-len(changes), private_inventory=modified, argv=argv,
            exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True, expected_reason=expected_reason,
            stdout=native.reader.identity(directory / "stdout.bin"), stderr=native.reader.identity(directory / "stderr.bin")))
    s.need(native.bind(options.runtime.resolve(strict=True), options.build_report.resolve(strict=True),
                       options.source_sha256, options.native_sha256) == build,
           "all complete native build inputs and products unchanged after controls")
    s.need(native.reader.read(options.reference, recipes)[1] == reference and replay.inventory(root) == original,
           "all complete actual reference and native originals remain unchanged")
    s.need(all(native.reader.identity(path) == expected for path, expected in reader_sources.items()),
           "complete unchanged negative and pure reader source inputs")
    result = dict(schema="heptatorch.rankn-strided-autograd.negative.v1",
        status="PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED", controls=results,
        build=build, reference=reference, original_inventory=original, original_native_report=native.reader.identity(root / "report.json"),
        original_evidence_unchanged=True, comparator_source_changed=False, reader_sources=reader_sources, native_executed=False,
        torch_executed=False, full_pytorch_rewrite_complete=False)
    (options.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], controls=len(results), original_files=len(original))))


if __name__ == "__main__":
    main()
