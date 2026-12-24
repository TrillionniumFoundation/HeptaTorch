#!/usr/bin/env python3
"""Real original-supervisor SOURCE controls; no HIA, Torch or native admission."""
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

PREFIX = "continuation/current_job_supervised_context_v1/"
SELF_PATH = PREFIX + "source_controls.py"
INPUT_PATH = PREFIX + "source-input.json"
PURPOSE = "current-job-context-source-controls"
CHILD_ROLE = "context-source-child"
SCHEMA = "heptatorch.actual-parent-context.real-supervisor-source.v1"
STATUS = "PASS_ACTUAL_ORIGINAL_SUPERVISOR_CONTEXT_SOURCE_ONLY"
CHILD_STATUS = "PASS_ACTUAL_CONTEXT_SOURCE_CONTROL"
INPUT_SCHEMA = "heptatorch.actual-parent-context.source-input.v1"
INPUT_STATUS = "PENDING_ACTUAL_ORIGINAL_SUPERVISOR_CONTEXT_SOURCE_ONLY"
BASE = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
MAX_FILE = 64 * 1024 * 1024
MAX_REPORT = 8 * 1024 * 1024
CHILD_TIMEOUT = 15
RECORD_TOKEN = "{complete_context_record_sha256}"
FILE_TOKEN = "{complete_context_file_sha256:"
CONTEXT_FIELDS = ["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP","HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"]
AUTHORITY = {
    "SOURCE_admission_granted": False, "build_admission_granted": False,
    "native_execution_granted": False, "Torch_execution_granted": False,
    "Owner_admission_granted": False, "numerical_qualification_granted": False,
    "full_domain_qualification_granted": False,
}
FIXED_SUPERVISOR = {"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
FIXED_CUSTODY = {"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"}
CONTROL_PLAN = [{"name":"actual-parent-record-and-fourteen-public-fields","kind":"parent","outcome":"ACCEPT"},{"name":"actual-supervisor-native-BASE3-child","kind":"native-positive","outcome":"ACCEPT"},{"name":"actual-supervisor-reference-BASE3-child","kind":"reference-positive","outcome":"ACCEPT"},{"name":"incorrect-record-sha256","kind":"record-sha256","outcome":"REJECT"},{"name":"incorrect-record-byte-count","kind":"record-bytes","outcome":"REJECT"},{"name":"float-record-byte-count","kind":"record-bytes-float","outcome":"REJECT"},{"name":"extra-record-pin-field","kind":"record-extra","outcome":"REJECT"},{"name":"different-producer-identity","kind":"producer-sha256","outcome":"REJECT"},{"name":"different-current-purpose","kind":"purpose","outcome":"REJECT"},{"name":"undeclared-child-role","kind":"role","outcome":"REJECT"},{"name":"missing-bridge-source","kind":"missing-bridge","outcome":"REJECT"},{"name":"changed-original-supervisor-identity","kind":"supervisor-sha256","outcome":"REJECT"},{"name":"undeclared-source-label","kind":"extra-source","outcome":"REJECT"},{"name":"writable-record-is-refused","kind":"record-writable","outcome":"REJECT"},{"name":"hardlinked-record-is-refused","kind":"record-hardlink","outcome":"REJECT"},{"name":"symbolic-record-path-is-refused","kind":"record-symlink","outcome":"REJECT"},{"name":"dynamic-file-changed-after-command","kind":"dynamic-changed","outcome":"REJECT"},{"name":"actual-child-argv-does-not-match-template","kind":"argv-changed","outcome":"REJECT"},{"name":"actual-child-cwd-does-not-match-template","kind":"cwd-changed","outcome":"REJECT"},{"name":"actual-child-flags-do-not-match-template","kind":"flags-changed","outcome":"REJECT"},{"name":"record-public-run-id-does-not-match-real-parent","kind":"record-context","outcome":"REJECT"},{"name":"same-value-float-process-start-is-refused","kind":"typed-process-start","outcome":"REJECT","mutation_path":["producer","process","start_ticks"]},{"name":"same-value-float-process-parent-is-refused","kind":"typed-process-parent","outcome":"REJECT","mutation_path":["producer","process","parent_pid"]},{"name":"same-value-float-producer-pin-is-refused","kind":"typed-producer-pin","outcome":"REJECT","mutation_path":["producer_pin","bytes"]},{"name":"same-value-float-program-bytes-is-refused","kind":"typed-program-bytes","outcome":"REJECT","mutation_path":["producer","program","identity","bytes"]},{"name":"same-value-float-program-stat-is-refused","kind":"typed-program-stat","outcome":"REJECT","mutation_path":["producer","program","stat","st_size"]},{"name":"same-value-float-interpreter-bytes-is-refused","kind":"typed-interpreter-bytes","outcome":"REJECT","mutation_path":["producer","interpreter","identity","bytes"]},{"name":"same-value-float-interpreter-stat-is-refused","kind":"typed-interpreter-stat","outcome":"REJECT","mutation_path":["producer","interpreter","stat","st_size"]},{"name":"same-value-float-source-pin-is-refused","kind":"typed-source-pin","outcome":"REJECT","mutation_path":["sources","controls","pin","bytes"]},{"name":"same-value-float-source-bytes-is-refused","kind":"typed-source-bytes","outcome":"REJECT","mutation_path":["sources","controls","fact","identity","bytes"]},{"name":"same-value-float-source-stat-is-refused","kind":"typed-source-stat","outcome":"REJECT","mutation_path":["sources","controls","fact","stat","st_size"]}]
EXPECTED_ERRORS = {
    "record-sha256": "complete three-identity input match",
    "record-bytes": "complete three-identity input match",
    "record-bytes-float": "bounded nonempty complete source bytes",
    "record-extra": "closed four-field full-byte pin",
    "producer-sha256": "exact caller, source, authority and public-context record contract",
    "purpose": "exact caller, source, authority and public-context record contract",
    "role": "one exact declared supervised child role",
    "missing-bridge": "closed source set includes this bridge and original supervisor",
    "supervisor-sha256": "complete three-identity input match",
    "extra-source": "all complete fixed sources and physical facts unchanged",
    "record-writable": "same owned single-link read-only complete context record",
    "record-hardlink": "ordinary single-link bounded whole input",
    "record-symlink": "canonical whole input path",
    "dynamic-changed": "complete actual child argv, cwd and interpreter match the declared original spawn",
    "argv-changed": "complete actual child argv, cwd and interpreter match the declared original spawn",
    "cwd-changed": "complete actual child argv, cwd and interpreter match the declared original spawn",
    "flags-changed": "complete actual child argv, cwd and interpreter match the declared original spawn",
    "record-context": "whole live parent interpreter and selected actual job context unchanged",
    "typed-process-start": "same live actual parent PID, start, argv, interpreter and cwd",
    "typed-process-parent": "same live actual parent PID, start, argv, interpreter and cwd",
    "typed-producer-pin": "exact caller, source, authority and public-context record contract",
    "typed-program-bytes": "whole exact isolated parent program remains unchanged",
    "typed-program-stat": "whole exact isolated parent program remains unchanged",
    "typed-interpreter-bytes": "whole live parent interpreter and selected actual job context unchanged",
    "typed-interpreter-stat": "whole live parent interpreter and selected actual job context unchanged",
    "typed-source-pin": "all complete fixed sources and physical facts unchanged",
    "typed-source-bytes": "all complete fixed sources and physical facts unchanged",
    "typed-source-stat": "all complete fixed sources and physical facts unchanged",
}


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


def rewrite_control(path, raw, mode):
    """Deliberate retained negative fixture; never changes fixed source inputs."""
    path = Path(path)
    need(path.is_absolute() and not path.is_symlink() and path.is_file()
         and path.stat().st_nlink == 1 and type(raw) is bytes and len(raw) <= MAX_REPORT,
         "one explicit negative-control regular file")
    os.chmod(path, 0o600)
    with path.open("wb") as stream:
        need(stream.write(raw) == len(raw), "complete negative-fixture mutation")
        stream.flush()
        os.fchmod(stream.fileno(), mode)
        os.fsync(stream.fileno())
    saved, fact = whole(path, maximum=MAX_REPORT)
    need(saved == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         "complete negative-fixture readback and mode")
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


def load_inputs(args):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and root.is_dir() and not root.is_symlink(),
         "canonical actual producer repository")
    path = args.input.absolute()
    need(path == root / INPUT_PATH, "one fixed complete current SOURCE input path")
    raw, input_fact = whole(path, maximum=1 << 20)
    need(input_fact["identity"]["sha256"] == args.input_sha256, "caller-bound complete SOURCE input")
    value = decode(raw)
    need(value["schema"] == INPUT_SCHEMA and value["status"] == INPUT_STATUS
         and value["namespace"] == PREFIX and value["source_only"] is True
         and exact_value(value["control_plan"], CONTROL_PLAN) and value["context_fields"] == CONTEXT_FIELDS
         and type(value["per_child_timeout_seconds"]) is int and value["per_child_timeout_seconds"] == CHILD_TIMEOUT
         and value["actual_native"] is value["actual_Torch"] is value["actual_HIA_compiler"] is False,
         "exact real-supervisor SOURCE-only declaration")
    programs = value["programs"]
    need(type(programs) is dict and set(programs) == {"controls", "bridge", "supervisor", "custody"}
         and programs["controls"]["path"] == SELF_PATH
         and programs["bridge"]["path"] == PREFIX + "context_bridge.py"
         and exact_value(programs["supervisor"], FIXED_SUPERVISOR)
         and exact_value(programs["custody"], FIXED_CUSTODY),
         "exact current bridge, self and two unchanged original programs")
    files = [programs[name] for name in ("bridge", "supervisor", "custody", "controls")]
    need(exact_value(value["files"], files) and len({pin["path"] for pin in files}) == 4,
         "all four complete source programs in fixed order")
    facts, sources = {}, {}
    for role in ("bridge", "supervisor", "custody", "controls"):
        pin = checked_pin(programs[role], False)
        absolute = dict(pin, path=str(root / pin["path"]))
        complete, fact = whole(absolute["path"], absolute)
        compile(complete, absolute["path"], "exec", dont_inherit=True, optimize=0)
        facts[role], sources[role] = fact, absolute
    sources["input"] = dict(path=str(path), **input_fact["identity"])
    facts["input"] = input_fact
    need(Path(__file__).resolve(strict=True) == root / SELF_PATH
         and Path(sys.argv[0]).resolve(strict=True) == root / SELF_PATH,
         "actual whole current control program")
    bridge, unused = source_module(root, programs["bridge"], "actual_current_job_context_bridge_source_control")
    custody, unused = source_module(root, programs["custody"], "original_private_custody_process_source_control")
    need(bridge.SUPERVISOR_IDENTITY == {key: FIXED_SUPERVISOR[key] for key in ("blob_sha", "bytes", "sha256")}
         and list(bridge.CONTEXT_FIELDS) == CONTEXT_FIELDS
         and bridge.BASE_ENVIRONMENT == custody.BASE_ENVIRONMENT == BASE
         and exact_value(bridge.AUTHORITY, AUTHORITY),
         "unchanged original BASE3 contract and exact fourteen-field bridge boundary")
    return root, value, facts, sources, bridge, custody


