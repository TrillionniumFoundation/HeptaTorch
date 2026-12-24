#!/usr/bin/env python3
"""Whole same-job expanded-client admission and four independent stopped readers."""
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/private_reference_cache_v1/workflow/"
FAMILIES = ("arithmetic", "unary", "scalar", "comparison")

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


REPORT_LIMIT_BYTES = 64 << 20
REPORT_BOUND_STATUS = "PASS_ACTUAL_COMPLETE_REPORT_BOUND_SOURCE_ONLY"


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


def report_bound_fixtures():
    return (("empty.bin", 0, False), ("above-original.bin", (32 << 20) + 1, False),
            ("at-limit.bin", REPORT_LIMIT_BYTES, False),
            ("original-default.bin", (32 << 20) + 1, False),
            ("last-byte.bin", (32 << 20) + 1, True))


def report_bound_bytes(size, changed=False):
    if changed:
        return b"r" * (size - 1) + b"s"
    return b"r" * size


def report_bound_error(A, function, message):
    try:
        function()
    except ValueError as error:
        A.need(str(error) == message, "exact report boundary refusal")
        return dict(type=type(error).__name__, message=str(error))
    raise ValueError("report boundary control must refuse")


def read_report_bound_source(A, custody, scope):
    area = scope / "report-bound-source"
    report_raw = custody.read(area / "report.json", limit=1 << 20)
    report = A.decode(report_raw)
    expected_names = sorted([name for name, _, _ in report_bound_fixtures()] + ["report.json"])
    A.need(A.inventory(area) == expected_names, "exact complete report bound SOURCE roster")
    physical = A.Custody()
    files = {}
    for name, size, changed in report_bound_fixtures():
        raw = physical.read(area / name, limit=REPORT_LIMIT_BYTES)
        A.need(len(raw) == size and raw == report_bound_bytes(size, changed),
               "entire real report boundary fixture including final byte")
        files[name] = dict(path=str(area / name), **A.identity(raw))
    expected = []
    for name in ("empty.bin", "above-original.bin", "at-limit.bin"):
        expected.append(dict(name=name, outcome="whole-write-readback",
                             returned=files[name]))
    expected.append(dict(name="over-limit.bin", outcome="refused-before-create",
        requested_bytes=REPORT_LIMIT_BYTES + 1,
        error=dict(type="ValueError", message="complete report exceeds fixed 64MiB write bound")))
    expected.append(dict(name="original-default.bin", outcome="original-32MiB-refusal-retained",
        error=dict(type="ValueError", message="complete file exceeds fixed byte bound"),
        complete_written_file=files["original-default.bin"]))
    original_raw = report_bound_bytes((32 << 20) + 1)
    expected.append(dict(name="last-byte.bin", outcome="whole-final-byte-mismatch-refused",
        original_identity=A.identity(original_raw), complete_changed_file=files["last-byte.bin"],
        error=dict(type="ValueError", message="whole file identity mismatch")))
    wanted = dict(schema="heptatorch.i64-expanded-native.report-bound-source.v1",
        status=REPORT_BOUND_STATUS, control_count=6, whole_write_controls=3, refusal_controls=3,
        original_generic_writer_default_bytes=32 << 20,
        report_writer_and_existing_reader_limit_bytes=REPORT_LIMIT_BYTES,
        controls=expected, complete_fixture_files=files,
        actual_CPython=True, actual_Torch=False, actual_HIA=False,
        native_qualification=False, full_PyTorch_qualification=False)
    A.need(A.same(report, wanted), "complete actual report SOURCE controls and original refusals")
    A.need(not (area / "over-limit.bin").exists()
           and A.inventory(area) == expected_names, "oversized report never created")
    physical.stable()
    return dict(report=dict(path=str(area / "report.json"), **A.identity(report_raw)),
                value=report, complete_fixture_custody=A.decode(A.encode(physical.files)),
                all_real_files_whole_read=True, original_generic_writer_unchanged=True)


