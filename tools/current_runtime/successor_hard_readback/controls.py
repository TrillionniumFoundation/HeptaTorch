#!/usr/bin/env python3
"""Exercise the new outer-process admission against private copies of actual records.

These are source/record rejection controls only. They never execute native code,
Torch, a compiler, or the complete physical reader, and grant no numeric credit.
"""
import argparse
import copy
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
READER_SHA256 = "3e939c4aa8187d8a68b32e4d2009a2ee99487a545e7b713dd7492d56c3a5c342"
COMMON_SHA256 = "05c1fe6b1dfe7ca3f6b201c93fcd1411c1ec958805a640906f4c3ec4e0b41477"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("terminal-status", "stdout", "stderr", "output"):
        parser.add_argument("--" + name, type=lambda value:Path(value).resolve(), required=True)
    parser.add_argument("--expected-terminal-sha256", required=True)
    parser.add_argument("--expected-job-id", required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated stdlib-only unoptimized controls")
    raw = (HERE / "reader.py").read_bytes()
    import hashlib
    if hashlib.sha256(raw).hexdigest() != READER_SHA256:
        raise ValueError("the exact complete successor reader")
    reader = types.ModuleType("successor_hard_outer_controls_reader")
    reader.__file__ = str(HERE / "reader.py")
    sys.modules[reader.__name__] = reader
    exec(compile(raw, reader.__file__, "exec", dont_inherit=True, optimize=0), reader.__dict__)
    common_path = ROOT / "tools/current_runtime/hard_sigmoid_swish_layout_f32/capture_common.py"
    common = reader.module(reader.raw_source(common_path, COMMON_SHA256), common_path,
                           "successor_hard_outer_controls_common")
    actual = common.Inputs()
    terminal_raw = actual.bind(args.terminal_status, args.expected_terminal_sha256)
    stdout = actual.bind(args.stdout)
    stderr = actual.bind(args.stderr)
    actual.bind(HERE / "reader.py", READER_SHA256)
    actual.bind(Path(__file__).resolve())
    terminal = json.loads(terminal_raw)
    final = json.loads(stdout.decode().splitlines()[-1])
    positive_args = types.SimpleNamespace(outer_terminal_status=args.terminal_status,
        expected_outer_terminal_sha256=args.expected_terminal_sha256,
        expected_outer_job_id=args.expected_job_id, outer_stdout=args.stdout, outer_stderr=args.stderr)
    positive = reader.outer_admission(positive_args, actual)
    args.output.mkdir(parents=True, exist_ok=False)
    fixtures = args.output / "private-rejection-fixtures"
    fixtures.mkdir()
    rows = []
    changes = [
        ("wrong-job", ("job_id",), "private-control-other-job"),
        ("nonterminal-state", ("state",), "running"),
        ("outer-failed", ("exit_code",), 1),
        ("boolean-exit-is-not-integer-zero", ("exit_code",), False),
        ("cancelled", ("cancelled",), True),
        ("timed-out", ("timed_out",), True),
        ("incomplete-outer-output", ("output_complete",), False),
        ("nondurable-outer-output", ("output_durable",), False),
        ("unconfirmed-terminal", ("terminal_publication_confirmed",), False),
        ("unsynced-stdout", ("log_synced", "stdout"), False),
        ("unsynced-stderr", ("log_synced", "stderr"), False),
        ("truncated-stdout", ("log_truncated", "stdout"), True),
        ("truncated-stderr", ("log_truncated", "stderr"), True),
        ("stdout-log-error", ("log_errors", "stdout"), "private-control-error"),
        ("stderr-log-error", ("log_errors", "stderr"), "private-control-error"),
        ("stdout-seen-disagrees", ("log_bytes", "stdout", "seen"), len(stdout) + 1),
        ("stdout-stored-disagrees", ("log_bytes", "stdout", "stored"), len(stdout) + 1),
        ("stderr-seen-disagrees", ("log_bytes", "stderr", "seen"), len(stderr) + 1),
        ("stderr-stored-disagrees", ("log_bytes", "stderr", "stored"), len(stderr) + 1),
    ]
    specifications = []
    for label, keys, value in changes:
        changed = copy.deepcopy(terminal)
        target = changed
        for key in keys[:-1]:
            target = target[key]
        target[keys[-1]] = value
        specifications.append((label, changed, stdout, stderr, None))
    specifications.append(("wrong-terminal-whole-sha256", terminal, stdout, stderr, "0" * 64))
    changed = copy.deepcopy(terminal)
    changed["log_bytes"]["stderr"] = {"seen":1, "stored":1}
    specifications.append(("nonempty-complete-stderr", changed, stdout, b"x", None))
    for label, key, value in (
        ("wrong-live-status", "status", "FAIL"),
        ("missing-one-case", "cases", 1043),
        ("view-denominator-substituted-for-total", "backward_cases", 282),
        ("wrong-native-image", "native_sha256", "0" * 64),
        ("extra-unrecognized-terminal-field", "unrecognized", True),
    ):
        changed_final = dict(final)
        changed_final[key] = value
        changed_stdout = (json.dumps(changed_final, sort_keys=True) + "\n").encode()
        changed = copy.deepcopy(terminal)
        changed["log_bytes"]["stdout"] = {"seen":len(changed_stdout), "stored":len(changed_stdout)}
        specifications.append((label, changed, changed_stdout, stderr, None))
    for label, changed_stdout in (("missing-complete-stdout", b""), ("invalid-final-stdout-json", b"{\n")):
        changed = copy.deepcopy(terminal)
        changed["log_bytes"]["stdout"] = {"seen":len(changed_stdout), "stored":len(changed_stdout)}
        specifications.append((label, changed, changed_stdout, stderr, None))
    changed = copy.deepcopy(terminal)
    del changed["output_durable"]
    specifications.append(("missing-required-terminal-field", changed, stdout, stderr, None))
    for index, (label, status, out, err, expected_override) in enumerate(specifications):
        directory = fixtures / ("%02d-" % index + label)
        directory.mkdir()
        status_raw = reader.encoded(status)
        for name, content in (("private-status-fixture.json", status_raw),
                              ("private-stdout-fixture.bin", out), ("private-stderr-fixture.bin", err)):
            with (directory / name).open("xb") as stream:
                stream.write(content)
        arguments = types.SimpleNamespace(outer_terminal_status=directory / "private-status-fixture.json",
            expected_outer_terminal_sha256=expected_override or reader.sha(status_raw),
            expected_outer_job_id=args.expected_job_id,
            outer_stdout=directory / "private-stdout-fixture.bin",
            outer_stderr=directory / "private-stderr-fixture.bin")
        inputs = common.Inputs()
        try:
            reader.outer_admission(arguments, inputs)
        except (ValueError, AssertionError, KeyError) as error:
            rows.append(dict(control=label, rejected=True, exception=type(error).__name__, reason=str(error),
                             private_fixture_only=True))
        else:
            raise AssertionError("changed private outer-record fixture was accepted: " + label)
        inputs.finish()
    reader.need(len(rows) == 29, "all new outer process-identity/terminal/stream-denominator controls")
    actual.finish()
    result = dict(schema="heptatorch.successor-hard1044.outer-record-controls.v1",
        status="PASS_OUTER_RECORD_CONTROLS_ONLY", positive_actual_outer_admission=positive,
        source_reader_sha256=READER_SHA256, rejected_private_fixtures=rows, rejected=len(rows),
        actual_source_inputs_unchanged=True, private_fixture_only=True,
        original_complete_physical_reader_executed=False, native_or_Torch_or_compiler_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with (args.output / "report.json").open("xb") as stream:
        stream.write(reader.encoded(result))
    print(json.dumps(dict(status=result["status"], rejected=len(rows))), flush=True)


if __name__ == "__main__":
    main()
