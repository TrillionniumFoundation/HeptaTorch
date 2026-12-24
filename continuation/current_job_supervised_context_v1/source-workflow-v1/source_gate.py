#!/usr/bin/env python3
"""Run only the real supervised-context SOURCE controls and read stopped evidence."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/current_job_supervised_context_v1/source-workflow-v1/"
SELF_PATH = PREFIX + "source_gate.py"
INPUT_PATH = PREFIX + "workflow-input.json"
CONTEXT_FIELDS = ["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP","HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"]
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
MAX_FILE = 64 * 1024 * 1024
MAX_REPORT = 16 * 1024 * 1024
SOURCE_LIMIT = 8 * 1024 * 1024
PARENT_TIMEOUT = 900
STATUS = "PASS_ACTUAL_STOPPED_SUPERVISED_CONTEXT_SOURCE_ONLY"
SCHEMA = "heptatorch.supervised-context.independent-source-wrapper.v1"
INPUT_SCHEMA = SCHEMA + ".input"
WORKFLOW_PATH = ".github/workflows/hia-supervised-current-context-source.yml"
FIXED_CONTROLS = {"path":"continuation/current_job_supervised_context_v1/source_controls.py","blob_sha":"0dd50d585adaf26658ccccf8efd172cf11ec3682","bytes":53233,"sha256":"8695b0c222885f978150df97eeb9000ca40db7b02e6ca632019be9c12a79761e"}
FIXED_SOURCE_INPUT = {"path":"continuation/current_job_supervised_context_v1/source-input.json","blob_sha":"efc9ccb18684ffb14088ced73acd5f2f766f9746","bytes":8666,"sha256":"456a8fe2a4f47773026f2b8ddde6d57f87cb6804dcc91e266d6fce91194f78f9"}
FIXED_BRIDGE = {"path":"continuation/current_job_supervised_context_v1/context_bridge.py","blob_sha":"9df5bfdc81669ae450016ddbb8729c11fb785349","bytes":27137,"sha256":"1893fabd9931960c11afd80baf9871f0cf1e0fa88bdef8b16ea141d26279afd9"}
FIXED_SUPERVISOR = {"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
FIXED_CUSTODY = {"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"}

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


def write_new(path, value, raw=False):
    path = Path(path)
    data = value if raw else encode(value)
    need(type(data) is bytes and len(data) <= MAX_REPORT, "complete bounded retained bytes")
    need(path.parent.resolve(strict=True) == path.parent and not path.exists() and not path.is_symlink(),
         "fresh complete retained output")
    with path.open("xb") as stream:
        need(stream.write(data) == len(data), "entire retained output write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path, maximum=MAX_REPORT)
    need(saved == data, "complete retained output readback")
    return fact


def error_record(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback=traceback.format_exception(type(error), error, error.__traceback__))


def source_module(root, pin, name):
    pin = checked_pin(pin, False)
    path = root / pin["path"]
    raw, fact = whole(path, dict(pin, path=str(path)))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, fact


def public_context():
    need(all(name in os.environ for name in CONTEXT_FIELDS), "actual current job has all fourteen public fields")
    result = {name: os.environ[name] for name in CONTEXT_FIELDS}
    need(all(type(value) is str and value and "\0" not in value for value in result.values()),
         "complete public current-job strings")
    return result


def flag_state():
    return {name: getattr(sys.flags, name) for name in (
        "isolated", "no_site", "no_user_site", "ignore_environment", "dont_write_bytecode", "optimize")}


def flags_for(reference):
    return dict(isolated=1, no_site=0 if reference else 1, no_user_site=1,
                ignore_environment=1, dont_write_bytecode=1, optimize=0)


def empty_authority():
    return dict(source_only=True, actual_native=False, actual_Torch=False,
                actual_HIA_compiler=False, Runtime_constructed=False, Tensor_constructed=False,
                Owner_constructed=False, native_qualification_granted=False,
                numerical_qualification_granted=False, full_PyTorch_qualification=False)


PROGRAM_ROLES = ("controls", "controls_input", "bridge", "supervisor", "custody",
                 "parent_supervisor", "reader", "gate", "emitter", "original_emitter")
EXPECTED_SCOPE_NAMES = {
    "HIA_COMMON_SOURCE_DIR": "hia-context-independent-source",
    "HIA_CANONICAL_NATIVE_SOURCE_DIR": "hia-context-source-canonical",
    "UNION_SCOPE": "hia-context-source-union",
    "MSE4005_SCOPE": "hia-context-source-mse",
}
WRAPPER_SCOPE_STEM = "hia-context-source-wrapper"


def canonical_directory(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path
         and path.is_dir() and not path.is_symlink(), "canonical existing wrapper directory")
    current = path.lstat()
    need(stat.S_ISDIR(current.st_mode) and current.st_uid == os.getuid()
         and stat.S_IMODE(current.st_mode) & 0o022 == 0, "owned non-writable-by-others wrapper directory")
    return path


def load_configuration(args):
    context = public_context()
    workspace = Path(context["GITHUB_WORKSPACE"])
    runner_temp = Path(context["RUNNER_TEMP"])
    need(workspace.is_absolute() and workspace.resolve(strict=True) == workspace
         and runner_temp.is_absolute() and runner_temp.resolve(strict=True) == runner_temp,
         "real complete current workspace and runner temp")
    root = Path(args.repository).absolute()
    need(root == workspace / ".frontend" and canonical_directory(root) == root
         and Path.cwd() == root, "one actual frontend producer checkout and cwd")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and __debug__ and flag_state() == flags_for(False)
         and "torch" not in sys.modules, "isolated CPython3.12 SOURCE-only wrapper")
    input_path = Path(args.input).absolute()
    need(input_path == root / INPUT_PATH, "one complete fixed wrapper input path")
    raw, input_fact = whole(input_path, maximum=1 << 20)
    need(input_fact["identity"]["sha256"] == args.input_sha256,
         "actual caller-bound complete wrapper input")
    declaration = decode(raw)
    need(declaration["schema"] == INPUT_SCHEMA
         and declaration["status"] == "PENDING_ACTUAL_CONTEXT_SOURCE_ONLY"
         and declaration["namespace"] == PREFIX and declaration["context_fields"] == CONTEXT_FIELDS
         and declaration["source_only"] is True
         and declaration["actual_native"] is declaration["actual_Torch"] is declaration["actual_HIA_compiler"] is False
         and type(declaration["parent_timeout_seconds"]) is int
         and declaration["parent_timeout_seconds"] == PARENT_TIMEOUT
         and exact_value(declaration["scope_names"], EXPECTED_SCOPE_NAMES)
         and declaration["wrapper_scope_stem"] == WRAPPER_SCOPE_STEM,
         "exact independent context SOURCE-only wrapper declaration")
    programs = declaration["programs"]
    need(type(programs) is dict and set(programs) == set(PROGRAM_ROLES),
         "closed complete wrapper program roles")
    for name, expected in (("controls", FIXED_CONTROLS), ("controls_input", FIXED_SOURCE_INPUT),
                           ("bridge", FIXED_BRIDGE), ("supervisor", FIXED_SUPERVISOR),
                           ("custody", FIXED_CUSTODY)):
        need(exact_value(programs[name], expected), "unchanged original SOURCE program " + name)
    need(programs["gate"]["path"] == SELF_PATH
         and programs["reader"]["path"] == "continuation/current_job_supervised_context_v1/read_stopped_source.py"
         and programs["parent_supervisor"]["path"] == PREFIX + "source_parent_supervisor.py"
         and programs["emitter"]["path"] == PREFIX + "emit_source_outputs.py",
         "complete current wrapper program paths")
    need(exact_value(declaration["files"], [programs[name] for name in PROGRAM_ROLES])
         and len({pin["path"] for pin in declaration["files"]}) == len(PROGRAM_ROLES),
         "all ten complete program/input pins in exact declared order")
    facts = {}
    for name in PROGRAM_ROLES:
        pin = checked_pin(programs[name], False)
        absolute = dict(pin, path=str(root / pin["path"]))
        complete, fact = whole(absolute["path"], absolute)
        if name != "controls_input":
            need(pin["path"].endswith(".py"), "whole Python program role " + name)
            compile(complete, absolute["path"], "exec", dont_inherit=True, optimize=0)
        facts[name] = fact
    need(Path(__file__).resolve(strict=True) == root / SELF_PATH
         and Path(sys.argv[0]).resolve(strict=True) == root / SELF_PATH,
         "actual complete current wrapper program")
    template = declaration["complete_workflow_template"]
    token = "__WRAPPER_INPUT_SHA256__"
    need(type(template) is str and template.count(token) == 3
         and declaration["workflow_path"] == WORKFLOW_PATH,
         "one whole workflow template and its three complete input SHA bindings")
    workflow_raw, workflow_fact = whole(root / WORKFLOW_PATH, maximum=1 << 20)
    need(workflow_raw == template.replace(token, args.input_sha256).encode("utf-8"),
         "entire exact actual workflow bound to the complete wrapper input")
    need(context["GITHUB_ACTIONS"] == "true"
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and context["GITHUB_JOB"] == "native"
         and context["GITHUB_WORKFLOW"] == declaration["workflow_name"]
         and len(context["GITHUB_SHA"]) == 40
         and all(char in "0123456789abcdef" for char in context["GITHUB_SHA"])
         and all(context[name].isdigit() and not context[name].startswith("0")
                 for name in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")),
         "actual named current GitHub SOURCE job")
    suffix = context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
    for name, stem in EXPECTED_SCOPE_NAMES.items():
        path = runner_temp / (stem + "-" + suffix)
        need(context[name] == str(path) and canonical_directory(path) == path
             and workspace not in path.parents, "one independent actual SOURCE scope " + name)
    wrapper_root = runner_temp / (WRAPPER_SCOPE_STEM + "-" + suffix)
    need(os.environ.get("CONTEXT_SOURCE_WRAPPER_DIR") == str(wrapper_root)
         and canonical_directory(wrapper_root) == wrapper_root,
         "one actual independent SOURCE wrapper output directory")
    output = Path(args.output).absolute()
    source_output = Path(context["HIA_COMMON_SOURCE_DIR"]) / "supervised-context-source"
    need(output == wrapper_root / "execution" and output.resolve() == output
         and not output.exists() and not output.is_symlink()
         and source_output.resolve() == source_output and not source_output.exists()
         and not source_output.is_symlink(), "fresh exact parent SOURCE and wrapper execution outputs")
    bridge, unused = source_module(root, FIXED_BRIDGE, "actual_context_SOURCE_wrapper_environment")
    need(exact_value(bridge.selected_actual_environment(os.getpid()), context),
         "all fourteen public fields equal this actual process initial environment")
    return root, declaration, input_fact, facts, workflow_fact, context, source_output, output


def recheck_configuration(root, declaration, input_fact, facts, workflow_fact, context):
    after = {}
    for name in PROGRAM_ROLES:
        pin = declaration["programs"][name]
        raw, fact = whole(root / pin["path"], dict(pin, path=str(root / pin["path"])))
        need(exact_value(fact, facts[name]), "unchanged complete wrapper input physical file " + name)
        after[name] = fact
    need(exact_value(whole(input_fact["path"])[1], input_fact)
         and exact_value(whole(workflow_fact["path"])[1], workflow_fact)
         and exact_value(public_context(), context) and "torch" not in sys.modules,
         "whole workflow/input/public context unchanged without Torch")
    return after


def stopped_outer_receipt(directory, receipt, command):
    raw, runner_fact = whole(directory / "runner.json", maximum=1 << 20)
    saved = decode(raw)
    stdout, stdout_fact = whole(directory / "runner.stdout")
    stderr, stderr_fact = whole(directory / "runner.stderr")
    need(exact_value(saved, receipt), "entire saved outer SOURCE supervisor receipt")
    need(type(receipt["timeout_seconds"]) is int and receipt["timeout_seconds"] == PARENT_TIMEOUT
         and receipt["argv"] == command and receipt["started"] is True
         and type(receipt["pid"]) is int and receipt["pid"] > 1
         and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and receipt["stderr_mirrored"] is False and "execution_error" not in receipt
         and receipt["cleanup_errors"] == receipt["running_descendants_after_cleanup"] ==
             receipt["terminated_process_groups"] == []
         and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
         "outer SOURCE parent stopped with zero exit, both EOF and no cleanup errors")
    for name, raw_stream in (("stdout", stdout), ("stderr", stderr)):
        need(type(receipt[name + "_bytes"]) is int
             and receipt[name + "_bytes"] == len(raw_stream)
             and receipt[name + "_sha256"] == identity(raw_stream)["sha256"],
             "entire actual outer SOURCE stream " + name)
    need(stderr == b"", "successful real SOURCE parent has complete empty stderr")
    tracked = receipt["tracked_processes"]
    need(type(tracked) is list and tracked
         and len({row["pid"] for row in tracked}) == len(tracked),
         "complete distinct outer original tracked process incarnations")
    roots = [row for row in tracked if row["pid"] == receipt["pid"]]
    need(len(roots) == 1 and type(roots[0]["start_ticks"]) is int and roots[0]["start_ticks"] > 0
         and type(roots[0]["ppid"]) is int and roots[0]["ppid"] == os.getpid(),
         "exact outer-spawned actual producer PID, parent and start-time")
    return dict(value=receipt, fact=runner_fact, stdout=stdout_fact, stderr=stderr_fact,
                producer_tracked_process=roots[0])


def bind_stopped_source(readback, outer, command, root, context, facts, interpreter_fact):
    need(type(readback) is dict
         and readback["schema"] == "heptatorch.actual-parent-context.complete-stopped-source-readback.v1"
         and readback["status"] == "PASS_COMPLETE_STOPPED_CONTEXT_SOURCE_READBACK_ONLY"
         and exact_value(readback["current_public_context"], context)
         and readback["before_after_all_files_equal"] is True
         and readback["original_parent_required_live"] is False
         and readback["new_reader_PID_substituted_for_original_parent"] is False
         and readback["actual_CPython"] is readback["actual_file_IO"] is True,
         "whole real stopped original SOURCE reader and its current-job boundary")
    numbers = dict(complete_files=369, complete_directories=124, controls=31,
        positive_controls=3, rejection_controls=28, complete_original_supervisor_children=30,
        complete_original_validator_children=30, complete_original_typed_record_refusals=10)
    for name, value in numbers.items():
        need(type(readback[name]) is int and readback[name] == value,
             "complete actual stopped SOURCE count " + name)
    for name, value in empty_authority().items():
        need(readback[name] is value, "complete stopped reader SOURCE-only authority " + name)
    process = readback["producer_process"]
    receipt, tracked = outer["value"], outer["producer_tracked_process"]
    expected_process = dict(pid=receipt["pid"], parent_pid=os.getpid(),
        start_ticks=tracked["start_ticks"], cwd=str(root), executable=command[0], argv=command)
    need(exact_value(process, expected_process),
         "original SOURCE producer equals the actual outer-spawned PID/start/argv/cwd/executable")
    need(exact_value(readback["producer_program"], facts["controls"])
         and exact_value(readback["producer_interpreter"], interpreter_fact)
         and exact_value(readback["source_program"], FIXED_CONTROLS)
         and exact_value(readback["source_input"], FIXED_SOURCE_INPUT),
         "entire producer program and interpreter physical facts match actual outer execution")
    need(readback["producer_detached_HEAD"]["path"] == str(root / ".git/HEAD"),
         "whole original producer is the one detached current checkout")
    expected_sources = {name: facts[name] for name in ("bridge", "supervisor", "custody", "controls")}
    expected_sources["input"] = facts["controls_input"]
    need(exact_value(readback["complete_source_inputs"], expected_sources)
         and exact_value(readback["complete_source_inputs_after"], expected_sources),
         "five complete original SOURCE inputs equal outer whole-file custody")
    main = readback["original_main_report"]
    summary = readback["original_gate_summary"]
    need(type(main) is dict and set(main) == {"fact", "value"}
         and type(summary) is dict and set(summary) == {"fact", "value"}
         and exact_value(summary["value"]["complete_report"], main["fact"])
         and exact_value(summary["value"]["current_public_context"], context),
         "entire original main/gate report retained after the real producer stopped")
    return dict(complete_original_parent_process=process, complete_original_parent_program=readback["producer_program"],
        complete_original_parent_interpreter=readback["producer_interpreter"],
        actual_outer_tracked_process=tracked, exact_original_parent_binding=True,
        current_detached_HEAD=readback["producer_detached_HEAD"],
        original_main_report=main["fact"], original_gate_summary=summary["fact"], **numbers)


def failure_diagnostics(source_output, primary):
    diagnostic = dict(schema=SCHEMA + ".stopped-failure-diagnostics",
        status="DIAGNOSTIC_ONLY_NO_QUALIFICATION", complete_primary=primary,
        original_source_report_state="MISSING", failed_controls=[], complete_diagnostic_errors=[],
        **empty_authority())
    try:
        path = source_output / "report.json"
        if path.exists() or path.is_symlink():
            raw, fact = whole(path, maximum=SOURCE_LIMIT)
            value = decode(raw)
            diagnostic.update(original_source_report_state="WHOLE_FILE_READ",
                complete_original_source_report=fact, original_status=value.get("status"),
                original_complete_primary=value.get("complete_primary"),
                original_complete_retention_errors=value.get("complete_retention_errors"))
            for row in value.get("controls", []):
                if row.get("status") == "PASS" and not row.get("complete_retention_errors"):
                    continue
                record = {key: row.get(key) for key in (
                    "ordinal", "name", "kind", "status", "expected_outcome",
                    "complete_primary", "complete_retention_errors")}
                prefix = "%02d-%s" % (row["ordinal"], row["name"])
                directory = source_output / prefix
                record["complete_stopped_files"] = {}
                for label, name in (("runner", "runner/runner.json"), ("child", "child/report.json"),
                                    ("stderr", "runner/runner.stderr"), ("stdout", "runner/runner.stdout")):
                    path = directory / name
                    if not path.exists() and not path.is_symlink():
                        record["complete_stopped_files"][label] = dict(state="MISSING")
                        continue
                    complete, file_fact = whole(path, maximum=SOURCE_LIMIT)
                    content = decode(complete) if name.endswith(".json") else complete.decode("utf-8")
                    record["complete_stopped_files"][label] = dict(state="WHOLE_FILE_READ", fact=file_fact, value=content)
                diagnostic["failed_controls"].append(record)
    except BaseException as error:
        diagnostic["complete_diagnostic_errors"].append(error_record(error))
    return diagnostic


def run(args):
    root, declaration, input_fact, before, workflow_fact, context, source_output, output = load_configuration(args)
    output.mkdir(mode=0o700)
    parent_directory = output / "parent-process"
    parent_directory.mkdir(mode=0o700)
    program = declaration["programs"]["controls"]
    original_input = declaration["programs"]["controls_input"]
    interpreter = Path(sys.executable).resolve(strict=True)
    unused, interpreter_fact = whole(interpreter)
    command = [str(interpreter), "-I", "-S", "-B", str(root / program["path"]),
        "parent", "--repository", str(root), "--input", str(root / original_input["path"]),
        "--input-sha256", original_input["sha256"], "--output", str(source_output)]
    report = dict(schema=SCHEMA, status="RUNNING_SOURCE_ONLY",
        current_public_context=context, wrapper_input=input_fact, complete_actual_workflow=workflow_fact,
        complete_fixed_inputs_before=before, actual_parent_command=command,
        actual_parent_cwd=str(root), actual_parent_interpreter=interpreter_fact,
        parent_timeout_seconds=PARENT_TIMEOUT, original_child_timeout_seconds=15,
        original_inner_supervisor=FIXED_SUPERVISOR, complete_retention_errors=[],
        primary_present=False, all_controls_passed=False, actual_CPython=True, actual_file_IO=True,
        process_environment_modified=False, private_begin_called=False, torch_imported=False,
        **empty_authority())
    primary, outer, readback_fact = None, None, None
    try:
        supervisor, unused = source_module(root, declaration["programs"]["parent_supervisor"],
                                         "independent_SOURCE_parent_supervisor")
        expected_environment = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context)
        need(exact_value(supervisor.source_parent_environment(), expected_environment)
             and set(expected_environment) == set(CONTEXT_FIELDS) | {"PATH", "LANG", "LC_ALL"},
             "outer SOURCE parent only receives original BASE3 and the fourteen real public fields")
        report["actual_parent_environment"] = expected_environment
        receipt = supervisor.execute(command, parent_directory, PARENT_TIMEOUT,
                                     cwd=str(root), mirror_stderr=False)
        outer = stopped_outer_receipt(parent_directory, receipt, command)
        report["complete_actual_outer_supervisor"] = outer
        reader, unused = source_module(root, declaration["programs"]["reader"],
                                      "complete_stopped_actual_context_SOURCE_reader")
        readback = reader.read_stopped_source(root, source_output, current_context=context)
        binding = bind_stopped_source(readback, outer, command, root, context, before, interpreter_fact)
        report["complete_actual_producer_binding"] = binding
        readback_fact = write_new(output / "complete-stopped-source.json", readback)
        saved_raw, saved_fact = whole(output / "complete-stopped-source.json", maximum=MAX_REPORT)
        need(exact_value(decode(saved_raw), readback) and exact_value(saved_fact, readback_fact),
             "entire stopped SOURCE reader result retained without truncation")
        report["complete_stopped_source_readback"] = readback_fact
        report["all_controls_passed"] = True
    except BaseException as error:
        primary = error_record(error)
    finally:
        try:
            report["complete_fixed_inputs_after"] = recheck_configuration(
                root, declaration, input_fact, before, workflow_fact, context)
            need(exact_value(whole(interpreter)[1], interpreter_fact),
                 "whole actual producer interpreter unchanged after the original parent stopped")
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
        if primary is not None or report["complete_retention_errors"]:
            report["all_controls_passed"] = False
            try:
                diagnostic = failure_diagnostics(source_output, primary)
                report["complete_failure_diagnostics"] = write_new(output / "failure-diagnostics.json", diagnostic)
            except BaseException as error:
                report["complete_retention_errors"].append(error_record(error))
    report["primary_present"] = primary is not None
    if primary is not None:
        report["complete_primary"] = primary
    success = report["all_controls_passed"] is True and primary is None and report["complete_retention_errors"] == []
    report["status"] = STATUS if success else "FAIL_ACTUAL_STOPPED_CONTEXT_SOURCE_ONLY"
    fact = write_new(output / "report.json", report)
    raw, saved_fact = whole(output / "report.json", maximum=MAX_REPORT)
    need(exact_value(decode(raw), report) and exact_value(saved_fact, fact),
         "whole independent SOURCE wrapper result and complete retained readback")
    summary = dict(schema=SCHEMA + ".gate", status=report["status"], complete_report=fact,
        current_public_context=context, wrapper_input=input_fact,
        all_controls_passed=success, primary_present=report["primary_present"],
        complete_retention_errors=report["complete_retention_errors"],
        complete_stopped_source_readback=readback_fact, actual_outer_supervisor_stopped=outer is not None,
        actual_CPython=True, actual_file_IO=True, parent_timeout_seconds=PARENT_TIMEOUT,
        complete_source_controls=31 if success else None, complete_original_supervisor_children=30 if success else None,
        complete_original_validator_children=30 if success else None, complete_typed_record_refusals=10 if success else None,
        complete_original_files=369 if success else None, complete_original_directories=124 if success else None,
        **empty_authority())
    write_new(output / "gate-summary.json", summary)
    print(json.dumps(dict(status=report["status"], complete_report=fact["identity"],
                         actual_native=False, actual_Torch=False), sort_keys=True, allow_nan=False), flush=True)
    return 0 if success else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