def run_report_bound_source(A, custody, scope):
    area = scope / "report-bound-source"
    A.no_links(area)
    A.need(not area.exists(), "fresh actual report bound SOURCE directory")
    area.mkdir(mode=0o700)
    controls = []
    for name, size, _ in report_bound_fixtures()[:3]:
        raw = report_bound_bytes(size)
        returned = put_report(A, area / name, raw)
        controls.append(dict(name=name, outcome="whole-write-readback", returned=returned))
    raw = report_bound_bytes(REPORT_LIMIT_BYTES + 1)
    error = report_bound_error(A, lambda: put_report(A, area / "over-limit.bin", raw),
                              "complete report exceeds fixed 64MiB write bound")
    A.need(not (area / "over-limit.bin").exists(), "oversized report refused before creation")
    controls.append(dict(name="over-limit.bin", outcome="refused-before-create",
                         requested_bytes=len(raw), error=error))
    raw = report_bound_bytes((32 << 20) + 1)
    error = report_bound_error(A, lambda: A.put(area / "original-default.bin", raw),
                              "complete file exceeds fixed byte bound")
    retained = A.Custody().read(area / "original-default.bin", limit=REPORT_LIMIT_BYTES)
    A.need(retained == raw, "entire original failed write remains available")
    controls.append(dict(name="original-default.bin", outcome="original-32MiB-refusal-retained",
        error=error, complete_written_file=dict(path=str(area / "original-default.bin"),
                                                **A.identity(retained))))
    original_identity = A.identity(raw)
    put_report(A, area / "last-byte.bin", raw)
    fd = os.open(area / "last-byte.bin", os.O_WRONLY | os.O_NOFOLLOW)
    try:
        A.need(os.lseek(fd, len(raw) - 1, os.SEEK_SET) == len(raw) - 1,
               "exact last byte offset")
        A.need(os.write(fd, b"s") == 1, "one last byte changed")
        os.fsync(fd)
    finally:
        os.close(fd)
    error = report_bound_error(A,
        lambda: A.Custody().read(area / "last-byte.bin", original_identity, REPORT_LIMIT_BYTES),
        "whole file identity mismatch")
    changed = A.Custody().read(area / "last-byte.bin", limit=REPORT_LIMIT_BYTES)
    A.need(changed == raw[:-1] + b"s", "only final fixture byte changed")
    controls.append(dict(name="last-byte.bin", outcome="whole-final-byte-mismatch-refused",
        original_identity=original_identity,
        complete_changed_file=dict(path=str(area / "last-byte.bin"), **A.identity(changed)),
        error=error))
    files = {}
    for name, size, changed in report_bound_fixtures():
        expected = report_bound_bytes(size, changed)
        actual = A.Custody().read(area / name, limit=REPORT_LIMIT_BYTES)
        A.need(actual == expected, "complete generated report boundary file")
        files[name] = dict(path=str(area / name), **A.identity(actual))
    value = dict(schema="heptatorch.i64-expanded-native.report-bound-source.v1",
        status=REPORT_BOUND_STATUS, control_count=6, whole_write_controls=3, refusal_controls=3,
        original_generic_writer_default_bytes=32 << 20,
        report_writer_and_existing_reader_limit_bytes=REPORT_LIMIT_BYTES,
        controls=controls, complete_fixture_files=files,
        actual_CPython=True, actual_Torch=False, actual_HIA=False,
        native_qualification=False, full_PyTorch_qualification=False)
    put_report(A, area / "report.json", A.encode(value))
    return read_report_bound_source(A, custody, scope)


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