def recheck_inputs(sources, before):
    result = {}
    for name, pin in sources.items():
        unused, fact = whole(pin["path"], pin)
        need(exact_value(fact, before[name]), "whole original control source remains physically unchanged " + name)
        result[name] = fact
    return result


def checked_binding(value, role, context, producer_pin, sources, parent):
    need(type(value) is dict and set(value) == {
        "schema", "status", "context", "record", "producer", "consumer", "role", "sources", "child_template", "authority"},
        "complete actual bridge return schema")
    need(value["schema"] == "heptatorch.actual-parent-supervised-context.v1.verified"
         and value["status"] == "PASS_ACTUAL_PARENT_CONTEXT_ONLY"
         and value["role"] == role and exact_value(value["context"], context)
         and set(value["context"]) == set(CONTEXT_FIELDS)
         and exact_value(value["authority"], AUTHORITY)
         and exact_value({name: row["pin"] for name, row in value["sources"].items()}, sources),
         "exact public context, source pins and all authority refusals")
    need(exact_value(value["producer"]["program"]["identity"],
         {key: producer_pin[key] for key in ("blob_sha", "bytes", "sha256")}),
         "complete producer source identity")
    if parent:
        need(value["consumer"]["initial_environment"] is None
             and value["child_template"] is None, "actual parent without retained ambient environment")
    else:
        need(value["consumer"]["initial_environment"] == BASE
             and value["child_template"]["template"]["role"] == role,
             "actual strict BASE3 child and complete matching template")
    return value


