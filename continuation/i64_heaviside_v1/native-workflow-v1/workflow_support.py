#!/usr/bin/env python3
"""Whole same-job admission for the fixed Heaviside source, builds and finite gates."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_heaviside_v1/native-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")
REPORT_LIMIT_BYTES = 64 << 20


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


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


def load_inputs(repository, input_path, input_sha256):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(path == root / PREFIX / "workflow-input.json", "fixed complete workflow input path")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == input_sha256, "caller-bound full workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.i64-heaviside.workflow-input.v1", "fixed actual workflow schema")
    require(W["deadlines_seconds"] == dict(recovery=2040, apply=600, execution_source=600,
        cold=2040, prepare=2040, original_reference=2040, heaviside_reference=2040, native_pair=2040),
        "unchanged original stage boundaries and no retries")
    pin = W["core_program"]; body = (root / pin["path"]).read_bytes()
    require(identity(body) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "whole fixed core utility before import")
    A = module(body, root / pin["path"], "heaviside_complete_source_utilities")
    custody = A.Custody()
    A.no_links(root)
    require(root.resolve(strict=True) == root and Path.cwd() == root, "canonical checkout and actual cwd")
    require(A.same(A.decode(custody.read(path)), W), "strict whole workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] >= 0 and pin["path"] not in files,
                "one complete typed identity per source")
        raw = custody.read(A.relative(root, pin["path"]), pin)
        files[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(list(files) == sorted(files) and len(files) == W["file_count"]
            and len(compiled) == W["python_count"]
            and sum(len(x) for x in files.values()) == W["full_file_bytes"],
            "complete fixed runtime roster and all complete Python modules")
    pins = {p["path"]: p for p in W["files"]}
    def exact(pin):
        require(A.same(pins.get(pin["path"]), pin), "exact complete dependency descriptor")
        return files[pin["path"]]
    for pin in W["programs"].values(): exact(pin)
    require(Path(__file__).absolute() == root / W["programs"]["support"]["path"],
            "complete fixed workflow support path")
    E = A.decode(exact(W["execution_input"]))
    require(E["schema"] == "heptatorch.i64-heaviside.execution-input.v1",
            "complete unchanged standalone finite execution contract")
    for pin in E["files"]: exact(pin)
    I = A.decode(exact(W["core_input"]))
    _, checked = A.bind_input(root, root / W["core_input"]["path"], W["core_input"]["sha256"],
                              "apply", custody, root / W["core_program"]["path"])
    require(A.same(checked, I)
            and A.same(I["complete_bases"]["heaviside"]["input"], E["inputs"]["source"])
            and A.same(I["complete_bases"]["heaviside"]["program"], E["programs"]["apply"]),
            "entire current joint-plus-Heaviside input and unchanged finite execution ancestor")
    J = A.decode(exact(W["cold_input"]))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and A.same(J["programs"]["supervisor"], W["programs"]["supervisor"]),
            "same current source, cold program and original supervisor")
    for pin in J["files"]: exact(pin)
    Q = module(exact(W["programs"]["cold"]), root / W["programs"]["cold"]["path"],
               "heaviside_complete_source_report_contract")
    require(type(J["complete_source_report_bytes"]) is int
            and J["complete_source_report_bytes"] == Q.SOURCE_REPORT_LIMIT_BYTES
            == REPORT_LIMIT_BYTES == W["budgets"]["selected_complete_report_bytes"]
            and W["budgets"]["unchanged_generic_custody_bytes"] == 32 << 20,
            "one fixed64MiB complete-report contract; original32MiB generic custody unchanged")
    for pin in W["recovery_program_files"]: exact(pin)
    recovery = A.decode(exact(W["recovery_input"]))
    require(A.same(recovery["files"], W["recovery_program_files"])
            and A.same(recovery["programs"], W["recovery_programs"])
            and A.same(recovery["retained_files"], W["retained_files"])
            and recovery["retained_commit"] == W["retained_commit"]
            and len(W["retained_files"]) == 68, "whole original retained recovery contract")
    S = module(exact(W["programs"]["outer"]), root / W["programs"]["outer"]["path"], "original_outer")
    R = module(exact(W["programs"]["phase_reader"]), root / W["programs"]["phase_reader"]["path"], "original_stopped_reader")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and W["public_context_fields"] == list(PUBLIC_FIELDS), "all ten actual public context fields")
    return A, custody, S, R, root, W, I, E, compiled


def context(A, custody, S, root, retained, scope, W, mode, *, fresh):
    require(mode in ("source", "native") and os.uname().sysname == "Linux",
            "fixed actual SOURCE/native mode")
    expected = W["execution"][mode]
    require(os.uname().machine == expected["architecture"], "exact job architecture")
    values = {}
    for name in PUBLIC_FIELDS:
        value = os.environ.get(name)
        require(type(value) is str and value and "\0" not in value, "complete real public job field")
        values[name] = value
    require(values["GITHUB_ACTIONS"] == "true"
            and values["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and values["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
            and values["GITHUB_JOB"] == expected["job"], "exact actual job and branch")
    workspace, temporary = Path(values["GITHUB_WORKSPACE"]), Path(values["RUNNER_TEMP"])
    require(root == workspace / expected["current_checkout"]
            and retained == workspace / expected["retained_checkout"]
            and scope.parent == temporary and scope.name == expected["scope_basename"]
                + "-" + values["GITHUB_RUN_ID"] + "-" + values["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current/retained/evidence roots")
    for path in (retained, scope):
        A.no_links(path)
        require(path.resolve(strict=True) == path and path.is_dir(), "real canonical roots")
    require(root != retained and custody.read(root / ".git/HEAD") == (values["GITHUB_SHA"] + "\n").encode()
            and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "actual detached current and immutable retained heads")
    for pin in W["retained_files"]: custody.read(A.relative(retained, pin["path"]), pin)
    require(S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **values),
            "only actual ten fields and original BASE3 enter outer children")
    if fresh:
        require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
                "fresh evidence scope")
    else:
        saved = A.decode(custody.read(scope / "current-job.json"))
        require(A.same(saved, values), "whole same-job context reread")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return values, executable


def run_phase(A, custody, S, R, W, root, argv, directory, seconds,
              allowed=(0,), *, base_environment=False, empty_stderr=True, shell=False):
    require(not directory.exists() and directory.parent.is_dir(), "fresh complete phase directory")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 SOURCE/native worker600")
        pin = W["programs"]["supervisor"]
        original = module(custody.read(root / pin["path"], pin), root / pin["path"], "_expanded_original_BASE3")
        directory.mkdir(mode=0o700)
        with (directory / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)
        require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "original complete BASE3 stdout mirror")
    elif shell:
        require(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
                "one unchanged complete fixed-wheel preparation")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    else:
        require(seconds in (600, 2040), "bounded source, recovery, cold and reference phases")
        returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    return R.stopped(A, custody, S, directory, argv, seconds, returned, set(allowed), empty_stderr)

def recovered_source(A, custody, R, scope):
    complete = R.read_json(A, custody, scope / "recovered/report.json")
    value = complete["value"]
    require(value["schema"] == "heptatorch.retained-r46.source-recovery.v1"
            and value["status"] == "PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
            and A.same({key: value[key] for key in ("source70_count", "hardsigmoid_client14_count",
                        "retained_toolchain_count", "selected_file_count")},
                       dict(source70_count=70, hardsigmoid_client14_count=14,
                            retained_toolchain_count=2, selected_file_count=86))
            and value["actual_original_restore_executed"] is True
            and value["actual_HIA_compilation"] is False and value["actual_HIA_execution"] is False
            and value["historical_numerical_qualification_transferred"] is False,
            "complete original recovery86 without qualification transfer")
    require(len(value["selected_rows"]) == 86, "complete selected recovery population")
    for row in value["selected_rows"]:
        fact = row["current_source_fact"]
        require(Path(fact["path"]).is_relative_to(scope / "recovered"), "actual current recovery destination")
        custody.read(Path(fact["path"]), fact["identity"])
        require(A.same(custody.files[fact["path"]]["stat"], fact["physical"]),
                "complete original recovery bytes and nine physical fields")
    custody.stable()
    return complete

def source_report_contract_controls(A, custody, R, Q, path, pin):
    """Test the exact report-size gate and read the entire current SOURCE report."""
    require(Q.SOURCE_REPORT_LIMIT_BYTES == REPORT_LIMIT_BYTES == 64 << 20
            and A.Custody.read.__defaults__ == (None, 32 << 20)
            and R.read_json.__defaults__ == (64 << 20,),
            "fixed report and generic-custody contracts are distinct and unchanged")
    require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
            and pin["path"] == str(path), "complete current report identity and exact path")
    rows = []
    for name, size in (
            ("zero-descriptor", 0), ("receipt-bound-descriptor", 4 << 20),
            ("above-receipt-bound-descriptor", (4 << 20) + 1),
            ("actual-report-descriptor", pin["bytes"]),
            ("complete-report-bound-descriptor", REPORT_LIMIT_BYTES)):
        require(Q.source_report_limit(A, size) == REPORT_LIMIT_BYTES,
                "exact complete-report descriptor acceptance")
        rows.append(dict(name=name, kind="descriptor-accept", supplied_size=size,
                         limit_bytes=REPORT_LIMIT_BYTES))
    for name, size in (
            ("false-size", False), ("true-size", True), ("null-size", None),
            ("floating-size", 1.0), ("string-size", "1"),
            ("negative-size", -1), ("above-complete-report-bound", REPORT_LIMIT_BYTES + 1)):
        try:
            Q.source_report_limit(A, size)
        except ValueError as error:
            require(str(error) == "typed complete SOURCE report size within fixed64MiB contract",
                    "exact production report-size predicate refusal")
        else:
            raise ValueError("complete-report size predicate accepted " + name)
        rows.append(dict(name=name, kind="descriptor-reject", supplied_size=size,
                         supplied_type=type(size).__name__))
    raw = custody.read(path, pin, Q.source_report_limit(A, pin["bytes"]))
    require(A.same(A.identity(raw), {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
            "all current complete SOURCE report bytes and all three identities")
    rows.append(dict(name="entire-current-source-report", kind="whole-read-accept",
                     complete_report=pin))
    old_refused = False
    try:
        old = custody.read(path, pin, 4 << 20)
    except ValueError as error:
        require(pin["bytes"] > 4 << 20
                and str(error) == "complete file exceeds fixed byte bound",
                "only the historical receipt-size mismatch is reproduced")
        old_refused = True
    else:
        require(pin["bytes"] <= 4 << 20 and old == raw,
                "small complete reports remain accepted by the historical bound")
    rows.append(dict(name="historical4MiB-receipt-bound-on-current-report",
                     kind="historical-size-observation", rejected=old_refused,
                     complete_report=pin, complete_original_reader=True))
    require(len(rows) == 14
            and sum(row["kind"] == "descriptor-accept" for row in rows) == 5
            and sum(row["kind"] == "descriptor-reject" for row in rows) == 7,
            "all14 exact report-contract SOURCE observations")
    return dict(schema="heptatorch.i64-heaviside.complete-source-report-bound.source.v1",
        status="PASS_COMPLETE_SOURCE_REPORT_BOUNDARY_CONTROLS_ONLY",
        control_count=14, descriptor_positive=5, descriptor_negative=7,
        complete_current_report_reads=1, complete_current_report=pin,
        historical4MiB_reader_refused=old_refused, complete_report_bytes=REPORT_LIMIT_BYTES,
        generic_custody_bytes=32 << 20, process_receipt_bytes=4 << 20, controls=rows,
        descriptor_controls_are_not_physical64MiB_file_tests=True,
        actual_CPython_SOURCE=True, actual_Torch=False, actual_HIA=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def read_source(A, custody, R, root, scope, W, I):
    repair = scope / "repair"
    Q = load_fixed(A, custody, root, W["programs"]["cold"], "source_report_bound_reader")
    complete = R.read_json(A, custody, repair / "REPORT.json",
        Q.source_report_limit(A, (repair / "REPORT.json").stat().st_size))
    report_bound = source_report_contract_controls(
        A, custody, R, Q, repair / "REPORT.json", complete["fact"])
    report = complete["value"]
    require(report["schema"] == A.SOURCE_SCHEMA and report["status"] == A.SOURCE_STATUS
            and A.same(report["authority"], A.AUTHORITY)
            and report["actual_CPython_source_execution"] is True
            and all(report[key] is False for key in (
                "actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "physical_relocation_verification", "native_numeric_qualification",
                "public_frontend_qualification", "full_PyTorch_qualification")),
            "complete current SOURCE report and no runtime qualification transfer")
    candidate, client = repair / "candidate", repair / "client14"
    require(report["parent_source"] == str(scope / "recovered/source70")
            and report["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and report["candidate"] == str(candidate) and report["client14"] == str(client),
            "exact same-job original70/original14/candidate70/derived14 roots")
    expected = A.verify_candidate(root, I, scope / "recovered/source70",
        scope / "recovered/hardsigmoid-client14", candidate, client, custody)
    require(set(report) == set(expected) | {
                "complete_input_custody", "all_input_bytes_and_nine_fields_unchanged"}
            and all(A.same(report[key], value) for key, value in expected.items())
            and report["all_input_bytes_and_nine_fields_unchanged"] is True,
            "entire original report equals independently repeated final-source controls and all source bytes")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "exact saved input fact path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "every original input byte and all nine physical fields")
    summary = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))
    require(A.same(summary, dict(status=A.SOURCE_STATUS, report=complete["fact"], authority=A.AUTHORITY)),
            "complete actual apply stdout names the whole saved report")
    expected_names = sorted(["REPORT.json"] + ["candidate/" + name for name in report["after_source70"]]
                            + ["client14/" + name for name in report["after_client14"]])
    require(A.inventory(repair) == expected_names and len(expected_names) == 85,
            "all70 source files, all14 client modules and the sole complete report")
    require(report["composed_runtime_counts"] == {"functions": 4211, "blocks": 43201, "instructions": 198508}
            and report["external_source_call_sites"] == 22177
            and report["changed_aggregate_functions"] == 7
            and report["unchanged_aggregate_functions"] == 4204
            and report["changed_support_functions"] == ["step_impl"]
            and report["unchanged_source_files"] == 63
            and report["unchanged_object_source_units"] == 48,
            "whole actual composed source counts and explicitly separate support function")
    controls = report["complete_original_SOURCE_controls"]
    require(set(controls) == {"shift", "divrem", "heaviside", "bool_clone", "geometry", "readonly_owner", "owner147"}
            and controls["heaviside"]["status"] == "PASS_COMPLETE_COMPOSED_HEAVISIDE_AND_ORIGINAL_DIVREM_SOURCE_ONLY"
            and A.same(controls["divrem"], controls["heaviside"]["complete_original_divrem_controls"])
            and controls["divrem"]["recipes"] == 50 and controls["divrem"]["action_observations"] == 183
            and report["complete_heaviside_actions_retained"] == {"original_divrem": 183, "additional_heaviside": 52}
            and report["bool_clone_numeric_qualification"] is False,
            "all seven complete SOURCE reports, original183 and additional52, no Bool numerical grant")
    owner = controls["owner147"]
    require(owner["status"] == "PASS_COMPLETE_OWNER147_I64_QUERY_READ_SOURCE_ONLY"
            and owner["additional_case_count"] == 153 and owner["positive_count"] == 19
            and owner["refusal_count"] == 134 and owner["mutation_count"] == 11
            and owner["provider_count"] == 246
            and len(owner["complete_before153"]) == len(owner["complete_after153"]) == 153
            and len(owner["complete_mutation_refusals"]) == 11
            and controls["readonly_owner"]["source_control_total"] == 400
            and controls["readonly_owner"]["source_model_functions_unchanged"] is False
            and A.same(A.identity(A.encode(controls["readonly_owner"])),
                       owner["complete_original400_identity"]),
            "original400 and exact153 plus11 Owner147 controls, complete actual provider closure")
    custody.stable()
    return dict(schema="heptatorch.joint-heaviside.source.complete-readback.v1",
                status="PASS_COMPLETE_JOINT_HEAVISIDE_SOURCE_STOPPED_READBACK_ONLY",
                original_report=complete, complete_report_boundary_controls=report_bound,
                complete_reconstructed_report_identity=A.identity(A.encode(expected)),
                complete_original_input_custody_verified=True,
                exact85_output_files=expected_names,
                original52_unit_graph_and_all14_limits_unchanged=True,
                all_original_SOURCE_controls_reexecuted_on_actual_final_source=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False,
                physical_relocation_verification=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)



def read_cold(A, custody, R, root, scope, W, I, executable):
    directory = scope / "two-cold"
    complete = R.read_json(A, custody, directory / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.joint-heaviside.actual-two-cold.v1"
            and report["status"] == "PASS_ACTUAL_JOINT_HEAVISIDE_TWO_COLD_BUILD_ONLY"
            and report["actual_HIA_compilation"] is True
            and report["complete_same_job_two_cold"] is True
            and report["physical_relocations_verified"] is True
            and all(report[key] is False for key in (
                "actual_native_application_executed", "native_numeric_qualification_granted",
                "full_pytorch_rewrite_complete", "historical_qualification_transferred",
                "source33_original_four_regressions_complete", "original_truth79_complete",
                "original_native_numeric_matrices_complete")),
            "complete actual two-cold report grants no numeric or historical qualification")
    require(report.get("retention_error") is None and report.get("error") is None,
            "no cold primary or custody failure")
    pin = W["programs"]["cold"]
    Q = module(custody.read(root / pin["path"], pin), root / pin["path"], "joint_complete_cold_reader")
    C, candidate, client, source, source_pin = Q.source_state(A, custody, root, I, scope / "repair")
    require(A.same(report["source_report"], source_pin)
            and A.same(report["source_summary"], source["summary"]),
            "whole current source report and same-job source summary")
    interpreter = report["actual_interpreter"]
    require(interpreter["path"] == str(executable), "original cold controller executable")
    custody.read(executable, interpreter, 32 << 20)
    J = A.decode(custody.read(root / W["cold_input"]["path"], W["cold_input"]))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and A.same(J["programs"]["supervisor"], W["programs"]["supervisor"]),
            "same complete cold/source input and original supervisor")
    pin = W["programs"]["supervisor"]
    T = module(custody.read(root / pin["path"], pin), root / pin["path"], "joint_original_build_supervisor")
    require(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
            "exact two independent original cold reports")
    builds, stopped_processes = [], {}
    for index, label in enumerate(("cold-a", "cold-b")):
        location = directory / label
        saved = report["cold_builds"][index]
        argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(location / "native")]
        previous = saved["outer_original_supervisor"]
        require(set(previous) == {"receipt", "value", "complete_streams"},
                "whole original geometry supervisor result schema")
        stopped = R.stopped(A, custody, T, location / "supervisor", argv, 330,
                            previous["value"], {0})
        require(A.same(previous, {key: stopped[key] for key in previous}),
                "whole original builder receipt and both streams after exact incarnations stopped")
        mirror = custody.read(location / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
        require(mirror == custody.read(location / "supervisor/runner.stdout", limit=64 << 20),
                "complete original builder stdout mirror")
        observed = Q.verify_cold(A, custody, C, candidate, location / "native", source)
        observed["outer_original_supervisor"] = previous
        require(A.same(observed, saved), "all original53 tools,56 complete products,48 objects and22177 RELA re-read")
        builds.append(observed)
        stopped_processes[label] = stopped
    require(set(builds[0]["products"]) == set(builds[1]["products"]) and len(builds[0]["products"]) == 56,
            "same complete56 product names")
    for name in builds[0]["products"]:
        left = builds[0]["products"][name]
        right = builds[1]["products"][name]
        require(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
                "every complete product byte identical across the two independent cold builds")
    require(A.same(builds[0]["stack"], builds[1]["stack"])
            and A.same(report["observed_patched_native"], builds[0]["products"]["heptatorch"])
            and report["old_native_image_identity_used_as_acceptance"] is False,
            "same complete stack analyses and actual new image identity")
    require(all(report[key] is True for key in (
                "two53_processes_executed", "all56_products_identical_between_colds",
                "all_bound_inputs_unchanged", "all14_original_limits_unchanged",
                "all48_unchanged_original_objects_exact_each", "all22177_external_relocations_exact_each",
                "all56_complete_products_read_each", "all_bound_bytes_and_nine_fields_unchanged")),
            "all original cold verification predicates completed")
    before = report["complete_output_tree_before_terminal_report"]
    require(set(before) == {"files", "file_count", "bytes", "controller_budget_bytes",
                           "controller_file_budget_bytes", "original_worker_limits_unchanged"}
            and before["controller_budget_bytes"] == 1 << 30
            and before["controller_file_budget_bytes"] == 64 << 20
            and before["original_worker_limits_unchanged"] is True
            and before["file_count"] == len(before["files"]),
            "unchanged full retained-output limits and exact prior tree")
    require(A.inventory(directory) == sorted([*before["files"], "REPORT.json"]),
            "every original cold output retained with only the terminal report added")
    total = 0
    for name, pin in before["files"].items():
        require(pin["path"] == str(directory / name), "exact original output path")
        total += len(custody.read(directory / name, pin, 64 << 20))
    require(total == before["bytes"] and total <= 1 << 30, "all original cold output bytes completely re-read")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "exact original cold input path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "all original cold input bytes and nine fields unchanged")
    summary = A.decode(custody.read(scope / "cold-process/runner.stdout", limit=64 << 20))
    require(A.same(summary, dict(status=report["status"], report=complete["fact"],
                actual_HIA_compilation=True, complete_same_job_two_cold=True,
                physical_relocations_verified=True, actual_native_application_executed=False,
                source33_original_four_regressions_complete=False,
                native_numeric_qualification_granted=False, full_pytorch_rewrite_complete=False)),
            "complete one-record original cold stdout")
    custody.stable()
    return dict(schema="heptatorch.joint-heaviside.complete-cold-readback.v1",
                status="PASS_COMPLETE_JOINT_HEAVISIDE_TWO_COLD_STOPPED_READBACK_ONLY",
                original_report=complete["fact"], complete_source_report=source_pin,
                complete_cold_builds=builds, complete_original_builder_processes=stopped_processes,
                original_output_tree_identity=A.identity(A.encode(before)),
                original_output_file_count=before["file_count"], original_output_bytes=total,
                original_input_custody_identity=A.identity(A.encode(report["complete_input_custody"])),
                all_original_input_bytes_and_nine_fields_unchanged=True,
                all106_tool_processes_and_all112_products_verified=True,
                unchanged_original_objects_each=48, actual_physical_relocations_each=22177,
                actual_HIA_compilation=True, actual_HIA_execution=False, actual_Torch=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def load_fixed(A, custody, root, pin, name):
    return module(custody.read(root / pin["path"], pin), root / pin["path"], name)


def check_facts(A, custody, facts):
    for path, fact in facts.items():
        require(path == fact["path"], "exact complete saved input path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[path], fact), "whole original bytes and all nine physical fields")


def new_reference_source(A, custody, root, E):
    pin, inp = E["programs"]["heaviside_reference"], E["inputs"]["reference"]
    N = load_fixed(A, custody, root, pin, "heaviside_actual_reference_SOURCE")
    a, c, i, r, parent, modules, bodies, selection = N.bootstrap(root, root / inp["path"], inp["sha256"])
    plan = N.case_plan(a, parent, modules, selection)
    c.stable()
    check_facts(A, custody, c.files)
    return dict(schema="heptatorch.i64-heaviside52.reference-source.v1",
                status="PASS_COMPLETE_HEAVISIDE52_REFERENCE_SOURCE_ONLY",
                complete_original_case_count=50, complete_original_action_count=183,
                selected_cases=52, actual_planned_actions=52, cases_source=N.CASES,
                actual_plan=plan, fixed_dependencies=i["dependencies"],
                actual_CPython_source_execution=True, actual_Torch=False, actual_HIA=False, qualification=False)


def read_original_reference_source(A, custody, R, root, E, directory):
    complete = R.read_json(A, custody, directory / "report.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.i64-incremental.reference-interface-SOURCE.v1"
            and report["status"] == "PASS_I64_REFERENCE_INTERFACE_SOURCE_ONLY"
            and report["primary"] is None and report["planned_actual_children"] == 11
            and report["planned_actual_Torch_operations"] == 318
            and report["complete_original_cases"] == 77 and report["complete_operand_snapshots"] == 154
            and report["actual_metadata_mutant_refusals"] == 11
            and report["actual_original_custody_adapter_loaded"] is True
            and report["original_begin_finish_and_read_execution_pending"] is True
            and all(report[k] is False for k in ("actual_Torch", "actual_HIA",
                "full_PyTorch_qualification", "original_private_custody_executed",
                "native_qualification", "source_target_equivalence_qualification")),
            "entire original reference SOURCE remains SOURCE only")
    parent = load_fixed(A, custody, root, E["parent_reference"], "complete_original_reference_SOURCE_reader")
    pin = E["inputs"]["original_reference"]
    a, c, i, repository, modules, bodies = parent.bootstrap(root, root / pin["path"], pin["sha256"])
    expected_names = ["all77_complete_cases_and318_original_actions",
        "all154_positive_whole_metadata_predicates", "all9_independent_boundary_process_plans",
        "dtype-same-value-float", "width-same-value-float", "offset-same-value-float",
        "storage_bytes-same-value-float", "numel-same-value-float",
        "shape-same-value-float", "strides-same-value-float", "bool-is-not-shape-int",
        "extra-snapshot-key", "truncated-whole-Storage", "changed-logical-byte",
        "actual_original_private_loader_and_three_API_signatures"]
    require(report["controls"] == expected_names and A.same(report["reference_program"], E["parent_reference"]),
            "all exact original reference controls and program")
    complete_rows = {}
    for family in ("shift", "divrem"):
        m = modules[family + "_cases"]; rows = m.cases(); expected = []
        cases_path = directory / (family + "-complete-cases.json")
        source_path = directory / (family + "-complete-interface-models.json")
        require(custody.read(cases_path, report["complete_cases"][family]) == A.encode(rows),
                "whole original reference case population")
        for row in rows:
            for action in row["actions"]:
                try: result = parent.expected_success(a, m, row, action)
                except (ValueError, ZeroDivisionError) as error:
                    require(row["expected_error"] is not None, "only declared original model refusals")
                    expected.append(dict(case=row["id"], action=action, kind=type(error).__name__))
                else:
                    require(row["expected_error"] is None, "exact original success domain")
                    expected.append(dict(case=row["id"], action=action, result=result))
        require(custody.read(source_path, report["complete_interface_models"][family]) == A.encode(expected),
                "every original complete interface model reread")
        complete_rows[family] = dict(cases=report["complete_cases"][family],
                                    models=report["complete_interface_models"][family])
    require(A.inventory(directory) == sorted(["report.json", "shift-complete-cases.json",
        "divrem-complete-cases.json", "shift-complete-interface-models.json",
        "divrem-complete-interface-models.json"]), "all five original SOURCE outputs")
    check_facts(A, custody, report["complete_input_custody"])
    check_facts(A, custody, c.files)
    return dict(complete_report=complete, complete_rows=complete_rows,
                actual_Torch=False, actual_HIA=False)


def terminal_contract_source(A, custody, root, E):
    """Evaluate all five exact production gates; no child or private execution."""
    import ast
    supervisor_pins = [pin for pin in E["files"] if pin["path"] == "tests/current_runtime_process.py"]
    require(len(supervisor_pins) == 1
            and supervisor_pins[0]["blob_sha"] == "d4341ebeaea9423433f92b1ea19807445a843724",
            "the unchanged complete supervisor supplies this optional-field contract")
    supervisor_pin = supervisor_pins[0]
    supervisor_raw = custody.read(root / supervisor_pin["path"], supervisor_pin, 1 << 20)
    tree = ast.parse(supervisor_raw)
    executes = [node for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "execute"]
    require(len(executes) == 1, "one unchanged complete supervisor execute")
    initial = [node.value for node in executes[0].body if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == "receipt" for target in node.targets)]
    require(len(initial) == 1 and isinstance(initial[0], ast.Call)
            and isinstance(initial[0].func, ast.Name) and initial[0].func.id == "dict"
            and all(keyword.arg != "timed_out" for keyword in initial[0].keywords),
            "normal receipt initializer does not create a timeout key")
    writes = []
    for node in ast.walk(executes[0]):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name)
                        and target.value.id == "receipt" and isinstance(target.slice, ast.Constant)
                        and target.slice.value == "timed_out"):
                    writes.append(node)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "receipt"
                and node.func.attr == "update"):
            require(all(keyword.arg != "timed_out" for keyword in node.keywords),
                    "no hidden timeout-key update on the normal path")
    require(len(writes) == 2 and all(isinstance(node.value, ast.Constant)
            and node.value.value is True for node in writes),
            "only the two original timeout paths create timed_out=True")
    plans = (
        ("original-reference-read", "original_reference_parent", "read_observation",
         "all original process receipts, both streams and full stop",
         'A.same(terminal, value["original_terminal"]) and terminal["receipt"]["exit_code"] == 0 and terminal["receipt"]["forced_cleanup"] is False and not terminal["receipt"]["timed_out"] and terminal["receipt"]["terminated_process_groups"] == []',
         'not terminal["receipt"]["timed_out"]', '"timed_out" not in terminal["receipt"]', "KeyError"),
        ("native-family-run", "native_pair", "run_native_pair",
         "each original/native family stops normally within original600s",
         'returned["exit_code"] == 0 and returned["forced_cleanup"] is False and not returned["timed_out"] and returned["terminated_process_groups"] == []',
         'not returned["timed_out"]', '"timed_out" not in returned', "KeyError"),
        ("native-family-read", "native_pair", "read_native_pair",
         "all original family child processes stopped normally",
         'receipt["exit_code"] == 0 and receipt["forced_cleanup"] is False and not receipt["timed_out"] and receipt["terminated_process_groups"] == []',
         'not receipt["timed_out"]', '"timed_out" not in receipt', "KeyError"),
        ("heaviside-reference-run", "heaviside_reference", "run_one",
         "normal reference child; a retained signal grants no qualification",
         'returned.get("exit_code") == 0 and returned.get("forced_cleanup") is False and not returned.get("timed_out") and returned.get("terminated_process_groups") == []',
         'not returned.get("timed_out")', '"timed_out" not in returned', "accept"),
        ("heaviside-reference-read", "heaviside_reference", "read_complete_reference",
         "all original process receipts and both complete streams",
         'A.same(terminal, saved["original_terminal"])',
         'A.same(terminal, saved["original_terminal"])',
         'A.same(terminal, saved["original_terminal"]) and "timed_out" not in terminal["receipt"]', "accept"),
    )
    synthetic = dict(started=True, exit_code=0, forced_cleanup=False, terminated_process_groups=[],
        stdout_EOF=True, stderr_EOF=True, cleanup_errors=[], running_descendants_after_cleanup=[],
        timeout_seconds=600)
    original_synthetic = A.encode(synthetic)
    variations = (
        ("timeout-true", "timed_out", True, False),
        ("timeout-false", "timed_out", False, False),
        ("timeout-null", "timed_out", None, False),
        ("timeout-integer-zero", "timed_out", 0, False),
        ("nonzero-exit", "exit_code", 1, False),
        ("signal-exit", "exit_code", -9, False),
        ("forced-cleanup", "forced_cleanup", True, False),
        ("integer-false-cleanup", "forced_cleanup", 0, False),
        ("null-cleanup", "forced_cleanup", None, False),
        ("terminated-group", "terminated_process_groups", [123], False),
        ("null-terminated-groups", "terminated_process_groups", None, False),
        ("missing-exit", "exit_code", None, True),
        ("missing-forced-cleanup", "forced_cleanup", None, True),
        ("missing-terminated-groups", "terminated_process_groups", None, True),
    )
    groups = []
    for label, role, function, message, old_text, old_piece, new_piece, old_kind in plans:
        pin = E["programs"][role]
        body = custody.read(root / pin["path"], pin, 1 << 20)
        module_tree = ast.parse(body)
        definitions = [node for node in module_tree.body
                       if isinstance(node, ast.FunctionDef) and node.name == function]
        require(len(definitions) == 1, "one complete selected production function")
        gates = [node for node in ast.walk(definitions[0]) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                 and node.func.value.id == "A" and node.func.attr == "need" and len(node.args) == 2
                 and isinstance(node.args[1], ast.Constant) and node.args[1].value == message]
        require(len(gates) == 1 and old_text.count(old_piece) == 1,
                "one exact complete production gate and literal replacement")
        current = gates[0].args[0]
        old_ast = ast.parse(old_text, mode="eval").body
        expected = ast.parse(old_text.replace(old_piece, new_piece), mode="eval").body
        old_dump = ast.dump(old_ast, include_attributes=False)
        current_dump = ast.dump(current, include_attributes=False)
        require(current_dump == ast.dump(expected, include_attributes=False) and old_dump != current_dump,
                "only exact timeout-key semantics differ in the complete production predicate")
        old_gate = compile(ast.fix_missing_locations(ast.Expression(old_ast)),
                           "<original-terminal-predicate>", "eval")
        current_gate = compile(ast.fix_missing_locations(ast.Expression(current)),
                               "<current-terminal-predicate>", "eval")
        def evaluate(gate, receipt, mismatch=False):
            terminal = dict(receipt=A.decode(A.encode(receipt)))
            value = dict(original_terminal=A.decode(A.encode(terminal)))
            saved = A.decode(A.encode(value))
            if mismatch:
                saved["original_terminal"]["receipt"]["exit_code"] = 1
            return eval(gate, {"__builtins__": {}}, dict(
                A=A, returned=receipt, receipt=receipt, terminal=terminal, value=value, saved=saved))
        rows = []
        try:
            old_result = evaluate(old_gate, synthetic)
        except KeyError as error:
            require(old_kind == "KeyError" and error.args == ("timed_out",),
                    "the original missing-field failure is reproduced exactly")
            rows.append(dict(name="original-missing-key", kind="legacy-KeyError", field="timed_out"))
        else:
            require(old_kind == "accept" and old_result is True,
                    "the unchanged original normal reference predicate is recorded accurately")
            rows.append(dict(name="original-normal-acceptance", kind="legacy-accept"))
        require(evaluate(current_gate, synthetic) is True, "normal absent-key receipt accepted")
        rows.append(dict(name="normal-absent-key", kind="accept"))
        selected = variations[:4] if label == "heaviside-reference-read" else variations
        for name, field, supplied, remove in selected:
            changed = A.decode(original_synthetic)
            if remove:
                del changed[field]
            else:
                changed[field] = supplied
            error_type = None
            try:
                accepted = evaluate(current_gate, changed)
            except KeyError as error:
                require(remove and error.args == (field,), "only an exact required missing key may raise")
                accepted, error_type = False, type(error).__name__
            require(accepted is False, "production predicate rejects " + label + ":" + name)
            rows.append(dict(name=name, kind="reject", field=field, field_removed=remove,
                             supplied_value=None if remove else supplied, error_type=error_type))
        if label == "heaviside-reference-read":
            require(evaluate(current_gate, synthetic, mismatch=True) is False,
                    "whole original saved-terminal equality remains required")
            rows.append(dict(name="whole-terminal-mismatch", kind="reject"))
        groups.append(dict(role=role, program=pin, function=function, predicate_message=message,
            original_predicate_ast=old_dump, corrected_predicate_ast=current_dump, controls=rows))
    rows = [row for group in groups for row in group["controls"]]
    require(len(groups) == 5 and len(rows) == 71
            and sum(row["kind"] == "accept" for row in rows) == 5
            and sum(row["kind"] == "reject" for row in rows) == 61
            and sum(row["kind"] == "legacy-KeyError" for row in rows) == 3
            and sum(row["kind"] == "legacy-accept" for row in rows) == 2,
            "all five exact normal-receipt gates and every planned SOURCE boundary")
    require(A.encode(synthetic) == original_synthetic, "synthetic successful receipt never modified")
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.terminal-contract-source.v1",
        status="PASS_COMPLETE_FIVE_TERMINAL_CONTRACT_SOURCE_ONLY",
        total=71, positive=5, negative=61, reproduced_original_KeyError=3,
        recorded_original_normal_acceptance=2, complete_groups=groups,
        complete_supervisor=supervisor_pin,
        original_normal_initializer_fields=[keyword.arg for keyword in initial[0].keywords],
        original_timeout_write_count=2, complete_synthetic_normal_receipt=synthetic,
        original_full_terminal_and_private_read_functions_unchanged=True,
        actual_CPython_SOURCE=True, synthetic_receipts_only=True,
        actual_supervisor_execution=False, actual_Torch=False, actual_HIA=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def run_execution_source(A, custody, R, root, E, output):
    require(dict(os.environ) == E["execution"]["original_reference_SOURCE_environment"],
            "original exact BASE3 SOURCE environment")
    A.no_links(output.parent)
    require(not output.exists() and not output.is_symlink() and not output.is_relative_to(root),
            "fresh execution SOURCE output outside checkout")
    output.mkdir(mode=0o700)
    pin = E["programs"]["original_reference_source_controls"]
    controls = load_fixed(A, custody, root, pin, "original_reference_SOURCE_controls")
    inp = E["inputs"]["original_reference"]
    with (output / "original-reference.stdout").open("x") as stream:
        with contextlib.redirect_stdout(stream):
            original = controls.run(types.SimpleNamespace(repository=root, input=root / inp["path"],
                input_sha256=inp["sha256"], output=output / "original-reference"))
    original = A.decode(A.encode(original))
    observed = read_original_reference_source(A, custody, R, root, E, output / "original-reference")
    require(A.same(observed["complete_report"]["value"], original),
            "whole original returned SOURCE report and stopped original files")
    summary = A.decode(custody.read(output / "original-reference.stdout"))
    require(A.same(summary, dict(status=original["status"], report=observed["complete_report"]["fact"],
                actual_Torch=False, actual_HIA=False)), "complete original SOURCE stdout")
    cache_module = load_fixed(A, custody, root, E["programs"]["shared_private_source"], "exact_private_SOURCE")
    cache = A.decode(A.encode(cache_module.run_source(A, custody, root, output / "private-cache")))
    require(A.same(cache, cache_module.read_source(A, custody, root, output / "private-cache")),
            "whole actual private-cache SOURCE and pure stopped readback")
    reader = load_fixed(A, custody, root, E["programs"]["native_reader"], "heaviside_stopped_reader")
    C = load_fixed(A, custody, root, E["programs"]["native_reader_source_controls"], "original_format_SOURCE")
    reader_controls = C.source_controls(A, reader)
    require(reader_controls["total"] == 17 and reader_controls["positive"] == 2
            and reader_controls["negative"] == 15, "all unchanged original reader format controls")
    reader_pin = put_report(A, output / "reader-source.json", A.encode(reader_controls))
    plan = new_reference_source(A, custody, root, E)
    plan_pin = put_report(A, output / "heaviside-reference-source.json", A.encode(plan))
    terminal = terminal_contract_source(A, custody, root, E)
    terminal_pin = put_report(A, output / "terminal-contract-source.json", A.encode(terminal))
    custody.stable()
    report = dict(schema="heptatorch.i64-heaviside.execution-source.v1",
        status="PASS_COMPLETE_HEAVISIDE_EXECUTION_SOURCE_ONLY",
        original_reference_report=observed["complete_report"]["fact"],
        private_cache_report=cache["report"],
        private_cache_readback_identity=A.identity(A.encode(cache)),
        reader_controls=reader_pin, heaviside_reference_source=plan_pin,
        complete_terminal_contract_source=terminal_pin,
        complete_input_custody=A.decode(A.encode(custody.files)),
        actual_CPython_SOURCE=True, actual_Torch=False, actual_HIA=False, qualification=False)
    put_report(A, output / "source-report.json", A.encode(report))
    return read_execution_source(A, custody, R, root, E, output)


def read_execution_source(A, custody, R, root, E, output):
    complete = R.read_json(A, custody, output / "source-report.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.i64-heaviside.execution-source.v1"
            and report["status"] == "PASS_COMPLETE_HEAVISIDE_EXECUTION_SOURCE_ONLY"
            and report["actual_CPython_SOURCE"] is True
            and all(report[k] is False for k in ("actual_Torch", "actual_HIA", "qualification")),
            "complete same-job execution SOURCE status")
    original = read_original_reference_source(A, custody, R, root, E, output / "original-reference")
    require(A.same(original["complete_report"]["fact"], report["original_reference_report"]),
            "whole original SOURCE report pin")
    old = original["complete_report"]
    require(A.same(A.decode(custody.read(output / "original-reference.stdout")),
        dict(status=old["value"]["status"], report=old["fact"], actual_Torch=False, actual_HIA=False)),
        "whole original SOURCE stdout retained")
    C = load_fixed(A, custody, root, E["programs"]["shared_private_source"], "private_SOURCE_reader")
    cache = C.read_source(A, custody, root, output / "private-cache")
    require(A.same(cache["report"], report["private_cache_report"])
            and A.same(A.identity(A.encode(cache)), report["private_cache_readback_identity"]),
            "all24 private-cache controls and full stopped artifacts")
    reader = load_fixed(A, custody, root, E["programs"]["native_reader"], "heaviside_native_format_reader")
    C = load_fixed(A, custody, root, E["programs"]["native_reader_source_controls"], "format_SOURCE_reader")
    controls = C.source_controls(A, reader)
    require(custody.read(output / "reader-source.json", report["reader_controls"]) == A.encode(controls)
            and controls["total"] == 17 and controls["positive"] == 2 and controls["negative"] == 15,
            "entire original format-control result")
    plan = new_reference_source(A, custody, root, E)
    require(custody.read(output / "heaviside-reference-source.json", report["heaviside_reference_source"])
            == A.encode(plan), "whole new52 plan and fixed original dependencies")
    terminal = terminal_contract_source(A, custody, root, E)
    require(custody.read(output / "terminal-contract-source.json", report["complete_terminal_contract_source"])
            == A.encode(terminal), "whole five-gate terminal SOURCE report independently rechecked")
    require({path.name for path in output.iterdir()} == {"source-report.json", "original-reference",
        "original-reference.stdout", "private-cache", "reader-source.json", "heaviside-reference-source.json",
        "terminal-contract-source.json"},
        "complete execution SOURCE top-level closure")
    check_facts(A, custody, report["complete_input_custody"])
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.execution-source-readback.v1",
        status="PASS_COMPLETE_HEAVISIDE_EXECUTION_SOURCE_READBACK",
        complete_report=complete, original_reference=original, complete_private_source=cache,
        complete_reader_source=controls, complete_heaviside_reference_source=plan,
        complete_terminal_contract_source=terminal,
        actual_Torch=False, actual_HIA=False, qualification=False)


def read_reference(A, custody, R, root, E, scope, family):
    require(family in ("original", "heaviside"), "exact fixed reference family")
    role = "original_reference_parent" if family == "original" else "heaviside_reference"
    pin = E["programs"][role]
    if family == "original":
        input_path = root / "continuation/i64_heaviside_v1/execution-input.json"
        input_raw = custody.read(input_path, limit=2 << 20)
        input_sha = A.identity(input_raw)["sha256"]
        require(A.same(A.decode(input_raw), E), "whole current execution input in stopped reference")
    else:
        input_path = root / E["inputs"]["reference"]["path"]
        input_sha = E["inputs"]["reference"]["sha256"]
    N = load_fixed(A, custody, root, pin, "complete_" + family + "_reference_reader")
    output = scope / (family + "-reference")
    value = A.decode(A.encode(N.read_complete_reference(root, input_path, input_sha, output)))
    wanted = ("PASS_COMPLETE_ORIGINAL318_STOPPED_REFERENCE" if family == "original"
              else "PASS_COMPLETE_STOPPED_HEAVISIDE52_TORCH_REFERENCE_ONLY")
    require(value["status"] == wanted and value["actual_Torch_rerun"] is False
            and value["actual_HIA"] is False and value["full_PyTorch_qualification"] is False,
            "entire actual reference reread without new process")
    record = value["complete_report"] if family == "original" else value["report"]
    path = output / "reference-report.json"
    raw = custody.read(path, limit=64 << 20)
    require(raw == A.encode(record["value"]) and A.same(custody.files[str(path)], record["fact"]),
            "whole retained parent report and all nine fields")
    stdout = A.decode(custody.read(scope / (family + "-reference-process") / "runner.stdout", limit=64 << 20))
    report_pin = dict(path=str(path), **A.identity(raw))
    require(A.same(stdout, dict(status=record["value"]["status"], report=report_pin)),
            "whole actual reference parent stdout")
    if family == "original":
        require(value["counters"] == dict(files=636, children=11, observations=318),
                "all original reference observations and independent boundaries")
        selected = value["complete_family_files"]["divrem"]
    else:
        selected = value["complete_family_file"]
    selected_path = Path(selected["pin"]["path"])
    require(selected_path == output / ("divrem-reference.json" if family == "original" else "heaviside-reference.json"),
            "exact finite native reference path")
    require(custody.read(selected_path, selected["pin"], 16 << 20) == A.encode(selected["value"])
            and A.same(custody.files[str(selected_path)], selected["fact"]),
            "whole finite family file within unchanged original16MiB consumer bound")
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.reference-file-admission.v1", family=family,
        status=wanted, reader=pin, input=dict(path=str(input_path), **A.identity(custody.read(input_path))),
        output=str(output), complete_report=dict(pin=report_pin, fact=record["fact"]),
        complete_reference=dict(path=str(selected_path), pin=selected["pin"]),
        complete_reference_fact=selected["fact"],
        complete_readback_JSON_identity=A.identity(A.encode(value)),
        complete_readback_reconstruction="fixed reader over all retained complete original files",
        actual_Torch_rerun=False, actual_HIA=False, full_PyTorch_qualification=False)


def native_admission(A, custody, R, root, scope, W, request_path, request_sha256):
    request_path = Path(request_path).absolute()
    require(request_path == scope / "native-admission-request.json", "fixed same-job admission request")
    raw = custody.read(request_path, limit=2 << 20)
    require(A.identity(raw)["sha256"] == request_sha256, "whole before-spawn admission request")
    request = A.decode(raw)
    require(set(request) == {"schema", "actual_context", "workflow_input", "source_readback",
                            "cold_readback", "binary", "references"}
            and request["schema"] == "heptatorch.i64-heaviside.same-job-native-request.v1"
            and A.same(request["actual_context"], A.decode(custody.read(scope / "current-job.json")))
            and A.same(request["workflow_input"], dict(path=PREFIX + "workflow-input.json",
                **A.identity(custody.read(root / PREFIX / "workflow-input.json")))),
            "entire current job, checkout and frozen caller contract")
    records = {}
    for role in ("source", "cold"):
        path = scope / ("complete-" + role + "-readback.json")
        pin = request[role + "_readback"]
        require(pin["path"] == str(path), "same-job complete original admission file")
        body = custody.read(path, pin, 64 << 20)
        records[role] = A.decode(body)
    source, cold = records["source"], records["cold"]
    require(source["status"] == "PASS_COMPLETE_JOINT_HEAVISIDE_SOURCE_STOPPED_READBACK_ONLY"
            and cold["status"] == "PASS_COMPLETE_JOINT_HEAVISIDE_TWO_COLD_STOPPED_READBACK_ONLY"
            and source["actual_CPython_SOURCE"] is True
            and cold["actual_HIA_compilation"] is True
            and cold["all106_tool_processes_and_all112_products_verified"] is True
            and cold["unchanged_original_objects_each"] == 48
            and cold["actual_physical_relocations_each"] == 22177
            and A.same(cold["complete_source_report"], source["original_report"]["fact"])
            and source["complete_report_boundary_controls"]["status"] ==
                "PASS_COMPLETE_SOURCE_REPORT_BOUNDARY_CONTROLS_ONLY"
            and source["complete_report_boundary_controls"]["control_count"] == 14
            and source["complete_report_boundary_controls"]["complete_report_bytes"] == REPORT_LIMIT_BYTES
            and A.same(source["complete_report_boundary_controls"]["complete_current_report"],
                       source["original_report"]["fact"]),
            "complete parent SOURCE/two-cold admission records without inherited numerical qualification")
    original = source["original_report"]
    Q = load_fixed(A, custody, root, W["programs"]["cold"], "native_source_report_bound_reader")
    require(original["fact"]["path"] == str(scope / "repair/REPORT.json")
            and custody.read(Path(original["fact"]["path"]), original["fact"],
                             Q.source_report_limit(A, original["fact"]["bytes"]))
                == A.encode(original["value"])
            and original["value"]["status"] == A.SOURCE_STATUS
            and original["value"]["candidate"] == str(scope / "repair/candidate")
            and original["value"]["parent_source"] == str(scope / "recovered/source70")
            and original["value"]["bool_clone_numeric_qualification"] is False,
            "whole same-job source report, exact candidate and limited scope")
    binary = request["binary"]
    require(binary["path"] == str(scope / "two-cold/cold-a/native/heptatorch")
            and A.same(binary, cold["complete_cold_builds"][0]["products"]["heptatorch"]),
            "exact observed first fresh cold image")
    left = custody.read(Path(binary["path"]), binary, 16 << 20)
    second = cold["complete_cold_builds"][1]["products"]["heptatorch"]
    require(second["path"] == str(scope / "two-cold/cold-b/native/heptatorch")
            and custody.read(Path(second["path"]), second, 16 << 20) == left,
            "both entire independently compiled images identical at native entry")
    require(set(request["references"]) == {"original", "heaviside"}, "two exact finite reference files")
    for family, filename in (("original", "divrem-reference.json"),
                             ("heaviside", "heaviside-reference.json")):
        value = request["references"][family]
        path = scope / (family + "-reference") / filename
        require(set(value) == {"path", "pin"} and value["path"] == str(path)
                and value["pin"]["path"] == str(path), "fixed whole actual reference destination")
        custody.read(path, value["pin"], 16 << 20)
    return dict(request=request, request_pin=dict(path=str(request_path), **A.identity(raw)),
                source_JSON_identity=A.identity(A.encode(source)),
                cold_JSON_identity=A.identity(A.encode(cold)),
                source_file_fact=A.decode(A.encode(custody.files[request["source_readback"]["path"]])),
                cold_file_fact=A.decode(A.encode(custody.files[request["cold_readback"]["path"]])))


def read_pair(A, custody, R, root, scope, W, E, binary_pin, references):
    pair = load_fixed(A, custody, root, E["programs"]["native_pair"], "complete_original_and_heaviside_pair")
    value = A.decode(A.encode(pair.read_native_pair(A, custody, root, Path(binary_pin["path"]), binary_pin,
        references, scope / "native-pair", execution_input_pin=W["execution_input"])))
    require(value["status"] == "PASS_COMPLETE_ORIGINAL_AND_HEAVISIDE_PAIRED_NATIVE_READBACK"
            and value["original_comparisons"] == 183 and value["heaviside_comparisons"] == 52
            and value["all_original_Owner_frames_and_outputs_replayed"] is True
            and value["actual_native_rerun"] is value["actual_Torch_rerun"] is False,
            "both full native populations reread")
    complete = R.read_json(A, custody, scope / "native-phase.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.i64-heaviside.native-phase.v1"
            and report["status"] == "PASS_COMPLETE_HEAVISIDE_NATIVE_PHASE"
            and A.same(report["binary"], binary_pin)
            and A.same(report["references"], references)
            and A.same(report["pair_readback_identity"], A.identity(A.encode(value)))
            and A.same(report["complete_pair_report"], value["complete_report"]["fact"])
            and report["whole_parent_SOURCE_and_two_cold_admission_consumed"] is True
            and report["complete_SOURCE_controls_rerun_inside_native_phase"] is False
            and report["actual_HIA"] is True and report["finite_native_comparison"] is True
            and report["full_PyTorch_qualification"] is False, "complete actual native phase admission")
    request = report["parent_admission"]["request_pin"]
    current = native_admission(A, custody, R, root, scope, W, Path(request["path"]), request["sha256"])
    require(A.same(current, report["parent_admission"])
            and A.same(current["request"]["binary"], binary_pin)
            and A.same(current["request"]["references"], references)
            and A.same(current["request"]["actual_context"], report["actual_context"]),
            "whole immutable before-spawn parent admission and current same-job fields")
    summary = A.decode(custody.read(scope / "native-pair-process/runner.stdout", limit=64 << 20))
    require(A.same(summary, dict(status=report["status"], report=complete["fact"])),
            "whole native phase stdout")
    custody.stable()
    return dict(complete_phase=complete, complete_pair_readback=value,
        actual_HIA_rerun=False, actual_Torch_rerun=False, full_PyTorch_qualification=False)


