#!/usr/bin/env python3
"""Whole stopped bridge-SOURCE readback; never grants execution or qualification."""
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
MAX_FILE = 64 * 1024 * 1024
MAX_REPORT = 8 * 1024 * 1024
READER_SCHEMA = "heptatorch.actual-parent-context.complete-stopped-source-readback.v1"
READER_STATUS = "PASS_COMPLETE_STOPPED_CONTEXT_SOURCE_READBACK_ONLY"

CONTROL_INPUT = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/source-input.json\",\"blob_sha\":\"efc9ccb18684ffb14088ced73acd5f2f766f9746\",\"bytes\":8666,\"sha256\":\"456a8fe2a4f47773026f2b8ddde6d57f87cb6804dcc91e266d6fce91194f78f9\"}")
CONTROL_PROGRAM = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/source_controls.py\",\"blob_sha\":\"0dd50d585adaf26658ccccf8efd172cf11ec3682\",\"bytes\":53233,\"sha256\":\"8695b0c222885f978150df97eeb9000ca40db7b02e6ca632019be9c12a79761e\"}")
STOPPED_VERIFIER_BEFORE = json.loads("\"def verify_stopped_child(case, paths, receipt, argv, cwd, actual_record_pin,\\n                         root, declaration, sources, custody, context):\\n    runner_raw, runner_fact = whole(paths[\\\"runner\\\"] / \\\"runner.json\\\", maximum=1 << 20)\\n    saved = decode(runner_raw)\\n    need(exact_value(saved, receipt), \\\"entire saved original supervisor result\\\")\\n    stdout, stdout_fact = whole(paths[\\\"runner\\\"] / \\\"runner.stdout\\\", maximum=1 << 20)\\n    stderr, stderr_fact = whole(paths[\\\"runner\\\"] / \\\"runner.stderr\\\", maximum=1 << 20)\\n    need(receipt[\\\"argv\\\"] == argv and receipt[\\\"timeout_seconds\\\"] == CHILD_TIMEOUT\\n         and receipt[\\\"started\\\"] is True and receipt[\\\"exit_code\\\"] == 0\\n         and receipt[\\\"stdout_EOF\\\"] is receipt[\\\"stderr_EOF\\\"] is True\\n         and receipt[\\\"forced_cleanup\\\"] is False and receipt.get(\\\"timed_out\\\", False) is False\\n         and \\\"execution_error\\\" not in receipt and receipt[\\\"stderr_mirrored\\\"] is False\\n         and receipt[\\\"cleanup_errors\\\"] == receipt[\\\"running_descendants_after_cleanup\\\"] ==\\n             receipt[\\\"terminated_process_groups\\\"] == []\\n         and receipt[\\\"termination_method\\\"] == \\\"exact-PID-starttime-and-pidfd-signals\\\",\\n         \\\"original bounded supervisor completed with zero exit, both EOF and no cleanup errors\\\")\\n    need(receipt[\\\"stdout_bytes\\\"] == len(stdout) and receipt[\\\"stdout_sha256\\\"] == identity(stdout)[\\\"sha256\\\"]\\n         and receipt[\\\"stderr_bytes\\\"] == len(stderr) and receipt[\\\"stderr_sha256\\\"] == identity(stderr)[\\\"sha256\\\"]\\n         and stderr == b\\\"\\\", \\\"both full original streams agree with their original receipt\\\")\\n    report_raw, report_fact = whole(paths[\\\"child\\\"] / \\\"report.json\\\", maximum=MAX_REPORT)\\n    value = decode(report_raw)\\n    need(value[\\\"schema\\\"] == SCHEMA + \\\".child\\\" and value[\\\"status\\\"] == CHILD_STATUS\\n         and exact_value(value[\\\"case\\\"], case) and value[\\\"expected_outcome\\\"] == case[\\\"outcome\\\"]\\n         and value[\\\"validator_call_count\\\"] == 1 and value[\\\"primary_present\\\"] is False\\n         and value[\\\"complete_retention_errors\\\"] == []\\n         and exact_value(value[\\\"complete_original_record_pin\\\"], actual_record_pin),\\n         \\\"one actual final-validator call and complete successful SOURCE child report\\\")\\n    for name, expected in empty_authority().items():\\n        need(value[name] is expected, \\\"exact child SOURCE-only boundary \\\" + name)\\n    initial, final = value[\\\"complete_original_process_before\\\"], value[\\\"complete_original_process_after\\\"]\\n    need(exact_value(initial, final) and initial[\\\"environment\\\"] == custody.BASE_ENVIRONMENT == BASE\\n         and initial[\\\"pid\\\"] == receipt[\\\"pid\\\"] and initial[\\\"ppid\\\"] == os.getpid()\\n         and initial[\\\"argv\\\"] == argv and initial[\\\"cwd\\\"] == cwd\\n         and initial[\\\"python\\\"] == custody.identity(argv[0])\\n         and initial[\\\"script\\\"] == custody.identity(root / SELF_PATH)\\n         and initial[\\\"python_runtime\\\"][\\\"implementation\\\"] == \\\"cpython\\\"\\n         and initial[\\\"python_runtime\\\"][\\\"version\\\"] == [3, 12],\\n         \\\"complete original actual-process custody independently agrees with the stopped child\\\")\\n    reference_flags = argv[1:3] == [\\\"-I\\\", \\\"-B\\\"]\\n    need(initial[\\\"flags\\\"] == flags_for(reference_flags)\\n         and value[\\\"actual_flags\\\"] == initial[\\\"flags\\\"], \\\"actual original isolated interpreter flag contract\\\")\\n    tracked = receipt[\\\"tracked_processes\\\"]\\n    need(len(tracked) == 1 and tracked[0][\\\"pid\\\"] == receipt[\\\"pid\\\"]\\n         and tracked[0][\\\"ppid\\\"] == os.getpid() and type(tracked[0][\\\"start_ticks\\\"]) is int\\n         and tracked[0][\\\"start_ticks\\\"] > 0, \\\"the one exact actual child was tracked by the original supervisor\\\")\\n    expected_summary = dict(status=CHILD_STATUS, case=case[\\\"name\\\"], report=report_fact[\\\"identity\\\"],\\n                            actual_native=False, actual_Torch=False)\\n    need(stdout == (json.dumps(expected_summary, sort_keys=True, allow_nan=False) + \\\"\\\\n\\\").encode(\\\"utf-8\\\"),\\n         \\\"entire original stdout is the actual complete-child-report summary\\\")\\n    if case[\\\"outcome\\\"] == \\\"ACCEPT\\\":\\n        need(value[\\\"accepted\\\"] is True and \\\"complete_expected_rejection\\\" not in value,\\n             \\\"actual positive validator accepted without a rejection\\\")\\n        verified = value[\\\"complete_verified_context\\\"]\\n        checked_binding(verified, CHILD_ROLE, context, declaration[\\\"programs\\\"][\\\"controls\\\"], sources, False)\\n        need(verified[\\\"consumer\\\"][\\\"process\\\"][\\\"pid\\\"] == receipt[\\\"pid\\\"]\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"parent_pid\\\"] == os.getpid()\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"argv\\\"] == argv\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"cwd\\\"] == cwd\\n             and verified[\\\"producer\\\"][\\\"process\\\"][\\\"pid\\\"] == os.getpid(),\\n             \\\"positive full actual parent and child relationship\\\")\\n    else:\\n        need(value[\\\"accepted\\\"] is False and \\\"complete_verified_context\\\" not in value\\n             and value[\\\"complete_expected_rejection\\\"][\\\"type\\\"] == \\\"ValueError\\\"\\n             and value[\\\"complete_expected_rejection\\\"][\\\"message\\\"] == EXPECTED_ERRORS[case[\\\"kind\\\"]],\\n             \\\"the precise intended actual final-validator refusal\\\")\\n    return dict(complete_original_supervisor=saved, complete_original_supervisor_file=runner_fact,\\n                complete_stdout=stdout_fact, complete_stderr=stderr_fact,\\n                complete_child_report=report_fact, complete_child_value=value)\\n\\n\\n\"")
STOPPED_VERIFIER_AFTER = json.loads("\"def verify_stopped_child_after_parent(case, paths, receipt, argv, cwd, actual_record_pin,\\n                         root, declaration, sources, custody, context, original_parent_pid):\\n    runner_raw, runner_fact = whole(paths[\\\"runner\\\"] / \\\"runner.json\\\", maximum=1 << 20)\\n    saved = decode(runner_raw)\\n    need(exact_value(saved, receipt), \\\"entire saved original supervisor result\\\")\\n    stdout, stdout_fact = whole(paths[\\\"runner\\\"] / \\\"runner.stdout\\\", maximum=1 << 20)\\n    stderr, stderr_fact = whole(paths[\\\"runner\\\"] / \\\"runner.stderr\\\", maximum=1 << 20)\\n    need(receipt[\\\"argv\\\"] == argv and receipt[\\\"timeout_seconds\\\"] == CHILD_TIMEOUT\\n         and receipt[\\\"started\\\"] is True and receipt[\\\"exit_code\\\"] == 0\\n         and receipt[\\\"stdout_EOF\\\"] is receipt[\\\"stderr_EOF\\\"] is True\\n         and receipt[\\\"forced_cleanup\\\"] is False and receipt.get(\\\"timed_out\\\", False) is False\\n         and \\\"execution_error\\\" not in receipt and receipt[\\\"stderr_mirrored\\\"] is False\\n         and receipt[\\\"cleanup_errors\\\"] == receipt[\\\"running_descendants_after_cleanup\\\"] ==\\n             receipt[\\\"terminated_process_groups\\\"] == []\\n         and receipt[\\\"termination_method\\\"] == \\\"exact-PID-starttime-and-pidfd-signals\\\",\\n         \\\"original bounded supervisor completed with zero exit, both EOF and no cleanup errors\\\")\\n    need(receipt[\\\"stdout_bytes\\\"] == len(stdout) and receipt[\\\"stdout_sha256\\\"] == identity(stdout)[\\\"sha256\\\"]\\n         and receipt[\\\"stderr_bytes\\\"] == len(stderr) and receipt[\\\"stderr_sha256\\\"] == identity(stderr)[\\\"sha256\\\"]\\n         and stderr == b\\\"\\\", \\\"both full original streams agree with their original receipt\\\")\\n    report_raw, report_fact = whole(paths[\\\"child\\\"] / \\\"report.json\\\", maximum=MAX_REPORT)\\n    value = decode(report_raw)\\n    need(value[\\\"schema\\\"] == SCHEMA + \\\".child\\\" and value[\\\"status\\\"] == CHILD_STATUS\\n         and exact_value(value[\\\"case\\\"], case) and value[\\\"expected_outcome\\\"] == case[\\\"outcome\\\"]\\n         and value[\\\"validator_call_count\\\"] == 1 and value[\\\"primary_present\\\"] is False\\n         and value[\\\"complete_retention_errors\\\"] == []\\n         and exact_value(value[\\\"complete_original_record_pin\\\"], actual_record_pin),\\n         \\\"one actual final-validator call and complete successful SOURCE child report\\\")\\n    for name, expected in empty_authority().items():\\n        need(value[name] is expected, \\\"exact child SOURCE-only boundary \\\" + name)\\n    initial, final = value[\\\"complete_original_process_before\\\"], value[\\\"complete_original_process_after\\\"]\\n    need(exact_value(initial, final) and initial[\\\"environment\\\"] == custody.BASE_ENVIRONMENT == BASE\\n         and initial[\\\"pid\\\"] == receipt[\\\"pid\\\"] and initial[\\\"ppid\\\"] == original_parent_pid\\n         and initial[\\\"argv\\\"] == argv and initial[\\\"cwd\\\"] == cwd\\n         and initial[\\\"python\\\"] == custody.identity(argv[0])\\n         and initial[\\\"script\\\"] == custody.identity(root / SELF_PATH)\\n         and initial[\\\"python_runtime\\\"][\\\"implementation\\\"] == \\\"cpython\\\"\\n         and initial[\\\"python_runtime\\\"][\\\"version\\\"] == [3, 12],\\n         \\\"complete original actual-process custody independently agrees with the stopped child\\\")\\n    reference_flags = argv[1:3] == [\\\"-I\\\", \\\"-B\\\"]\\n    need(initial[\\\"flags\\\"] == flags_for(reference_flags)\\n         and value[\\\"actual_flags\\\"] == initial[\\\"flags\\\"], \\\"actual original isolated interpreter flag contract\\\")\\n    tracked = receipt[\\\"tracked_processes\\\"]\\n    need(len(tracked) == 1 and tracked[0][\\\"pid\\\"] == receipt[\\\"pid\\\"]\\n         and tracked[0][\\\"ppid\\\"] == original_parent_pid and type(tracked[0][\\\"start_ticks\\\"]) is int\\n         and tracked[0][\\\"start_ticks\\\"] > 0, \\\"the one exact actual child was tracked by the original supervisor\\\")\\n    expected_summary = dict(status=CHILD_STATUS, case=case[\\\"name\\\"], report=report_fact[\\\"identity\\\"],\\n                            actual_native=False, actual_Torch=False)\\n    need(stdout == (json.dumps(expected_summary, sort_keys=True, allow_nan=False) + \\\"\\\\n\\\").encode(\\\"utf-8\\\"),\\n         \\\"entire original stdout is the actual complete-child-report summary\\\")\\n    if case[\\\"outcome\\\"] == \\\"ACCEPT\\\":\\n        need(value[\\\"accepted\\\"] is True and \\\"complete_expected_rejection\\\" not in value,\\n             \\\"actual positive validator accepted without a rejection\\\")\\n        verified = value[\\\"complete_verified_context\\\"]\\n        checked_binding(verified, CHILD_ROLE, context, declaration[\\\"programs\\\"][\\\"controls\\\"], sources, False)\\n        need(verified[\\\"consumer\\\"][\\\"process\\\"][\\\"pid\\\"] == receipt[\\\"pid\\\"]\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"parent_pid\\\"] == original_parent_pid\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"argv\\\"] == argv\\n             and verified[\\\"consumer\\\"][\\\"process\\\"][\\\"cwd\\\"] == cwd\\n             and verified[\\\"producer\\\"][\\\"process\\\"][\\\"pid\\\"] == original_parent_pid,\\n             \\\"positive full actual parent and child relationship\\\")\\n    else:\\n        need(value[\\\"accepted\\\"] is False and \\\"complete_verified_context\\\" not in value\\n             and value[\\\"complete_expected_rejection\\\"][\\\"type\\\"] == \\\"ValueError\\\"\\n             and value[\\\"complete_expected_rejection\\\"][\\\"message\\\"] == EXPECTED_ERRORS[case[\\\"kind\\\"]],\\n             \\\"the precise intended actual final-validator refusal\\\")\\n    return dict(complete_original_supervisor=saved, complete_original_supervisor_file=runner_fact,\\n                complete_stdout=stdout_fact, complete_stderr=stderr_fact,\\n                complete_child_report=report_fact, complete_child_value=value)\\n\\n\\n\"")
STOPPED_VERIFIER_BEFORE_IDENTITY = json.loads("{\"blob_sha\":\"1fa53cdee7a45d9d74f81558af3abc1207f2fe7b\",\"bytes\":5250,\"sha256\":\"8396dfa3c661b31fb2246426ec2809a4cf407011e24fa7f187826216d4f38561\"}")
STOPPED_VERIFIER_AFTER_IDENTITY = json.loads("{\"blob_sha\":\"2b6c100e1dfebb99ce11da892815fabb1dc245ff\",\"bytes\":5316,\"sha256\":\"73005a4b5c8da7a5cac784484283e8f1a559b5c4017f0531b088651e7d40c1ed\"}")

