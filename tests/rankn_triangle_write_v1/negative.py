#!/usr/bin/env python3
"""Reject altered saved destination bytes and write counters in complete private copies."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("triangle_write_negative_reader", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
need = replay.s.need


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path)
    mode.add_argument("--capture-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use unoptimized Python -I -S -B")
    original = args.native.resolve(strict=True)
    before = replay.inventory(original)
    script_before = Path(__file__).read_bytes()
    args.output.mkdir(parents=True, exist_ok=False)
    controls = []
    for kind in ("physical", "counter"):
        directory = args.output / kind
        directory.mkdir()
        private = directory / "changed-evidence"
        shutil.copytree(original, private, symlinks=False)
        need(replay.inventory(private) == before, "every private original byte copied completely")
        if kind == "physical":
            name = "cases.jsonl"
            target = private / name
            lines = target.read_bytes().splitlines()
            first = json.loads(lines[0])
            value = first["after"]["destination"]
            need(value is not None and value["numel"] > 0, "first actual destination contains complete physical bytes")
            raw = bytearray.fromhex(value["physical_hex"])
            raw[0] ^= 1
            value["physical_hex"] = raw.hex()
            lines[0] = replay.native.reader.canonical(first).encode()
            target.write_bytes(b"\n".join(lines) + b"\n")
            reason = b"every original raw value, identity, diagnostic and mismatch replays exactly"
            mutation = "first actual destination physical byte xor one"
        else:
            name = "report.json"
            target = private / name
            report = json.loads(target.read_bytes())
            need(report["counts"]["write_prefix_rollbacks"] == 5580, "fixed original complete write-prefix rollback denominator")
            report["counts"]["write_prefix_rollbacks"] = 5579
            target.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
            reason = b"all actual original write counters recomputed"
            mutation = "write_prefix_rollbacks 5580 to 5579; complete population and outcomes unchanged"
        changed = replay.inventory(private)
        need(set(changed) == set(before)
             and {key for key in before if before[key] != changed[key]} == {name},
             "exactly one private claim file changed; every raw response, Owner and producer unchanged")
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"),
                "--native", str(private), "--runtime", str(args.runtime.resolve(strict=True)),
                "--build-report", str(args.build_report.resolve(strict=True)),
                "--output", str(directory / "refused-reader-output")]
        if args.capture_only:
            argv.append("--capture-only")
        else:
            argv.extend(("--reference", str(args.reference.resolve(strict=True))))
        child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=1800, check=False)
        (directory / "reader.stdout.bin").write_bytes(child.stdout)
        (directory / "reader.stderr.bin").write_bytes(child.stderr)
        need(child.returncode == 1 and reason in child.stderr,
             "actual unchanged pure reader rejects the intended changed claim: " + kind)
        need(replay.inventory(private) == changed, "actual pure reader leaves all private evidence unchanged")
        need(replay.inventory(original) == before, "every original native file remains byte-identical")
        controls.append(dict(kind=kind, changed_file=name, mutation=mutation,
            changed_file_before=before[name], changed_file_after=changed[name],
            unchanged_private_files=len(before) - 1, reader_argv=argv,
            reader_exit_code=child.returncode, expected_stderr_fragment=reason.decode(),
            stdout=replay.native.reader.identity(directory / "reader.stdout.bin"),
            stderr=replay.native.reader.identity(directory / "reader.stderr.bin")))
    need(Path(__file__).read_bytes() == script_before, "complete original control producer unchanged")
    report = dict(schema="heptatorch.rankn-triangle-write.integrity-controls.v1",
        status="PASS_CHANGED_WRITE_PHYSICAL_BYTES_AND_COUNT_REJECTED",
        complete_original_files=len(before), original_inventory=before, controls=controls,
        control_source=dict(bytes=len(script_before), sha256=replay.s.sha(script_before)),
        original_evidence_unchanged=True, other_private_files_unchanged=True,
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(replay.native.reader.canonical({key: value for key, value in report.items()
                                         if key != "original_inventory"}))


if __name__ == "__main__":
    main()
