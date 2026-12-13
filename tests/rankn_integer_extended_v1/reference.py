#!/usr/bin/env python3
"""Collect both unchanged index_select populations under one fully verified private-installation lock."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_index_select"
SOURCE_PINS = {
    "cases.py": "193e0dca589fe47a1018fc649b35ad037dc03b0f690bf3bc8a913112a86e823e",
    "supplement_cases.py": "6395c8bc62dd017383e6c9f28520873a6b95ed9076bb269070562f9e21fbcb25",
    "reference.py": "01f6e11e377f416f09f25e4102f9fd425d233f53d4c88db6c969ef2a6e166c3c",
    "collect_reference.py": "b692bcfa512b6c342a36d78d5aa97f03abd9185495b46575a59c2097c2a81bb0",
}
ENVIRONMENT = ROOT / "tests/rankn_float_copysign_v1/reference_environment.py"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
SPECS = {
    "index_select": ("cases.py", 3948, 2676, 1272),
    "index_select_supplement": ("supplement_cases.py", 346, 334, 12),
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "ordinary single-link input: " + str(path))
    raw = path.read_bytes()
    fields = lambda x: (x.st_dev, x.st_ino, x.st_mode, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    need(fields(first) == fields(path.lstat()) and len(raw) == first.st_size, "stable complete input")
    need(expected is None or sha(raw) == expected, "fixed entire source: " + str(path))
    return raw


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "use Python -I -S -B without optimization")
    prefix = args.prefix.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    manifest_raw = read(manifest)
    captured = {str((ORIGINAL / name).relative_to(ROOT)): digest for name, digest in SOURCE_PINS.items()}
    for relative, digest in captured.items():
        read(ROOT / relative, digest)
    environment_raw = read(ENVIRONMENT, ENVIRONMENT_SHA)
    captured[str(ENVIRONMENT.relative_to(ROOT))] = ENVIRONMENT_SHA
    own_raw = read(Path(__file__))
    spec = importlib.util.spec_from_file_location("integer_extended_index_reference_environment", ENVIRONMENT)
    environment = importlib.util.module_from_spec(spec)
    exec(compile(environment_raw, str(ENVIRONMENT), "exec"), environment.__dict__)
    lock_path = prefix / "strict-oracle.lock"
    before_lock = lock_path.lstat()
    need(stat.S_ISREG(before_lock.st_mode) and before_lock.st_nlink == 1, "existing sole private lock")
    with lock_path.open("r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current_lock = lock_path.lstat()
        need((before_lock.st_dev, before_lock.st_ino) == (current_lock.st_dev, current_lock.st_ino),
             "same private lock inode after admission")
        args.output = args.output.resolve()
        args.output.mkdir(parents=True, exist_ok=False)
        before = environment.verify(prefix, prefix / "pytorch-reference-wheel.whl", manifest)
        write(args.output / "environment-before.json", before)
        receipts, references = {}, {}
        for family, (case_file, count, successes, errors) in SPECS.items():
            producer = args.output / (family + "-producer")
            producer.mkdir()
            copied = {"cases.py": case_file, "reference.py": "reference.py",
                      "collect_reference.py": "collect_reference.py"}
            if case_file == "supplement_cases.py":
                copied["base_cases.py"] = "cases.py"
            for destination, original in copied.items():
                raw = read(ORIGINAL / original, SOURCE_PINS[original])
                with (producer / destination).open("xb") as stream:
                    stream.write(raw)
                need(read(producer / destination) == raw, "entire unchanged original producer copy")
            collector = producer / "collect_reference.py"
            command = [sys.executable, "-I", "-S", "-B", str(collector),
                       "--python", str(prefix / "bin/python3.12"),
                       "--output", str(args.output / family)]
            started = time.time()
            with (args.output / (family + ".stdout")).open("xb") as so, (args.output / (family + ".stderr")).open("xb") as se:
                process = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                         stdout=so, stderr=se, timeout=600)
            stdout, stderr = (read(args.output / (family + "." + suffix)) for suffix in ("stdout", "stderr"))
            receipt = dict(argv=command, exit_code=process.returncode, started_epoch=started, ended_epoch=time.time(),
                           stdout_bytes=len(stdout), stderr_bytes=len(stderr), stdout_sha256=sha(stdout),
                           stderr_sha256=sha(stderr), stdout_EOF=True, stderr_EOF=True,
                           collector_sha256=sha(read(collector)))
            write(args.output / (family + ".process.json"), receipt)
            receipts[family] = receipt
            need(process.returncode == 0 and not stderr, "complete original reference collector: " + family)
            report = json.loads(read(args.output / family / "report.json"))
            need(report["status"] == "PASS_RANKN_INDEX_SELECT_PINNED_TORCH_REFERENCE"
                 and report["cases"] == count and report["successes"] == successes and report["errors"] == errors,
                 "entire unchanged original reference population and expected acceptance domain: " + family)
            need(report["sources"] == {"cases.py": SOURCE_PINS[case_file],
                                      "reference.py": SOURCE_PINS["reference.py"]},
                 "actual executed original producer sources")
            references[family] = {}
            for path in sorted((args.output / family).iterdir()):
                raw = read(path)
                references[family][path.name] = dict(bytes=len(raw), sha256=sha(raw))
            print(json.dumps(dict(stage="fixed-index-select-reference", family=family, cases=count, successes=successes, errors=errors)), flush=True)
        after = environment.verify(prefix, prefix / "pytorch-reference-wheel.whl", manifest)
        need(after == before, "entire fixed installation unchanged across both reference populations")
        write(args.output / "environment-after.json", after)
        for relative, digest in captured.items():
            read(ROOT / relative, digest)
        need(read(manifest) == manifest_raw and read(Path(__file__)) == own_raw, "collector and copied installation identity stable")
        result = dict(schema="heptatorch.rankn-integer-extended.index-select-reference.v1",
            status="PASS_BOTH_ORIGINAL_INDEX_SELECT_REFERENCES_AND_FULL_PRIVATE_INSTALLATION",
            references=references, source_files=captured, reference_collector_sha256=sha(own_raw),
            reference_environment_sha256=ENVIRONMENT_SHA, environment_before=before,
            environment_after_identical=True, copied_manifest_sha256=sha(manifest_raw),
            exclusive_private_lock_held_across_verification_and_collection=True,
            lock=dict(path=str(lock_path), device=current_lock.st_dev, inode=current_lock.st_ino),
            actual_collector_receipts=receipts, torch_executed=True, native_executed=False,
            original_producers_and_numerical_populations_unchanged=True, full_pytorch_rewrite_complete=False)
        write(args.output / "reference-environment-binding.json", result)
        print(json.dumps(dict(status=result["status"], families=list(SPECS), cases=4294, successful_results=3010, expected_refusals=1284)), flush=True)


if __name__ == "__main__":
    main()