def need(condition, message):
    if not condition:
        raise ValueError("context SOURCE: " + message)


def exact_value(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(exact_value(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(exact_value(a, b) for a, b in zip(left, right))
    return left == right


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("context SOURCE: non-finite JSON constant")
    need(type(raw) is bytes, "whole JSON bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def encode(value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    need(exact_value(decode(raw), value), "complete JSON-native exact type and value round trip")
    return raw


def checked_pin(pin, absolute):
    need(type(pin) is dict and set(pin) == PIN_FIELDS and type(pin["path"]) is str,
         "closed four-field source pin")
    path = PurePosixPath(pin["path"])
    need(path.parts and path.is_absolute() is absolute and str(path) == pin["path"]
         and all(part not in ("", ".", "..") for part in path.parts),
         "exact canonical source pin path")
    need(type(pin["bytes"]) is int and 0 < pin["bytes"] <= MAX_FILE, "complete positive source byte count")
    for key, size in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[key]) is str and len(pin[key]) == size
             and all(char in "0123456789abcdef" for char in pin[key]), "complete source identity")
    return copy.deepcopy(pin)


def whole(path, expected=None, maximum=MAX_FILE):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete regular path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= maximum, "one whole bounded regular file")
    first = {key: getattr(before, key) for key in STAT_FIELDS}
    with path.open("rb") as stream:
        opened = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
        raw = stream.read(before.st_size + 1)
        eof = stream.read(1)
        closed = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
    after = {key: getattr(path.lstat(), key) for key in STAT_FIELDS}
    need(first == opened == closed == after and len(raw) == before.st_size and eof == b"",
         "complete EOF and unchanged physical file")
    actual = identity(raw)
    if expected is not None:
        need(type(expected) is dict and set(expected) == PIN_FIELDS
             and expected["path"] == str(path)
             and exact_value(actual, {key: expected[key] for key in actual}),
             "whole fixed source identity and path")
    return raw, dict(path=str(path), identity=actual, stat=first)


def source_module(root, pin, name):
    pin = checked_pin(pin, False)
    path = root / pin["path"]
    raw, fact = whole(path, dict(pin, path=str(path)))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, fact


def directory_stat(path):
    value = path.lstat()
    need(stat.S_ISDIR(value.st_mode) and value.st_uid == os.getuid()
         and not path.is_symlink() and path.resolve(strict=True) == path,
         "one canonical owned stopped SOURCE directory")
    return {name: getattr(value, name) for name in STAT_FIELDS}


def finite_tree(output, files, directories):
    def failed(error):
        raise error
    observed_files, observed_directories = set(), {}
    for parent, child_dirs, child_files in os.walk(output, topdown=True, onerror=failed, followlinks=False):
        parent = Path(parent)
        relative = parent.relative_to(output).as_posix()
        need(relative in directories and relative not in observed_directories,
             "exact finite stopped SOURCE directory")
        observed_directories[relative] = directory_stat(parent)
        child_dirs.sort()
        child_files.sort()
        for name in child_dirs:
            directory_stat(parent / name)
        for name in child_files:
            path = parent / name
            name = path.relative_to(output).as_posix()
            info = path.lstat()
            need(name in files and name not in observed_files
                 and stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and not path.is_symlink(),
                 "only complete known ordinary stopped SOURCE outputs")
            observed_files.add(name)
    need(observed_files == files and set(observed_directories) == directories,
         "entire369-file124-directory stopped SOURCE population")
    return observed_directories


def historical_process(value):
    need(type(value) is dict and set(value) == {
        "pid", "parent_pid", "start_ticks", "cwd", "executable", "argv"},
        "closed saved original producer process")
    need(type(value["pid"]) is type(value["parent_pid"]) is type(value["start_ticks"]) is int
         and value["pid"] > 1 and value["parent_pid"] >= 1 and value["start_ticks"] > 0
         and type(value["argv"]) is list and len(value["argv"]) >= 5
         and all(type(part) is str and part and "\0" not in part for part in value["argv"]),
         "exact complete historical process fields without a new-reader PID")
    for key in ("cwd", "executable"):
        path = Path(value[key])
        need(path.is_absolute() and path.resolve(strict=True) == path,
             "canonical saved original process path")
    return value


def historical_fact(value, path, expected):
    need(type(value) is dict and set(value) == {"path", "identity", "stat"}
         and value["path"] == str(path) and exact_value(value["identity"], expected),
         "complete original physical receipt and exact original bytes")
    info = value["stat"]
    need(type(info) is dict and set(info) == set(STAT_FIELDS)
         and all(type(number) is int for number in info.values())
         and stat.S_ISREG(info["st_mode"]) and info["st_nlink"] == 1
         and info["st_dev"] >= 0 and info["st_ino"] > 0 and info["st_size"] == expected["bytes"],
         "exact builtin original physical receipt fields")
    return value


def read_stopped_source(producer_root, source_output, *, current_context):
    """Read all stopped original SOURCE outputs; return no execution authority."""
    root, output = Path(producer_root), Path(source_output)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir()
         and not root.is_symlink() and output.is_absolute() and output.resolve(strict=True) == output,
         "canonical current producer root and complete stopped output")
    program_raw, program_fact = whole(root / CONTROL_PROGRAM["path"],
        dict(CONTROL_PROGRAM, path=str(root / CONTROL_PROGRAM["path"])))
    C, unused = source_module(root, CONTROL_PROGRAM, "complete_original_stopped_context_SOURCE")
    input_raw, input_fact = whole(root / CONTROL_INPUT["path"],
        dict(CONTROL_INPUT, path=str(root / CONTROL_INPUT["path"])))
    declaration = decode(input_raw)
    need(declaration["schema"] == C.INPUT_SCHEMA and declaration["status"] == C.INPUT_STATUS
         and declaration["namespace"] == C.PREFIX and declaration["source_only"] is True
         and exact_value(declaration["control_plan"], C.CONTROL_PLAN)
         and exact_value(declaration["programs"]["controls"], CONTROL_PROGRAM)
         and exact_value(declaration["programs"]["supervisor"], C.FIXED_SUPERVISOR)
         and exact_value(declaration["programs"]["custody"], C.FIXED_CUSTODY),
         "whole fixed31-control SOURCE declaration and original programs")
    need(type(current_context) is dict and set(current_context) == set(C.CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in current_context.values())
         and current_context["GITHUB_ACTIONS"] == "true"
         and re.fullmatch(r"[0-9a-f]{40}", current_context["GITHUB_SHA"]) is not None
         and re.fullmatch(r"[1-9][0-9]*", current_context["GITHUB_RUN_ID"]) is not None
         and re.fullmatch(r"[1-9][0-9]*", current_context["GITHUB_RUN_ATTEMPT"]) is not None,
         "all fourteen exact current public job fields")
    workspace, runner = Path(current_context["GITHUB_WORKSPACE"]), Path(current_context["RUNNER_TEMP"])
    need(workspace.is_absolute() and workspace.resolve(strict=True) == workspace
         and runner.is_absolute() and runner.resolve(strict=True) == runner
         and root == workspace / ".frontend"
         and output == Path(current_context["HIA_COMMON_SOURCE_DIR"]) / "supervised-context-source"
         and runner in output.parents and workspace not in output.parents,
         "exact current job producer and independent stopped SOURCE directory")
    head_raw, head_fact = whole(root / ".git/HEAD", maximum=128)
    need(head_raw == (current_context["GITHUB_SHA"] + "\n").encode("ascii"),
         "same detached current producer HEAD")
    facts, sources = {}, {}
    for role in ("bridge", "supervisor", "custody", "controls"):
        pin = C.checked_pin(declaration["programs"][role], False)
        absolute = dict(pin, path=str(root / pin["path"]))
        complete, fact = whole(absolute["path"], absolute)
        compile(complete, absolute["path"], "exec", dont_inherit=True, optimize=0)
        facts[role], sources[role] = fact, absolute
    facts["input"] = input_fact
    sources["input"] = dict(path=str(root / CONTROL_INPUT["path"]), **input_fact["identity"])
    B, unused = source_module(root, declaration["programs"]["bridge"], "original_bridge_for_stopped_data_only")
    custody, unused = source_module(root, declaration["programs"]["custody"], "original_custody_for_stopped_file_identities")
    need(exact_value(B.AUTHORITY, C.AUTHORITY) and B.BASE_ENVIRONMENT == C.BASE == custody.BASE_ENVIRONMENT,
         "original clean supervisor and no-authority bridge contract")
    need(program_raw.count(STOPPED_VERIFIER_BEFORE.encode("utf-8")) == 1
         and identity(STOPPED_VERIFIER_BEFORE.encode("utf-8")) == STOPPED_VERIFIER_BEFORE_IDENTITY
         and identity(STOPPED_VERIFIER_AFTER.encode("utf-8")) == STOPPED_VERIFIER_AFTER_IDENTITY,
         "complete original and narrowly derived stopped child validator")
    namespace = dict(C.__dict__)
    exec(compile(STOPPED_VERIFIER_AFTER, str(Path(__file__)) + ":complete-original-stopped-validator",
                 "exec", dont_inherit=True, optimize=0), namespace)
    verify_after_parent = namespace["verify_stopped_child_after_parent"]
    files, directories = {"report.json", "gate-summary.json"}, {"."}
    prefixes = []
    for ordinal, case in enumerate(C.CONTROL_PLAN, 1):
        prefix = "%02d-%s" % (ordinal, case["name"])
        prefixes.append(prefix)
        directories.update((prefix, prefix + "/runner", prefix + "/alternate-cwd"))
        for name in ("parent-context.json", "record-before-control.json", "record-pin.json",
                     "dynamic-probe.txt", "parent-verification.json", "original-child-command.json",
                     "control-result.json"):
            files.add(prefix + "/" + name)
        if case["kind"] != "parent":
            directories.add(prefix + "/child")
            for name in ("control-mutation.json", "runner/runner.json", "runner/runner.stdout",
                         "runner/runner.stderr", "child/report.json"):
                files.add(prefix + "/" + name)
    need(len(files) == 369 and len(directories) == 124, "complete fixed control artifact roster")
    before_directories = finite_tree(output, files, directories)
    raw_outputs, output_facts = {}, {}
    for name in sorted(files):
        raw_outputs[name], output_facts[name] = whole(output / name, maximum=MAX_REPORT)
    def json_file(name):
        value = decode(raw_outputs[name])
        need(encode(value) == raw_outputs[name], "complete canonical original JSON output " + name)
        return value
    def bound_fact(value, name):
        need(exact_value(value, output_facts[name]), "whole original output physical receipt " + name)
        return value
    report, summary = json_file("report.json"), json_file("gate-summary.json")
    need(report["schema"] == C.SCHEMA and report["status"] == C.STATUS
         and report["context_fields"] == C.CONTEXT_FIELDS
         and exact_value(report["current_public_context"], current_context)
         and exact_value(report["original_supervisor"], C.FIXED_SUPERVISOR)
         and exact_value(report["original_private_custody"], C.FIXED_CUSTODY)
         and exact_value(report["bridge"], declaration["programs"]["bridge"])
         and exact_value(report["complete_source_inputs_before"], facts)
         and exact_value(report["complete_source_inputs_after"], facts),
         "complete actual same-job main SOURCE report and every fixed source fact")
    expected_counts = dict(control_count=31, positive_count=3, rejection_count=28,
        actual_supervised_child_count=30, actual_completed_validator_child_count=30,
        actual_typed_record_refusal_count=10, passed_controls=31, per_child_timeout_seconds=15)
    for name, number in expected_counts.items():
        need(type(report[name]) is int and report[name] == number, "exact actual SOURCE count " + name)
    for name in ("actual_CPython", "actual_file_IO", "all_controls_passed",
                 "original_supervisor_function_body_unchanged", "original_private_actual_process_function_body_unchanged"):
        need(report[name] is True, "whole actual SOURCE positive boundary " + name)
    for name in ("primary_present", "private_begin_called", "torch_imported", "environment_modified"):
        need(report[name] is False, "whole actual SOURCE refusal boundary " + name)
    need(report["complete_retention_errors"] == [] and "complete_primary" not in report,
         "complete original SOURCE retention and primary error absence")
    for name, value in C.empty_authority().items():
        need(report[name] is value, "complete SOURCE-only authority boundary " + name)
    expected_summary = dict(schema=C.SCHEMA + ".gate", status=C.STATUS,
        complete_report=output_facts["report.json"], source_input=sources["input"],
        bridge=declaration["programs"]["bridge"], controls=31, positive_controls=3,
        rejection_controls=28, actual_original_supervisor_children=30,
        actual_completed_validator_children=30, actual_typed_record_refusals=10,
        actual_CPython=True, actual_file_IO=True, all_controls_passed=True, primary_present=False,
        complete_retention_errors=[], original_supervisor=C.FIXED_SUPERVISOR,
        original_private_custody=C.FIXED_CUSTODY, current_public_context=current_context, **C.empty_authority())
    need(exact_value(summary, expected_summary), "every complete actual gate-summary field")
    need(type(report["controls"]) is list and len(report["controls"]) == 31,
         "all original complete31 control rows")
    producer = None
    complete_controls = []
    original_probe = b"complete context SOURCE dynamic file\n"
    for ordinal, case in enumerate(C.CONTROL_PLAN, 1):
        prefix, row = prefixes[ordinal-1], report["controls"][ordinal-1]
        directory = output / prefix
        parent_case = case["kind"] == "parent"
        need(row["ordinal"] == ordinal and type(row["ordinal"]) is int
             and row["name"] == case["name"] and row["kind"] == case["kind"]
             and row["status"] == "PASS" and row["expected_outcome"] == case["outcome"]
             and row["complete_retention_errors"] == [] and "complete_primary" not in row
             and exact_value(row["complete_source_inputs_after"], facts),
             "complete ordered actual SOURCE control")
        bound_fact(row["complete_control_result"], prefix + "/control-result.json")
        need(exact_value(json_file(prefix + "/control-result.json"),
                         {key:value for key,value in row.items() if key != "complete_control_result"}),
             "entire control-result equals the row before its own physical receipt")
        details = row["details"]
        for field, name in (("complete_original_record_copy", "record-before-control.json"),
                            ("complete_parent_verification", "parent-verification.json"),
                            ("original_child_command", "original-child-command.json"),
                            ("retained_record_after_control", "parent-context.json")):
            bound_fact(details[field], prefix + "/" + name)
        before_raw = raw_outputs[prefix + "/record-before-control.json"]
        original_record = json_file(prefix + "/record-before-control.json")
        initial_pin = dict(path=str(directory / "parent-context.json"), **identity(before_raw))
        need(exact_value(details["record_pin"], initial_pin), "whole original pre-mutation record pin")
        historical_fact(details["record_at_creation"], directory / "parent-context.json", identity(before_raw))
        need(stat.S_IMODE(details["record_at_creation"]["stat"]["st_mode"]) == 0o444,
             "original parent record created readonly")
        need(type(original_record) is dict and set(original_record) == {
            "schema","purpose","record_path","producer_root","producer_pin","producer",
            "selected_context_fields","sources","children","authority","actual_environment_modified",
            "unselected_parent_environment_retained","original_supervisor_unchanged"}
             and original_record["schema"] == B.SCHEMA and original_record["purpose"] == C.PURPOSE
             and original_record["record_path"] == initial_pin["path"]
             and original_record["producer_root"] == str(root)
             and exact_value(original_record["producer_pin"], CONTROL_PROGRAM)
             and original_record["selected_context_fields"] == C.CONTEXT_FIELDS
             and exact_value(original_record["authority"], C.AUTHORITY)
             and original_record["actual_environment_modified"] is False
             and original_record["unselected_parent_environment_retained"] is False
             and original_record["original_supervisor_unchanged"] is True,
             "complete original parent record scope and zero authority")
        source_facts = {name:dict(pin=pin, fact=facts[name]) for name,pin in sources.items()}
        need(exact_value(original_record["sources"], source_facts),
             "all five complete original source roles and still-current physical facts")
        current_producer = original_record["producer"]
        need(type(current_producer) is dict and set(current_producer) == {"process","program","interpreter","context"}
             and exact_value(current_producer["context"], current_context)
             and exact_value(current_producer["program"], program_fact),
             "whole original actual producer source and current fourteen fields")
        process = historical_process(current_producer["process"])
        need(process["cwd"] == str(root) and process["argv"][1:4] == ["-I","-S","-B"],
             "saved original isolated SOURCE producer cwd and flags")
        parent_script = Path(process["argv"][4])
        if not parent_script.is_absolute():
            parent_script = root / parent_script
        need(parent_script.resolve(strict=True) == root / CONTROL_PROGRAM["path"]
             and process["argv"][5:] == ["parent","--repository",str(root),"--input",
                 str(root / CONTROL_INPUT["path"]),"--input-sha256",CONTROL_INPUT["sha256"],
                 "--output",str(output)],
             "entire original producer command binds current source/input/output")
        interpreter_raw, interpreter_fact = whole(process["executable"])
        need(exact_value(current_producer["interpreter"], interpreter_fact),
             "whole original actual producer interpreter")
        if producer is None:
            producer = copy.deepcopy(current_producer)
        else:
            need(exact_value(current_producer, producer), "one complete actual original producer across31 controls")
        reference = case["kind"] == "reference-positive"
        child_case = C.CONTROL_PLAN[1]["name"] if parent_case else case["name"]
        template_argv = [process["executable"], *(["-I","-B"] if reference else ["-I","-S","-B"]),
            str(root / CONTROL_PROGRAM["path"]),"child","--repository",str(root),"--input",
            str(root / CONTROL_INPUT["path"]),"--input-sha256",CONTROL_INPUT["sha256"],
            "--output",str(directory/"child"),"--case",child_case,
            "--record",str(directory/"parent-context.json"),"--record-sha256",C.RECORD_TOKEN,
            "--record-pin-file",str(directory/"record-pin.json"),"--record-pin-file-sha256",C.FILE_TOKEN+"record_pin}",
            "--probe-file",str(directory/"dynamic-probe.txt"),"--probe-file-sha256",C.FILE_TOKEN+"probe}"]
        template = dict(role=C.CHILD_ROLE, argv=template_argv, cwd=str(root), program="controls",
            dynamic_files=dict(record_pin=str(directory/"record-pin.json"),probe=str(directory/"dynamic-probe.txt")))
        need(exact_value(original_record["children"], [template])
             and exact_value(details["child_template"], template)
             and exact_value(details["current_public_context"], current_context),
             "whole exact original child template without new process intent")
        parent_verified = json_file(prefix + "/parent-verification.json")
        expected_parent = dict(schema=B.SCHEMA+".verified", status="PASS_ACTUAL_PARENT_CONTEXT_ONLY",
            context=current_context, record=dict(pin=initial_pin,fact=details["record_at_creation"]),
            producer=current_producer, consumer=dict(current_producer,initial_environment=None),
            role="parent", sources=source_facts, child_template=None, authority=C.AUTHORITY)
        need(exact_value(parent_verified, expected_parent), "entire originally verified parent proof")
        command = json_file(prefix + "/original-child-command.json")
        need(exact_value(command, details["complete_command_value"]), "complete original child_command value")
        original_sidecar_identity = identity(C.encode(initial_pin))
        replacements = {C.RECORD_TOKEN:initial_pin["sha256"],
            C.FILE_TOKEN+"record_pin}":original_sidecar_identity["sha256"],
            C.FILE_TOKEN+"probe}":identity(original_probe)["sha256"]}
        original_argv = [replacements.get(value,value) for value in template_argv]
        need(type(command) is dict and set(command) == {"argv","cwd","role","record","dynamic_files"}
             and command["argv"] == original_argv and command["cwd"] == str(root)
             and command["role"] == C.CHILD_ROLE and exact_value(command["record"], initial_pin)
             and set(command["dynamic_files"]) == {"record_pin","probe"},
             "whole original expanded command and two exact late files")
        historical_fact(command["dynamic_files"]["record_pin"], directory/"record-pin.json", original_sidecar_identity)
        historical_fact(command["dynamic_files"]["probe"], directory/"dynamic-probe.txt", identity(original_probe))
        original = copy.deepcopy(original_record)
        kind = case["kind"]
        if kind == "record-context":
            original["producer"]["context"]["GITHUB_RUN_ID"] += "0"
        elif kind.startswith("typed-"):
            target = original
            for part in case["mutation_path"][:-1]:
                target = target[part]
            integer = target[case["mutation_path"][-1]]
            need(type(integer) is int and abs(integer) <= 2**53, "exact original typed-control integer")
            target[case["mutation_path"][-1]] = float(integer)
        record_raw = raw_outputs[prefix + "/parent-context.json"]
        need(record_raw == C.encode(original), "complete retained original or precisely intended mutant record")
        actual_pin = dict(path=str(directory/"parent-context.json"), **identity(record_raw))
        need(exact_value(json_file(prefix + "/record-pin.json"), actual_pin)
             and stat.S_IMODE(output_facts[prefix+"/parent-context.json"]["stat"]["st_mode"]) == 0o444,
             "complete late actual record pin and restored readonly final node")
        expected_probe = original_probe + (b"changed after exact child_command\n" if kind == "dynamic-changed" else b"")
        need(raw_outputs[prefix+"/dynamic-probe.txt"] == expected_probe,
             "entire original or precisely changed dynamic probe")
        cleanup = details["complete_negative_fixture_cleanup"]
        need(type(cleanup) is list and len(cleanup) == (1 if kind in ("record-writable","record-hardlink","record-symlink") else 0),
             "only three declared temporary negative fixtures require cleanup")
        need(not os.path.lexists(directory/"record-hardlink.json") and not os.path.lexists(directory/"record-symlink.json"),
             "no temporary negative hardlink or symlink retained outside the original control contract")
        if parent_case:
            need(row["actual_child_launched"] is False and details["actual_child_launched"] is False,
                 "original parent-only positive never spawns")
            for role,name in (("runner","runner/runner.json"),("stdout","runner/runner.stdout"),
                              ("stderr","runner/runner.stderr"),("child","child/report.json")):
                need(exact_value(details["complete_stopped_outputs"][role],
                     dict(state="MISSING",path=str(directory/name))), "explicit missing parent-only child output")
            mutation = None
        else:
            mutation = json_file(prefix+"/control-mutation.json")
            bound_fact(details["controlled_mutation"], prefix+"/control-mutation.json")
            need(details["actual_child_spawn_attempted"] is details["actual_child_launched"] is True,
                 "every one of the thirty actual original child processes launched")
            argv, cwd, changes = list(original_argv), str(root), []
            if kind == "argv-changed":
                argv += ["--extra-argv","explicit-invalid-SOURCE-extra"]
                changes = [dict(operation="append",values=["--extra-argv","explicit-invalid-SOURCE-extra"])]
            elif kind == "cwd-changed":
                cwd = str(directory/"alternate-cwd")
            elif kind == "flags-changed":
                del argv[2]
                changes = [dict(operation="remove",position=2,value="-S")]
            elif kind == "record-context" or kind.startswith("typed-"):
                for option,replacement in (("--record-sha256",actual_pin["sha256"]),
                        ("--record-pin-file-sha256",output_facts[prefix+"/record-pin.json"]["identity"]["sha256"])):
                    index = argv.index(option)+1
                    changes.append(dict(option=option,before=argv[index],after=replacement))
                    argv[index] = replacement
            expected_mutation = dict(kind=kind,parameter_only=True,record_before=initial_pin,
                argv_changes=changes,fixed_sources_modified=False,environment_modified=False,
                intentional_mutation=kind not in ("native-positive","reference-positive"),
                record_after=actual_pin,actual_spawn_argv=argv,actual_spawn_cwd=cwd)
            if kind == "record-writable":
                need(cleanup[0]["kind"] == "mode" and cleanup[0]["path"] == initial_pin["path"]
                     and exact_value(cleanup[0]["after"], output_facts[prefix+"/parent-context.json"]["stat"])
                     and stat.S_IMODE(cleanup[0]["before"]["st_mode"]) == 0o644,
                     "complete original writable-record cleanup receipt")
                expected_mutation.update(parameter_only=False,mode_before=details["record_at_creation"]["stat"],
                                         mode_after=cleanup[0]["before"])
            elif kind in ("record-hardlink","record-symlink"):
                alias = directory / ("record-hardlink.json" if kind == "record-hardlink" else "record-symlink.json")
                item = cleanup[0]
                need(item["kind"] == ("hardlink" if kind == "record-hardlink" else "symlink")
                     and item["path"] == str(alias) and item["remaining"] is False
                     and all(type(value) is int for value in item["before"].values())
                     and set(item["before"]) == set(STAT_FIELDS),
                     "complete original removed negative alias receipt")
                if kind == "record-hardlink":
                    need(stat.S_ISREG(item["before"]["st_mode"]) and item["before"]["st_nlink"] == 2
                         and item["before"]["st_ino"] == details["record_at_creation"]["stat"]["st_ino"]
                         and item["before"]["st_dev"] == details["record_at_creation"]["stat"]["st_dev"],
                         "exact controlled hardlink identity and count")
                else:
                    need(stat.S_ISLNK(item["before"]["st_mode"])
                         and item["link_text"] == initial_pin["path"]
                         and item["before"]["st_size"] == len(os.fsencode(item["link_text"])),
                         "exact controlled symlink text and size")
                expected_mutation.update(parameter_only=False,alias=str(alias),aliased_stat=item["before"])
                if kind == "record-symlink":
                    expected_mutation["link_text"] = initial_pin["path"]
            elif kind == "dynamic-changed":
                expected_mutation.update(parameter_only=False,probe_before=command["dynamic_files"]["probe"],
                                         probe_after=output_facts[prefix+"/dynamic-probe.txt"])
            elif kind == "cwd-changed":
                expected_mutation["cwd_change"] = dict(before=str(root),after=cwd)
            elif kind == "record-context" or kind.startswith("typed-"):
                location = ["producer","context","GITHUB_RUN_ID"] if kind == "record-context" else case["mutation_path"]
                prior, after = original_record, original
                for part in location:
                    prior, after = prior[part], after[part]
                expected_mutation.update(parameter_only=False,exact_mutation_path=location,
                    before_value=prior,after_value=after,before_type=type(prior).__name__,after_type=type(after).__name__,
                    whole_record_before=details["record_at_creation"],
                    whole_record_after=output_facts[prefix+"/parent-context.json"],complete_new_record_pin=actual_pin,
                    complete_new_pin_descriptor=output_facts[prefix+"/record-pin.json"],
                    negative_command_rebound_to_actual_mutant_bytes=True)
            need(exact_value(mutation, expected_mutation), "every original mutation field and exact spawn command")
            paths = dict(record=directory/"parent-context.json",record_pin=directory/"record-pin.json",
                probe=directory/"dynamic-probe.txt",child=directory/"child",runner=directory/"runner",
                alternate_cwd=directory/"alternate-cwd")
            receipt = json_file(prefix+"/runner/runner.json")
            checked = verify_after_parent(case, paths, receipt, argv, cwd, actual_pin,
                root, declaration, sources, custody, current_context, producer["process"]["pid"])
            for name,value in checked.items():
                need(exact_value(details[name], value), "full original stopped child readback " + name)
            child = checked["complete_child_value"]
            need(exact_value(child["complete_source_inputs_after"], facts),
                 "every child source still equals complete actual current source inputs")
            arguments = types.SimpleNamespace(repository=root,record=paths["record"])
            supplied, kwargs = C.child_arguments(case, arguments, actual_pin, CONTROL_PROGRAM, sources)
            expected_arguments = dict(record_pin=supplied,producer_root=str(kwargs["producer_root"]),
                producer_pin=kwargs["producer_pin"],purpose=kwargs["purpose"],sources=kwargs["sources"],role=kwargs["role"])
            need(exact_value(child["complete_verifier_arguments"], expected_arguments),
                 "entire original actual verifier arguments including every intended refusal mutation")
            bound_fact(child["complete_record_pin_descriptor"],prefix+"/record-pin.json")
            for role,name in (("runner","runner/runner.json"),("stdout","runner/runner.stdout"),
                              ("stderr","runner/runner.stderr"),("child","child/report.json")):
                retained = dict(state="WHOLE_FILE_RETAINED",fact=output_facts[prefix+"/"+name])
                if role == "runner":
                    retained["value"] = receipt
                need(exact_value(details["complete_stopped_outputs"][role], retained),
                     "complete original stopped-output retention " + role)
            if case["outcome"] == "ACCEPT":
                verified = child["complete_verified_context"]
                child_process = historical_process(verified["consumer"]["process"])
                tracked = receipt["tracked_processes"][0]
                need(child_process["start_ticks"] == tracked["start_ticks"]
                     and child_process["pid"] != producer["process"]["pid"]
                     and child_process["start_ticks"] >= producer["process"]["start_ticks"]
                     and exact_value(verified["producer"], producer)
                     and exact_value(verified["record"], expected_parent["record"])
                     and exact_value(verified["sources"], source_facts),
                     "complete independent original parent/child start-time and whole source relationship")
                expected_child = dict(expected_parent,consumer=dict(process=child_process,
                    program=facts["controls"],interpreter=interpreter_fact,initial_environment=C.BASE),
                    role=C.CHILD_ROLE,child_template=dict(template=template,expanded_argv=argv,
                    complete_dynamic_files=command["dynamic_files"]))
                need(exact_value(verified, expected_child), "entire accepted original bridge child witness")
        complete_controls.append(dict(ordinal=ordinal,name=case["name"],kind=case["kind"],
            complete_control_result=output_facts[prefix+"/control-result.json"],
            original_record=original_record,current_record=original,parent_verification=parent_verified,
            original_command=command,controlled_mutation=mutation,original_stopped_parent_PID=producer["process"]["pid"]))
    after_sources = C.recheck_inputs(sources, facts)
    after_directories = finite_tree(output, files, directories)
    need(exact_value(after_directories,before_directories), "all complete stopped SOURCE directories unchanged")
    for name in sorted(files):
        after_raw,after_fact = whole(output/name, maximum=MAX_REPORT)
        need(after_raw == raw_outputs[name] and exact_value(after_fact,output_facts[name]),
             "every complete stopped SOURCE file unchanged after full semantic readback " + name)
    return dict(schema=READER_SCHEMA,status=READER_STATUS,current_public_context=copy.deepcopy(current_context),
        producer_process=producer["process"],producer_program=producer["program"],
        producer_interpreter=producer["interpreter"],producer_detached_HEAD=head_fact,
        source_input=CONTROL_INPUT,source_program=CONTROL_PROGRAM,
        complete_source_inputs=facts,complete_source_inputs_after=after_sources,
        original_main_report=dict(fact=output_facts["report.json"],value=report),
        original_gate_summary=dict(fact=output_facts["gate-summary.json"],value=summary),
        complete_control_readbacks=complete_controls,
        complete_output_inventory=[dict(relative=name,fact=output_facts[name]) for name in sorted(files)],
        complete_directory_inventory=[dict(relative=name,stat=before_directories[name]) for name in sorted(directories)],
        complete_files=369,complete_directories=124,controls=31,positive_controls=3,rejection_controls=28,
        complete_original_supervisor_children=30,complete_original_validator_children=30,
        complete_original_typed_record_refusals=10,before_after_all_files_equal=True,
        original_parent_required_live=False,new_reader_PID_substituted_for_original_parent=False,
        original_stopped_child_validator_derivation=dict(before=STOPPED_VERIFIER_BEFORE_IDENTITY,
                                                         after=STOPPED_VERIFIER_AFTER_IDENTITY),
        actual_CPython=True,actual_file_IO=True,**C.empty_authority())