def case_spec(name):
    matches = [row for row in CONTROL_PLAN if row["name"] == name]
    need(len(matches) == 1, "one fixed actual SOURCE case")
    return copy.deepcopy(matches[0])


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


def child_arguments(case, args, record_pin, producer_pin, sources):
    kwargs = dict(producer_root=args.repository.absolute(), producer_pin=copy.deepcopy(producer_pin),
                  purpose=PURPOSE, sources=copy.deepcopy(sources), role=CHILD_ROLE)
    supplied = copy.deepcopy(record_pin)
    kind = case["kind"]
    if kind == "record-sha256":
        supplied["sha256"] = "0" * 64
    elif kind == "record-bytes":
        supplied["bytes"] += 1
    elif kind == "record-bytes-float":
        supplied["bytes"] = float(supplied["bytes"])
    elif kind == "record-extra":
        supplied["unexpected"] = "explicit-SOURCE-negative-control"
    elif kind == "producer-sha256":
        kwargs["producer_pin"]["sha256"] = "0" * 64
    elif kind == "purpose":
        kwargs["purpose"] = PURPOSE + "-different"
    elif kind == "role":
        kwargs["role"] = "undeclared-source-child"
    elif kind == "missing-bridge":
        del kwargs["sources"]["bridge"]
    elif kind == "supervisor-sha256":
        kwargs["sources"]["supervisor"]["sha256"] = "0" * 64
    elif kind == "extra-source":
        kwargs["sources"]["extra_control_source"] = copy.deepcopy(sources["controls"])
    elif kind == "record-symlink":
        supplied["path"] = str(Path(args.record).with_name("record-symlink.json"))
    return supplied, kwargs


