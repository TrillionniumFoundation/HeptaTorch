#!/usr/bin/env python3
"""Complete SOURCE/two-cold and worker readback without executing native code."""
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/i64_incremental_native_v1/"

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


def stopped(A, custody, S, directory, argv, seconds, returned, allowed, empty_stderr=True):
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    require(A.same(value, returned) and value["argv"] == argv
            and type(value["timeout_seconds"]) is int and value["timeout_seconds"] == seconds,
            "complete original outer receipt and exact command")
    require(value["started"] is True and type(value["pid"]) is int and value["pid"] > 0
            and type(value["exit_code"]) is int and value["exit_code"] in allowed,
            "original outer start and permitted exit")
    require(value["stdout_EOF"] is True and value["stderr_EOF"] is True
            and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
            and not value.get("timed_out") and not value.get("execution_error")
            and value["cleanup_errors"] == [] and value["terminated_process_groups"] == []
            and value["running_descendants_after_cleanup"] == []
            and value["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
            "whole stopped tree, both EOFs, no cleanup defect")
    tracked = value["tracked_processes"]
    require(type(tracked) is list and len({r["pid"] for r in tracked}) == len(tracked)
            and any(r["pid"] == value["pid"] and type(r["start_ticks"]) is int
                    for r in tracked), "exact outer parent incarnation")
    table = S.process_table()
    for row in tracked:
        now = table.get(row["pid"])
        require(now is None or now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X"),
                "all owned exact PID/starttime descendants stopped")
    streams = {}
    for name in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + name),
                            dict(bytes=value[name + "_bytes"], sha256=value[name + "_sha256"]),
                            64 << 20)
        streams[name] = dict(path=str(directory / ("runner." + name)), **A.identity(data))
    if empty_stderr:
        require(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams, all_exact_incarnations_stopped=True)


def read_json(A, custody, path, limit=64 << 20):
    raw = custody.read(path, limit=limit)
    return dict(fact=dict(path=str(path), **A.identity(raw)), value=A.decode(raw))


