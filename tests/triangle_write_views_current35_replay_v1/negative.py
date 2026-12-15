#!/usr/bin/env python3
"""Challenge the complete current35 journal reader on two whole private copies."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent


def load_reader():
    spec = importlib.util.spec_from_file_location("current35_reader_control_support", HERE / "read.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "records", "replay-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    reader = load_reader()
    need = reader.need
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated controls with all original assertions")
    repository, records = a.repository.resolve(strict=True), a.records.resolve(strict=True)
    out = a.output.absolute()
    need(not out.is_relative_to(records) and not out.is_relative_to(repository), "new controls outside originals")
    out.mkdir(parents=True, exist_ok=False)
    inputs = reader.Inputs()
    result = dict(schema="heptatorch.exact2350.current35.journal-integrity-controls.v1", status="RUNNING",
        native_executed=False, Torch_executed=False, original_records_modified=False, failures=[], controls=[])
    original = None
    try:
        inputs.bind(__file__)
        read_raw = inputs.bind(HERE / "read.py")
        inputs.bind(HERE / "original-inputs.json")
        good = json.loads(inputs.bind(a.replay_report))
        need(good["status"] == "PASS_COMPLETE_EXACT2350_CURRENT35_RECORDED_OWNER_AND_WIRE_REPLAY" and
             good["cases"] == 35 and good["counts"]["frames"] == 6344 and good["counts"]["endpoint_checks"] == 12688 and
             not good["failures"] and good["native_executed"] is False and good["Torch_executed"] is False,
             "complete successful positive reader before negative controls")
        need(good["inputs"][str((HERE / "read.py").resolve())]["sha256"] == reader.sha(read_raw), "same entire actually successful reader")
        original = reader.census(records, inputs)
        need(original == good["original_census"], "whole original files equal positive replay inputs")
        (out / "executed-read.py").write_bytes(read_raw)
        native = json.loads(inputs.bind(records / "original-suite/original-report.json"))
        case = native["rows"][0]["case"]
        key = reader.sha(case.encode())[:16]
        event_relative = "original-suite/observer/owners/" + key + "/events.json"
        snapshot_relative = "original-suite/observer/owners/" + key + "/snapshots.jsonl.gz"
        canonical = lambda x: json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
        for name in ("changed-live-node-reference", "removed-final-frame"):
            folder = out / name
            folder.mkdir()
            private = folder / "private-records"
            shutil.copytree(records, private, copy_function=shutil.copy2)
            fresh = reader.Inputs()
            need(reader.census(private, fresh) == original, "every complete original copied byte and mode before corruption")
            event_path = private / event_relative
            events = json.loads(event_path.read_bytes())
            if name == "changed-live-node-reference":
                with gzip.open(private / snapshot_relative, "rb") as stream:
                    snapshots = [json.loads(line) for line in stream]
                altered = False
                for saved in snapshots:
                    live = [(int(k), n) for k, n in saved["snapshot"]["nodes"].items() if n[304 // 8]]
                    if not live:
                        continue
                    index, node = min(live)
                    old_digest = saved["sha256"]
                    before = node[208 // 8]
                    node[208 // 8] += 1
                    saved["sha256"] = reader.sha(canonical(saved["snapshot"]))
                    new_digest = saved["sha256"]
                    for event in events:
                        for side in ("before", "after"):
                            if event[side] == old_digest:
                                event[side] = new_digest
                    altered = dict(node=index, offset=208, before=before, after=node[208 // 8],
                        original_snapshot_sha256=old_digest, changed_snapshot_sha256=new_digest,
                        complete_snapshot_canonical_digest_rebound=True, all_journal_endpoint_links_rebound=True,
                        full_84_word_structure_preserved=True, all_wire_and_original_report_bytes_unchanged=True)
                    break
                need(bool(altered), "actual first live node available for semantic negative control")
                with (private / snapshot_relative).open("wb") as raw:
                    with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, compresslevel=1) as stream:
                        for saved in snapshots:
                            stream.write(canonical(saved) + b"\n")
                expected_files = {event_relative, snapshot_relative}
                expected_error = "node-reference-count"
            else:
                need(events[-1]["commands"] == [[54, 0, 0, 0, 0, 0, 0, 0]], "actual original last stats frame")
                removed = events.pop()
                altered = dict(original_frames=len(events) + 1, changed_frames=len(events), removed_event=removed,
                    original_wire_census_and_all_snapshots_preserved=True)
                expected_files = {event_relative}
                expected_error = "complete case request/response/event/report population"
            event_path.write_text(json.dumps(events, indent=2) + "\n")
            changed_inputs = reader.Inputs()
            modified = reader.census(private, changed_inputs)
            differences = {relative for relative in original if original[relative] != modified[relative]}
            need(set(original) == set(modified) and differences == expected_files, "only the explicitly declared full private files changed")
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / "read.py"), "--repository", str(repository),
                    "--records", str(private), "--output", str(folder / "reader-output")]
            start = time.monotonic()
            with (folder / "stdout.bin").open("xb") as stdout, (folder / "stderr.bin").open("xb") as stderr:
                child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, timeout=1800)
            report = json.loads(inputs.bind(folder / "reader-output/report.json"))
            need(child.returncode == 1 and not (folder / "stderr.bin").read_bytes() and
                 report["status"] == "FAIL_EXACT2350_CURRENT35_RECORDED_JOURNAL_REPLAY" and len(report["failures"]) == 1 and
                 expected_error in report["failures"][0]["message"] and
                 report["all_complete_inputs_unchanged"] is True and report["all_original_records_unchanged"] is True and
                 report["native_executed"] is False and report["Torch_executed"] is False and report["process_launch_attempts"] == [],
                 "the actual full reader rejects precisely the intended private corruption")
            need(reader.census(private, reader.Inputs()) == modified, "every whole private byte remains unchanged during reader rejection")
            need(reader.census(records, inputs) == original, "all original files remain unchanged after private reader")
            receipt = dict(control=name, case=case, argv=argv, exit_code=child.returncode, elapsed_seconds=time.monotonic() - start,
                expected_error=expected_error, actual_error=report["failures"][0], alteration=altered,
                private_original_census=original, private_altered_census=modified,
                changed_files=sorted(differences), unchanged_private_files=len(original) - len(differences),
                original_untouched=True, private_unchanged_during_rejection=True,
                stdout=dict(bytes=(folder / "stdout.bin").stat().st_size, sha256=reader.sha(inputs.bind(folder / "stdout.bin"))),
                stderr=dict(bytes=(folder / "stderr.bin").stat().st_size, sha256=reader.sha(inputs.bind(folder / "stderr.bin"))),
                reader_report=dict(bytes=(folder / "reader-output/report.json").stat().st_size, sha256=reader.sha((folder / "reader-output/report.json").read_bytes())))
            reader.dump(folder / "process.json", receipt)
            result["controls"].append(receipt)
            print(json.dumps(dict(control=name, status="PASS_EXACT_PRIVATE_CORRUPTION_REJECTED", changed_files=len(differences))), flush=True)
        result.update(status="PASS_CHANGED_CURRENT35_RECORDED_OWNER_AND_FRAME_CENSUS_REJECTED",
            positive_reader=inputs.records[str(a.replay_report.absolute())], original_files=len(original),
            original_bytes=sum(p["bytes"] for p in original.values()), whole_private_copies=2,
            complete_original_census=original, source_sha256=reader.SOURCE, native_sha256=reader.IMAGE,
            original_Owner_predicates_modified=False, whole_unrecorded_heap_bytes_reconstructed=False)
    except BaseException as error:
        result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            inputs.recheck()
            if original is not None:
                need(reader.census(records, inputs) == original, "complete original remains unchanged at final control boundary")
            result["all_complete_inputs_unchanged"] = True
        except BaseException as error:
            result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if result["failures"]:
            result["status"] = "FAIL_CURRENT35_JOURNAL_INTEGRITY_CONTROLS"
        result["inputs"] = inputs.records
        reader.dump(out / "report.json", result)
    print(json.dumps({k: result[k] for k in ("status", "original_files", "original_bytes", "failures") if k in result}), flush=True)
    return 0 if result["status"].startswith("PASS_") and not result["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