def child(args):
    root, declaration, before_inputs, sources, bridge, custody = load_inputs(args)
    case = case_spec(args.case)
    need(case["kind"] != "parent" and all(value is not None for value in (
        args.record, args.record_sha256, args.record_pin_file, args.record_pin_file_sha256,
        args.probe_file, args.probe_file_sha256)), "all exact child template arguments")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.dont_write_bytecode and "torch" not in sys.modules,
         "actual isolated CPython child without native or Torch")
    need(dict(os.environ) == BASE, "the original supervisor actually supplied BASE3")
    initial = custody.actual_process(root / SELF_PATH)
    need(initial["environment"] == custody.BASE_ENVIRONMENT == BASE
         and initial["argv"] == list(sys.orig_argv) and initial["pid"] == os.getpid()
         and initial["ppid"] == os.getppid(), "complete original actual-process custody before bridge")
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent
         and not output.exists() and not output.is_symlink(), "fresh stopped-child SOURCE output")
    output.mkdir(mode=0o700)
    report = dict(schema=SCHEMA + ".child", status="RUNNING", case=case,
                  complete_original_process_before=initial, actual_flags=flag_state(),
                  actual_CPython=True, actual_file_IO=True,
                  validator_call_count=0, expected_outcome=case["outcome"],
                  accepted=False, primary_present=False, complete_retention_errors=[],
                  **empty_authority())
    primary = None
    try:
        raw, pin_fact = whole(args.record_pin_file, maximum=1 << 20)
        need(pin_fact["identity"]["sha256"] == args.record_pin_file_sha256,
             "complete late record-pin descriptor bound by actual argv")
        record_pin = checked_pin(decode(raw), True)
        need(record_pin["path"] == str(args.record)
             and record_pin["sha256"] == args.record_sha256, "complete original record pin and SHA arguments")
        report["complete_original_record_pin"] = record_pin
        report["complete_record_pin_descriptor"] = pin_fact
        supplied, kwargs = child_arguments(case, args, record_pin, declaration["programs"]["controls"], sources)
        report["complete_verifier_arguments"] = dict(record_pin=supplied,
            producer_root=str(kwargs["producer_root"]), producer_pin=kwargs["producer_pin"],
            purpose=kwargs["purpose"], sources=kwargs["sources"], role=kwargs["role"])
        report["validator_call_count"] += 1
        try:
            verified = bridge.verify_context(supplied, **kwargs)
        except BaseException as error:
            report["complete_expected_rejection"] = error_record(error)
            need(case["outcome"] == "REJECT" and type(error) is ValueError
                 and str(error) == EXPECTED_ERRORS[case["kind"]],
                 "the exact intended final-validator rejection type and predicate")
        else:
            need(case["outcome"] == "ACCEPT", "invalid controlled child was accepted")
            checked_binding(verified, CHILD_ROLE, verified["context"],
                            declaration["programs"]["controls"], sources, False)
            need(verified["consumer"]["process"]["pid"] == os.getpid()
                 and verified["consumer"]["process"]["parent_pid"] == os.getppid()
                 and verified["consumer"]["process"]["argv"] == list(sys.orig_argv),
                 "actual complete child process, without reconstructed intent")
            report["accepted"] = True
            report["complete_verified_context"] = verified
        need(report["validator_call_count"] == 1 and dict(os.environ) == BASE
             and "torch" not in sys.modules, "one actual unchanged-validator call and BASE3 retained")
        final = custody.actual_process(root / SELF_PATH)
        need(exact_value(final, initial), "complete original process and BASE3 unchanged through bridge")
        report["complete_original_process_after"] = final
        report["complete_source_inputs_after"] = recheck_inputs(sources, before_inputs)
        report["status"] = CHILD_STATUS
    except BaseException as error:
        primary = error
        report.update(status="FAIL_CONTEXT_SOURCE_CONTROL", primary_present=True,
                      complete_primary=error_record(error))
    finally:
        try:
            need(dict(os.environ) == BASE, "BASE3 retained on every child path")
            final = custody.actual_process(root / SELF_PATH)
            report["complete_original_process_after"] = final
            need(exact_value(final, initial), "complete original child custody retained after rejection")
            report["complete_source_inputs_after"] = recheck_inputs(sources, before_inputs)
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
            if primary is None:
                primary = error
        if primary is not None or report["complete_retention_errors"]:
            report["status"], report["primary_present"] = "FAIL_CONTEXT_SOURCE_CONTROL", True
        fact = write_new(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], case=case["name"],
                          report=fact["identity"], actual_native=False, actual_Torch=False),
                     sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["status"] == CHILD_STATUS and not report["primary_present"] else 1


def create_case(args, root, declaration, sources, bridge, context, case, directory):
    directory.mkdir(mode=0o700)
    paths = {name: directory / tail for name, tail in (
        ("record", "parent-context.json"), ("record_pin", "record-pin.json"),
        ("probe", "dynamic-probe.txt"), ("child", "child"), ("runner", "runner"),
        ("alternate_cwd", "alternate-cwd"))}
    paths["runner"].mkdir(mode=0o700)
    paths["alternate_cwd"].mkdir(mode=0o700)
    interpreter = Path(sys.executable).resolve(strict=True)
    reference = case["kind"] == "reference-positive"
    flags = ["-I", "-B"] if reference else ["-I", "-S", "-B"]
    child_case = CONTROL_PLAN[1]["name"] if case["kind"] == "parent" else case["name"]
    argv = [str(interpreter), *flags, str(root / SELF_PATH), "child",
        "--repository", str(root), "--input", str(args.input.absolute()),
        "--input-sha256", args.input_sha256, "--output", str(paths["child"]),
        "--case", child_case, "--record", str(paths["record"]),
        "--record-sha256", RECORD_TOKEN,
        "--record-pin-file", str(paths["record_pin"]),
        "--record-pin-file-sha256", FILE_TOKEN + "record_pin}",
        "--probe-file", str(paths["probe"]),
        "--probe-file-sha256", FILE_TOKEN + "probe}"]
    template = dict(role=CHILD_ROLE, argv=argv, cwd=str(root), program="controls",
                    dynamic_files=dict(record_pin=str(paths["record_pin"]), probe=str(paths["probe"])))
    producer_pin = declaration["programs"]["controls"]
    record_pin = bridge.create_parent_record(paths["record"], producer_root=root,
        producer_pin=producer_pin, purpose=PURPOSE, sources=sources, children=[template])
    checked_pin(record_pin, True)
    parent = bridge.verify_context(record_pin, producer_root=root, producer_pin=producer_pin,
        purpose=PURPOSE, sources=sources, role="parent")
    checked_binding(parent, "parent", context, producer_pin, sources, True)
    need(parent["producer"]["process"]["pid"] == os.getpid()
         and parent["producer"]["process"]["argv"] == list(sys.orig_argv)
         and parent["producer"]["process"]["cwd"] == str(Path.cwd().resolve(strict=True)),
         "actual whole parent process at record creation")
    record_raw, record_fact = whole(paths["record"], record_pin, maximum=MAX_REPORT)
    original = write_new(directory / "record-before-control.json", record_raw, raw=True)
    parent_fact = write_new(directory / "parent-verification.json", parent)
    pin_fact = write_new(paths["record_pin"], record_pin)
    probe_fact = write_new(paths["probe"], b"complete context SOURCE dynamic file\n", raw=True)
    command = bridge.child_command(record_pin, producer_root=root, producer_pin=producer_pin,
        purpose=PURPOSE, sources=sources, role=CHILD_ROLE)
    need(command["role"] == CHILD_ROLE and command["record"] == record_pin
         and command["cwd"] == str(root) and command["argv"].count(record_pin["sha256"]) == 1
         and exact_value(command["dynamic_files"], {"record_pin": pin_fact, "probe": probe_fact}),
         "complete late-file expansion after exact original parent record")
    command_fact = write_new(directory / "original-child-command.json", command)
    result = dict(record_pin=record_pin, record_at_creation=record_fact,
        complete_original_record_copy=original, complete_parent_verification=parent_fact,
        original_child_command=command_fact, complete_command_value=command,
        child_template=template, current_public_context=context,
        actual_child_launched=False, expected_outcome=case["outcome"])
    return paths, record_pin, command, result


