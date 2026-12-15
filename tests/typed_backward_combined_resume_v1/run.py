#!/usr/bin/env python3
"""Resume only the missing original24 entries after the retained ENOSPC failure.

The frozen 2043 source, complete117 reader, gates and physical replay are used
unchanged. One completed216 record is replayed; four incomplete/unstarted full24
entries run anew. Both complete cold images and every ancestor are rechecked
before and after. No earlier failed outer process is relabelled.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import types

MATRIX_SHA = "247d2c91505626467a389df93995e0ac97211b9e9796e7643234ea1066fc26bb"
CORE_SHA = "cd59c921342db705969b7062bd53c8d865b70715cb31b477faca4091e8e06d6e"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FREEZE_SHA = "b298931ca2ed29890307ac2e4dd9d487001037a5be2a054f5d3a09177dc2b194"
SOURCE_SHA = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE_SHA = "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
FAILED_JOB = "1a275c20132-10ced-1a90d"
GATES = (
    ("combined216", "profile.py", "extension", 22, 2, 383),
    ("inherited212", "profile.py", "inherited212", 12, 12, 363),
    ("inherited213", "profile213.py", "extension", 16, 8, 371),
    ("inherited214", "profile214.py", "extension", 16, 8, 371),
    ("inherited215", "profile215.py", "extension", 14, 10, 367),
)

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         ("ordinary complete single-link file", str(path)))
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode,
                         s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size,
         ("whole stable physical file", str(path)))
    return raw

def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical_tree(root):
    root = Path(root)
    files = {}
    for path in sorted(root.rglob("*")):
        s = path.lstat()
        need(not stat.S_ISLNK(s.st_mode), ("no linked raw path", str(path)))
        if stat.S_ISDIR(s.st_mode):
            continue
        value = identity(path)
        files[str(path.relative_to(root))] = dict(
            **value, physical_metadata=[s.st_dev, s.st_ino, s.st_size,
            s.st_mode, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink])
    return files

def dump(path, value):
    path = Path(path)
    need(not path.exists(), ("new report only", str(path)))
    partial = path.with_name(path.name + ".pending")
    with partial.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    need(not path.exists(), ("report destination still absent", str(path)))
    partial.rename(path)

def load(path, expected, name):
    need(identity(path)["sha256"] == expected, ("whole fixed observer", str(path)))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(read(path), str(path), "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module

def completed_runner(path, expected_argv):
    result = json.loads(read(path))
    need(result["argv"] == expected_argv, ("exact retained supervised argv", str(path)))
    need(result["started"] and result["exit_code"] == 0
         and result["stdout_EOF"] and result["stderr_EOF"]
         and not result.get("timed_out") and not result.get("execution_error")
         and not result["forced_cleanup"] and not result["cleanup_errors"]
         and not result["running_descendants_after_cleanup"],
         ("whole successful supervised execution", str(path)))
    for channel in ("stdout", "stderr"):
        need(identity(path.parent / ("runner." + channel)) == dict(
            bytes=result[channel + "_bytes"], sha256=result[channel + "_sha256"]),
            ("all exact observed stream bytes", str(path), channel))
    return result

def check_scope(root, gate):
    label, profile, mode, supported, refused, files = gate
    top = json.loads(read(root / "report.json"))
    native = json.loads(read(root / "native/report.json"))
    replay = json.loads(read(root / "replay.json"))
    need(top["status"] == "PASS_SUPERVISED_FIXED24_SUCCESSOR_SCOPE_AND_RAW_REPLAY"
         and native["status"] == "PASS_FIXED24_SUCCESSOR_SCOPE_NATIVE"
         and replay["status"] == "PASS_COMPLETE_FIXED24_SUCCESSOR_SCOPE_RAW_REPLAY",
         (label, "all three original complete success reports"))
    for result in (top, native, replay):
        need(result["source_sha256"] == SOURCE_SHA
             and result["native_sha256"] == NATIVE_SHA and result["functions"] == 2043,
             (label, "actual exact2043 image"))
    need(top["original_reference_cases"] == replay["original_reference_cases"] == 24
         and top["scope_supported"] == replay["scope_supported"] == supported
         and top["scope_refused"] == replay["scope_refused"] == refused
         and replay["files_consumed"] == files,
         (label, "complete original denominator and physical raw census"))
    need(top["native_executed"] and top["complete_native_execution_and_raw_replay"]
         and top["full_build_bound_before_and_after"]
         and top["complete_fresh_reference_bound_before_and_after"]
         and top["original24_inputs_and_labels_unmodified"]
         and top["new_gate_cases_complete_byte_inverse"],
         (label, "all frozen matrix completion predicates"))
    need(top["native_report"] == replay["native_record"] == identity(root / "native/report.json")
         and top["replay_report"] == identity(root / "replay.json")
         and top["actual_counts"] == native["actual_counts"] == replay["actual_counts"]
         and top["complete_denominators"] == native["complete_denominators"] == replay["complete_denominators"]
         and top["scope"] == native["scope"] == replay["scope"],
         (label, "every exact report and whole count set agree"))
    return top, native, replay

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "first", "second", "reference", "inherited",
                 "supervisor", "previous", "failure-authority", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete recovery coordinator")
    repository, first, second, reference, inherited, supervisor, previous, authority = (
        x.resolve(strict=True) for x in (a.repository, a.first, a.second, a.reference,
        a.inherited, a.supervisor, a.previous, a.failure_authority))
    here = repository / "tests/typed_backward_combined_v1"
    core_dir = repository / "tests/original24_backward_combined_scope_v1"
    output = a.output.resolve()
    need(not output.exists() and not output.is_relative_to(previous)
         and not previous.is_relative_to(output), "new disjoint output directory")
    available = os.statvfs(output.parent)
    need(available.f_bavail * available.f_frsize >= 2 * 1024 ** 3,
         "two GiB available for the bounded recovery output")
    matrix = load(here / "run_matrix.py", MATRIX_SHA, "fixed_complete2043_matrix")
    need(tuple(x[:5] for x in GATES) == matrix.GATES, "all five original scopes in original order")
    core = load(core_dir / "core.py", CORE_SHA, "fixed_complete2043_core")
    need(identity(supervisor)["sha256"] == SUPERVISOR_SHA, "whole frozen process supervisor")
    freeze_path = previous.parent / "source-freeze.json"
    need(identity(freeze_path)["sha256"] == FREEZE_SHA, "original whole20 source-freeze receipt")
    freeze = json.loads(read(freeze_path))
    need(len(freeze["files"]) == 20, "all twenty frozen test files")
    recovery_observer = identity(Path(__file__).resolve(strict=True))
    producer = {name: identity(repository / name) for name in freeze["files"]}
    need(producer == freeze["files"], "all originally frozen tests unchanged")
    old_authority = json.loads(read(authority))
    need(old_authority["job_id"] == FAILED_JOB and old_authority["state"] == "failed"
         and old_authority["exit_code"] == 1 and old_authority["output_complete"]
         and old_authority["output_durable"] and old_authority["terminal_publication_confirmed"],
         "retained actual failure remains a failure")
    need(read(previous / "report.json") == b""
         and read(previous / "processes/inherited212/receipt.json") == b""
         and read(previous / "inherited212/native/report.json") == b""
         and all(not (previous / name).exists() for name in
                 ("inherited213", "inherited214", "inherited215")),
         "exact observed incomplete212 and unstarted213214215")
    previous_files = physical_tree(previous)
    output.mkdir(parents=True, exist_ok=False)
    (output / "failure-authority.json").write_bytes(read(authority))
    dump(output / "previous-physical-files.json", previous_files)
    resources = dict(cpu_count=os.cpu_count(), affinity=len(os.sched_getaffinity(0)),
        load_average=list(os.getloadavg()),
        data_available_bytes=available.f_bavail * available.f_frsize,
        output_budget_bytes=1024 ** 3)
    report = dict(schema="heptatorch.combined2043.recovered-five-entry-matrix.v1",
        status="RUNNING", source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA, functions=2043,
        previous_outer_job=FAILED_JOB, previous_outer_state="failed",
        previous_outer_failure_unchanged=True, retained_scope_replayed=["combined216"],
        fresh_full24_scopes=[x[0] for x in GATES[1:]], total_original_case_runs=120,
        automatic_backward=False, full_pytorch_rewrite_complete=False,
        frozen_producers=producer, recovery_observer=recovery_observer, resources=resources, results=[])
    base = [sys.executable, "-I", "-S", "-B"]
    pair_command = [*base, str(here / "build_binding.py"), "--first", str(first), "--second", str(second)]

    def execute(label, command, timeout):
        destination = output / "processes" / label
        destination.mkdir(parents=True, exist_ok=False)
        request = destination / "request.json"
        dump(request, dict(argv=command, cwd=str(repository), timeout_seconds=timeout,
                           supervisor=str(supervisor)))
        helper_argv = [*base, str(Path(__file__).resolve(strict=True)),
                       "--supervised-command", str(request)]
        with (destination / "driver.stdout").open("xb") as stdout, (destination / "driver.stderr").open("xb") as stderr:
            result = subprocess.run(helper_argv, cwd=repository, stdout=stdout, stderr=stderr, check=False)
            stdout.flush(); os.fsync(stdout.fileno())
            stderr.flush(); os.fsync(stderr.fileno())
        driver = dict(argv=helper_argv, cwd=str(repository), returncode=result.returncode,
                      stdout=identity(destination / "driver.stdout"),
                      stderr=identity(destination / "driver.stderr"))
        dump(destination / "driver.json", driver)
        need(result.returncode == 0, (label, "isolated supervisor helper failed", result.returncode))
        completed_runner(destination / "runner.json", command)
        return dict(receipt=identity(destination / "runner.json"),
                    isolated_driver=identity(destination / "driver.json"), argv=command)

    def scope_command(gate, target):
        label, profile, mode, *_ = gate
        return [*base, str(core_dir / "run.py"), "--profile", str(here / profile),
            "--inherited", str(inherited), "--repository", str(repository),
            "--binary", str(second / "heptatorch"), "--build-report", str(second / "build.json"),
            "--reference", str(reference), "--output", str(target), "--mode", mode,
            "--supervisor", str(supervisor)]

    def verify_scope_producers(root, gate):
        context = core.Context(here / gate[1], inherited, gate[2])
        expected = context.inventory()
        top, native, replay = check_scope(root, gate)
        need(top["producer_files"] == native["producers"] == expected
             and top["scope"] == context.description
             and {str(p.relative_to(root / "producer")): identity(p)
                  for p in sorted((root / "producer").rglob("*")) if p.is_file()} == expected,
             (gate[0], "entire actual staged producer equals frozen current sources"))
        common = ["--profile", str(root / "producer/profile.py"),
                  "--inherited", str(root / "producer/inherited"), "--mode", gate[2]]
        native_argv = [*base, str(root / "producer/core/qualify.py"), *common,
            "--repository", str(repository), "--binary", str(second / "heptatorch"),
            "--build-report", str(second / "build.json"), "--reference", str(reference),
            "--output", str(root / "native")]
        replay_argv = [*base, str(root / "producer/core/read_record.py"), *common,
            "--record", str(root / "native"), "--output", str(root / "replay.json")]
        completed_runner(root / "processes/native24/runner.json", native_argv)
        completed_runner(root / "processes/raw-replay/runner.json", replay_argv)
        return top, native, replay

    def fresh_scope(gate):
        target = output / gate[0]
        receipt = execute(gate[0], scope_command(gate, target), 5100)
        observed = check_scope(target, gate)[0]
        return dict(entry=gate[0], mode=gate[2], original24_cases=24,
            supported=gate[3], refused=gate[4], files_consumed=gate[5],
            execution="fresh_full24_and_complete_physical_replay",
            report=identity(target / "report.json"), process=receipt,
            actual_counts=observed["actual_counts"],
            complete_denominators=observed["complete_denominators"])

    try:
        execute("cold-pair-before", [*pair_command, "--output", str(output / "cold-pair-before.json")], 10800)
        pair_raw = read(output / "cold-pair-before.json")
        pair = json.loads(pair_raw)
        need(pair["status"] == "PASS_COMPLETE2043_COLD_PAIR_AND_BOTH_INPUT_ANCESTRIES"
             and pair["pair"]["compared_files"] == 117,
             "all117 physical cold artifacts and both whole input-image ancestries")
        need(pair_raw == read(previous / "cold-pair-before.json"),
             "complete current pair equals the actual pre-failure admitted pair")
        old = previous / "combined216"
        old_receipt = json.loads(read(previous / "processes/combined216/receipt.json"))
        need(old_receipt["returncode"] == 0 and old_receipt["argv"] == scope_command(GATES[0], old)
             and old_receipt["cwd"] == str(repository), "complete exact retained216 outer invocation")
        for channel in ("stdout", "stderr"):
            need(old_receipt[channel] == identity(previous / "processes/combined216" / channel),
                 "all retained216 outer stream bytes")
        observed, native, original_replay = verify_scope_producers(old, GATES[0])
        staged = old / "producer"
        command = [*base, str(staged / "core/read_record.py"),
            "--profile", str(staged / "profile.py"), "--inherited", str(staged / "inherited"),
            "--mode", "extension", "--record", str(old / "native"),
            "--output", str(output / "combined216-replay.json")]
        receipt = execute("combined216-replay", command, 2400)
        need(read(output / "combined216-replay.json") == read(old / "replay.json"),
             "new pure replay rederives the complete identical retained216 result")
        report["results"].append(dict(entry="combined216", mode="extension",
            original24_cases=24, supported=22, refused=2, files_consumed=383,
            execution="retained_actual_full24_replayed_without_rerunning_native",
            retained_report=identity(old / "report.json"),
            current_replay=identity(output / "combined216-replay.json"), process=receipt,
            actual_counts=observed["actual_counts"],
            complete_denominators=observed["complete_denominators"]))
        dump(output / "retained216-rechecked.json", report["results"][0])
        workers = min(4, max(1, len(os.sched_getaffinity(0)) // 2))
        report["fresh_parallel_workers"] = workers
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(fresh_scope, gate) for gate in GATES[1:]]
            for future in futures:
                report["results"].append(future.result())
        for gate in GATES[1:]:
            verify_scope_producers(output / gate[0], gate)
        execute("cold-pair-after", [*pair_command, "--output", str(output / "cold-pair-after.json")], 10800)
        need(read(output / "cold-pair-after.json") == pair_raw,
             "both complete physical images and all ancestors unchanged throughout recovery")
        need(physical_tree(previous) == previous_files,
             "every original successful, incomplete, empty and failed byte and physical identity unchanged")
        need(identity(Path(__file__).resolve(strict=True)) == recovery_observer, "whole new recovery observer unchanged")
        need({name: identity(repository / name) for name in producer} == producer,
             "all twenty frozen original test sources unchanged")
        need([x["entry"] for x in report["results"]] == [x[0] for x in GATES]
             and sum(x["original24_cases"] for x in report["results"]) == 120
             and sum(x["supported"] for x in report["results"]) == 80
             and sum(x["refused"] for x in report["results"]) == 40
             and sum(x["files_consumed"] for x in report["results"]) == 1855,
             "all five complete original24 populations and all physical raw files")
        totals = {name: sum(row["complete_denominators"][name] for row in report["results"])
                  for name in ("frames", "owners", "events", "snapshots", "queries", "tensors")}
        need(totals == dict(frames=1680, owners=5840, events=7520,
                           snapshots=1400, queries=560, tensors=440),
             "whole120 case execution denominators")
        report.update(status="PASS_COMPLETE2043_RECOVERED_ALL_FIVE_EXPLICIT_ENTRIES",
            all_five_entries_physically_replayed=True, native_executed=True,
            original24_inputs_and_labels_unchanged=True,
            complete_cold_pair_bound_before_and_after=True,
            all117_artifacts_compared_before_and_after=True,
            original_failed_outer_process_not_relabelled=True,
            all_previous_physical_files_unchanged=True,
            complete_denominators=totals, fields=23800, files_consumed=1855,
            before_pair=identity(output / "cold-pair-before.json"),
            after_pair=identity(output / "cold-pair-after.json"))
    except BaseException as error:
        report.update(status="FAIL_COMPLETE2043_RECOVERY", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "native_sha256",
        "total_original_case_runs", "complete_denominators", "files_consumed")}, sort_keys=True), flush=True)

def supervised_command(request_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated supervisor helper")
    request_path = Path(request_path).resolve(strict=True)
    before = identity(request_path)
    request = json.loads(read(request_path))
    process = load(Path(request["supervisor"]), SUPERVISOR_SHA, "fixed_complete2043_process")
    process.execute(request["argv"], request_path.parent,
                    request["timeout_seconds"], cwd=Path(request["cwd"]))
    completed_runner(request_path.parent / "runner.json", request["argv"])
    need(identity(request_path) == before, "whole actual invocation unchanged")

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--supervised-command":
        supervised_command(sys.argv[2])
    else:
        main()