def load_contract(repository, input_path, input_sha256, scope, program_role):
    root, ip, scope = Path(repository).absolute(), Path(input_path).absolute(), Path(scope).absolute()
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode, "actual complete expanded interpreter")
    require(Path.cwd() == root and ip == root / PREFIX / "workflow-input.json", "fixed expanded input and cwd")
    raw = ip.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == input_sha256, "whole expanded workflow input SHA")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.i64-expanded-native.workflow-input.v1"
            and W["family_order"] == list(FAMILIES) and set(W["families"]) == set(FAMILIES),
            "fixed four independent family contracts")
    pin = W["repair_programs"]["apply"]
    source = (root / pin["path"]).read_bytes()
    require(identity(source) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "whole original five-function composition utility")
    A = module(source, root / pin["path"], "_expanded_original_composition")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(ip)), W), "strict complete workflow input")
    for path in (root, scope):
        A.no_links(path)
        require(path.resolve(strict=True) == path and path.is_dir(), "canonical current roots")
    files, compiled = {}, []
    for row in W["files"]:
        require(set(row) == {"path", "blob_sha", "bytes", "sha256"}
                and type(row["bytes"]) is int and row["bytes"] >= 0
                and row["path"] not in files, "one typed complete source pin per path")
        files[row["path"]] = custody.read(A.relative(root, row["path"]), row, max(32 << 20, row["bytes"]))
        if row["path"].endswith(".py"):
            compile(files[row["path"]], str(root / row["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(row)
    require(len(files) == W["file_count"] and len(compiled) == W["python_count"]
            and sum(len(value) for value in files.values()) == W["full_file_bytes"],
            "all declared complete source bytes and whole Python bodies")
    require(program_role in ("read_outputs", "native_bridge")
            and W["programs"]["read_outputs"]["path"] == str(Path(__file__).absolute().relative_to(root)),
            "fixed complete reader instance")
    I = A.decode(files[W["repair_input"]["path"]])
    require(A.same(I["programs"], W["repair_programs"])
            and A.same(I["fixed_dependencies"], W["repair_fixed_dependencies"]),
            "original composed SOURCE input/program relation")
    context = A.decode(custody.read(scope / "current-job.json", limit=1 << 20))
    require(set(context) == set(W["public_context_fields"])
            and all(type(value) is str and value and "\0" not in value for value in context.values()),
            "whole saved ten public fields")
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "saved actual repository and branch")
    modes = [row for row in W["execution_modes"].values() if row["job"] == context["GITHUB_JOB"]]
    require(len(modes) == 1, "one actual declared workflow mode")
    mode = modes[0]
    require(root == Path(context["GITHUB_WORKSPACE"]) / mode["current_checkout"]
            and scope == Path(context["RUNNER_TEMP"]) /
                (mode["scope_basename"] + "-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
            "same-job exact current source and external evidence roots")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "same original detached source commit")
    sp = W["programs"]["outer"]
    S = module(files[sp["path"]], root / sp["path"], "_expanded_original_outer")
    custody.stable()
    return A, custody, S, root, scope, W, I, context


def load_fixed(A, custody, root, pin, tag):
    path = A.relative(root, pin["path"])
    return module(custody.read(path, pin, max(1 << 20, pin["bytes"])), path, tag)


def check_facts(A, custody, facts):
    require(type(facts) is dict, "complete original physical ledger")
    for path, fact in facts.items():
        require(path == fact["path"], "complete original fact path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[path], fact), "all original bytes and nine physical fields")


def read_client(A, custody, root, scope, W):
    config = W["client_source"]
    pin = config["input"]
    I = A.decode(custody.read(root / pin["path"], pin, 1 << 20))
    require(A.same(I["program"], config["program"]), "complete final metadata producer binding")
    M = load_fixed(A, custody, root, config["program"], "_expanded_current_metadata_source")
    original14 = {name: custody.read(A.relative(root, row["path"]), row, 1 << 20)
                  for name, row in I["source_files"].items()}
    after14, source, base = M.derive_metadata_client(A, custody, root, I, original14)
    directory = scope / "expanded-client"
    complete = read_json(A, custody, directory / "report.json", 32 << 20)
    report = complete["value"]
    require(report["schema"] == "heptatorch.i64-expanded-public-client.actual-source.v1"
            and report["status"] == "PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY"
            and report["actual_CPython"] is True and report["actual_HIA"] is False
            and report["actual_Torch"] is False and report["native_numeric_qualification"] is False
            and report["full_PyTorch_qualification"] is False and report["current_source_only"] is True
            and "error" not in report, "whole current final fourteen-file SOURCE success")
    base_path = directory / "expanded-base-source.json"
    base_raw = custody.read(base_path, limit=32 << 20)
    require(base_raw == M.compact(base), "whole inherited expanded SOURCE body reproduced")
    source["inherited_expanded_source"]["complete_report"] = dict(path=str(base_path), **A.identity(base_raw))
    require(A.same(report["complete_controls"], source)
            and A.same(report["source_producer"], config["program"])
            and A.same(report["source_input"], pin), "entire actual producer, input and SOURCE result")
    require(source["merged_control_total"] == 1623 and source["metadata_source_controls"] == 214
            and source["final_source_observation_total"] == 1837
            and source["all1623_interface_observations_reexecuted_after_metadata_repair"] is True,
            "all original five families and final metadata controls rerun")
    meta = source["metadata_repair"]
    require(meta["original_and_candidate_controls_each"] == 214
            and meta["exact_changed_observations"] == 52 and len(meta["changed_observations"]) == 52
            and meta["all5_mutations_rejected"] is True and len(meta["rejected_mutations"]) == 5,
            "all complete empty-metadata boundaries and mutations retained")
    pins = report["complete_client14"]
    require(set(pins) == set(after14) and len(pins) == 14
            and A.inventory(directory / "client14") == sorted(after14), "exact final14 output roster")
    for name, wanted in after14.items():
        path = A.relative(directory / "client14", name)
        require(pins[name]["path"] == str(path) and custody.read(path, pins[name], 1 << 20) == wanted,
                "whole current final14 emitted bytes and physical identities")
    require(A.inventory(directory) == sorted(["report.json", "expanded-base-source.json"]
            + ["client14/" + name for name in after14]), "complete sixteen-file client SOURCE tree")
    check_facts(A, custody, report["complete_input_custody"])
    custody.stable()
    return dict(schema="heptatorch.i64-expanded-native.complete-client-readback.v1",
                status="PASS_COMPLETE_CURRENT_EXPANDED_CLIENT1837_SOURCE_ONLY",
                original_report=complete, client_admission=dict(path=complete["fact"]["path"],
                    pin={key: complete["fact"][key] for key in ("blob_sha", "bytes", "sha256")}),
                client14=str(directory / "client14"), complete_controls=source,
                complete_client14=pins, actual_HIA=False, actual_Torch=False,
                native_qualification=False)


def reference_source_expected(A, custody, root, W, family):
    config = W["families"][family]["reference"]
    F = load_fixed(A, custody, root, config["program"], "_expanded_reference_source_" + family)
    localA, local, FI, localroot, R, modules, bodies, selection = F.bootstrap(
        root, root / config["input"]["path"], config["input"]["sha256"])
    require(localroot == root, "original independent reference SOURCE root")
    plan = F.case_plan(localA, R, modules, selection)
    expected = dict(config["source_expectation"], actual_plan=plan,
                    fixed_dependencies=FI["dependencies"], actual_CPython_source_execution=True,
                    actual_Torch=False, actual_HIA=False, qualification=False)
    if family == "comparison":
        expected["complete_controls"] = F.source_controls(localA, modules)
    local.stable()
    check_facts(A, custody, local.files)
    return expected


def native_format_controls(A, custody, root, W):
    result = {}
    for family in FAMILIES:
        spec = W["families"][family]["native"]
        worker = load_fixed(A, custody, root, spec["worker"], "_expanded_format_" + family)
        if family in ("arithmetic", "unary", "scalar"):
            value = worker.source_controls(A, worker, root)
        else:
            value = worker.source_controls(A, worker)
        require(A.same({key: value[key] for key in spec["source_expectation"]},
                       spec["source_expectation"]), "entire declared native format SOURCE population")
        rows = value["controls"]
        require(type(rows) is list and len(rows) == value["total"]
                and len({row["control"] for row in rows}) == len(rows)
                and all(type(row["expected_rejection"]) is bool for row in rows)
                and sum(row["expected_rejection"] for row in rows) == value["negative"]
                and len(rows) - value["negative"] == value["positive"]
                and all(row["kind"] == ("negative" if row["expected_rejection"] else "positive")
                        for row in rows), "every original encoder/parser positive and refusal")
        require(A.same(A.decode(A.encode(value)), value), "complete stable SOURCE result")
        result[family] = dict(program=spec["worker"], report=value)
    custody.stable()
    return result


def read_import_source(A, custody, S, root, scope, W):
    config = W["canonical_import_source"]
    require(config["total"] == 18 and config["positive"] == 2
            and config["original_refusals"] == 2 and config["negative"] == 14
            and config["original_routes"] == 396 and config["original_mutations"] == 7,
            "complete fixed actual canonical-import SOURCE population")
    exe = str(Path(sys.executable).resolve(strict=True))
    argv = [exe, "-I", "-S", "-B", str(root / config["program"]["path"]),
            "--repository", str(root), "--input", str(root / config["input"]["path"]),
            "--input-sha256", config["input"]["sha256"],
            "--output", str(scope / "canonical-import-source")]
    area = scope / "canonical-import-process"
    receipt = A.decode(custody.read(area / "runner.json", limit=4 << 20))
    terminal = stopped(A, custody, S, area, argv, 600, receipt, {0})
    directory = scope / "canonical-import-source"
    saved = read_json(A, custody, directory / "report.json", 32 << 20)
    value = saved["value"]
    require(A.inventory(directory) == ["report.json"]
            and value["schema"] == "heptatorch.client14-canonical-import.actual-source.v1"
            and value["status"] == "PASS_COMPLETE_CLIENT14_CANONICAL_IMPORT_SOURCE_ONLY"
            and A.same([value["total"], value["positive"], value["original_refusals"], value["negative"]],
                       [18, 2, 2, 14])
            and value["actual_CPython"] is True and value["actual_HIA"] is False
            and value["actual_Torch"] is False and value["native_numeric_qualification"] is False
            and value["full_PyTorch_qualification"] is False,
            "whole actual import result and exact emitted tree")
    original_pin = dict(path=str(directory / "report.json"),
                        **{key: saved["fact"][key] for key in ("blob_sha", "bytes", "sha256")})
    expected_stdout = dict(status=value["status"], report=original_pin, actual_HIA=False,
                           actual_Torch=False, native_numeric_qualification=False)
    require(A.same(A.decode(custody.read(area / "runner.stdout", limit=32 << 20)), expected_stdout),
            "whole original import SOURCE stdout bound to the complete original report")
    V = load_fixed(A, custody, root, config["program"], "_canonical_import_SOURCE_complete_reader")
    original_A, original_custody, original_root, original_input = V.bootstrap(
        str(root), str(root / config["input"]["path"]), config["input"]["sha256"])
    reread = V.run_controls(original_A, original_custody, original_root, original_input)
    require(A.same(reread, value), "all original eighteen and396+7 complete SOURCE results reproduced")
    check_facts(A, custody, value["complete_input_custody"])
    custody.stable()
    return dict(original_report=saved, complete_original_terminal=terminal,
                full_original_result_reexecuted_equal=True, actual_HIA=False,
                actual_Torch=False, native_qualification=False)


def read_source(A, custody, S, root, scope, W, I):
    report_bounds = read_report_bound_source(A, custody, scope)
    cache_source = load_fixed(A, custody, root, W["programs"]["private_cache_source"],
                              "_expanded_complete_private_cache_source")
    require(A.same(cache_source.PRIVATE, W["reference_fixed_dependencies"]["private_boundary"]),
            "same explicit private cache module in SOURCE and every reference")
    cache = cache_source.read_source(A, custody, root, scope / "private-cache-source")
    require(A.same(A.decode(custody.read(scope / "complete-private-cache-source.json")), cache),
            "entire original actual private-cache SOURCE stopped readback")
    imports = read_import_source(A, custody, S, root, scope, W)
    Q = load_fixed(A, custody, root, W["repair_programs"]["regression"], "_expanded_current_cold_source")
    C, candidate, old_client, expected, source_pin = Q.source_state(A, custody, root, I, scope / "repair")
    require(expected["parent_source"] == str(scope / "recovered/source70")
            and expected["parent_client14"] == str(scope / "recovered/hardsigmoid-client14"),
            "original composition from this job's complete recovered70 and14")
    client = read_client(A, custody, root, scope, W)
    interfaces = {}
    executable = str(Path(sys.executable).resolve(strict=True))
    for family in FAMILIES:
        config = W["families"][family]["reference"]
        area = scope / "reference-source-processes" / family
        argv = [executable, "-I", "-S", "-B", str(root / config["program"]["path"]), "source",
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"]]
        receipt = A.decode(custody.read(area / "runner.json", limit=4 << 20))
        terminal = stopped(A, custody, S, area, argv, 600, receipt, {0})
        require(custody.read(area / "parent-mirror.stdout", limit=64 << 20)
                == custody.read(area / "runner.stdout", limit=64 << 20),
                "complete original SOURCE stdout mirror")
        actual = A.decode(custody.read(area / "runner.stdout", limit=64 << 20))
        wanted = reference_source_expected(A, custody, root, W, family)
        require(A.same(actual, wanted), "entire original independently executed reference SOURCE report")
        interfaces[family] = dict(original_terminal=terminal, complete_original_source=actual)
    formats = native_format_controls(A, custody, root, W)
    custody.stable()
    return dict(schema="heptatorch.i64-expanded-native.complete-source-readback.v1",
                status="PASS_COMPLETE_CURRENT_EXPANDED_SOURCE_ONLY",
                complete_canonical_import_SOURCE=imports, complete_private_cache_SOURCE=cache,
                complete_report_bound_SOURCE=report_bounds,
                complete_five_function_HIA_source=expected, original_source_report=source_pin,
                complete_final_client_source=client, complete_reference_source=interfaces,
                complete_native_format_source=formats, actual_HIA=False, actual_Torch=False,
                native_qualification=False, previous_eight_operation_qualification_transferred=False)


def read_reference(A, custody, root, scope, W, family):
    require(family in FAMILIES, "one of four independent reference producers")
    config = W["families"][family]["reference"]
    F = load_fixed(A, custody, root, config["program"], "_expanded_stopped_reference_" + family)
    output = scope / "references" / family
    value = F.read_complete_reference(root, root / config["input"]["path"],
                                      config["input"]["sha256"], output)
    require(value["status"] == config["reader_status"] and value["actual_Torch_rerun"] is False
            and value["actual_HIA"] is False and value["target_source_qualification"] is False
            and value["full_PyTorch_qualification"] is False, "whole original stopped reference")
    original = value["report"]["value"]
    require(original["complete_preparation"]["reference_root"] == str(scope / "reference-preparation")
            and original["actual_Torch_reference"] is True and len(original["observations"]) == 1,
            "one actual independent child using the single current preparation")
    file = value["complete_family_file"]
    require(file["pin"]["path"] == str(output / config["family_filename"])
            and file["value"]["status"] == config["family_status"]
            and file["value"]["Torch_executed"] is True
            and file["value"]["native_HIA_executed"] is False
            and file["value"]["source_semantics_commit"] == W["source_semantics_commit"]
            and file["value"]["actual_oracle_build_commit"] == W["actual_oracle_build_commit"],
            "complete actual family and separately recorded target/oracle commits")
    check_facts(A, custody, value["complete_input_custody"])
    custody.stable()
    return A.decode(A.encode(value))


def worker_spec(A, custody, root, W, family):
    require(family in FAMILIES, "one fixed expanded native family")
    spec = W["families"][family]["native"]
    require(spec["result_style"] == "readback" and spec["report_relative"] == "REPORT.json"
            and spec["argument_style"] in ("admission-reference-pins", "admission-reference-file"),
            "exact complete original return and argument contract")
    custody.read(root / spec["worker"]["path"], spec["worker"], 1 << 20)
    return spec


def read_family(A, custody, root, scope, W, family, binary_pin, client, reference):
    spec = worker_spec(A, custody, root, W, family)
    worker = load_fixed(A, custody, root, spec["worker"], "_expanded_original_reader_" + family)
    function = getattr(worker, spec["read_function"])
    output = scope / "workers" / family / "output"
    file = reference["complete_family_file"]
    ref = dict(path=file["pin"]["path"],
               pin={key: file["pin"][key] for key in ("blob_sha", "bytes", "sha256")})
    if spec["argument_style"] == "admission-reference-file":
        require(family == "comparison", "original comparison eight-argument read interface")
        value = function(A, custody, root, output, binary_pin, Path(client["client14"]),
                         client["client_admission"], dict(path=Path(ref["path"]), pin=ref["pin"]))
    else:
        value = function(A, custody, root, Path(binary_pin["path"]), binary_pin,
                         Path(client["client14"]), client["client_admission"],
                         Path(ref["path"]), ref["pin"], output)
    require(type(value) is dict and value["status"] == spec["reader_status"]
            and A.same(A.decode(A.encode(value)), value), "entire stable original native stopped readback")
    custody.stable()
    return A.decode(A.encode(value))


def read_bridge(A, custody, root, scope, W, family, binary_pin, client, reference):
    area = scope / "workers" / family
    saved = read_json(A, custody, area / "bridge-report.json", 64 << 20)
    value = saved["value"]
    ref = reference["complete_family_file"]["pin"]
    require(value["schema"] == "heptatorch.i64-expanded-native.native-bridge.v1"
            and value["status"] == "PASS_COMPLETE_EXPANDED_I64_NATIVE_FAMILY"
            and value["family"] == family and value["primary_failure"] is None
            and value["retention_failures"] == [] and A.same(value["binary"], binary_pin)
            and A.same(value["client_admission"], client["client_admission"])
            and A.same(value["reference"], ref), "entire current native bridge identity and success")
    spec = worker_spec(A, custody, root, W, family)
    original = read_json(A, custody, area / "output" / spec["report_relative"], 64 << 20)
    returned_file = read_json(A, custody, area / "native-return.json", 64 << 20)
    returned = returned_file["value"]
    require(A.same(value["complete_original_return"], returned_file["fact"])
            and A.same(value["complete_native_readback"], returned_file["fact"])
            and returned["status"] == spec["reader_status"]
            and A.same(returned["original_report"], original["fact"])
            and A.same(returned["report"], original["value"])
            and original["value"]["status"] == spec["worker_status"],
            "whole original readback file, exact two references and saved worker report")
    fresh = A.Custody()
    reread = read_family(A, fresh, root, scope, W, family, binary_pin, client, reference)
    reread_identity = A.identity(A.encode(reread))
    require(A.same(reread, returned)
            and A.same(reread_identity, {key: returned_file["fact"][key]
                                        for key in ("blob_sha", "bytes", "sha256")}),
            "independent full stopped native readback equals whole frozen return bytes")
    tree = complete_tree(A, custody, area, omit=("bridge-report.json",))
    require(A.same(tree, value["complete_output_tree_before_terminal"]),
            "complete family evidence tree plus its sole terminal report")
    custody.stable()
    return dict(schema="heptatorch.i64-expanded-native.complete-native-family-readback.v1",
                status="PASS_COMPLETE_STOPPED_EXPANDED_I64_NATIVE_FAMILY",
                family=family, original_bridge=saved["fact"],
                complete_original_report=original["fact"],
                complete_original_return=returned_file["fact"],
                complete_native_readback=dict(file=returned_file["fact"], identity=reread_identity,
                    whole_original_value_retained_in_file=True, full_stopped_readback_equal=True),
                complete_output_tree=tree, all_referenced_original_files_whole_read=True,
                actual_native_rerun=False, previous_eight_operation_qualification_transferred=False)