def read_cold(A, custody, S, root, scope, W, I, phases=None):
    rp = W["repair_programs"]["regression"]
    Q = module(custody.read(root / rp["path"], rp), root / rp["path"], "_geometry_complete_cold_readback")
    repair, native = scope / "repair", scope / "native"
    C, candidate, client, expected_source, source_pin = Q.source_state(A, custody, root, I, repair)
    require(expected_source["parent_source"] == str(scope / "recovered" / "source70")
            and expected_source["parent_client14"] == str(scope / "recovered" / "hardsigmoid-client14"),
            "actual same-job recovered source and client roots")
    complete = read_json(A, custody, native / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.i64-incremental.actual-two-cold.v1"
            and report["status"] == "PASS_ACTUAL_COMPOSED_I64_TWO_COLD_BUILD_ONLY"
            and "error" not in report and "retention_error" not in report,
            "complete two-cold controller without hidden failure")
    require(report["actual_HIA_compilation"] is True
            and report["actual_native_application_executed"] is False
            and report["raw_protocol_numerical_qualification"] is False
            and report["public_frontend_qualification"] is False
            and report["native_numeric_qualification_granted"] is False
            and report["full_pytorch_rewrite_complete"] is False
            and report["historical_qualification_transferred"] is False
            and report["source_only_checks_are_not_runtime_qualification"] is True,
            "cold compilation scope has no numerical or public qualification")
    require(A.same(report["source_report"], source_pin)
            and A.same(report["source_summary"], expected_source["summary"]),
            "same-job complete five-function and client14 source application")
    interpreter = str(Path(sys.executable).resolve(strict=True))
    require(report["actual_interpreter"]["path"] == interpreter
            and A.identity(custody.read(Path(interpreter), report["actual_interpreter"]))
            == {k: report["actual_interpreter"][k] for k in ("blob_sha", "bytes", "sha256")},
            "complete actual cold interpreter identity")
    compiler = scope / "recovered" / "toolchain" / "stack-module-compiler"
    linker = scope / "recovered" / "toolchain" / "stack-linker-session"
    require(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
            "exact two independent cold builds")
    cold = []
    for index, label in enumerate(("cold-a", "cold-b")):
        value = Q.verify_cold(A, custody, C, candidate, native / label / "native", expected_source)
        old = report["cold_builds"][index]
        require(set(old) == set(value) | {"outer_original_supervisor"}
                and all(A.same(old[k], v) for k, v in value.items()),
                "complete original cold build result")
        original = old["outer_original_supervisor"]
        directory = native / label / "supervisor"
        stored = A.decode(custody.read(directory / "runner.json"))
        require(A.same(stored, original["value"]) and stored["timeout_seconds"] == 330,
                "original unchanged builder supervisor receipt")
        argv = [interpreter, "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root",
                str(candidate / A.SOURCE_ROOT), "--compiler", str(compiler),
                "--linker", str(linker), "--output", str(native / label / "native")]
        checked = stopped(A, custody, S, directory, argv, 330, stored, {0})
        require(A.same(checked["receipt"], original["receipt"])
                and A.same(checked["complete_streams"], original["complete_streams"]),
                "all original builder complete stream identities")
        require(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "complete original builder stdout mirror")
        cold.append(value)
    require(set(cold[0]["products"]) == set(cold[1]["products"]), "same complete56 product roster")
    for name in cold[0]["products"]:
        left, right = cold[0]["products"][name], cold[1]["products"][name]
        require(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
                "all56 complete product bytes equal between independent colds")
    require(A.same(cold[0]["stack"], cold[1]["stack"]), "complete stack analysis equality")
    require(A.same(report["observed_patched_native"], cold[0]["products"]["heptatorch"])
            and report["old_native_image_identity_used_as_acceptance"] is False,
            "new patched native identity is observed without old-image qualification")
    for key in ("two53_processes_executed", "all56_products_identical_between_colds",
                "all_bound_inputs_unchanged", "all14_original_limits_unchanged",
                "all50_unchanged_original_objects_exact_each",
                "all_current_source_external_relocations_exact_each", "all56_complete_products_read_each",
                "all_bound_bytes_and_nine_fields_unchanged"):
        require(report[key] is True, "complete cold invariant " + key)
    tree = report["complete_output_tree_before_terminal_report"]
    require(set(A.inventory(native)) == set(tree["files"]) | {"REPORT.json"},
            "complete actual output roster plus sole terminal report")
    total = 0
    for name, pin in tree["files"].items():
        require(pin["path"] == str(A.relative(native, name)), "complete build output pin path")
        raw = custody.read(Path(pin["path"]), pin, 64 << 20)
        total += len(raw)
    require(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
            and type(tree["bytes"]) is int and tree["bytes"] == total
            and tree["controller_budget_bytes"] == 1 << 30 and total <= 1 << 30
            and tree["controller_file_budget_bytes"] == 64 << 20,
            "complete original bounded output inventory")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "fixed original custody path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "complete original byte and nine-field custody")
    if phases is not None:
        require(phases["cold"]["value"]["exit_code"] == 0,
                "outer cold exit and complete two-cold result agree")
    custody.stable()
    return dict(schema="heptatorch.i64-incremental.complete-stopped-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_I64_COLD_READBACK_ONLY",
                original_cold_controller=complete, complete_cold_builds=cold,
                complete_actual_build_output_tree=tree, observed_patched_native=report["observed_patched_native"],
                actual_HIA_compilation=True, actual_native_application_executed=False,
                raw_protocol_numerical_qualification=False, public_frontend_qualification=False,
                native_numeric_qualification_granted=False,
                historical_qualification_transferred=False, full_pytorch_rewrite_complete=False)



