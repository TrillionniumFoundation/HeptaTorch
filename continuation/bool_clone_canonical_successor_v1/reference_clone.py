#!/usr/bin/env python3
"""One independently supervised fixed-wheel child observes24 complete clone byte/layout cases."""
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

PREFIX = "continuation/bool_clone_canonical_successor_v1/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
SELECTION = {
    "path": "continuation/bool_clone_raw_preservation_v1/clone-selection.json",
    "blob_sha": "df532b160c3c66e223d143bdac679c78f5b1457d",
    "bytes": 2691,
    "sha256": "84b17dfa198d031ee18b4f94e9bbf6636a62141f6d0b81e11c4fccefcfb41b0c"
}
CASES = {
    "path": "continuation/bool_clone_raw_preservation_v1/cases.py",
    "blob_sha": "faef0b90c4e8ea4200e7d1af35dadb29f02ed330",
    "bytes": 8373,
    "sha256": "8d1fc673e10915bca905af453047c8b6d96163ceeff306b965601c09e55bbd04"
}
UTILITY = {
    "path": "continuation/source33_r45_geometry_postcondition_v1/apply_repair.py",
    "blob_sha": "3d0f44437b30adc5f003eb1629a8df5137d9e7fd",
    "bytes": 20321,
    "sha256": "6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORACLE_VERSION = "2.15.0+cpu"
SCHEMA = "heptatorch.canonical-bool-clone.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.canonical-bool-clone.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_CANONICAL_BOOL_CLONE24_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_CANONICAL_BOOL_CLONE24_CHILD"
PARENT_SCHEMA = "heptatorch.canonical-bool-clone.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_CANONICAL_BOOL_CLONE24_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_CANONICAL_BOOL_CLONE24_TORCH_REFERENCE"
HISTORICAL_EVIDENCE = {
    "observations": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v384/bool24/complete24-observations.json",
        "blob_sha": "af6d7ae454bc816679d7ceeaaf3c84ce11cf57fa",
        "bytes": 99848,
        "sha256": "27b310e329acb9361b6eda3aff09c0a73752fa957caa7b84dadb5aa3bccc50b1"
    },
    "child_report": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v384/bool24/original-assertion-child-report.json",
        "blob_sha": "69bcedf955433fa59def3761236bf4cec9bba9b9",
        "bytes": 165771,
        "sha256": "5d5321fd51df1d377bd34d4b7feb4eeaee94ce950189273c1229a3f1cc3e0bbe"
    },
    "prior_reference": {
        "path": "continuation/bool_clone_private_cache_v1/reference_clone.py",
        "blob_sha": "db2f85b303595d449e301f41fd15f360befb8ddc",
        "bytes": 44949,
        "sha256": "28cf3980df0648054755a30f1010abf41deeb132844ec9f6991b8ac89e3ce09f"
    }
}
EXPECTED_IDS = [
    "bool-scalar-00",
    "bool-scalar-01",
    "bool-scalar-02",
    "bool-scalar-7f",
    "bool-scalar-80",
    "bool-scalar-ff",
    "bool-all256-rank1",
    "bool-canonical-rank1",
    "bool-all256-rank5",
    "bool-all256-rank64",
    "bool-permuted",
    "bool-gapped",
    "bool-broadcast",
    "bool-overlap",
    "bool-singleton-large-strides",
    "bool-empty",
    "bool-empty-offset",
    "bool-channels-last",
    "bool-channels-last-3d",
    "regression-float32",
    "regression-int64",
    "regression-float64",
    "regression-float16",
    "regression-bfloat16"
]


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("clone24_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "clone-reference-input.json",
           "exact independent reference checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound independent reference input")
    I = A.decode(raw)
    pp = PARENT_REFERENCE
    path = root / pp["path"]
    R = A.load_module(custody.read(path, pp, 1 << 20), path, "clone24_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], pp)
           and A.same(I["selection"], SELECTION) and A.same(I["cases_source"], CASES)
           and A.same(I["dependencies"], R.FIXED)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and A.same([I["declared_case_count"], I["actual_reference_attempts"],
                       I["complete_reference_children"], I["child_deadline_seconds"]], [24, 24, 1, 600])
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"}
           and A.same(I["historical_evidence"], HISTORICAL_EVIDENCE),
           "independent clone24 contract preserves every original private custody requirement")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete independent reference entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    selection = A.decode(custody.read(root / SELECTION["path"], SELECTION, 1 << 20))
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    role = "supervisor"
    modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"], "clone24_original_" + role)
    case_bytes = custody.read(root / CASES["path"], CASES, 1 << 20)
    modules["clone_cases"] = A.load_module(case_bytes, root / CASES["path"], "clone24_complete_cases")
    case_plan(A, R, modules, selection)
    modules["contract_review"] = review_historical_contract(A, custody, root, modules["clone_cases"])
    return A, custody, I, root, R, modules, bodies, selection

