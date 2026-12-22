#!/usr/bin/env python3
"""Finite SOURCE controls against both complete emitters; no native or Torch execution."""
import argparse
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import traceback
import types

BEFORE = dict(blob_sha="ad3072820c4a03556f4570b4f74ed0122dea4a54", bytes=9166,
              sha256="9c188d003e6f8bab9b553063f9225f5dc8333598b8eb1c4a9fda64a819a69f4c")
AFTER = dict(blob_sha="f6eccdb5591ac561d3a7d14aee34b329d4f04752", bytes=10090,
             sha256="a2a056b138a766d92296c23044b5b8d44d4cc343fb71a8fe8bfd809b9232a36b")

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True,
                       separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")

def load_module(path, expected, label):
    path = path.absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),
         "canonical complete SOURCE module")
    raw = path.read_bytes()
    need(identity(raw)==expected, "complete fixed SOURCE module triple identity")
    module = types.ModuleType("public_diagnostic_retention_"+label)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, raw

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--original", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    old, original_raw = load_module(args.original, BEFORE, "original")
    new, candidate_raw = load_module(args.candidate, AFTER, "candidate")
    out = args.output.absolute()
    need(out.resolve()==out and not out.exists(), "fresh SOURCE control output")
    out.mkdir(parents=True)
    result = dict(schema="heptatorch.public-diagnostic-retention.actual-source-controls.v1",
                  status="FAIL", before=BEFORE, after=AFTER, controls=[],
                  synthetic_report_inputs=True, actual_complete_Python_modules_loaded=True,
                  actual_CPython_executed=True, actual_HIA_executed=False,
                  actual_native_executed=False, actual_Torch_executed=False,
                  production_execution_or_exit_conditions_changed=False)
    def record(label, **facts):
        result["controls"].append(dict(label=label, status="PASS", **facts))
    try:
        legacy = [
            dict(status="PASS"),
            dict(status="FAIL", failure=dict(message="original failure")),
            dict(status="FAIL", processes=[dict(status="FAIL_PROCESS")]),
            dict(status="FAIL", processes=[dict(status="ENTERED_OUTCOME_PENDING")]),
            dict(status="FAIL", processes=[dict(failure=dict(message="child failure"))]),
            dict(status="FAIL", processes=[dict(complete_process_primary=dict(type="ValueError"))]),
            dict(status="FAIL", processes=[dict(complete_retention_errors=[dict(field="original")])]),
            dict(status="FAIL", processes=[dict(complete_worker_terminal_before_validation=dict(primary_present=True))]),
            dict(status="FAIL", processes=[dict(complete_return=dict(exit_code=7))]),
        ]
        for ordinal, report in enumerate(legacy):
            untouched = encode(report)
            left, right = old.projection(report), new.projection(report)
            need(left==right and old.encoded(left)==new.encoded(right),
                 "every legacy selected field and encoding remains exact")
            need(encode(report)==untouched, "source projection leaves input untouched")
            record("legacy-%02d"%ordinal, complete_input=report, complete_projection=right)
        runner = dict(argv=["python3.12", "-I", "-S", "-B", "source-control.py"],
                      timeout_seconds=600, started=True, stdout_EOF=True, stderr_EOF=True,
                      exit_code=0, forced_cleanup=False, cleanup_errors=[],
                      running_descendants_after_cleanup=[], terminated_process_groups=[],
                      stderr_bytes=0, stdout_bytes=17, stderr_sha256=hashlib.sha256(b"").hexdigest(),
                      stdout_sha256=hashlib.sha256(b"source-only-data\n").hexdigest(),
                      tracked_processes=[dict(pid=123, starttime=456, process_group=123)],
                      future_extension=dict(unknown_nested_fields=[0, False, None, {"unicode":"\u03a9\u4e2d"}]))
        original_error = "Traceback (most recent call last):\n  complete original frame\nValueError: SOURCE-only failure \u03a9\u4e2d\n"
        failed = copy.deepcopy(runner)
        failed["exit_code"] = 1
        failed["stderr_bytes"] = 97
        full_report = dict(schema="heptatorch.training-unified.actual-join.v1",
                           status="FAIL", error=original_error,
                           processes=[dict(population="optimizer", label="reference",
                                           complete_original_runner=failed)])
        untouched = encode(full_report)
        before, after = old.projection(full_report), new.projection(full_report)
        need("error" not in before and "complete_selected_process_records" not in before,
             "reproduce original exact training report omission")
        need(after["error"]==original_error and len(after["complete_selected_process_records"])==1,
             "retain complete original training exception")
        need(after["complete_selected_process_records"][0]["complete_original_runner"]==failed,
             "retain entire original runner including unknown nested fields")
        need(encode(full_report)==untouched and new.secret(after) is False,
             "source report unchanged and safe full fields")
        record("complete-original-training-error-and-runner", complete_input=full_report,
               complete_original_projection=before, complete_candidate_projection=after)
        clean = dict(status="PASS", processes=[dict(population="optimizer", label="a",
                                                   complete_original_runner=runner)])
        need(old.projection(clean)==new.projection(clean)
             and "complete_selected_process_records" not in new.projection(clean),
             "clean successful original runner is not reclassified")
        record("successful-original-runner-stays-unselected", complete_input=clean)
        failures = [
            ("started", False), ("exit_code", 2), ("stdout_EOF", False), ("stderr_EOF", False),
            ("forced_cleanup", True), ("timed_out", True),
            ("execution_error", dict(type="RuntimeError", message="synthetic original failure")),
            ("cleanup_errors", [dict(operation="original-cleanup", pid=123)]),
            ("running_descendants_after_cleanup", [123]),
            ("terminated_process_groups", [123]), ("stderr_bytes", 1),
        ]
        for field, value in failures:
            changed = copy.deepcopy(runner)
            changed[field] = value
            report = dict(status="FAIL", processes=[dict(population="linear", label="b",
                                                        complete_original_runner=changed)])
            original = encode(report)
            selected = new.projection(report)["complete_selected_process_records"]
            need(len(selected)==1 and selected[0]["complete_original_runner"]==changed,
                 "whole original failed runner selected: "+field)
            need(encode(report)==original, "failed receipt is never rewritten")
            record("original-runner-failure-"+field, complete_input=report,
                   complete_selected_process_records=selected)
        required = ("started", "exit_code", "stdout_EOF", "stderr_EOF", "forced_cleanup",
                    "cleanup_errors", "running_descendants_after_cleanup",
                    "terminated_process_groups", "stderr_bytes")
        for field in required:
            changed = copy.deepcopy(runner)
            del changed[field]
            report = dict(status="FAIL", processes=[dict(population="cumsum", label="a",
                                                        complete_original_runner=changed)])
            selected = new.projection(report)["complete_selected_process_records"]
            need(selected[0]["complete_original_runner"]==changed,
                 "whole incomplete original receipt is retained: "+field)
            record("missing-original-runner-field-"+field, complete_input=report,
                   complete_selected_process_records=selected)
        def actual_main(module, label, report):
            runner_root = out/"actual-file-IO"/label
            scope = runner_root/"hia-training4005-scalar-public"/"source-controls-1"
            (scope/"original135").mkdir(parents=True)
            path = scope/"original135/report.json"
            report_raw = encode(report)
            path.write_bytes(report_raw)
            old_args = sys.argv
            names = ("RUNNER_TEMP", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")
            previous = {name:os.environ.get(name) for name in names}
            capture = io.StringIO()
            try:
                os.environ.update(RUNNER_TEMP=str(runner_root), GITHUB_RUN_ID="source-controls",
                                  GITHUB_RUN_ATTEMPT="1")
                sys.argv = [module.__file__, "--scope", str(scope)]
                with contextlib.redirect_stdout(capture):
                    module.main()
            finally:
                sys.argv = old_args
                for name, value in previous.items():
                    if value is None:
                        os.environ.pop(name, None)
                    else:
                        os.environ[name] = value
            terminal = capture.getvalue()
            (out/(label+".console.txt")).write_text(terminal, encoding="utf-8")
            need(path.read_bytes()==report_raw, "main leaves complete real source report unchanged")
            lines = terminal.splitlines()
            need(lines and all(line.startswith(module.PREFIX) for line in lines),
                 "complete original fixed console framing")
            rows = [json.loads(line[len(module.PREFIX):]) for line in lines]
            need(rows[-1]["event"]=="TRANSPORT_COMPLETE"
                 and rows[-1]["qualification_granted"] is False
                 and rows[-1]["original_reports_modified"] is False
                 and rows[-1]["original_exit_codes_reclassified"] is False,
                 "actual main gives no qualification or exit reclassification")
            return rows, terminal, report_raw
        long_report = copy.deepcopy(full_report)
        long_report["error"] = original_error+("complete Unicode traceback \u03a9\u4e2d\n"*300)
        old_rows, old_console, original_file = actual_main(old, "original-main", long_report)
        rows, console, report_file = actual_main(new, "candidate-main", long_report)
        begin = [row for row in rows if row["event"]=="BEGIN_COMPLETE_SELECTED_FIELDS"]
        end = [row for row in rows if row["event"]=="END_COMPLETE_SELECTED_FIELDS"]
        chunks = [row for row in rows if row["event"]=="SELECTED_FIELDS_CHUNK"]
        need(len(begin)==len(end)==1 and begin[0]["role"]==end[0]["role"]=="original135",
             "one actual complete selected report")
        need(len(chunks)>1 and [row["index"] for row in chunks]==list(range(len(chunks)))
             and all(row["role"]=="original135" for row in chunks),
             "all complete chunks preserved in exact order")
        complete = "".join(row["text"] for row in chunks).encode("ascii")
        expected = new.encoded(new.projection(long_report))
        need(complete==expected and json.loads(complete)["error"]==long_report["error"],
             "reassemble full non-ASCII error and complete runner without projection loss")
        pin = dict(bytes=len(complete), sha256=hashlib.sha256(complete).hexdigest())
        need(begin[0]["complete_projection"]==end[0]["complete_projection"]==pin
             and end[0]["chunks"]==len(chunks), "whole actual projection transport identity")
        original_pin = dict(bytes=len(report_file), sha256=hashlib.sha256(report_file).hexdigest())
        need(begin[0]["complete_original_report"]==original_pin and original_file==report_file,
             "whole unchanged original report binding")
        record("actual-file-IO-and-complete-multichunk-output",
               complete_input=long_report, complete_old_console=old_console,
               complete_new_console=console, complete_projection=json.loads(complete),
               original_report=original_pin, complete_projection_identity=pin)
        credential = copy.deepcopy(full_report)
        credential["error"] = "authorization: synthetic-sensitive-field"
        rows, terminal, raw = actual_main(new, "credential-filter", credential)
        need(any(row["event"]=="OMITTED_WHOLE_PROJECTION"
                 and row["reason"]=="environment_or_credential_field" for row in rows)
             and not any(row["event"]=="SELECTED_FIELDS_CHUNK" for row in rows),
             "new full error remains subject to unchanged whole credential filter")
        record("actual-credential-error-whole-omission", complete_console=terminal,
               original_report=identity(raw))
        environment = copy.deepcopy(full_report)
        environment["processes"][0]["complete_original_runner"]["environment"] = {"SOURCE_ONLY":"value"}
        projected = new.projection(environment)
        need(projected["complete_selected_process_records"][0]["complete_original_runner"]==
             environment["processes"][0]["complete_original_runner"],
             "new unknown runner field is complete before the unchanged safety decision")
        rows, terminal, raw = actual_main(new, "environment-filter", environment)
        need(any(row["event"]=="OMITTED_WHOLE_PROJECTION"
                 and row["reason"]=="environment_or_credential_field" for row in rows)
             and not any(row["event"]=="SELECTED_FIELDS_CHUNK" for row in rows),
             "new complete runner never bypasses existing environment filter")
        record("actual-unknown-environment-field-whole-omission", complete_console=terminal,
               original_report=identity(raw))
        need(len(result["controls"])==34, "all34 exact finite SOURCE controls")
        need(args.original.read_bytes()==original_raw and args.candidate.read_bytes()==candidate_raw,
             "complete input modules remain unchanged")
        result.update(status="PASS_PUBLIC_DIAGNOSTIC_RETENTION_SOURCE_ONLY", controls_passed=34,
                      actual_file_IO_and_console_reassembly=True)
    except BaseException:
        result["complete_failure"] = traceback.format_exc()
        raise
    finally:
        (out/"complete-source-controls.json").write_bytes(encode(result))
    print(result["status"], flush=True)

if __name__ == "__main__":
    main()