def replace_argument(argv, option, value):
    need(argv.count(option) == 1, "one exact controlled argv option")
    index = argv.index(option)
    need(index + 1 < len(argv), "whole controlled argv option value")
    before = argv[index + 1]
    argv[index + 1] = value
    return dict(option=option, before=before, after=value)


def setup_negative(case, paths, original_pin, original_command, directory, cleanup):
    argv, cwd = list(original_command["argv"]), original_command["cwd"]
    kind = case["kind"]
    changes = []
    mutation = dict(kind=kind, parameter_only=True, record_before=original_pin,
                    argv_changes=[], fixed_sources_modified=False, environment_modified=False)
    record_pin = copy.deepcopy(original_pin)
    if kind == "record-writable":
        before = {key: getattr(paths["record"].lstat(), key) for key in STAT_FIELDS}
        os.chmod(paths["record"], 0o644)
        cleanup.append(("mode", paths["record"]))
        after = {key: getattr(paths["record"].lstat(), key) for key in STAT_FIELDS}
        mutation.update(parameter_only=False, mode_before=before, mode_after=after)
    elif kind == "record-hardlink":
        alias = paths["record"].with_name("record-hardlink.json")
        os.link(paths["record"], alias)
        cleanup.append(("hardlink", alias))
        mutation.update(parameter_only=False, alias=str(alias),
            aliased_stat={key: getattr(alias.lstat(), key) for key in STAT_FIELDS})
    elif kind == "record-symlink":
        alias = paths["record"].with_name("record-symlink.json")
        alias.symlink_to(paths["record"])
        cleanup.append(("symlink", alias))
        mutation.update(parameter_only=False, alias=str(alias), link_text=os.readlink(alias),
            aliased_stat={key: getattr(alias.lstat(), key) for key in STAT_FIELDS})
    elif kind == "dynamic-changed":
        old_raw, old_fact = whole(paths["probe"])
        after = rewrite_control(paths["probe"], old_raw + b"changed after exact child_command\n", 0o644)
        mutation.update(parameter_only=False, probe_before=old_fact, probe_after=after)
    elif kind == "argv-changed":
        argv += ["--extra-argv", "explicit-invalid-SOURCE-extra"]
        changes.append(dict(operation="append", values=["--extra-argv", "explicit-invalid-SOURCE-extra"]))
    elif kind == "cwd-changed":
        cwd = str(paths["alternate_cwd"])
        mutation["cwd_change"] = dict(before=original_command["cwd"], after=cwd)
    elif kind == "flags-changed":
        need(argv[1:4] == ["-I", "-S", "-B"], "original native SOURCE flags")
        del argv[2]
        changes.append(dict(operation="remove", position=2, value="-S"))
    elif kind == "record-context" or kind.startswith("typed-"):
        raw, original_fact = whole(paths["record"], original_pin, maximum=MAX_REPORT)
        value = decode(raw)
        if kind == "record-context":
            location = ["producer", "context", "GITHUB_RUN_ID"]
            prior = value["producer"]["context"]["GITHUB_RUN_ID"]
            replacement = prior + "0"
            value["producer"]["context"]["GITHUB_RUN_ID"] = replacement
        else:
            location = case["mutation_path"]
            target = value
            for part in location[:-1]:
                target = target[part]
            prior = target[location[-1]]
            need(type(prior) is int and abs(prior) <= 2 ** 53, "exact integer chosen for same-value float refusal")
            replacement = float(prior)
            need(replacement == prior and type(replacement) is not type(prior), "same value, different actual JSON number type")
            target[location[-1]] = replacement
        changed = encode(value)
        need(changed != raw, "actual complete record bytes changed for the intended refusal")
        changed_fact = rewrite_control(paths["record"], changed, 0o444)
        record_pin = dict(path=str(paths["record"]), **changed_fact["identity"])
        sidecar = rewrite_control(paths["record_pin"], encode(record_pin), 0o644)
        changes.append(replace_argument(argv, "--record-sha256", record_pin["sha256"]))
        changes.append(replace_argument(argv, "--record-pin-file-sha256", sidecar["identity"]["sha256"]))
        mutation.update(parameter_only=False, exact_mutation_path=location, before_value=prior, after_value=replacement,
            before_type=type(prior).__name__, after_type=type(replacement).__name__,
            whole_record_before=original_fact, whole_record_after=changed_fact,
            complete_new_record_pin=record_pin, complete_new_pin_descriptor=sidecar,
            negative_command_rebound_to_actual_mutant_bytes=True)
    mutation["intentional_mutation"] = kind not in ("native-positive", "reference-positive")
    mutation["argv_changes"] = changes
    mutation["record_after"] = record_pin
    mutation["actual_spawn_argv"] = argv
    mutation["actual_spawn_cwd"] = cwd
    mutation_fact = write_new(directory / "control-mutation.json", mutation)
    return argv, cwd, record_pin, cleanup, mutation_fact