def load_contract(repository, input_path, input_sha256, scope, program_role):
    root, ip, scope = Path(repository).absolute(), Path(input_path).absolute(), Path(scope).absolute()
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode, "actual complete native/source interpreter")
    require(Path.cwd() == root and ip == root / PREFIX / "workflow-input.json", "fixed current input and cwd")
    raw = ip.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == input_sha256, "whole current workflow input SHA")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.i64-incremental.actual-workflow-input.v1", "fixed workflow schema")
    pin = W["repair_programs"]["apply"]
    source = (root / pin["path"]).read_bytes()
    require(identity(source) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete composed SOURCE utility before import")
    A = module(source, root / pin["path"], "_i64_whole_composed_source")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(ip)), W), "strict current workflow input")
    for path in (root, scope):
        A.no_links(path)
        require(path.resolve(strict=True) == path and path.is_dir(), "canonical current roots")
    files, compiled = {}, []
    for row in W["files"]:
        require(set(row) == {"path", "blob_sha", "bytes", "sha256"}
                and type(row["bytes"]) is int and row["bytes"] >= 0, "typed full fixed dependency")
        require(row["path"] not in files, "one source identity per path")
        files[row["path"]] = custody.read(A.relative(root, row["path"]), row, max(32 << 20, row["bytes"]))
        if row["path"].endswith(".py"):
            compile(files[row["path"]], str(root / row["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(row)
    require(len(files) == W["file_count"] and len(compiled) == W["python_count"],
            "all fixed current files and whole Python bodies")
    require(root / W["programs"][program_role]["path"] in
            (Path(__file__).absolute(), root / W["programs"]["native_bridge"]["path"]),
            "declared current reader or native bridge")
    I = A.decode(files[W["repair_input"]["path"]])
    require(A.same(I["programs"], W["repair_programs"])
            and A.same(I["fixed_dependencies"], W["repair_fixed_dependencies"]),
            "whole composed SOURCE program and dependency relation")
    context = A.decode(custody.read(scope / "current-job.json", limit=1 << 20))
    require(set(context) == set(W["public_context_fields"])
            and all(type(value) is str and value and "\0" not in value for value in context.values()),
            "complete saved public job fields without private environment")
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "saved exact current repository and branch")
    matching = [row for row in W["execution_modes"].values() if row["job"] == context["GITHUB_JOB"]]
    require(len(matching) == 1, "one fixed original execution mode")
    mode = matching[0]
    require(root == Path(context["GITHUB_WORKSPACE"]) / mode["current_checkout"]
            and scope == Path(context["RUNNER_TEMP"]) /
                (mode["scope_basename"] + "-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
            "original actual workflow checkout and output paths")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "same original detached current source head")
    sp = W["programs"]["outer"]
    S = module(files[sp["path"]], root / sp["path"], "_i64_original_outer_process_reader")
    custody.stable()
    return A, custody, S, root, scope, W, I, context


def read_reader_format_controls(A, custody, root, W):
    require(list(W["reader_format_controls"]) == ["shift", "divrem", "public"],
            "two raw and one public reader SOURCE families in fixed order")
    result = {}
    for family, config in W["reader_format_controls"].items():
        spec = W["native_families"][family]
        reader_pin, control_pin = spec["reader"], config["program"]
        raw = custody.read(root / reader_pin["path"], reader_pin)
        reader = module(raw, root / reader_pin["path"], "_i64_" + family + "_format_reader")
        if A.same(control_pin, reader_pin):
            program = reader
        else:
            require(family == "divrem", "only the separate frozen divrem format module")
            program = module(custody.read(root / control_pin["path"], control_pin),
                             root / control_pin["path"], "_i64_" + family + "_format_controls")
        if config.get("input") is not None:
            declared = A.decode(custody.read(root / config["input"]["path"], config["input"]))
            require(A.same(declared["programs"]["reader"], reader_pin)
                    and A.same(declared["programs"]["source_controls"], control_pin),
                    "complete independent reader SOURCE declaration")
        report = program.source_controls(A, reader)
        require(type(report) is dict and type(report.get("controls")) is list
                and A.same({key: report[key] for key in config["expected"]}, config["expected"]),
                "complete fixed actual reader format SOURCE result")
        rows = report["controls"]
        name_key = "name" if family == "divrem" else "control"
        require(len(rows) == report["total"] and len({r[name_key] for r in rows}) == len(rows)
                and all(type(r["expected_rejection"]) is bool for r in rows)
                and sum(r["expected_rejection"] for r in rows) == report["negative"]
                and len(rows) - report["negative"] == report["positive"],
                "all actual format positives/refusals retained individually")
        if family == "divrem":
            require(all(r["status"] == "PASS" for r in rows), "original divrem result status")
        else:
            require(all(r["kind"] == ("negative" if r["expected_rejection"] else "positive")
                        for r in rows), "original raw/public positive and refusal kinds")
        encoded = A.encode(report)
        require(A.same(A.decode(encoded), report), "complete JSON-native format SOURCE evidence")
        result[family] = dict(program=control_pin, reader=reader_pin, report=report,
                              complete_encoded_identity=A.identity(encoded))
    custody.stable()
    return result


def read_source(A, custody, root, scope, W, I):
    pin = W["repair_programs"]["regression"]
    Q = module(custody.read(root / pin["path"], pin), root / pin["path"], "_i64_same_source_reader")
    C, candidate, client, expected, source_pin = Q.source_state(A, custody, root, I, scope / "repair")
    require(expected["parent_source"] == str(scope / "recovered/source70")
            and expected["parent_client14"] == str(scope / "recovered/hardsigmoid-client14"),
            "same-job original recovered full source70/client14")
    interface = read_json(A, custody, scope / "reference-source/report.json", 32 << 20)
    value = interface["value"]
    require(value["status"] == "PASS_I64_REFERENCE_INTERFACE_SOURCE_ONLY"
            and value["primary"] is None and value["actual_Torch"] is False and value["actual_HIA"] is False
            and value["actual_original_custody_adapter_loaded"] is True
            and type(value["planned_actual_children"]) is int and value["planned_actual_children"] == 11
            and type(value["planned_actual_Torch_operations"]) is int and value["planned_actual_Torch_operations"] == 318
            and value["complete_original_cases"] == 77 and value["complete_operand_snapshots"] == 154
            and value["actual_metadata_mutant_refusals"] == 11, "complete actual reference interface SOURCE")
    for group in ("complete_cases", "complete_interface_models"):
        require(set(value[group]) == {"shift", "divrem"}, "both complete original SOURCE family roles")
        for name, fact in value[group].items():
            require(Path(fact["path"]).parent == scope / "reference-source", "fixed SOURCE report directory")
            custody.read(Path(fact["path"]), fact, 32 << 20)
    for name, fact in value["complete_input_custody"].items():
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "complete SOURCE fixed input physical facts")
    reader_controls = read_reader_format_controls(A, custody, root, W)
    custody.stable()
    return dict(schema="heptatorch.i64-incremental.complete-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_I64_SOURCE_ONLY", complete_composed_source=expected,
                source_report=source_pin, complete_reference_interface_SOURCE=interface,
                complete_reader_format_SOURCE=reader_controls,
                actual_HIA=False, actual_Torch=False, public_native_qualification=False)

def read_reference(A, custody, root, scope, W):
    pin = W["reference_input"]
    program = W["reference_programs"]["reference"]
    R = module(custody.read(root / program["path"], program), root / program["path"],
               "_i64_complete_stopped_actual_reference")
    value = R.read_complete_reference(root, root / pin["path"], pin["sha256"], scope / "reference")
    require(value["status"] == "PASS_COMPLETE_STOPPED_I64_TORCH_REFERENCE_ONLY"
            and set(value["complete_family_files"]) == {"shift", "divrem"}
            and value["actual_Torch_rerun"] is False and value["actual_HIA"] is False
            and value["target_source_qualification"] is False, "whole original reference readback")
    for name, fact in value["complete_input_custody"].items():
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "complete original reference input custody remains unchanged")
    custody.stable()
    return value


