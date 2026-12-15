#!/usr/bin/env python3
"""Run all five full original24 explicit VJP gates on the exact combined2043 ELF."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = HERE.parent / "original24_backward_combined_scope_v1"
GATES = (
    ("combined216", "profile.py", "extension", 22, 2),
    ("inherited212", "profile.py", "inherited212", 12, 12),
    ("inherited213", "profile213.py", "extension", 16, 8),
    ("inherited214", "profile214.py", "extension", 16, 8),
    ("inherited215", "profile215.py", "extension", 14, 10),
)

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source or observation")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete bytes")
    return raw

def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def inventory():
    files = {}
    for base in (HERE, CORE):
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.suffix in (".py", ".json"):
                files[str(path)] = identity(path)
    return files

def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--inherited", type=Path, default=HERE.parent / "typed_view_vjp_common_v1")
    parser.add_argument("--supervisor", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated actual complete five-entry matrix")
    repository, first, second = (p.resolve(strict=True) for p in (args.repository,args.first,args.second))
    reference, inherited = args.reference.resolve(strict=True), args.inherited.resolve(strict=True)
    output = args.output.resolve()
    need(not output.is_relative_to(HERE) and not output.is_relative_to(CORE), "outputs outside frozen producer packages")
    output.mkdir(parents=True, exist_ok=False)
    before = inventory()
    rows = []
    report = dict(schema="heptatorch.combined2043.actual-five-entry-matrix.v1", status="RUNNING",
        planned_entries=[x[0] for x in GATES], planned_full_original24_runs=5, total_case_runs=120,
        selected_build_directory=str(second), reference_directory=str(reference),
        producer_files=before, results=rows, automatic_backward=False, full_pytorch_rewrite_complete=False)
    def execute(label, command):
        streams = output / "processes" / label
        streams.mkdir(parents=True, exist_ok=False)
        dump(streams / "request.json", dict(argv=command,cwd=str(repository)))
        with (streams / "stdout").open("xb") as stdout, (streams / "stderr").open("xb") as stderr:
            completed = subprocess.run(command, cwd=repository, stdout=stdout, stderr=stderr, check=False)
        receipt = dict(returncode=completed.returncode, stdout=identity(streams / "stdout"),
                       stderr=identity(streams / "stderr"), argv=command, cwd=str(repository))
        dump(streams / "receipt.json", receipt)
        need(completed.returncode == 0, (label, "actual complete command failed", completed.returncode))
        return receipt
    base_command = [sys.executable,"-I","-S","-B"]
    pair_command = [*base_command,str(HERE / "build_binding.py"),"--first",str(first),"--second",str(second)]
    try:
        execute("cold-pair-before", [*pair_command,"--output",str(output / "cold-pair-before.json")])
        pair_before = read(output / "cold-pair-before.json")
        pair = json.loads(pair_before)
        need(pair["status"] == "PASS_COMPLETE2043_COLD_PAIR_AND_BOTH_INPUT_ANCESTRIES"
             and pair["pair"]["compared_files"] == 117,
             "both actual builds, every artifact, three child images and all ancestors")
        source_sha, native_sha = (pair["second_binding"][name] for name in ("source_sha256","native_sha256"))
        functions = pair["second_binding"]["functions"]
        for label, profile, mode, supported, refused in GATES:
            destination = output / label
            command = [*base_command,str(CORE / "run.py"),"--profile",str(HERE / profile),
                "--inherited",str(inherited),"--repository",str(repository),
                "--binary",str(second / "heptatorch"),"--build-report",str(second / "build.json"),
                "--reference",str(reference),"--output",str(destination),"--mode",mode]
            if args.supervisor:
                command.extend(["--supervisor",str(args.supervisor.resolve(strict=True))])
            receipt = execute(label, command)
            observed = json.loads(read(destination / "report.json"))
            need(observed["status"] == "PASS_SUPERVISED_FIXED24_SUCCESSOR_SCOPE_AND_RAW_REPLAY"
                 and observed["original_reference_cases"] == 24
                 and observed["scope_supported"] == supported and observed["scope_refused"] == refused
                 and observed["source_sha256"] == source_sha and observed["native_sha256"] == native_sha
                 and observed["functions"] == functions and observed["native_executed"]
                 and observed["complete_native_execution_and_raw_replay"]
                 and observed["full_build_bound_before_and_after"]
                 and observed["complete_fresh_reference_bound_before_and_after"]
                 and observed["original24_inputs_and_labels_unmodified"]
                 and observed["new_gate_cases_complete_byte_inverse"],
                 (label, "full actual complete24 execution and entire physical replay"))
            rows.append(dict(entry=label,mode=mode,original24_cases=24,supported=supported,refused=refused,
                report=identity(destination / "report.json"),process=receipt,
                actual_counts=observed["actual_counts"],complete_denominators=observed["complete_denominators"]))
            print(json.dumps(dict(entry=label,status=observed["status"],supported=supported,refused=refused),sort_keys=True),flush=True)
        execute("cold-pair-after", [*pair_command,"--output",str(output / "cold-pair-after.json")])
        need(read(output / "cold-pair-after.json") == pair_before and inventory() == before,
             "both builds, all child images, all ancestors and every producer unchanged")
        need([x["entry"] for x in rows] == report["planned_entries"]
             and sum(x["original24_cases"] for x in rows) == 120, "all five complete original24 runs")
        report.update(status="PASS_COMPLETE2043_ALL_FIVE_RETAINED_EXPLICIT_ENTRIES",
            source_sha256=source_sha,native_sha256=native_sha,functions=functions,
            before_pair=identity(output / "cold-pair-before.json"),
            after_pair=identity(output / "cold-pair-after.json"),
            native_executed=True,all_five_entries_physically_replayed=True,
            original_reference_denominator=24,original24_inputs_and_labels_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status","source_sha256","native_sha256","functions",
        "total_case_runs","native_executed","automatic_backward","full_pytorch_rewrite_complete")},sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
