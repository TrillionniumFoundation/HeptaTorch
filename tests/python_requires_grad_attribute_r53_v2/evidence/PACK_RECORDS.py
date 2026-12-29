#!/usr/bin/env python3
"""Recheck and archive all frozen requires_grad v2 executions, including failures."""
import argparse
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    runner_path = Path(__file__).resolve().parents[1] / "run.py"
    runner_raw = runner_path.read_bytes()
    assert pin(runner_raw)["sha256"] == "838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813"
    spec = importlib.util.spec_from_file_location("requires_grad_frozen", runner_path)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    check_trace, checker_pin = runner.trace_checker()
    expected = {
        "requires-grad-v2-tests": {"canonical-client14-before":69,"canonical-client14-setter":147,
                                   "client14-before":69,"client14-setter":147},
        "requires-grad-v2-native-v1": {"canonical-client14":152,"client14":152},
        "requires-grad-v2-native-v2": {"canonical-client14":160,"client14":160}}
    args.output.mkdir(parents=True, exist_ok=False)
    bundles, runs = {}, []
    for stage, labels in expected.items():
        root = args.work / stage
        for label, passed in labels.items():
            directory = root / label
            report = json.loads((directory / "report.json").read_bytes())
            assert report["passed"] == passed and report["total"] == 160
            assert report["status"] == ("PASS" if passed == 160 else "FAIL")
            assert report["runner"] == pin(runner_raw) and report["trace_checker"] == checker_pin
            assert report["all_inputs_unchanged"]
            assert [row["case"] for row in report["cases"]] == runner.plan()
            assert json.loads((directory / "plan.json").read_bytes()) == runner.plan()
            frames = 0
            for row in report["cases"]:
                count = check_trace(directory / row["case"]["name"], report["native"])
                assert count == row["frames"]
                frames += count
            assert frames == report["frames"]
            runs.append({"stage":stage,"label":label,"status":report["status"],
                         "passed":passed,"total":160,"frames":frames,
                         "native":report["native"],"report":pin((directory / "report.json").read_bytes()),
                         "all_processes_complete":True,"all_inputs_unchanged":True})
        members = {}
        for path in sorted(root.rglob("*")):
            if path.is_dir():
                continue
            assert path.is_file() and not path.is_symlink()
            members[stage + "/" + path.relative_to(root).as_posix()] = path.read_bytes()
        archive_path = args.output / (stage + ".tar.xz")
        identities = {name:pin(raw) for name,raw in members.items()}
        with tarfile.open(archive_path, "x:xz", preset=6) as archive:
            for name, raw in sorted(members.items()):
                entry = tarfile.TarInfo(name)
                entry.size, entry.mode, entry.mtime = len(raw), 0o644, 0
                archive.addfile(entry, io.BytesIO(raw))
        recovered = {}
        with tarfile.open(archive_path, "r:xz") as archive:
            for entry in archive:
                assert entry.isfile() and entry.name not in recovered
                recovered[entry.name] = pin(archive.extractfile(entry).read())
        assert recovered == identities
        for name, raw in members.items():
            assert (args.work / name).read_bytes() == raw
        bundles[archive_path.name] = {"archive":pin(archive_path.read_bytes()),"members":identities}
    index = args.output / "ARCHIVE_INDEX.json"
    index.write_text(json.dumps(bundles,sort_keys=True,indent=2)+"\n")
    compressed_index = args.output / "ARCHIVE_INDEX.json.gz"
    compressed_index.write_bytes(gzip.compress(index.read_bytes(), compresslevel=9, mtime=0))
    assert gzip.decompress(compressed_index.read_bytes()) == index.read_bytes()
    result = {"schema":"heptatorch.requires-grad-attribute.full-records.r53.v2",
              "status":"PASS_COMPLETE_READBACK", "runs":runs,"runner":pin(runner_raw),
              "trace_checker":checker_pin,"archive_index":pin(index.read_bytes()),
              "archive_index_gzip":pin(compressed_index.read_bytes()),
              "archive_count":len(bundles),"raw_files":sum(len(b["members"]) for b in bundles.values()),
              "case_processes":1280,"frame_pairs":sum(r["frames"] for r in runs),
              "original_failing_case_results_preserved":True,
              "version_note":"Fresh frozen v2 records after executor replacement; earlier unavailable v1 bytes were not reconstructed.",
              "whole_pytorch_rewrite_complete":False}
    (args.output / "REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k != "runs"},sort_keys=True))


if __name__ == "__main__":
    main()