def worker_spec(A, custody, root, W, family):
    require(family in ("shift", "divrem", "public") and family in W["native_families"],
            "one fixed independent native family")
    spec = W["native_families"][family]
    required = {"worker", "reader", "reader_function", "result_style", "report_relative",
                "reader_status", "worker_status"}
    require(set(spec) == required, "exact worker and pure-reader contract")
    for role in ("worker", "reader"):
        pin = spec[role]
        custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
    return spec


def read_family(A, custody, root, scope, W, I, family, binary_pin, reference_files):
    spec = worker_spec(A, custody, root, W, family)
    pin = spec["reader"]
    reader = module(custody.read(root / pin["path"], pin), root / pin["path"], "_i64_stopped_" + family)
    function = getattr(reader, spec["reader_function"])
    output = scope / "workers" / family / "output"
    if family == "public":
        value = function(A, custody, root, output, binary_pin, scope / "repair/client14", reference_files)
    else:
        family_pin = I["families"][family]["input"]
        FI = A.decode(custody.read(root / family_pin["path"], family_pin, 1 << 20))
        ref = reference_files[family]
        value = function(A, custody, FI, root, Path(binary_pin["path"]), binary_pin,
                         Path(ref["path"]), ref["pin"], output)
    require(type(value) is dict and value["status"] == spec["reader_status"],
            "complete pure original-family readback")
    require(A.same(A.decode(A.encode(value)), value), "stable JSON-native complete native readback")
    custody.stable()
    return value