def verify_stopped_child(case, paths, receipt, argv, cwd, actual_record_pin,
                         root, declaration, sources, custody, context):
    runner_raw, runner_fact = whole(paths["runner"] / "runner.json", maximum=1 << 20)
    saved = decode(runner_raw)
    need(exact_value(saved, receipt), "entire saved original supervisor result")
    stdout, stdout_fact = whole(paths["runner"] / "runner.stdout", maximum=1 << 20)
    stderr, stderr_fact = whole(paths["runner"] / "runner.stderr", maximum=1 << 20)
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == CHILD_TIMEOUT
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and "execution_error" not in receipt and receipt["stderr_mirrored"] is False
         and receipt["cleanup_errors"] == receipt["running_descendants_after_cleanup"] ==
             receipt["terminated_process_groups"] == []
         and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
         "original bounded supervisor completed with zero exit, both EOF and no cleanup errors")
    need(receipt["stdout_bytes"] == len(stdout) and receipt["stdout_sha256"] == identity(stdout)["sha256"]
         and receipt["stderr_bytes"] == len(stderr) and receipt["stderr_sha256"] == identity(stderr)["sha256"]
         and stderr == b"", "both full original streams agree with their original receipt")
    report_raw, report_fact = whole(paths["child"] / "report.json", maximum=MAX_REPORT)
    value = decode(report_raw)
    need(value["schema"] == SCHEMA + ".child" and value["status"] == CHILD_STATUS
         and exact_value(value["case"], case) and value["expected_outcome"] == case["outcome"]
         and value["validator_call_count"] == 1 and value["primary_present"] is False
         and value["complete_retention_errors"] == []
         and exact_value(value["complete_original_record_pin"], actual_record_pin),
         "one actual final-validator call and complete successful SOURCE child report")
    for name, expected in empty_authority().items():
        need(value[name] is expected, "exact child SOURCE-only boundary " + name)
    initial, final = value["complete_original_process_before"], value["complete_original_process_after"]
    need(exact_value(initial, final) and initial["environment"] == custody.BASE_ENVIRONMENT == BASE
         and initial["pid"] == receipt["pid"] and initial["ppid"] == os.getpid()
         and initial["argv"] == argv and initial["cwd"] == cwd
         and initial["python"] == custody.identity(argv[0])
         and initial["script"] == custody.identity(root / SELF_PATH)
         and initial["python_runtime"]["implementation"] == "cpython"
         and initial["python_runtime"]["version"] == [3, 12],
         "complete original actual-process custody independently agrees with the stopped child")
    reference_flags = argv[1:3] == ["-I", "-B"]
    need(initial["flags"] == flags_for(reference_flags)
         and value["actual_flags"] == initial["flags"], "actual original isolated interpreter flag contract")
    tracked = receipt["tracked_processes"]
    need(len(tracked) == 1 and tracked[0]["pid"] == receipt["pid"]
         and tracked[0]["ppid"] == os.getpid() and type(tracked[0]["start_ticks"]) is int
         and tracked[0]["start_ticks"] > 0, "the one exact actual child was tracked by the original supervisor")
    expected_summary = dict(status=CHILD_STATUS, case=case["name"], report=report_fact["identity"],
                            actual_native=False, actual_Torch=False)
    need(stdout == (json.dumps(expected_summary, sort_keys=True, allow_nan=False) + "\n").encode("utf-8"),
         "entire original stdout is the actual complete-child-report summary")
    if case["outcome"] == "ACCEPT":
        need(value["accepted"] is True and "complete_expected_rejection" not in value,
             "actual positive validator accepted without a rejection")
        verified = value["complete_verified_context"]
        checked_binding(verified, CHILD_ROLE, context, declaration["programs"]["controls"], sources, False)
        need(verified["consumer"]["process"]["pid"] == receipt["pid"]
             and verified["consumer"]["process"]["parent_pid"] == os.getpid()
             and verified["consumer"]["process"]["argv"] == argv
             and verified["consumer"]["process"]["cwd"] == cwd
             and verified["producer"]["process"]["pid"] == os.getpid(),
             "positive full actual parent and child relationship")
    else:
        need(value["accepted"] is False and "complete_verified_context" not in value
             and value["complete_expected_rejection"]["type"] == "ValueError"
             and value["complete_expected_rejection"]["message"] == EXPECTED_ERRORS[case["kind"]],
             "the precise intended actual final-validator refusal")
    return dict(complete_original_supervisor=saved, complete_original_supervisor_file=runner_fact,
                complete_stdout=stdout_fact, complete_stderr=stderr_fact,
                complete_child_report=report_fact, complete_child_value=value)


