#!/usr/bin/env python3
"""Exercise the exact bounded scheduler with isolated finite Bash fixtures."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from decimal import Decimal

KEYS = ("core_mean", "core_typed", "public_mean_tensor", "public_mean_functional",
        "public_interfaces", "f32_mean100", "arg164_scalar29")
PREFIX = "continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/bounded-collector-scheduler-v1/"
ANCHOR = '\nlaunch="$UNION_SCOPE/collector-launch"\n'

def need(condition, message):
    if not condition:
        raise ValueError("bounded collector SOURCE: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as handle:
        handle.write(raw)
    need(path.read_bytes() == raw, "complete saved report")
    return identity(raw)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).absolute()
    output = Path(args.output).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical input root")
    need(not output.exists() and not output.is_relative_to(root), "fresh separate output")
    output.mkdir(parents=True, exist_ok=False)
    seen = {}
    def read(pin):
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "exact immutable pin")
        relative = Path(pin["path"])
        need(not relative.is_absolute() and all(p not in ("", ".", "..") for p in relative.parts),
             "canonical fixed relative path")
        path = root / relative
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "complete regular fixed input")
        raw = path.read_bytes()
        after = path.lstat()
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
             (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
             "unchanged fixed physical file")
        need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
             "complete fixed original three identities")
        seen[pin["path"]] = dict(pin=pin, identity=identity(raw))
        return raw
    contract_path = root / PREFIX / "scheduler-contract.json"
    contract_raw = contract_path.read_bytes()
    need(hashlib.sha256(contract_raw).hexdigest() == args.contract_sha256, "contract SHA256")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.native130.bounded-seven-collector-scheduler.v1",
         "contract schema")
    need(contract["collector_keys"] == list(KEYS) and contract["max_parallel_collectors"] == 2,
         "all seven fixed keys and two bounded slots")
    old = read(contract["original_coordinator"])
    current = read(contract["candidate"])
    tail = read(contract["tail"])
    old_text = old.decode("utf-8")
    current_text = current.decode("utf-8")
    need(old_text.count(ANCHOR) == 1 and current_text.count(ANCHOR) == 1,
         "one complete original scheduler boundary")
    old_prefix, old_tail = old_text.split(ANCHOR, 1)
    current_prefix, current_tail = current_text.split(ANCHOR, 1)
    need(current_prefix == old_prefix and current == old_prefix.encode() + tail,
         "complete original seven function bodies byte unchanged")
    need(identity(old_prefix.encode()) == contract["unchanged_original_prefix"] and
         identity((ANCHOR + old_tail).encode()) == contract["original_tail"],
         "entire prefix and replaced original tail identity")
    need(re.findall(r"^run_([a-z0-9_]+)\(\) \{$", old_prefix, re.M) == list(KEYS),
         "exact original seven function declarations")
    need((ANCHOR + current_tail).encode() == tail, "whole candidate tail, no suffix edit")
    footer = old_text[old_text.rindex("printf '{\"schema\":\"heptatorch.public4019-unified-native.seven-calls.v1\""):]
    need(current_text.endswith(footer), "entire original final result writer and exit")
    original_exit_format = next(line.strip() for line in old_text.splitlines()
                                if "collector-launch.v1" in line)
    need(original_exit_format in [line.strip() for line in current_text.splitlines()],
         "entire original collector exit JSON format")
    need(contract["original_deadlines"] ==
         dict(child_seconds=600, outer_seconds=3600, cleanup_seconds=30, seal_seconds=60,
              postvalidation_seconds_where_present=300, step_minutes=75),
         "all original process and step bounds")
    environment = dict(PATH="/usr/bin:/bin", LC_ALL="C")
    syntax = subprocess.run(["/usr/bin/bash", "--noprofile", "--norc", "-n",
                             str(root / contract["candidate"]["path"])],
                            env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=10, check=False)
    (output / "syntax.stdout").write_bytes(syntax.stdout)
    (output / "syntax.stderr").write_bytes(syntax.stderr)
    need(syntax.returncode == 0 and syntax.stdout == b"" and syntax.stderr == b"",
         "actual complete Bash syntax check")
    scenarios = [("all-zero", [0] * 7)]
    for position, key in enumerate(KEYS):
        exits = [0] * 7
        exits[position] = 17
        scenarios.append(("failure-" + key, exits))
    scenarios.append(("all-nonzero", list(range(11, 18))))
    results = []
    for name, exits in scenarios:
        directory = output / name
        directory.mkdir()
        scope = directory / "scope"
        scope.mkdir()
        script = "#!/usr/bin/env bash\nset -euo pipefail\n"
        for key, code in zip(KEYS, exits):
            script += ('run_' + key + '() {\n'
                       '  printf "start\\t%s\\n" "$EPOCHREALTIME"\n'
                       '  printf "fixture-' + key + '\\n" >&2\n'
                       '  sleep 0.06\n'
                       '  printf "finish\\t%s\\n" "$EPOCHREALTIME"\n'
                       '  return ' + str(code) + '\n}\n')
        script += tail.decode("utf-8")
        script_path = directory / "exact-tail-fixture.sh"
        script_path.write_text(script, encoding="utf-8")
        run = subprocess.run(["/usr/bin/bash", "--noprofile", "--norc", str(script_path)],
                             env=dict(environment, UNION_SCOPE=str(scope)),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             timeout=15, check=False)
        (directory / "stdout.raw").write_bytes(run.stdout)
        (directory / "stderr.raw").write_bytes(run.stderr)
        need(run.returncode == int(any(exits)) and run.stdout == b"" and run.stderr == b"",
             name + " actual overall status and no lost raw child streams")
        launch = scope / "collector-launch"
        schedule = scope / "collector-schedule"
        need({p.name for p in launch.iterdir()} ==
             {key + suffix for key in KEYS for suffix in (".stdout", ".stderr", ".exit.json")} |
             {"complete-launch-status.json"}, name + " exact original output population")
        need({p.name for p in schedule.iterdir()} == {"plan.json", "events.tsv", "complete.json"},
             name + " separate complete scheduler output population")
        events = [line.split("\t") for line in (schedule / "events.tsv").read_text().splitlines()]
        need(len(events) == 14 and all(len(row) == 5 for row in events),
             name + " all original invocations and waits observed")
        pending = {}
        launched = []
        reaped = []
        peak = 0
        for kind, key, pid, stamp, code in events:
            need(key in KEYS and pid.isdecimal() and Decimal(stamp).is_finite(),
                 name + " exact event fields")
            if kind == "launched":
                need(key not in launched and key not in pending and code == "-",
                     name + " exactly once launch")
                pending[key] = pid
                launched.append(key)
                peak = max(peak, len(pending))
                need(len(pending) <= 2, name + " bounded maximum live collector population")
            else:
                need(kind == "reaped" and pending.get(key) == pid and
                     code == str(exits[KEYS.index(key)]), name + " exact child wait status")
                del pending[key]
                reaped.append(key)
        need(not pending and launched == list(KEYS) and reaped == list(KEYS) and peak == 2,
             name + " seven complete calls and waits despite any failed earlier group")
        intervals = []
        for key, code in zip(KEYS, exits):
            observed = json.loads((launch / (key + ".exit.json")).read_bytes())
            expected = dict(schema="heptatorch.public4019-unified-native.collector-launch.v1",
                            key=key, status="RETURNED_ZERO" if code == 0 else "RETURNED_NONZERO",
                            exit_code=code, original_outer_seconds=3600, original_cleanup_seconds=30,
                            original_seal_seconds=60, original_child_seconds=600,
                            postvalidation_deadline_seconds_where_present=300,
                            raw_original_streams_preserved=True, historical_pass_transferred=False,
                            full_PyTorch_qualification=False)
            need(observed == expected, name + " entire original collector exit schema " + key)
            need((launch / (key + ".stderr")).read_bytes() ==
                 ("fixture-" + key + "\n").encode(), name + " complete separate child stderr")
            lines = (launch / (key + ".stdout")).read_text().splitlines()
            need(len(lines) == 2 and lines[0].startswith("start\t") and
                 lines[1].startswith("finish\t"), name + " complete separate child stdout")
            start = Decimal(lines[0].split("\t")[1])
            finish = Decimal(lines[1].split("\t")[1])
            need(start <= finish, name + " actual child interval")
            intervals.extend(((start, 1), (finish, -1)))
        active = 0
        for _, delta in sorted(intervals):
            active += delta
            need(0 <= active <= 2, name + " actual Bash child intervals bounded")
        need(active == 0, name + " actual Bash fixture children all finished")
        final = json.loads((launch / "complete-launch-status.json").read_bytes())
        need(final == dict(schema="heptatorch.public4019-unified-native.seven-calls.v1",
                           all_returned_zero=not any(exits), collector_invocations=7,
                           finite_suite_families=7, planned_native_children=14,
                           planned_reference_children=7, build_directory=str(scope / "native"),
                           cold_builds=2, historical_pass_transferred=False,
                           full_PyTorch_qualification=False),
             name + " whole unchanged final launch schema")
        completed = json.loads((schedule / "complete.json").read_bytes())
        need(completed == dict(schema="heptatorch.public4019-unified-native.bounded-schedule-complete.v1",
                               max_parallel_collectors=2, launched=7, reaped=7,
                               all_seven_returned=True, historical_pass_transferred=False,
                               full_PyTorch_qualification=False), name + " complete schedule record")
        results.append(dict(name=name, status="PASS", original_exit_codes=exits,
                            actual_Bash_exit=run.returncode, peak_outstanding_collectors=peak,
                            complete_original_output_files=22, complete_scheduler_output_files=3,
                            script_identity=identity(script.encode())))
    for pin in (contract["original_coordinator"], contract["candidate"], contract["tail"]):
        read(pin)
    need(contract_path.read_bytes() == contract_raw, "complete contract unchanged")
    report = dict(schema="heptatorch.native130.bounded-collector-scheduler-SOURCE.v1",
                  status="PASS_ACTUAL_BASH_BOUNDED_SCHEDULER_SOURCE_ONLY",
                  contract=identity(contract_raw), complete_fixed_files=list(seen.values()),
                  actual_Bash_syntax=True, actual_Bash_fixture_scenarios=results,
                  scenario_count=9, complete_fixture_invocations=63,
                  complete_original_collector_function_bytes=26701,
                  exact_original_output_schemas_preserved=True,
                  original_process_deadlines=contract["original_deadlines"],
                  actual_original_native_collectors_executed=False,
                  actual_native=False, actual_Torch=False, timeout_root_cause_proven=False,
                  full_PyTorch_qualification=False)
    save(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], scenarios=9, fixture_invocations=63,
                          source_only=True, actual_native=False), sort_keys=True))

if __name__ == "__main__":
    main()