def complete_tree(A, custody, directory, *, omit=()):
    names = A.inventory(directory)
    files, total = {}, 0
    for name in names:
        if name in omit:
            continue
        path = A.relative(directory, name)
        raw = custody.read(path, limit=64 << 20)
        total += len(raw)
        require(total <= 1 << 30, "complete bounded one-family evidence tree")
        files[name] = dict(path=str(path), **A.identity(raw))
    require(A.inventory(directory) == names, "complete output tree roster unchanged")
    return dict(files=files, file_count=len(files), bytes=total,
                per_file_cap_bytes=64 << 20, total_cap_bytes=1 << 30)


def read_bridge(A, custody, root, scope, W, I, family, binary_pin, reference_files):
    area = scope / "workers" / family
    saved = read_json(A, custody, area / "bridge-report.json", 64 << 20)
    value = saved["value"]
    require(value["schema"] == "heptatorch.i64-incremental.native-bridge.v1"
            and value["status"] == "PASS_COMPLETE_CURRENT_I64_NATIVE_FAMILY"
            and value["family"] == family and value["primary_failure"] is None
            and value["retention_failures"] == []
            and A.same(value["binary"], binary_pin)
            and A.same(value["references"], reference_files),
            "whole independent native bridge result")
    spec = worker_spec(A, custody, root, W, family)
    report_path = area / "output" / spec["report_relative"]
    original = read_json(A, custody, report_path, 32 << 20)
    result = value["complete_original_return"]
    if spec["result_style"] == "wrapped":
        require(set(result) == {"report", "result"}
                and A.same(result["report"], original["fact"]), "exact original wrapped worker report pin")
        result = result["result"]
    elif spec["result_style"] == "readback":
        require(result["status"] == spec["reader_status"]
                and A.same(result["original_report"], original["fact"]),
                "whole original public stopped-reader return identity")
        result = result["report"]
    else:
        require(spec["result_style"] == "report", "fixed original return schema")
    require(A.same(original["value"], result) and result["status"] == spec["worker_status"],
            "entire original worker return equals its saved report")
    separate = A.Custody()
    reread = read_family(A, separate, root, scope, W, I, family, binary_pin, reference_files)
    require(A.same(reread, value["complete_native_readback"]), "whole native evidence independently reread")
    inventory = complete_tree(A, custody, area, omit=("bridge-report.json",))
    require(A.same(inventory, value["complete_output_tree_before_terminal"]),
            "all original native evidence and sole terminal report close exact tree")
    custody.stable()
    return dict(schema="heptatorch.i64-incremental.complete-stopped-bridge.v1",
                status="PASS_COMPLETE_STOPPED_I64_NATIVE_FAMILY_ONLY", family=family,
                original_bridge=saved, complete_original_worker=original,
                complete_family_readback=reread, complete_output_tree=inventory,
                actual_native_rerun=False, target_source_version_equivalence_qualified=False)