def case_plan(A, R, modules, selection):
    rows = modules["clone_cases"].cases()
    A.need(len(rows) == 24 and [row["id"] for row in rows] == list(EXPECTED_IDS)
           and sum(row["dtype"] == 1 for row in rows) == 19, "complete24 byte/layout cases")
    A.need(selection["schema"] == "heptatorch.raw-bool-clone.reference-selection.v1"
           and A.same(selection["cases_source"], CASES)
           and A.same([selection["case_count"], selection["actual_reference_attempts"],
                       selection["reference_children"]], [24, 24, 1])
           and selection["selection_id"] == "clone-byte-batch"
           and selection["qualification"] is False, "one fixed complete clone reference selection")
    chosen = selection["selections"]
    A.need(type(chosen) is list
           and A.same(chosen, [dict(case_id=row["id"], actions=[1]) for row in rows]),
           "one actual default clone for each complete original input")
    for row in rows:
        modules["clone_cases"].validate_case(row)
    return [dict(id="clone-byte-batch", family="clone", selections=chosen)]


def snapshot(A, module, torch, value, dtype):
    A.need(dtype in module.DTYPE_NAMES and value.dtype == getattr(torch, module.DTYPE_NAMES[dtype])
           and value.device.type == "cpu" and value.layout == torch.strided
           and value.requires_grad is False, "actual CPU strided scalar-dtype noAD Tensor")
    physical = bytes(value.untyped_storage())
    result = dict(dtype=dtype, width=value.element_size(), shape=list(value.shape),
                  strides=list(value.stride()), offset=value.storage_offset(),
                  storage_bytes=value.untyped_storage().nbytes(), numel=value.numel(),
                  physical_hex=physical.hex(),
                  logical_hex=module.logical_bytes(physical, list(value.shape), list(value.stride()),
                                                   value.storage_offset(), value.element_size()).hex())
    module.validate_metadata(result)
    return result


def check_case(A, module, observed):
    A.need(type(observed) is dict and set(observed) == {"input", "source", "result"},
           "complete clone observation fields")
    row, source, result = observed["input"], observed["source"], observed["result"]
    module.validate_case(row)
    module.validate_metadata(source)
    A.need(A.same(source, module.expected_input(row)), "all actual input bytes and geometry")
    A.need(type(result) is dict
           and set(result) == {"name", "status", "default", "input_after", "independent_storage",
                               "source_version_before", "source_version_after", "result_version"}
           and result["name"] == "clone" and result["status"] == "success",
           "one retained actual successful copy")
    module.validate_metadata(result["default"])
    module.validate_metadata(result["input_after"])
    A.need(A.same(result["input_after"], source)
           and result["independent_storage"] is True
           and type(result["source_version_before"]) is int
           and result["source_version_before"] >= 0
           and type(result["source_version_after"]) is int
           and result["source_version_after"] == result["source_version_before"]
           and type(result["result_version"]) is int and result["result_version"] == 0,
           "actual input unchanged and independent fresh output")
    out = result["default"]
    source_bytes = bytes.fromhex(source["logical_hex"])
    expected_logical = (bytes(int(byte != 0) for byte in source_bytes)
                        if source["dtype"] == 1 else source_bytes).hex()
    expected_strides = (module.contiguous(source["shape"])
                        if row["id"] in ("bool-gapped", "bool-broadcast", "bool-overlap")
                        else source["strides"])
    A.need(out["dtype"] == source["dtype"] and out["width"] == source["width"]
           and out["shape"] == source["shape"] and out["offset"] == 0
           and A.same(out["strides"], expected_strides)
           and out["storage_bytes"] == out["numel"] * out["width"]
           and out["logical_hex"] == expected_logical,
           "fixed actual clone canonical Bool bytes and all24 exact output layouts")