def preserve_stopped(paths):
    retained = {}
    for role, path in (("runner", paths["runner"] / "runner.json"),
                       ("stdout", paths["runner"] / "runner.stdout"),
                       ("stderr", paths["runner"] / "runner.stderr"),
                       ("child", paths["child"] / "report.json")):
        if not path.exists() and not path.is_symlink():
            retained[role] = dict(state="MISSING", path=str(path))
            continue
        raw, fact = whole(path, maximum=MAX_REPORT)
        retained[role] = dict(state="WHOLE_FILE_RETAINED", fact=fact)
        if role == "runner":
            retained[role]["value"] = decode(raw)
    return retained


def cleanup_fixture(paths, cleanup):
    result = []
    for kind, path in cleanup:
        before = {key: getattr(path.lstat(), key) for key in STAT_FIELDS}
        if kind == "mode":
            need(path == paths["record"] and stat.S_ISREG(before["st_mode"]), "exact negative mode fixture")
            os.chmod(path, 0o444)
            result.append(dict(kind=kind, path=str(path), before=before,
                after={key: getattr(path.lstat(), key) for key in STAT_FIELDS}))
        elif kind == "hardlink":
            need(path.parent == paths["record"].parent and not path.is_symlink()
                 and path.stat().st_ino == paths["record"].stat().st_ino,
                 "only the explicit SOURCE negative hardlink removed")
            path.unlink()
            result.append(dict(kind=kind, path=str(path), before=before, remaining=False))
        elif kind == "symlink":
            need(path.parent == paths["record"].parent and path.is_symlink()
                 and os.readlink(path) == str(paths["record"]),
                 "only the explicit SOURCE negative symlink removed")
            text = os.readlink(path)
            path.unlink()
            result.append(dict(kind=kind, path=str(path), before=before, link_text=text, remaining=False))
        else:
            raise ValueError("context SOURCE: unknown cleanup operation")
    return result


