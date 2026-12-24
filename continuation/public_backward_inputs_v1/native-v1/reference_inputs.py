#!/usr/bin/env python3
"""Actual fixed-wheel public backward lifecycle observations; no derivative model."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types
import warnings

PREFIX = "continuation/public_backward_inputs_v1/native-v1/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
UTILITY = {
    "path": "continuation/source33_r45_geometry_postcondition_v1/apply_repair.py",
    "blob_sha": "3d0f44437b30adc5f003eb1629a8df5137d9e7fd",
    "bytes": 20321,
    "sha256": "6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b"
}
CASES = {
    "path": "continuation/public_backward_inputs_v1/native-v1/cases.py",
    "blob_sha": "3cbe324a6e7cf0e22707b0bd0bc3ed79a1877330",
    "bytes": 18060,
    "sha256": "ed61c2a056e75b53022f1c5642cfe725f9d860667bbf433688daf475657301cc"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORACLE_VERSION = "2.15.0+cpu"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
INPUT_SCHEMA = "heptatorch.public-backward-inputs.reference-input.v1"
CHILD_SCHEMA = "heptatorch.public-backward-inputs.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_BACKWARD_INPUTS35_48_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_BACKWARD_INPUTS35_48_CHILD"
FAMILY_SCHEMA = "heptatorch.public-backward-inputs.actual-torch-reference.v1"
FAMILY_PASS = "PASS_COMPLETE_ACTUAL_TORCH_BACKWARD_INPUTS35_48"
REPORT_LIMIT_BYTES = 64 << 20
TERMINAL_CONTRACT = {
    "original_reference": {
        "path": "continuation/public_backward_retain_none_v1/native-v1/reference_backward.py",
        "blob_sha": "8c3961fc3f1d90f00dd7e9d556ae6d270e70d48d",
        "bytes": 28919,
        "sha256": "d7bb927824177eb92d4b575c0545c9435044128f8e9cf04cb53d981ab69825aa"
    },
    "actual_success": {
        "path": "continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/fixtures/actual-success-receipt.json",
        "blob_sha": "ca83492c711202ad3547fc069a01f92aaea6aaae",
        "bytes": 1670,
        "sha256": "ff291feb3fa854b77a25da9424052a34e7a1480d7af482aaf99e392868a93197"
    },
    "supervisor": {
        "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
        "bytes": 9586,
        "path": "tests/current_runtime_process.py",
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    }
}


def put_report(A, path, raw, mode=0o600):
    A.need(type(raw) is bytes and len(raw) <= REPORT_LIMIT_BYTES,
           "complete report exceeds fixed 64MiB write bound")
    path = Path(path)
    A.no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        A.need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = A.Custody()
    A.need(check.read(path, A.identity(raw), REPORT_LIMIT_BYTES) == raw,
           "whole output write/readback")
    return dict(path=str(path), **A.identity(raw))


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    raw = path.read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if got != {k: UTILITY[k] for k in got}:
        raise ValueError("complete original physical-custody utility")
    A = types.ModuleType("backward_reference_original_utility")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child), "original isolated CPython3.12 flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "reference-input.json", "fixed reference root,cwd,input")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "whole caller-bound reference input")
    I = A.decode(raw)
    R = A.load_module(custody.read(root / PARENT_REFERENCE["path"], PARENT_REFERENCE, 1 << 20),
        root / PARENT_REFERENCE["path"], "backward_reference_original_parent")
    A.need(I["schema"] == INPUT_SCHEMA and A.same(I["parent_reference"], PARENT_REFERENCE)
           and A.same(I["cases"], CASES) and A.same(I["dependencies"], R.FIXED)
           and A.same(I["terminal_contract"], TERMINAL_CONTRACT)
           and set(I["programs"]) == {"reference"} and I["case_count"] == 35
           and I["backward_attempts"] == 48 and I["supported_dtypes"] == [0]
           and I["maximum_targets"] == 2
           and I["selected_nonleaf_behavior_from_actual_observations"] is True
           and I["reference_children"] == 1 and I["child_deadline_seconds"] == 600
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT
           and I["oracle_version"] == ORACLE_VERSION
           and I["full_PyTorch_qualification"] is False, "complete fixed actual lifecycle contract")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "actual fixed reference program path")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    pin = I["layout_custody"]
    A.need(pin["path"] == "tests/rankn_expand_v1/reference.py"
           and pin["blob_sha"] == "8cc31bd773615cd486794d19902ee39ada6c2d25",
           "original actual dynamic private-prepare dependency")
    compile(custody.read(root / pin["path"], pin, 1 << 20), pin["path"], "exec", dont_inherit=True)
    K = A.load_module(custody.read(root / CASES["path"], CASES, 1 << 20),
        root / CASES["path"], "backward_reference_fixed_cases")
    supervisor = A.load_module(bodies["supervisor"], root / R.FIXED["supervisor"]["path"],
                               "backward_reference_original_supervisor")
    plan = K.case_plan()
    A.need(len(plan) == 35, "complete declared35 actual public cases")
    return A, custody, I, root, R, K, supervisor, bodies


class TorchAPI:
    def __init__(self, A, K, torch):
        self.A, self.K, self.torch = A, K, torch
        self.held = []
        self.partial_case = None
        self.warning_records = []

    def hold(self, value):
        self.held.append(value)
        return value

    def tensor(self, desc, dtype, label):
        torch = self.torch
        raw = bytearray.fromhex(desc["logical_hex"])
        value = torch.frombuffer(raw, dtype=getattr(torch, dtype)).clone().reshape(desc["shape"])
        value.requires_grad_(desc["requires_grad"])
        return self.hold(value)

    def multiply(self, left, right, label):
        return self.hold(left * right)

    def add(self, left, right, label):
        return self.hold(left + right)

    def snapshot(self, value, label):
        torch = self.torch
        self.A.need(value.device.type == "cpu" and value.dtype in (torch.float32, torch.float64),
                    "actual fixed CPU F32/F64 Tensor")
        raw = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
        physical = bytes(value.untyped_storage())
        row = dict(dtype=0 if value.dtype == torch.float32 else 4, width=value.element_size(),
            shape=list(value.shape), strides=list(value.stride()), offset=value.storage_offset(),
            storage_bytes=len(physical), numel=value.numel(), logical_hex=raw.hex(),
            physical_hex=physical.hex(), requires_grad=value.requires_grad,
            is_leaf=value.is_leaf, version=value._version)
        self.K.metadata_contract(row)
        return row

    def gradient(self, value, label):
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            result = value.grad
        self.warning_records.extend(dict(category=w.category.__name__, message=str(w.message),
            filename=w.filename, lineno=w.lineno) for w in captured)
        return None if result is None else self.hold(result)

    def reset_grad(self, value, label):
        value.grad = None

    def mutate_no_grad(self, value, scalar, label):
        with self.torch.no_grad():
            return value.fill_(scalar)

    def backward(self, value, seed, retain, label):
        args = {} if seed is None else {"gradient": seed}
        if retain != "default":
            args["retain_graph"] = {"None": None, "False": False, "True": True}[retain]
        return value.backward(**args)

    def validate_expected_error(self, error, kind):
        text = str(error)
        wanted = ("Trying to backward through the graph a second time" if
                  kind == "released-graph-error" else "modified by an inplace operation")
        self.A.need(isinstance(error, RuntimeError) and wanted in text,
                    "actual original Torch backward error class and semantic cause")


    def retains(self, value, label):
        result = value.retains_grad
        self.A.need(type(result) is bool, "actual public retained-gradient flag")
        return result

    def retain(self, value, label):
        return value.retain_grad()

    def assign_grad(self, value, gradient, label):
        value.grad = gradient

    def backward_inputs(self, value, seed, retain, inputs, label):
        args = dict(inputs=inputs)
        if seed is not None:
            args["gradient"] = seed
        if retain != "default":
            args["retain_graph"] = {"None": None, "False": False, "True": True}[retain]
        return value.backward(**args)

    def classify_backward_error(self, error):
        text = str(error)
        if isinstance(error, RuntimeError) and "Trying to backward through the graph a second time" in text:
            return "released-graph-error"
        if isinstance(error, RuntimeError) and "modified by an inplace operation" in text:
            return "saved-version-error"
        if isinstance(error, RuntimeError) and (
                "requires_grad=False" in text or "does not require grad" in text):
            return "requires-grad-error"
        raise ValueError("unexpected actual fixed Torch backward(inputs) error: " + text) from error


def terminal_contract_source(A, custody, root):
    """Execute only the exact production completion predicate on retained receipt data."""
    import ast
    actual_raw = custody.read(root / TERMINAL_CONTRACT["actual_success"]["path"],
                              TERMINAL_CONTRACT["actual_success"], 1 << 20)
    original_raw = custody.read(root / TERMINAL_CONTRACT["original_reference"]["path"],
                                TERMINAL_CONTRACT["original_reference"], 1 << 20)
    supervisor_raw = custody.read(root / TERMINAL_CONTRACT["supervisor"]["path"],
                                  TERMINAL_CONTRACT["supervisor"], 1 << 20)
    current_raw = custody.read(Path(__file__).absolute(), limit=1 << 20)
    actual = A.decode(actual_raw)
    A.need(type(actual) is dict and "timed_out" not in actual
           and actual["started"] is True and actual["exit_code"] == 0
           and actual["forced_cleanup"] is False
           and actual["terminated_process_groups"] == []
           and actual["cleanup_errors"] == [] and actual["running_descendants_after_cleanup"] == []
           and actual["stdout_EOF"] is True and actual["stderr_EOF"] is True
           and type(actual["timeout_seconds"]) is int and actual["timeout_seconds"] == 600,
           "complete actual original successful supervisor receipt")
    supervisor_tree = ast.parse(supervisor_raw)
    executes = [node for node in supervisor_tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "execute"]
    A.need(len(executes) == 1, "one complete original supervisor execute definition")
    writes = []
    for node in ast.walk(executes[0]):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name)
                        and target.value.id == "receipt" and isinstance(target.slice, ast.Constant)
                        and target.slice.value == "timed_out"):
                    writes.append(node)
    A.need(len(writes) == 2 and all(isinstance(node.value, ast.Constant)
           and node.value.value is True for node in writes),
           "original supervisor creates the timeout field only as True on its two timeout paths")
    message = "actual private child completed normally without any forced cleanup"
    def extract(raw):
        tree = ast.parse(raw)
        functions = [node for node in tree.body
                     if isinstance(node, ast.FunctionDef) and node.name == "verify_child"]
        A.need(len(functions) == 1, "one complete reference stopped verifier")
        found = [node for node in ast.walk(functions[0])
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and isinstance(node.func.value, ast.Name) and node.func.value.id == "A"
                 and node.func.attr == "need" and len(node.args) == 2
                 and isinstance(node.args[1], ast.Constant) and node.args[1].value == message]
        A.need(len(found) == 1, "unique unchanged production completion gate")
        expression = found[0].args[0]
        return compile(ast.fix_missing_locations(ast.Expression(expression)),
                       "<exact-retained-production-predicate>", "eval"), ast.dump(expression, include_attributes=False)
    old_gate, old_ast = extract(original_raw)
    new_gate, new_ast = extract(current_raw)
    A.need(old_ast != new_ast, "the actual failing and corrected predicates are distinct")
    def evaluate(gate, value):
        return eval(gate, {"__builtins__": {}}, {"returned": value})
    rows = []
    try:
        evaluate(old_gate, actual)
    except KeyError as error:
        A.need(error.args == ("timed_out",), "the exact original actual failure is reproduced")
        rows.append(dict(name="original-actual-success-reproduces-KeyError", kind="original-refusal",
                         error_type=type(error).__name__, error_args=list(error.args)))
    else:
        raise ValueError("original missing-field failure was not reproduced")
    A.need(evaluate(new_gate, actual) is True, "corrected production predicate accepts the whole actual receipt")
    rows.append(dict(name="actual-success-with-absent-timeout-field", kind="accept"))
    variants = [
        ("timeout-true", "timed_out", True, False),
        ("timeout-false-is-still-not-a-normal-producer-record", "timed_out", False, False),
        ("timeout-null", "timed_out", None, False),
        ("timeout-integer-zero", "timed_out", 0, False),
        ("nonzero-exit", "exit_code", 1, False),
        ("signal-exit", "exit_code", -9, False),
        ("forced-cleanup", "forced_cleanup", True, False),
        ("integer-false-cleanup", "forced_cleanup", 0, False),
        ("null-cleanup", "forced_cleanup", None, False),
        ("terminated-group", "terminated_process_groups", [actual["pid"]], False),
        ("null-terminated-groups", "terminated_process_groups", None, False),
        ("missing-exit", "exit_code", None, True),
        ("missing-forced-cleanup", "forced_cleanup", None, True),
        ("missing-terminated-groups", "terminated_process_groups", None, True),
    ]
    for name, field, value, remove in variants:
        altered = A.decode(A.encode(actual))
        if remove:
            del altered[field]
        else:
            altered[field] = value
        error_type = None
        try:
            accepted = evaluate(new_gate, altered)
        except KeyError as error:
            A.need(remove and error.args == (field,), "only the exact missing required field may raise")
            accepted, error_type = False, type(error).__name__
        A.need(accepted is False, "the exact production predicate must reject " + name)
        rows.append(dict(name=name, kind="reject", field=field, field_removed=remove,
                         supplied_value=None if remove else value, error_type=error_type))
    A.need(len(rows) == 16 and sum(row["kind"] == "reject" for row in rows) == 14,
           "all exact terminal-contract SOURCE boundaries")
    A.need(A.same(actual, A.decode(actual_raw)), "the complete retained original receipt was never modified")
    return dict(schema="heptatorch.public-backward-retain-none.terminal-contract-source.v1",
        status="PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY", control_count=16,
        accepted_current=1, reproduced_original_failure=1, rejected_mutations=14, controls=rows,
        actual_original_receipt=TERMINAL_CONTRACT["actual_success"],
        original_reference=TERMINAL_CONTRACT["original_reference"],
        original_supervisor=TERMINAL_CONTRACT["supervisor"],
        original_predicate_ast=old_ast, corrected_predicate_ast=new_ast,
        complete_original_receipt=actual, actual_supervisor_execution=False,
        actual_Torch_executed=False, actual_native_HIA=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def source_controls(A, K, root, custody):
    plan = K.case_plan()
    attempts = [s for c in plan for s in c["steps"] if s["kind"] == "backward-inputs"]
    A.need(len(plan) == 35 and len(attempts) == 48
           and K.CASE_COUNT == 35 and K.BACKWARD_ATTEMPTS == 48,
           "whole selected-input plan with original32 and three additional poststate boundaries")
    untracked_ids = {"float32/nonleaf-then-requires-grad-false",
                     "float32/requires-grad-false-then-nonleaf"}
    for c in plan:
        A.need(c["dtype"] == "float32" and c["dtype_code"] == 0 and c["width"] == 4
               and c["x"]["requires_grad"] is True
               and c["z"]["requires_grad"] is (c["id"] not in untracked_ids)
               and c["u"]["requires_grad"] is True, "finite actual F32 graph and target inputs")
        for d in (c["x"], c["z"], c["u"], c["seed"], c["initial_gradient"]):
            if d is not None:
                A.need(d["shape"] in ([], [3]) and type(d["requires_grad"]) is bool
                       and bytes.fromhex(d["logical_hex"]).hex() == d["logical_hex"]
                       and len(bytes.fromhex(d["logical_hex"])) ==
                           (3 if d["shape"] == [3] else 1) * 4,
                       "all finite original floating words retained in full")
    A.need({c["id"] for c in plan if c["z"]["requires_grad"] is False} == untracked_ids
           and sum(s["expected"] == "requires-grad-error" for s in attempts) == 2,
           "two exact ordered invalid-target observations and their following successful backward")
    return dict(schema="heptatorch.public-backward-inputs.reference-source.v1",
        status="PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY", case_count=35, backward_attempts=48,
        complete_cases=plan, supported_dtypes=[0], maximum_targets=2,
        selected_nonleaf_behavior_from_actual_observations=True,
        terminal_contract=terminal_contract_source(A, custody, root),
        actual_Torch_executed=False, actual_native_HIA=False, native_numeric_qualification=False)

def child(args):
    A, custody, I, root, R, K, supervisor, bodies = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original private BASE3 x86 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external child output")
    output.mkdir(mode=0o700)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED_ONCE", cases=[], case_files=[],
        actual_Torch_executed=False, native_HIA_executed=False, full_PyTorch_qualification=False,
        source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
        cases_source=CASES, complete_preparation=R.preparation_binding(prep),
        complete_original_private_finish=False, primary_failure=None, retention_failures=[])
    state = primary = api = None
    try:
        env, private = R.original_boundary(A, custody, root, bodies)
        state = private.begin(env, output, Path(__file__).absolute())
        torch = state["torch"]
        A.need(torch.__version__ == ORACLE_VERSION and torch.version.git_version == ORACLE_COMMIT,
               "actual official fixed-wheel identity")
        report["actual_Torch_executed"] = True
        report["torch_identity"] = dict(version=torch.__version__, git_version=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            python=str(Path(sys.executable).resolve()), original_eleven_predicates=state["provenance"])
        for ordinal, case in enumerate(K.case_plan()):
            api = TorchAPI(A, K, torch)
            value = K.execute_case(api, case)
            K.validate_case(value, case)
            fact = A.put(output / ("case-" + str(ordinal).zfill(2) + ".json"), A.encode(value))
            report["case_files"].append(fact)
            report["cases"].append(value)
            api = None
        A.need(len(report["cases"]) == 35, "all35 actual public selected-input cases completed")
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                         traceback=traceback.format_exc())
        if api is not None and api.partial_case is not None:
            report["partial_case"] = api.partial_case
            A.put(output / "partial-case.json", A.encode(api.partial_case))
    finally:
        if state is not None:
            try:
                private.finish(state)
                report["complete_original_private_finish"] = True
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        try:
            custody.stable()
            report["complete_fixed_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = CHILD_PASS if primary is None else CHILD_FAIL
        pin = put_report(A, output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def verify_child(A, custody, root, R, K, I, bodies, prep, output, argv, returned):
    process, child_output = output / "process", output / "output"
    terminal = R.full_terminal(A, custody, process, returned, argv, 600)
    A.need(returned["exit_code"] == 0 and "timed_out" not in returned
           and returned["forced_cleanup"] is False and returned["terminated_process_groups"] == [],
           "actual private child completed normally without any forced cleanup")
    env, private = R.original_boundary(A, custody, root, bodies)
    full_private = private.read(env, child_output, process, returned, argv, 600)
    raw = custody.read(child_output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == CHILD_SCHEMA and report["status"] == CHILD_PASS
           and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
           and report["complete_original_private_finish"] is True
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["cases_source"], CASES)
           and A.same(report["complete_preparation"], R.preparation_binding(prep))
           and len(report["cases"]) == len(report["case_files"]) == 35,
           "complete actual child report and all original private predicates")
    files = []
    for ordinal, (case, value, fact) in enumerate(zip(K.case_plan(), report["cases"], report["case_files"])):
        K.validate_case(value, case)
        path = child_output / ("case-" + str(ordinal).zfill(2) + ".json")
        A.need(fact["path"] == str(path), "exact actual case file path")
        body = custody.read(path, fact, 1 << 20)
        A.need(A.same(A.decode(body), value), "whole actual case report equality")
        files.append(custody.files[str(path)])
    stdout = A.decode(custody.read(process / "runner.stdout", limit=1 << 20))
    A.need(A.same(stdout, dict(status=CHILD_PASS,
        report=dict(path=str(child_output / "report.json"), **A.identity(raw)))),
        "whole child stdout binds its complete report")
    return dict(terminal=terminal, child_report=report, child_report_fact=custody.files[str(child_output / "report.json")],
                case_files=files), full_private


def family_report(A, K, report):
    rows = report["cases"]
    A.need(len(rows) == 35, "complete actual fixed35 reference population")
    for value, case in zip(rows, K.case_plan()):
        K.validate_case(value, case)
    actions = [s for c in rows for s in c["steps"] if s["request"]["kind"] == "backward-inputs"]
    A.need(len(actions) == 48, "all48 whole actual backward inputs observations")
    return dict(schema=FAMILY_SCHEMA, status=FAMILY_PASS, cases_source=CASES,
        source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
        torch_identity=report["torch_identity"], cases=rows, case_count=35, backward_attempts=48,
        observed_successes=sum(s["outcome"] == "success" for s in actions),
        observed_released_errors=sum(s["error_kind"] == "released-graph-error" for s in actions),
        observed_Saved_version_errors=sum(s["error_kind"] == "saved-version-error" for s in actions),
        observed_requires_grad_errors=sum(s["error_kind"] == "requires-grad-error" for s in actions),
        observed_nonleaf_retains_and_saved_order=True, actual_Torch_executed=True,
        actual_native_HIA=False, native_numeric_qualification=False, full_PyTorch_qualification=False)

def complete_inventory(A, custody, output, *, excluding=()):
    names = [name for name in A.inventory(output) if name not in excluding]
    facts = {}
    total = 0
    for name in names:
        path = output / name
        raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
        total += len(raw)
        A.need(total <= 512 << 20, "finite complete reference output tree bound")
        facts[name] = custody.files[str(path)]
    A.need(names == [name for name in A.inventory(output) if name not in excluding],
           "whole output roster stable across complete reads")
    return facts


def run(args):
    A, custody, I, root, R, K, supervisor, bodies = bootstrap(
        args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh complete actual reference output")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.public-backward-inputs.complete-reference.v1",
        status="ENTERED_ONCE", reference_input=dict(path=str(Path(args.input).absolute()),
        **A.identity(custody.read(Path(args.input).absolute()))), source_controls=None,
        actual_Torch_executed=False, actual_Torch_execution_evidence="NOT_ATTEMPTED",
        native_HIA_executed=False, numeric_qualification=False, full_PyTorch_qualification=False,
        primary_failure=None, retention_failures=[], complete_child=None)
    primary = returned = prep = None
    area = output / "one-child"
    area.mkdir(mode=0o700)
    process, child_output = area / "process", area / "output"
    process.mkdir(mode=0o700)
    argv = None
    try:
        report["source_controls"] = source_controls(A, K, root, custody)
        A.put(output / "source-report.json", A.encode(report["source_controls"]))
        prep = R.preparation(A, custody, root, args.reference_root)
        argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(Path(args.input).absolute()),
            "--input-sha256", args.input_sha256, "--reference-root", prep["reference_root"],
            "--output", str(child_output)]
        A.put(process / "intent.json", A.encode(dict(argv=argv, cwd=str(root),
                                                   timeout_seconds=600, environment=BASE_ENV)))
        report["actual_Torch_executed"] = None
        report["actual_Torch_execution_evidence"] = "UNKNOWN_CHILD_ATTEMPT_WITHOUT_COMPLETE_REPORT"
        with (process / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = supervisor.execute(argv, process, 600, cwd=root, mirror_stderr=False)
        result, full_private = verify_child(A, custody, root, R, K, I, bodies, prep, area, argv, returned)
        private_pin = put_report(A, area / "private-readback.json", A.encode(full_private))
        result["complete_private_readback"] = private_pin
        report["complete_child"] = result
        family = family_report(A, K, result["child_report"])
        report["family"] = put_report(A, output / "reference.json", A.encode(family))
        report["complete_preparation"] = R.preparation_binding(prep)
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                         traceback=traceback.format_exc())
        A.put(output / "FAILURE.json", A.encode(report["primary_failure"]))
    finally:
        if (child_output / "report.json").is_file():
            try:
                child_raw = custody.read(child_output / "report.json", limit=REPORT_LIMIT_BYTES)
                child_report = A.decode(child_raw)
                A.need(child_report["schema"] == CHILD_SCHEMA
                       and child_report["status"] in (CHILD_PASS, CHILD_FAIL)
                       and type(child_report["actual_Torch_executed"]) is bool
                       and child_report["native_HIA_executed"] is False
                       and A.same(child_report["cases_source"], CASES), "whole original failed child evidence")
                report["actual_Torch_executed"] = child_report["actual_Torch_executed"]
                report["actual_Torch_execution_evidence"] = "COMPLETE_IDENTITY_BOUND_CHILD_REPORT"
                report["retained_child_report"] = dict(path=str(child_output / "report.json"), **A.identity(child_raw))
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        if argv is not None and (process / "runner.json").is_file():
            try:
                saved = A.decode(custody.read(process / "runner.json"))
                report["retained_original_terminal"] = R.full_terminal(A, custody, process, saved, argv, 600)
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        try:
            report["complete_output_files_before_report"] = complete_inventory(A, custody, output)
            custody.stable()
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = ("PASS_COMPLETE_ACTUAL_BACKWARD_REFERENCE_ONLY" if primary is None else
                            "FAIL_COMPLETE_ACTUAL_BACKWARD_REFERENCE")
        pin = put_report(A, output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return read_complete_reference(args.repository, args.input, args.input_sha256, args.reference_root, output)


def read_complete_reference(repository, input_path, input_sha256, reference_root, output):
    A, custody, I, root, R, K, supervisor, bodies = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    A.no_links(output)
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.public-backward-inputs.complete-reference.v1"
           and report["status"] == "PASS_COMPLETE_ACTUAL_BACKWARD_REFERENCE_ONLY"
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
           and report["actual_Torch_execution_evidence"] == "COMPLETE_IDENTITY_BOUND_CHILD_REPORT"
           and report["numeric_qualification"] is False and report["full_PyTorch_qualification"] is False,
           "only complete actual stopped reference accepted")
    A.need(A.same(report["reference_input"], dict(path=str(Path(input_path).absolute()),
        **A.identity(custody.read(Path(input_path).absolute())))), "same complete original reference input")
    source = source_controls(A, K, root, custody)
    A.need(A.same(report["source_controls"], source)
           and A.same(A.decode(custody.read(output / "source-report.json")), source),
           "whole declared reference SOURCE is recomputed")
    prep = R.preparation(A, custody, root, reference_root)
    A.need(A.same(report["complete_preparation"], R.preparation_binding(prep)),
           "whole original private preparation is re-read")
    area, process = output / "one-child", output / "one-child/process"
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
        "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
        "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
        "--output", str(area / "output")]
    returned = A.decode(custody.read(process / "runner.json"))
    result, full_private = verify_child(A, custody, root, R, K, I, bodies, prep, area, argv, returned)
    private_raw = custody.read(area / "private-readback.json", limit=REPORT_LIMIT_BYTES)
    A.need(A.same(A.decode(private_raw), full_private), "entire stopped original private readback is identical")
    result["complete_private_readback"] = dict(path=str(area / "private-readback.json"), **A.identity(private_raw))
    A.need(A.same(result, report["complete_child"])
           and A.same(report["retained_original_terminal"], result["terminal"])
           and A.same(report["retained_child_report"], dict(path=str(area / "output/report.json"),
               **result["child_report_fact"]["identity"])),
           "all actual child facts, retained streams and observations re-read")
    family = family_report(A, K, result["child_report"])
    family_raw = custody.read(output / "reference.json", report["family"], REPORT_LIMIT_BYTES)
    A.need(report["family"]["path"] == str(output / "reference.json")
           and A.same(A.decode(family_raw), family), "complete actual reference family re-derived")
    facts = complete_inventory(A, custody, output, excluding=("report.json",))
    A.need(A.same(facts, report["complete_output_files_before_report"]), "every original retained file unchanged")
    custody.stable()
    return dict(schema="heptatorch.public-backward-inputs.complete-stopped-reference.v1",
        status="PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY",
        report=dict(path=str(output / "report.json"), **A.identity(raw)), family=family,
        complete_child=result, complete_private_readback_identity=A.identity(private_raw),
        complete_retained_files=facts, actual_Torch_executed=True, actual_native_HIA=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("source", "child", "run", "read"))
    p.add_argument("--repository", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--input-sha256", required=True)
    p.add_argument("--reference-root")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    if args.mode == "child":
        child(args)
    elif args.mode == "run":
        run(args)
    elif args.mode == "read":
        value = read_complete_reference(args.repository, args.input, args.input_sha256,
                                        args.reference_root, args.output)
        print(json.dumps(dict(status=value["status"], report=value["report"]), sort_keys=True), flush=True)
    else:
        A, custody, I, root, R, K, supervisor, bodies = bootstrap(
            args.repository, args.input, args.input_sha256)
        output = Path(args.output).absolute()
        A.no_links(output.parent)
        A.need(not output.exists() and output.parent.is_dir() and not output.is_relative_to(root),
               "fresh external SOURCE output")
        output.mkdir(mode=0o700)
        value = source_controls(A, K, root, custody)
        pin = A.put(output / "report.json", A.encode(value))
        custody.stable()
        print(json.dumps(dict(status=value["status"], report=pin, case_count=35,
                              backward_attempts=48), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