def review_historical_contract(A, custody, root, module):
    """Read the complete unqualified diagnostic; never turn it into an actual reference."""
    values = {}
    for role, pin in HISTORICAL_EVIDENCE.items():
        body = custody.read(root / pin["path"], pin, 1 << 20)
        values[role] = (A.load_module(body, root / pin["path"], "clone24_retained_wrong_reference")
                        if role == "prior_reference" else A.decode(body))
    observed, child, old = (values["observations"], values["child_report"], values["prior_reference"])
    A.need(observed["schema"] == "heptatorch.bool-clone-semantics.complete-observed-values.v1"
           and observed["status"] == "OBSERVED_ALL24_ORIGINAL_ASSERTIONS_WITHOUT_NUMERIC_QUALIFICATION"
           and observed["actual_Torch_executed"] is True
           and observed["actual_native_HIA"] is False
           and observed["actual_reference_qualification"] is False
           and observed["native_numeric_qualification"] is False
           and observed["full_PyTorch_qualification"] is False
           and observed["original_contract_all_pass"] is False
           and observed["actual_oracle_build_commit"] == ORACLE_COMMIT
           and observed["source_semantics_commit"] == SOURCE_COMMIT
           and child["status"] == "RECORDED_COMPLETE_FIXED_TORCH_CLONE24_UNQUALIFIED"
           and child["actual_Torch_executed"] is True
           and child["native_HIA_executed"] is False
           and child["native_numeric_qualification"] is False
           and child["full_PyTorch_qualification"] is False
           and child["complete_original_private_finish"] is True
           and child["primary_failure"] is None and child["retention_failures"] == []
           and A.same(child["cases"], observed["cases"])
           and A.same(child["contract_checks"], observed["original_contract_checks"]),
           "entire retained diagnostic remains unqualified with all original failures")
    rows, checks, originals = observed["cases"], observed["original_contract_checks"], module.cases()
    A.need(len(rows) == len(checks) == len(originals) == 24, "complete retained24 observations and assertions")
    failed, records = [], []
    for row, check, original in zip(rows, checks, originals):
        A.need(A.same(row["input"], original) and check["case_id"] == original["id"]
               and check["original_assertion_executed"] is True
               and check["numeric_qualification"] is False
               and check["actual_native_HIA"] is False
               and check["full_PyTorch_qualification"] is False
               and check["complete_original_logical_hex"] == row["source"]["logical_hex"]
               and check["complete_observed_logical_hex"] == row["result"]["default"]["logical_hex"],
               "whole original fixed case and retained wrong-contract record")
        failure = None
        try:
            old.check_case(A, module, row)
        except ValueError as error:
            A.need(str(error) == "fixed actual clone preserves every original logical byte",
                   "only the retained wrong raw-preservation assertion fails")
            failure = dict(type=type(error).__name__, message=str(error))
        A.need(check["original_contract_pass"] is (failure is None),
               "original contract outcome retained without reinterpretation")
        if failure is None:
            A.need(check["original_assertion_exception"] is None, "original success has no failure")
        else:
            saved = check["original_assertion_exception"]
            A.need(type(saved) is dict and saved["type"] == failure["type"]
                   and saved["message"] == failure["message"]
                   and type(saved["traceback"]) is str and saved["traceback"],
                   "complete original exception and traceback retained")
            failed.append(original["id"])
        check_case(A, module, row)
        records.append(dict(case_id=original["id"], original_contract_pass=failure is None,
                            corrected_bounded_contract_pass=True))
    A.need(len(failed) == 14 and A.same(failed, observed["original_contract_failed_case_ids"])
           and child["original_contract_failure_count"] == 14
           and child["original_contract_all_pass"] is False,
           "all14 historical wrong-contract failures remain failures")
    return dict(schema="heptatorch.canonical-bool-clone.retained-contract-review.v1",
                source_only=True, historical_evidence=HISTORICAL_EVIDENCE,
                records=records, complete_cases=24, original_contract_failure_count=14,
                original_contract_failed_case_ids=failed,
                retained_diagnostic_numeric_qualification=False,
                actual_Torch_rerun=False, actual_HIA=False, numeric_qualification=False)