def parent(args):
    root, declaration, before_inputs, sources, bridge, custody = load_inputs(args)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and __debug__ and flag_state() == flags_for(False)
         and Path.cwd().resolve(strict=True) == root and "torch" not in sys.modules,
         "actual original isolated CPython3.12 SOURCE parent")
    context = public_context()
    workspace = Path(context["GITHUB_WORKSPACE"])
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_symlink()
         and root != output and root not in output.parents
         and workspace != output and workspace not in output.parents,
         "fresh canonical context SOURCE output outside every current checkout")
    output.mkdir(parents=True, mode=0o700)
    report = dict(schema=SCHEMA, status="RUNNING", context_fields=CONTEXT_FIELDS,
                  current_public_context=context, original_supervisor=FIXED_SUPERVISOR,
                  original_private_custody=FIXED_CUSTODY, bridge=declaration["programs"]["bridge"],
                  complete_source_inputs_before=before_inputs, controls=[],
                  per_child_timeout_seconds=CHILD_TIMEOUT, primary_present=False,
                  complete_retention_errors=[], original_supervisor_function_body_unchanged=True,
                  original_private_actual_process_function_body_unchanged=True,
                  actual_CPython=True, actual_file_IO=True,
                  all_controls_passed=False, actual_supervised_child_count=0,
                  private_begin_called=False, torch_imported=False, environment_modified=False,
                  **empty_authority())
    primary = None
    supervisor, unused = source_module(root, declaration["programs"]["supervisor"],
                                      "complete_original_context_source_supervisor")
    for ordinal, case in enumerate(CONTROL_PLAN, 1):
        row = dict(ordinal=ordinal, name=case["name"], kind=case["kind"], status="RUNNING",
                   expected_outcome=case["outcome"], details={}, complete_retention_errors=[])
        report["controls"].append(row)
        paths, cleanup = None, []
        directory = output / ("%02d-%s" % (ordinal, case["name"]))
        try:
            paths, record_pin, command, details = create_case(
                args, root, declaration, sources, bridge, context, case, directory)
            row["details"] = details
            if case["kind"] == "parent":
                need(case["outcome"] == "ACCEPT", "parent SOURCE case is a true positive")
                row["actual_child_launched"] = False
                row["status"] = "PASS"
            else:
                argv, cwd, actual_pin, unused_cleanup, mutation_fact = setup_negative(
                    case, paths, record_pin, command, directory, cleanup)
                details["controlled_mutation"] = mutation_fact
                details["actual_child_spawn_attempted"] = True
                receipt = supervisor.execute(argv, paths["runner"], CHILD_TIMEOUT,
                                             cwd=cwd, mirror_stderr=False)
                details["actual_child_launched"] = receipt["started"]
                details.update(verify_stopped_child(case, paths, receipt, argv, cwd, actual_pin,
                    root, declaration, sources, custody, context))
                row["status"] = "PASS"
            need(public_context() == context and "torch" not in sys.modules,
                 "all fourteen actual parent fields retained without Torch")
            row["complete_source_inputs_after"] = recheck_inputs(sources, before_inputs)
        except BaseException as error:
            row.update(status="FAIL", complete_primary=error_record(error))
            if primary is None:
                primary = error
        finally:
            if paths is not None:
                try:
                    row["details"]["complete_stopped_outputs"] = preserve_stopped(paths)
                    stopped = row["details"]["complete_stopped_outputs"]
                    if stopped["runner"]["state"] == "WHOLE_FILE_RETAINED":
                        row["details"]["actual_child_launched"] = stopped["runner"]["value"].get("started") is True
                except BaseException as error:
                    row["complete_retention_errors"].append(error_record(error))
                try:
                    row["details"]["complete_negative_fixture_cleanup"] = cleanup_fixture(paths, cleanup)
                    if paths["record"].exists():
                        row["details"]["retained_record_after_control"] = whole(paths["record"], maximum=MAX_REPORT)[1]
                    need(not paths["record"].with_name("record-hardlink.json").exists()
                         and not paths["record"].with_name("record-symlink.json").is_symlink(),
                         "no SOURCE-only special fixture remains after bounded child termination")
                except BaseException as error:
                    row["complete_retention_errors"].append(error_record(error))
            if row["complete_retention_errors"]:
                row["status"] = "FAIL"
                report["complete_retention_errors"].append(
                    dict(control=case["name"], complete_errors=row["complete_retention_errors"]))
            try:
                if directory.exists():
                    row["complete_control_result"] = write_new(directory / "control-result.json", row)
            except BaseException as error:
                row["status"] = "FAIL"
                report["complete_retention_errors"].append(
                    dict(control=case["name"], complete_errors=[error_record(error)]))
    try:
        report["complete_source_inputs_after"] = recheck_inputs(sources, before_inputs)
        need(public_context() == context and "torch" not in sys.modules,
             "whole parent context and source state unchanged after all real children")
        need(len(report["controls"]) == len(CONTROL_PLAN)
             and [row["name"] for row in report["controls"]] == [row["name"] for row in CONTROL_PLAN],
             "every fixed real SOURCE control executed in declared order")
    except BaseException as error:
        if primary is None:
            primary = error
        report["complete_retention_errors"].append(error_record(error))
    report["control_count"] = len(CONTROL_PLAN)
    report["positive_count"] = sum(row["outcome"] == "ACCEPT" for row in CONTROL_PLAN)
    report["rejection_count"] = sum(row["outcome"] == "REJECT" for row in CONTROL_PLAN)
    report["actual_supervised_child_count"] = sum(
        row["details"].get("actual_child_launched") is True for row in report["controls"])
    report["actual_completed_validator_child_count"] = sum(
        row["details"].get("complete_child_value", {}).get("validator_call_count") == 1
        for row in report["controls"])
    report["actual_typed_record_refusal_count"] = sum(
        row["kind"].startswith("typed-") and row["status"] == "PASS" for row in report["controls"])
    report["passed_controls"] = sum(row["status"] == "PASS" for row in report["controls"])
    report["primary_present"] = primary is not None
    if primary is not None:
        report["complete_primary"] = error_record(primary)
    report["all_controls_passed"] = (
        report["passed_controls"] == len(CONTROL_PLAN)
        and report["actual_supervised_child_count"] == len(CONTROL_PLAN) - 1
        and report["actual_completed_validator_child_count"] == len(CONTROL_PLAN) - 1
        and report["actual_typed_record_refusal_count"] == 10
        and report["complete_retention_errors"] == [] and primary is None)
    report["status"] = STATUS if report["all_controls_passed"] else "FAIL_ACTUAL_CONTEXT_SOURCE_CONTROLS"
    fact = write_new(output / "report.json", report)
    saved, saved_fact = whole(output / "report.json", maximum=MAX_REPORT)
    need(exact_value(decode(saved), report) and exact_value(saved_fact, fact),
         "complete final real-supervisor SOURCE report round trip")
    summary = dict(schema=SCHEMA + ".gate", status=report["status"], complete_report=fact,
        source_input=sources["input"], bridge=declaration["programs"]["bridge"],
        controls=len(CONTROL_PLAN), positive_controls=report["positive_count"],
        rejection_controls=report["rejection_count"],
        actual_original_supervisor_children=report["actual_supervised_child_count"],
        actual_completed_validator_children=report["actual_completed_validator_child_count"],
        actual_typed_record_refusals=report["actual_typed_record_refusal_count"],
        actual_CPython=True, actual_file_IO=True, all_controls_passed=report["all_controls_passed"],
        primary_present=report["primary_present"], complete_retention_errors=report["complete_retention_errors"],
        original_supervisor=FIXED_SUPERVISOR, original_private_custody=FIXED_CUSTODY,
        current_public_context=context, **empty_authority())
    write_new(output / "gate-summary.json", summary)
    print(json.dumps(dict(status=report["status"], control_count=len(CONTROL_PLAN),
        actual_original_supervisor_children=report["actual_supervised_child_count"],
        complete_report=fact["identity"], actual_native=False, actual_Torch=False),
        sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["all_controls_passed"] else 1


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("parent", "child"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case")
    parser.add_argument("--record", type=Path)
    parser.add_argument("--record-sha256")
    parser.add_argument("--record-pin-file", type=Path)
    parser.add_argument("--record-pin-file-sha256")
    parser.add_argument("--probe-file", type=Path)
    parser.add_argument("--probe-file-sha256")
    parser.add_argument("--extra-argv")
    args = parser.parse_args()
    if args.mode == "parent":
        need(all(value is None for value in (args.case, args.record, args.record_sha256,
             args.record_pin_file, args.record_pin_file_sha256, args.probe_file,
             args.probe_file_sha256, args.extra_argv)), "no child arguments on actual parent")
        return parent(args)
    need(args.case is not None, "one declared child SOURCE case")
    return child(args)


if __name__ == "__main__":
    raise SystemExit(main())
