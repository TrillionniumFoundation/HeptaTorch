#!/usr/bin/env python3
"""Actual finite collector context creation and complete stopped-child readback.

The original supervisor, private environment, numerical suites and all of their
failure paths remain authoritative. This module never changes an environment.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types
import traceback

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/"
BRIDGE = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/context_bridge.py","blob_sha":"9df5bfdc81669ae450016ddbb8729c11fb785349","bytes":27137,"sha256":"1893fabd9931960c11afd80baf9871f0cf1e0fa88bdef8b16ea141d26279afd9"}''')
REQUEST = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/context_request.py","blob_sha":"2010c38663a85fdf9c8ee692094a0fe224f169cc","bytes":17831,"sha256":"c0ebdc7f039ed62469f71432d51ac7910468911285fed951790f3f21b62c7fdc"}''')
SUPERVISOR = dict(path="tests/current_runtime_process.py",
    blob_sha="d4341ebeaea9423433f92b1ea19807445a843724", bytes=9586,
    sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(value, message):
    if not value:
        raise ValueError("current finite supervised context: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_boundary(root):
    root = Path(root)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir()
         and not root.is_symlink(), "complete actual canonical root")
    path = root / BRIDGE["path"]
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and before.st_size == BRIDGE["bytes"],
         "ordinary exact complete bridge source")
    initial = {key:getattr(before, key) for key in STAT_FIELDS}
    with path.open("rb") as stream:
        need({key:getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS} == initial,
             "same actual bridge source opened")
        raw = stream.read(BRIDGE["bytes"] + 1)
        need({key:getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS} == initial,
             "same whole bridge source read")
    need(identity(raw) == {key:BRIDGE[key] for key in ("blob_sha", "bytes", "sha256")}
         and {key:getattr(path.lstat(), key) for key in STAT_FIELDS} == initial,
         "all three bridge identities and complete physical facts")
    B = types.ModuleType("finite_actual_parent_context_bridge")
    B.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), B.__dict__)
    request_path = root / REQUEST["path"]
    request_raw, request_fact = B.whole(request_path, dict(REQUEST, path=str(request_path)))
    R = types.ModuleType("finite_actual_parent_context_request")
    R.__file__ = str(request_path)
    exec(compile(request_raw, str(request_path), "exec", dont_inherit=True, optimize=0), R.__dict__)
    return B, R


def child_template_argv(args, root, script, executable, flags, backend, side,
                        child_out, copy_fact):
    """The complete original all-child argv and cold suffix, without edits."""
    argv = [str(executable),*flags,str(script),"child","--repository",str(root),
            "--fixture-sha256",args.fixture_sha256,"--operation",args.operation,"--family",args.family,
            "--backend",backend,"--output",str(child_out),
            "--native-execution-input-sha256",args.native_execution_input_sha256,
            "--native-repository",str(args.native_repository.absolute()),
            "--build",str(args.build.absolute()),"--source",str(args.source.absolute()),
            "--base-source",str(args.base_source.absolute()),
            "--original-native",str(args.original_native.absolute()),
            "--active-native-sha256",args.active_native_sha256]
    if side is not None:
        argv += ["--side",side,"--candidate-manifest",copy_fact["path"],
                 "--candidate-sha256",copy_fact["identity"]["sha256"]]

    return argv


def context_arguments(record_pin, request_pin):
    return ["--parent-context-record", record_pin["path"],
            "--parent-context-record-sha256", record_pin["sha256"],
            "--parent-context-request", request_pin["path"],
            "--parent-context-request-sha256", request_pin["sha256"]]


def create_collect_context(args, execution_pin, execution):
    B, R = load_boundary(args.repository.absolute())
    root = B.canonical_directory(args.repository.absolute())
    need(args.mode == "collect" and execution["prefix"] == PREFIX
         and execution["context_bridge"] == BRIDGE and execution["context_request"] == REQUEST,
         "one actual current collector and complete fixed bridge programs")
    producer_pin = execution["numeric_driver"]
    need(producer_pin["path"] == PREFIX + "finite/driver.py"
         and Path(sys.argv[0]).resolve(strict=True) == root / producer_pin["path"],
         "the whole actual collector is the record producer")
    numeric_pin = execution["numeric_fixtures"][args.operation + "/" + args.family]
    need(numeric_pin["sha256"] == args.fixture_sha256,
         "exact current operation and family fixture")
    selected = B.current_selected_environment()
    expected = Path(selected["RUNNER_TEMP"]) / (
        "heptatorch-logical-current-finite-" + selected["GITHUB_RUN_ID"] + "-" +
        selected["GITHUB_RUN_ATTEMPT"]) / args.operation / args.family
    out = args.output.absolute()
    need(out == expected / "qualification" and expected.resolve(strict=True) == expected
         and expected.is_dir() and not out.exists() and not out.is_symlink(),
         "fresh exact same-job current finite family output")
    folder = expected / "current-context"
    need(not folder.exists() and not folder.is_symlink(), "fresh separate parent context directory")
    folder.mkdir(mode=0o700)
    record_path, request_path = folder / "record.json", folder / "request.json"
    named = dict(bridge=BRIDGE, context_request=REQUEST, supervisor=SUPERVISOR,
                 driver=producer_pin, execution_input=execution_pin, numeric_fixture=numeric_pin)
    sources = {name:dict(pin, path=str(root / pin["path"])) for name,pin in named.items()}
    children = []
    for name, backend, side in (("torch", "torch", None), ("native-a", "native", "a"),
                                ("native-b", "native", "b")):
        executable = (args.python.absolute() if backend == "torch"
                      else Path(sys.executable).resolve(strict=True))
        flags = ["-I", "-B"] if backend == "torch" else ["-I", "-S", "-B"]
        manifest = out / "candidate-copy-manifest.json"
        copy_fact = dict(path=str(manifest),
                         identity=dict(sha256="{complete_context_file_sha256:candidate}"))
        argv = child_template_argv(args, root, root / producer_pin["path"], executable, flags,
                                   backend, side, out / "children" / name, copy_fact)
        argv += context_arguments(
            dict(path=str(record_path), sha256="{complete_context_record_sha256}"),
            dict(path=str(request_path), sha256="{complete_context_file_sha256:request}"))
        dynamic = dict(request=str(request_path))
        if side is not None:
            dynamic["candidate"] = str(manifest)
        children.append(dict(role=name, argv=argv, cwd=str(root), program="driver", dynamic_files=dynamic))
    record_pin = B.create_parent_record(record_path, producer_root=root, producer_pin=producer_pin,
        purpose="canonical-finite", sources=sources, children=children)
    request_pin = R.create_request(request_path, record_pin=record_pin, producer_root=root,
        producer_pin=producer_pin, purpose="canonical-finite", sources=sources)
    proof = R.verify_request(request_pin)
    need(proof["role"] == "parent" and proof["shared"]["record"]["pin"] == record_pin,
         "complete live collector parent context was actually verified")
    return request_pin, proof


def child_context(args):
    B, R = load_boundary(args.repository.absolute())
    need(args.mode == "child", "explicit actual child context entry")
    pin, proof = R.request_from_arguments(str(args.parent_context_request.absolute()),
        args.parent_context_request_sha256, str(args.parent_context_record.absolute()),
        args.parent_context_record_sha256)
    name = "torch" if args.backend == "torch" else "native-" + args.side
    need(proof["role"] == name and proof["shared"]["record"]["pin"]["path"] ==
         str(args.parent_context_record.absolute()),
         "this actual original child and its whole four explicit context arguments")
    return pin, proof


def original_child_command(root, request_pin, role):
    B, R = load_boundary(root)
    proof = R.verify_request(request_pin)
    need(proof["role"] == "parent", "only the live original collector chooses its child command")
    value, unused = B.readonly_record(request_pin)
    command = B.child_command(value["record"], producer_root=value["producer_root"],
        producer_pin=value["producer_pin"], purpose=value["purpose"], sources=value["sources"], role=role)
    return command


def verify_stopped_context(root, request_pin, name, report, receipt, argv, cwd):
    """Recheck the complete saved child proof while the original collector lives."""
    B, R = load_boundary(root)
    parent = R.verify_request(request_pin)
    need(parent["role"] == "parent", "the original live collector independently reads its stopped child")
    value, request_fact = B.readonly_record(request_pin)
    record, record_fact = B.checked_record(value["record"], producer_root=value["producer_root"],
        producer_pin=value["producer_pin"], purpose=value["purpose"], sources=value["sources"])
    template, actual_argv, dynamic = B.expanded_child(record, value["record"], name)
    need(argv == actual_argv and str(cwd) == template["cwd"] and receipt["argv"] == argv
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["timeout_seconds"] == 600 and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and "execution_error" not in receipt
         and receipt["cleanup_errors"] == receipt["running_descendants_after_cleanup"] ==
             receipt["terminated_process_groups"] == [],
         "entire original stopped supervisor and exact actual bridged command")
    proof = report["complete_initial_parent_context"]
    need(type(proof) is dict and set(proof) == set(parent)
         and proof["schema"] == parent["schema"] and proof["status"] == parent["status"]
         and proof["role"] == name and B.same_value(proof["context"], parent["context"])
         and B.same_value(proof["shared"], parent["shared"])
         and B.same_value(proof["authority"], parent["authority"]),
         "complete closed child context shares every whole original parent and source fact")
    process = proof["process"]
    need(type(process) is dict and set(process) == {"process", "program", "interpreter", "initial_environment"}
         and B.same_value(process["initial_environment"], B.BASE_ENVIRONMENT),
         "child context was verified before all original private environment updates")
    actual = process["process"]
    need(type(actual) is dict and set(actual) == {
         "pid", "parent_pid", "start_ticks", "cwd", "executable", "argv"}
         and type(actual["pid"]) is type(actual["parent_pid"]) is type(actual["start_ticks"]) is int
         and actual["pid"] == receipt["pid"] and actual["parent_pid"] == os.getpid()
         and actual["parent_pid"] == parent["process"]["process"]["pid"]
         and actual["argv"] == argv and actual["cwd"] == str(cwd)
         and actual["executable"] == str(Path(argv[0]).resolve(strict=True)),
         "the exact stopped child process matches its live original producer and complete argv")
    tracked = [row for row in receipt["tracked_processes"] if row["pid"] == actual["pid"]]
    need(len(tracked) == 1 and type(tracked[0]["start_ticks"]) is int
         and tracked[0]["start_ticks"] == actual["start_ticks"] and tracked[0]["ppid"] == actual["parent_pid"],
         "same original supervisor-tracked child PID and process incarnation")
    program_raw, program_fact = B.whole(record["sources"]["driver"]["pin"]["path"],
                                       record["sources"]["driver"]["pin"])
    interpreter_raw, interpreter_fact = B.whole(actual["executable"])
    need(B.same_value(process["program"], program_fact)
         and B.same_value(process["interpreter"], interpreter_fact),
         "whole stopped child program and executable physical facts")
    expected_bridge = dict(parent["complete_bridge_verification"])
    expected_bridge.update(consumer=process, role=name,
        child_template=dict(template=template, expanded_argv=argv, complete_dynamic_files=dynamic))
    need(B.same_value(proof["complete_bridge_verification"], expected_bridge)
         and B.same_value(R.verify_request(request_pin)["shared"], parent["shared"]),
         "entire same-validator child witness and final live parent recheck")
    return dict(complete_child_verification=proof, complete_parent_recheck=parent,
                original_supervisor_receipt=receipt, complete_argv=argv,
                private_environment_modified=False, numerical_qualification_granted=False)


def finish_collection(args, request_pin, *, original_failure=None):
    """Retain a distinct context postgate after the complete original collector."""
    B, R = load_boundary(args.repository.absolute())
    out = args.output.absolute()
    need(out.is_dir() and out.resolve(strict=True) == out, "actual original collection directory exists")
    report = dict(schema="heptatorch.public-logical.current-finite-context-postgate.v1",
        status="ENTERED", request=request_pin, operation=args.operation, family=args.family,
        original_collector_failure_present=original_failure is not None,
        complete_children=[], complete_retention_errors=[],
        original_supervisor_unchanged=True, original_private_boundary_unchanged=True,
        child_context_verified_before_private_begin=True,
        actual_environment_modified=False, numerical_qualification_granted=False,
        full_PyTorch_qualification_granted=False)
    if original_failure is not None:
        report["original_collector_failure"] = dict(type=type(original_failure).__name__,
            message=str(original_failure), complete_traceback="".join(traceback.format_exception(original_failure)))
    primary = None
    try:
        collection_raw, collection_fact = B.whole(out / "collection-report.json")
        collection = B.decode(collection_raw)
        report["complete_original_collection"] = collection_fact
        need(original_failure is None and collection["status"] == "PASS_FINITE_LOGICAL_WITH_ALL_ORIGINAL_CUSTODY"
             and collection["primary_present"] is False and collection["complete_retention_errors"] == [],
             "original complete finite collection actually passed before context readback")
        need([row["name"] for row in collection["complete_processes"]] == ["torch", "native-a", "native-b"],
             "three whole original process records in exact order")
        for row in collection["complete_processes"]:
            name, argv = row["name"], row["argv"]
            directory = out / "processes" / name
            raw, runner_fact = B.whole(directory / "runner.json")
            receipt = B.decode(raw)
            need(B.same_value(receipt, row["complete_original_supervisor"]),
                 "original complete runner agrees with retained collector")
            stream_facts = {}
            for stream in ("stdout", "stderr"):
                raw, fact = B.whole(directory / ("runner." + stream)) if (directory / ("runner." + stream)).stat().st_size else empty_stream(directory / ("runner." + stream), B)
                need(receipt[stream + "_bytes"] == len(raw)
                     and receipt[stream + "_sha256"] == identity(raw)["sha256"],
                     "whole original stopped stream identity")
                stream_facts[stream] = fact
            child_raw, child_fact = B.whole(out / "children" / name / "child-report.json")
            child = B.decode(child_raw)
            need(child["status"] == "PASS_COMPLETE_ACTUAL_FINITE_LOGICAL_CHILD"
                 and child["primary_present"] is False and child["complete_retention_errors"] == [],
                 "whole original child result passed independently")
            proof = verify_stopped_context(args.repository.absolute(), request_pin, name,
                child, receipt, argv, args.repository.absolute())
            report["complete_children"].append(dict(role=name, complete_runner=runner_fact,
                complete_original_streams=stream_facts, complete_child_report=child_fact,
                complete_context_readback=proof))
        need(B.whole(out / "collection-report.json") == (collection_raw, collection_fact),
             "whole original collection unchanged after every context readback")
        report["status"] = "PASS_CURRENT_FINITE_COMPLETE_STOPPED_CONTEXT"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_CURRENT_FINITE_COMPLETE_STOPPED_CONTEXT"
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    report["primary_present"] = primary is not None
    target = out / "collection-context-gate.json"
    raw = B.encode(report)
    need(len(raw) <= 8388608 and not target.exists() and not target.is_symlink(),
         "bounded fresh whole context postgate")
    with target.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete context postgate saved")
    saved, fact = B.whole(target)
    need(saved == raw and B.same_value(B.decode(saved), report),
         "complete context postgate strict native JSON readback")
    if primary is not None and original_failure is None:
        raise primary
    return dict(fact=fact, value=report)


def empty_stream(path, B):
    """Permit only the exact original zero-byte stdout/stderr case."""
    path = Path(path)
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical empty original stream")
    before = path.lstat()
    first = {key:getattr(before, key) for key in STAT_FIELDS}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == 0,
         "ordinary exact zero-byte original stream")
    with path.open("rb") as stream:
        need({key:getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS} == first,
             "same exact empty original stream opened")
        raw = stream.read(1)
        need({key:getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS} == first,
             "same empty original stream read")
    need(raw == b"" and {key:getattr(path.lstat(), key) for key in STAT_FIELDS} == first,
         "complete stable zero-byte original stream")
    return raw, dict(path=str(path), identity=identity(raw), stat=first)