def observe_clone(A, module, torch, row, output, number):
    raw = bytes.fromhex(row["physical_hex"])
    backing = bytearray(raw)
    raw_tensor = (torch.frombuffer(backing, dtype=torch.uint8) if raw
                  else torch.empty(0, dtype=torch.uint8))
    base = raw_tensor.view(getattr(torch, module.DTYPE_NAMES[row["dtype"]]))
    source = torch.as_strided(base, size=row["shape"], stride=row["strides"],
                             storage_offset=row["offset"])
    before = snapshot(A, module, torch, source, row["dtype"])
    A.need(A.same(before, module.expected_input(row)), "actual complete clone input")
    version = source._version
    before_call = dict(schema="heptatorch.raw-bool-clone.before-actual-call.v1",
                       case=row, name="clone", source=before, source_version=version,
                       actual_process_pid=str(os.getpid()),
                       actual_python=str(Path(sys.executable).resolve()))
    A.put(output / ("before-%03d-clone.json" % number), A.encode(before_call))
    try:
        actual = source.clone()
    except BaseException as error:
        value = dict(name="clone", status="error", error_type=type(error).__name__,
                     error_message=str(error))
        A.put(output / ("observed-%03d-clone.json" % number), A.encode(value))
        raise
    result = dict(name="clone", status="success",
                  default=snapshot(A, module, torch, actual, row["dtype"]),
                  input_after=snapshot(A, module, torch, source, row["dtype"]),
                  independent_storage=source.untyped_storage()._cdata != actual.untyped_storage()._cdata,
                  source_version_before=version, source_version_after=source._version,
                  result_version=actual._version)
    A.put(output / ("observed-%03d-clone.json" % number), A.encode(result))
    observed = dict(input=row, source=before, result=result)
    check_case(A, module, observed)
    relation = dict(case_id=row["id"], independent_storage=result["independent_storage"],
                    input_version_before=version, input_version_after=source._version,
                    output_version=actual._version)
    return observed, relation

def process_identity_differences(left,right,path=()):
    """Exact typed differences; complete inputs are separately retained unchanged."""
    if type(left) is not type(right):
        return [dict(path=list(path),kind="type",left_type=type(left).__name__,
                     right_type=type(right).__name__,left=left,right=right)]
    if type(left) is dict:
        rows=[]
        for key in sorted(set(left)|set(right)):
            if key not in left or key not in right:
                row=dict(path=list(path+(key,)),kind="presence",
                         left_present=key in left,right_present=key in right)
                if key in left:row["left"]=left[key]
                if key in right:row["right"]=right[key]
                rows.append(row)
            else:
                rows.extend(process_identity_differences(left[key],right[key],path+(key,)))
        return rows
    if type(left) is list:
        rows=[]
        for index in range(max(len(left),len(right))):
            if index>=len(left) or index>=len(right):
                row=dict(path=list(path+(index,)),kind="presence",
                         left_present=index<len(left),right_present=index<len(right))
                if index<len(left):row["left"]=left[index]
                if index<len(right):row["right"]=right[index]
                rows.append(row)
            else:
                rows.extend(process_identity_differences(left[index],right[index],path+(index,)))
        return rows
    if left!=right:
        return [dict(path=list(path),kind="value",left=left,right=right)]
    return []


def process_identity_diagnostic(initial,receipt_actual,actual,updates):
    expected=dict(initial,environment=dict(initial["environment"],**updates))
    return dict(initial_process=initial,receipt_actual_process=receipt_actual,
                actual_process=actual,expected_process=expected,
                explicit_environment_updates=updates,
                receipt_matches_actual=receipt_actual==actual,
                actual_matches_expected=actual==expected,
                receipt_vs_actual=process_identity_differences(receipt_actual,actual),
                actual_vs_expected=process_identity_differences(actual,expected),
                initial_vs_actual=process_identity_differences(initial,actual))


def preserve_private_identity_failure(A,R,root,private,output,error):
    """Retain original failed begin-frame locals; never alter or bypass its rejection."""
    pin=R.FIXED["private_boundary"]
    A.need(pin["path"]=="continuation/private_reference_cache_v1/private_reference.py"
           and pin["blob_sha"]=="ad322ccd68ea9a246f8b9c735e0cea3648f50fe8"
           and private is not None
           and Path(private.__file__).absolute()==root/pin["path"],
           "diagnostic reads only the original complete private module")
    frames=[]
    cursor=error.__traceback__
    while cursor is not None:
        if cursor.tb_frame.f_code is private.begin.__code__:
            frames.append(cursor)
        cursor=cursor.tb_next
    report=dict(schema="heptatorch.private-reference.complete-process-identity-diagnostic.v1",
                status="ORIGINAL_PROCESS_IDENTITY_GUARD_NOT_REACHED",
                original_private_boundary=pin,original_error_type=type(error).__name__,
                original_error_message=str(error),original_begin_returned=None,
                traceback_begin_frame_count=len(frames),original_guard_relaxed=False,
                numerical_reference_started=None,qualification=False)
    if len(frames)==1:
        report.update(original_begin_returned=False,numerical_reference_started=False)
        trace=frames[0]
        A.need(Path(trace.tb_frame.f_code.co_filename).absolute()==root/pin["path"],
               "original immutable begin traceback code identity")
        local=trace.tb_frame.f_locals
        report["original_frame"]=dict(filename=trace.tb_frame.f_code.co_filename,
                                     function=trace.tb_frame.f_code.co_name,line=trace.tb_lineno)
        needed=("initial","receipt","actual")
        report["complete_identity_locals_present"]={name:name in local for name in needed}
        if (type(error) is ValueError
                and str(error)=="complete process identity and only explicit environment updates"
                and all(name in local for name in needed)):
            original_updates=A.decode(A.encode(private.ENVIRONMENT_UPDATES))
            updates=A.decode(A.encode(private.environment_updates(output)))
            A.need(A.same(original_updates,dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
                                               MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"))
                   and A.same(updates,dict(original_updates,TORCHINDUCTOR_CACHE_DIR=
                       str(Path(output).absolute()/"private-torchinductor-cache"))),
                   "original four updates and one exact per-output private cache remain fully bound")
            initial=A.decode(A.encode(local["initial"]))
            receipt_actual=A.decode(A.encode(local["receipt"]["actual_process"]))
            actual=A.decode(A.encode(local["actual"]))
            report.update(process_identity_diagnostic(initial,receipt_actual,actual,updates))
            A.need(not (report["receipt_matches_actual"] and report["actual_matches_expected"]),
                   "retained diagnostic preserves the original rejecting predicate")
            report.update(status="ORIGINAL_COMPLETE_PROCESS_IDENTITY_GUARD_REJECTED",
                          complete_original_frame_values_retained=True,
                          original_provenance=A.decode(A.encode(local["prov"])))
    return A.put(Path(output)/"process-identity-diagnostic.json",A.encode(report))


def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["clone_cases"]
    cases = {row["id"]: row for row in module.cases()}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual clone child evidence")
    output.mkdir(mode=0o700)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED_ONCE", selection=selected,
                  source_selection=SELECTION, cases=[], case_relations=[],
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  actual_Torch_executed=False, native_HIA_executed=False,
                  complete_preparation=R.preparation_binding(prep), primary_failure=None, retention_failures=[],
                  complete_original_private_finish=False, target_source_qualification=False)
    state = primary = None
    try:
        env, private = R.original_boundary(A, custody, root, bodies)
        state = private.begin(env, output, Path(__file__).absolute())
        torch = state["torch"]
        A.need(torch.__version__ == ORACLE_VERSION and torch.version.git_version == ORACLE_COMMIT,
               "actual complete fixed official wheel version and commit")
        report["actual_Torch_executed"] = True
        report["torch_identity"] = dict(version=torch.__version__, git_version=torch.version.git_version,
            declared_dtypes=[str(getattr(torch, module.DTYPE_NAMES[dtype])) for dtype in (0, 1, 2, 4, 5, 6)],
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), python=str(Path(sys.executable).resolve()),
            original_eleven_predicates=state["provenance"])
        for number, chosen in enumerate(selected["selections"]):
            A.need(A.same(chosen["actions"], [1]), "only one actual default clone may execute")
            case, relation = observe_clone(A, module, torch, cases[chosen["case_id"]], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 24 and len(report["case_relations"]) == 24,
               "all24 actual clone observations completed in the original private child")
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        try:
            report["process_identity_failure_diagnostic"] = preserve_private_identity_failure(
                A, R, root, locals().get("private"), output, error)
        except BaseException as diagnostic_error:
            report["retention_failures"].append(dict(type=type(diagnostic_error).__name__,
                message=str(diagnostic_error), traceback=traceback.format_exc()))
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
        pin = A.put(output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report

def run_one(A, custody, root, R, I, modules, bodies, prep, input_path, input_sha256, selection, output):
    area = output / selection["id"]
    area.mkdir(mode=0o700)
    process = area / "process"
    process.mkdir(mode=0o700)
    child_output = area / "output"
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(input_path),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", selection["id"], "--output", str(child_output)]
    A.put(process / "intent.json", A.encode(dict(argv=argv, cwd=str(root),
                                               timeout_seconds=600, environment=BASE_ENV)))
    result = dict(selection=selection, argv=argv, process_directory=str(process),
                  child_output=str(child_output), original_terminal=None, complete_private_readback=None,
                  child_report=None, child_report_fact=None, error=None, signal=None)
    returned = None
    try:
        with (process / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = modules["supervisor"].execute(argv, process, 600, cwd=root, mirror_stderr=False)
        result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
        if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
            result["signal"] = -returned["exit_code"]
        A.need(returned.get("exit_code") == 0 and returned.get("forced_cleanup") is False
               and not returned.get("timed_out") and returned.get("terminated_process_groups") == [],
               "normal reference child; a retained signal grants no qualification")
        env, P = R.original_boundary(A, custody, root, bodies)
        result["complete_private_readback"] = P.read(env, child_output, process, returned, argv, 600)
        report_raw = custody.read(child_output / "report.json", limit=32 << 20)
        report = A.decode(report_raw)
        A.need(report["status"] == CHILD_PASS
               and A.same(report["selection"], selection)
               and report["primary_failure"] is None and report["retention_failures"] == []
               and report["complete_original_private_finish"] is True
               and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
               and report["source_semantics_commit"] == SOURCE_COMMIT
               and report["actual_oracle_build_commit"] == ORACLE_COMMIT
               and A.same(report["complete_preparation"], R.preparation_binding(prep)),
               "complete actual child report and original finished custody")
        result["child_report"] = report
        result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        result["actual_observation_readback"] = verify_observation_files(
            A, custody, R, modules["clone_cases"], selection, child_output, report)
        summary = A.decode(custody.read(process / "runner.stdout"))
        A.need(summary["status"] == report["status"]
               and A.same(summary["report"], dict(path=str(child_output / "report.json"), **A.identity(report_raw))),
               "whole original stdout binds the entire saved report")
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if result["original_terminal"] is None and (process / "runner.json").is_file():
            try:
                returned = A.decode(custody.read(process / "runner.json"))
                result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
                if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
                    result["signal"] = -returned["exit_code"]
            except BaseException as error:
                result["terminal_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                          traceback=traceback.format_exc())
    if result["child_report"] is None and (child_output / "report.json").is_file():
        try:
            raw = custody.read(child_output / "report.json", limit=32 << 20)
            value = A.decode(raw)
            A.need(value["schema"] == CHILD_SCHEMA
                   and value["status"] in (CHILD_PASS, CHILD_FAIL)
                   and A.same(value["selection"], selection)
                   and type(value["actual_Torch_executed"]) is bool
                   and value["native_HIA_executed"] is False
                   and value["source_semantics_commit"] == SOURCE_COMMIT
                   and value["actual_oracle_build_commit"] == ORACLE_COMMIT,
                   "whole original failed child execution evidence, without qualification")
            result["child_report"] = value
            result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        except BaseException as error:
            result["child_report_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc())
    A.put(area / "observation.json", A.encode(result))
    return result


def verify_observation_files(A, custody, R, module, selected, output, report):
    originals = {row["id"]: row for row in module.cases()}
    A.need(type(report["cases"]) is list and len(report["cases"]) == 24
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 24,
           "all24 complete actual observations and relationships")
    facts = []
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"])):
        original = originals[chosen["case_id"]]
        A.need(A.same(observed["input"], original) and A.same(chosen["actions"], [1]),
               "complete fixed original copy input and one actual operation")
        check_case(A, module, observed)
        result = observed["result"]
        expected_relation = dict(case_id=original["id"], independent_storage=True,
                                 input_version_before=result["source_version_before"],
                                 input_version_after=result["source_version_after"],
                                 output_version=result["result_version"])
        A.need(A.same(relation, expected_relation), "actual copy storage/version relationships")
        path = output / ("before-%03d-clone.json" % number)
        raw = custody.read(path, limit=1 << 20)
        before = A.decode(raw)
        A.need(set(before) == {"schema", "case", "name", "source", "source_version",
                              "actual_process_pid", "actual_python"}
               and before["schema"] == "heptatorch.raw-bool-clone.before-actual-call.v1"
               and A.same(before["case"], original) and before["name"] == "clone"
               and A.same(before["source"], observed["source"])
               and type(before["source_version"]) is int
               and before["source_version"] == result["source_version_before"]
               and type(before["actual_process_pid"]) is str and str(int(before["actual_process_pid"]))
                   == before["actual_process_pid"] and int(before["actual_process_pid"]) > 0
               and before["actual_python"] == report["torch_identity"]["python"],
               "entire original before-call file and actual source bytes")
        facts.append(dict(path=str(path), **A.identity(raw)))
        path = output / ("observed-%03d-clone.json" % number)
        raw = custody.read(path, limit=1 << 20)
        A.need(A.same(A.decode(raw), result), "entire actual observed copy result")
        facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 48, "all24 before-call and24 actual observed result files")
    return dict(actual_before_and_after_files=facts, observations=24, cases=24,
                all_complete_original_results_rebuilt=True)

def family_report(A, R, I, module, observations, input_identity):
    A.need(len(observations) == 1, "one independently observed clone child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "clone-byte-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "normal complete original-custody actual clone child")
    originals = module.cases()
    report = observation["child_report"]
    ordered = report["cases"]
    A.need(len(ordered) == 24 and [row["input"]["id"] for row in ordered] == list(EXPECTED_IDS),
           "all24 original inputs in complete fixed order")
    for original, observed in zip(originals, ordered):
        A.need(A.same(observed["input"], original), "entire original case row")
        check_case(A, module, observed)
    provenance = [dict(selection=observation["selection"],
                       child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.canonical-bool-clone.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_CANONICAL_BOOL_CLONE24_REFERENCE",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=CASES, source_selection=SELECTION,
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                declared_cases=24, observed_actions=24, boolean_cases=19, other_dtype_cases=5,
                Torch_executed=True, native_HIA_executed=False,
                cases=ordered, complete_actual_child_evidence=provenance,
                payload_encoding="complete-little-endian-original-storage-bytes",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                historical_contract_evidence=HISTORICAL_EVIDENCE,
                historical_diagnostic_qualification_transferred=False,
                target_source_version_equivalence_independently_reproved=False,
                target_source_qualification=False, full_PyTorch_qualification=False)

def complete_tree(A, custody, output, *, omit=()):
    files = []
    for name in A.inventory(output):
        if name in omit:
            continue
        path = A.relative(output, name)
        raw = custody.read(path, limit=64 << 20)
        files.append(dict(path=name, **A.identity(raw)))
    return files


def run(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(args.repository, args.input, args.input_sha256)
    A.need(platform.machine() == "x86_64", "fixed official x86-64 CPU wheel")
    prep = R.preparation(A, custody, root, args.reference_root)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external independent reference output")
    output.mkdir(mode=0o700)
    report = dict(schema=PARENT_SCHEMA, status="ENTERED_ONCE",
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  plan=case_plan(A, R, modules, selection), complete_preparation=prep,
                  observations=[], family=None, primary_failure=None, retention_failures=[],
                  actual_Torch_reference=False, actual_HIA=False,
                  target_source_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        selected = report["plan"][0]
        observation = run_one(A, custody, root, R, I, modules, bodies, prep,
                               Path(args.input).absolute(), args.input_sha256, selected, output)
        report["observations"].append(observation)
        A.need(observation["error"] is None and observation["signal"] is None,
               "independent clone child completed all original private-custody checks")
        input_identity = dict(path=PREFIX + "clone-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules["clone_cases"], report["observations"], input_identity)
        report["family"] = A.put(output / "clone-reference.json", A.encode(family))
        report["actual_Torch_reference"] = True
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        report["child_execution_evidence"] = [
            dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                 actual_Torch_executed=None if row["child_report"] is None
                     else row["child_report"]["actual_Torch_executed"],
                 signal=row["signal"], observation_error=row["error"])
            for row in report["observations"]]
        try:
            report["complete_original_artifacts"] = complete_tree(A, custody, output)
            custody.stable()
            report["complete_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = PARENT_PASS if primary is None else PARENT_FAIL
        pin = A.put(output / "reference-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def read_complete_reference(repository, input_path, input_sha256, output):
    """Full pure stopped private-child reference replay; does not import Torch or spawn a process."""
    A, custody, I, root, R, modules, bodies, selection = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    report_raw = custody.read(output / "reference-report.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == PARENT_SCHEMA and report["status"] == PARENT_PASS
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["plan"], case_plan(A, R, modules, selection))
           and len(report["observations"]) == 1 and report["actual_Torch_reference"] is True
           and report["actual_HIA"] is False and report["target_source_qualification"] is False
           and report["full_PyTorch_qualification"] is False
           and report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["child_execution_evidence"], [
               dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                    actual_Torch_executed=row["child_report"]["actual_Torch_executed"],
                    signal=row["signal"], observation_error=row["error"])
               for row in report["observations"]])
           and report["child_execution_evidence"][0]["actual_Torch_executed"] is True,
           "complete independent24 reference success and proven actual private child")
    pins = report["complete_original_artifacts"]
    A.need(type(pins) is list and len({row["path"] for row in pins}) == len(pins)
           and A.inventory(output) == sorted(["reference-report.json"] + [row["path"] for row in pins]),
           "complete exact original clone reference artifact inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    prep = R.preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "entire original private preparation unchanged")
    observation, chosen = report["observations"][0], report["plan"][0]
    area = output / chosen["id"]
    saved = A.decode(custody.read(area / "observation.json", limit=32 << 20))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual clone child")
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", chosen["id"], "--output", str(area / "output")]
    terminal = R.full_terminal(A, custody, area / "process", saved["original_terminal"]["receipt"], argv, 600)
    A.need(A.same(terminal, saved["original_terminal"]), "all original process receipts and both complete streams")
    env, private = R.original_boundary(A, custody, root, bodies)
    whole = private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
    A.need(A.same(whole, saved["complete_private_readback"]), "all unchanged original private predicates replayed")
    raw = custody.read(area / "output/report.json", saved["child_report_fact"]["identity"], 32 << 20)
    child_report = A.decode(raw)
    A.need(A.same(child_report, saved["child_report"]) and child_report["schema"] == CHILD_SCHEMA
           and child_report["status"] == CHILD_PASS and A.same(child_report["selection"], chosen)
           and A.same(child_report["source_selection"], SELECTION)
           and child_report["primary_failure"] is None and child_report["retention_failures"] == []
           and child_report["actual_Torch_executed"] is True and child_report["native_HIA_executed"] is False
           and child_report["complete_original_private_finish"] is True
           and A.same(child_report["complete_preparation"], R.preparation_binding(prep))
           and child_report["torch_identity"]["version"] == ORACLE_VERSION
           and child_report["torch_identity"]["git_version"] == ORACLE_COMMIT,
           "entire successful actual private child and exact frozen Torch identity")
    original_observations = verify_observation_files(
        A, custody, R, modules["clone_cases"], chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all48 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "clone-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules["clone_cases"], report["observations"], input_identity)
    path, pin = output / "clone-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, 32 << 20)
    A.need(raw == A.encode(wanted), "entire clone family rebuilt from the independent24 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.canonical-bool-clone.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_CANONICAL_BOOL_CLONE24_TORCH_REFERENCE_ONLY",
                report=dict(fact=custody.files[str(output / "reference-report.json")], value=report),
                complete_family_file=family, complete_original_artifacts=pins,
                complete_input_custody=custody.files,
                actual_Torch_rerun=False, actual_HIA=False, target_source_qualification=False,
                full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "child", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-root")
    parser.add_argument("--selection")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.mode == "source":
        A, custody, I, root, R, modules, bodies, selection = bootstrap(
            args.repository, args.input, args.input_sha256)
        plan = case_plan(A, R, modules, selection)
        custody.stable()
        print(json.dumps(dict(schema="heptatorch.canonical-bool-clone24.reference-source.v1",
                              status="PASS_COMPLETE_CANONICAL_BOOL_CLONE24_REFERENCE_SOURCE_ONLY",
                              declared_case_count=24, actual_reference_attempts=24,
                              actual_plan=plan, fixed_dependencies=I["dependencies"],
                              retained_contract_review=modules["contract_review"],
                              actual_CPython_source_execution=True, actual_Torch=False,
                              actual_HIA=False, qualification=False), sort_keys=True), flush=True)
        return 0
    if args.output is None or (args.mode in ("run", "child") and args.reference_root is None) \
            or (args.mode == "child" and args.selection is None):
        parser.error("mode requires explicit output/reference-root/child selection")
    if args.mode == "child":
        child(args)
    elif args.mode == "run":
        run(args)
    else:
        result = read_complete_reference(args.repository, args.input, args.input_sha256, args.output)
        print(json.dumps(dict(status=result["status"], reference=result["complete_family_file"]["pin"],
                              actual_Torch_rerun=False, actual_HIA=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
