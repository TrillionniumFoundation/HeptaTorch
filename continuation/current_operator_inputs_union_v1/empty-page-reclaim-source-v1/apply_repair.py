#!/usr/bin/env python3
"""Compose the frozen experimental entry with the exact reachable4230 source71 parent."""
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

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
UNIT = SOURCE_ROOT + "units/scan3920v1_28.hepta"
BUILDER = "tools/current_runtime/build.py"
FUNCTION = "ua2019_entry"
UNIT_NAME = "scan3920v1_28"
CHANGED_FILES = (MANIFEST, RUNTIME, UNIT)
SOURCE_SCHEMA = "heptatorch.operator-inputs-empty-page-reclaim.production-source.v1"
SOURCE_STATUS = "PASS_COMPLETE_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_ONLY"
REPORT_LIMIT = 64 << 20
AUTHORITY = dict(actual_HIA_compilation=False, actual_HIA_execution=False,
                 actual_Torch_execution=False, physical_relocation_verification=False,
                 native_numeric_qualification=False, public_frontend_qualification=False,
                 compatibility_qualification=False, full_PyTorch_qualification=False)
FIXED_ROLES = tuple(["after_function","after_manifest","after_unit","before_function","before_manifest","before_unit","builder","composition_derivation","function_packet","handoff","legacy_input","legacy_program","original_contract","original_source_proof","outer","parent_cold_workflow_input","parent_input","parent_program","parent_source_reader","parent_source_workflow_input","parent_stage","phase_reader"])
BEFORE_RUNTIME = {"blob_sha":"acb9c81374c381fb501c94d8c0e1ac1af58df435","bytes":14662417,"sha256":"2226cacbbff86cfc613a3e06c3404a5487ce460e903227870319e97486dea8de"}
AFTER_RUNTIME = {"blob_sha":"775ed658a4e089c07c87319302018fee264f2f42","bytes":14696970,"sha256":"7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c"}
BEFORE_COUNTS = dict(functions=4230, blocks=43415, instructions=199420)
AFTER_COUNTS = dict(functions=4230, blocks=43453, instructions=199759)
EXPECTED_BEHAVIOR_CHANGES = [
    "Object statistics nextnode-minus-one becomes zero after eligible reclamation.",
    "The first implicit zero-boundary reset adds one to the reset counter compared with an old execution that has not reset.",
    "Certain dead positive reset requests change from error6 to error7; existing nonzero-boundary states are not reclaimed.",
    "Fresh-node raw IDs differ after reclamation; public handle generations and creation counter120 are preserved.",
]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and ".." not in p.parts, "normalized relative path")
    return root.joinpath(*p.parts)


def no_links(path):
    need(path.is_absolute() and ".." not in path.parts, "normalized absolute path required")
    for parent in (path, *path.parents):
        need(not parent.is_symlink(), "symlinked path")


def fields(st):
    return {name: str(getattr(st, name)) for name in STAT_FIELDS}


class Custody:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None, limit=32 << 20):
        path = Path(path)
        no_links(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file required")
        need(0 <= before.st_size <= limit, "complete file exceeds fixed byte bound")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            need(fields(os.fstat(stream.fileno())) == fields(before), "file changed before open")
            raw = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
        need(len(raw) == before.st_size and fields(before) == fields(after)
             == fields(path.lstat()), "file changed during whole read")
        actual = identity(raw)
        if expected is not None:
            need(type(expected) is dict and type(expected.get("bytes")) is int, "typed expected identity")
            for key in ("bytes", "sha256"):
                need(type(expected[key]) is type(actual[key]) and expected[key] == actual[key],
                     "whole file identity mismatch")
            if "blob_sha" in expected:
                need(type(expected["blob_sha"]) is str and expected["blob_sha"] == actual["blob_sha"],
                     "whole Git identity mismatch")
        fact = dict(path=str(path), identity=actual, stat=fields(after))
        need(str(path) not in self.files or same(self.files[str(path)], fact), "input custody changed")
        self.files[str(path)] = fact
        return raw

    def stable(self):
        before = dict(self.files)
        for path, fact in before.items():
            self.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(same(before, self.files), "complete input custody changed")


def inventory(root):
    root = Path(root)
    no_links(root)
    need(root.is_dir(), "source directory required")
    files = []
    def walk(directory):
        entries = sorted(directory.iterdir(), key=lambda p: p.name)
        for path in entries:
            st = path.lstat()
            if stat.S_ISDIR(st.st_mode):
                walk(path)
            else:
                need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "unexpected source tree node")
                files.append(path.relative_to(root).as_posix())
    walk(root)
    return sorted(files)


def whole_tree(custody, root, expected):
    need(type(expected) is dict and inventory(root) == sorted(expected), "exact source file roster")
    raw = {name: custody.read(relative(root, name), pin) for name, pin in expected.items()}
    need(inventory(root) == sorted(expected), "source roster changed during read")
    return raw


def put(path, raw, mode=0o600):
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw)) == raw, "whole output write/readback")
    return dict(path=str(path), **identity(raw))


def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module



def fixed(repository, I, custody, role):
    pin = I["fixed"][role]
    return custody.read(relative(repository, pin["path"]), pin, 1 << 20)


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)


def unit_records(builder, units):
    return {entry["name"]: dict(
        identity=identity(raw), functions=parsed["functions"], blocks=parsed["blocks"],
        instructions=parsed["instructions"], signatures=len(parsed["signatures"]),
        imports=len(parsed["imports"]), exports=parsed["exports"],
        external_call_sites=external_calls(builder, [(entry, raw, parsed)]))
        for entry, raw, parsed in units}


def put_report(path, value):
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete SOURCE report exceeds its fixed64MiB contract")
    path = Path(path)
    no_links(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw), REPORT_LIMIT) == raw, "complete report write/readback")
    return dict(path=str(path), **identity(raw))




def bind_input(repository, input_path, input_sha256, custody, caller_file):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated == sys.flags.no_site
         == sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0,
         "actual isolated CPython3.12 -I -S -B")
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(repository)
    need(repository.resolve(strict=True) == repository and repository.is_dir()
         and Path.cwd() == repository
         and input_path == relative(repository, PREFIX + "input.json"),
         "fixed canonical checkout and complete input path")
    raw = custody.read(input_path, limit=2 << 20)
    need(type(input_sha256) is str and identity(raw)["sha256"] == input_sha256,
         "complete fixed input SHA")
    I = decode(raw)
    need(I["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.production-input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["changed_source_files"], list(CHANGED_FILES))
         and I["changed_function"] == FUNCTION and I["changed_owner_unit"] == UNIT_NAME
         and same(I["before_runtime"], BEFORE_RUNTIME)
         and same(I["after_runtime"], AFTER_RUNTIME)
         and same(I["before_counts"], BEFORE_COUNTS)
         and same(I["after_counts"], AFTER_COUNTS)
         and type(I["source_report_limit_bytes"]) is int
         and I["source_report_limit_bytes"] == REPORT_LIMIT,
         "exact single-function experimental4230/53 SOURCE contract")
    own = I["programs"]["apply"]
    need(own["path"] == PREFIX + "apply_repair.py"
         and relative(repository, own["path"]) == Path(caller_file).absolute()
         and tuple(sorted(I["fixed"])) == FIXED_ROLES,
         "fixed production program and exact direct dependency roles")
    paths, compiled = {}, []
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int and 0 < pin["bytes"] <= (1 << 20)
             and pin["path"] not in paths, "unique typed whole fixed input")
        body = custody.read(relative(repository, pin["path"]), pin, 1 << 20)
        paths[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(body, str(relative(repository, pin["path"])), "exec",
                    dont_inherit=True, optimize=0)
            compiled.append(pin["path"])
    need(list(paths) == sorted(paths) and own["path"] in paths
         and same(paths[own["path"]], own)
         and len(paths) == I["file_count"] and len(compiled) == I["python_count"]
         and sum(pin["bytes"] for pin in paths.values()) == I["full_file_bytes"],
         "all complete fixed inputs and Python bodies, including this exact program")
    W = decode(fixed(repository, I, custody, "parent_source_workflow_input"))
    L = decode(fixed(repository, I, custody, "legacy_input"))
    expected = {}
    for pin in (W["files"] + L["fixed_dependencies"] +
                [L["programs"]["apply"], I["fixed"]["legacy_input"]] +
                list(I["fixed"].values()) + [own]):
        need(pin["path"] not in expected or same(expected[pin["path"]], pin),
             "no conflicting original dependency identity")
        expected[pin["path"]] = pin
    need(same(I["files"], [expected[name] for name in sorted(expected)])
         and W["file_count"] == 322 and W["python_count"] == 167
         and W["full_file_bytes"] == 19116867
         and same(W["core_program"], I["fixed"]["parent_program"])
         and same(W["core_input"], I["fixed"]["parent_input"])
         and same(W["programs"]["runner"], I["fixed"]["parent_source_reader"])
         and same(W["programs"]["stage"], I["fixed"]["parent_stage"])
         and same(W["programs"]["outer"], I["fixed"]["outer"])
         and same(W["programs"]["phase_reader"], I["fixed"]["phase_reader"]),
         "every original322 SOURCE dependency and exact parent-reader call contract retained")
    return repository, I, dict(path=str(input_path), **identity(raw))


def source_contract(repository, I, custody):
    old_raw = fixed(repository, I, custody, "legacy_program")
    old = load_module(old_raw, relative(repository, I["fixed"]["legacy_program"]["path"]),
                      "frozen_original_source70_empty_page_producer")
    L = decode(fixed(repository, I, custody, "legacy_input"))
    need(same(L["programs"]["apply"], I["fixed"]["legacy_program"]),
         "original70 producer remains frozen and is not retargeted")
    C, J, H, proof, original70 = old.source_contract(repository, L, custody)
    K = decode(fixed(repository, I, custody, "parent_input"))
    D = decode(fixed(repository, I, custody, "composition_derivation"))
    packet = decode(fixed(repository, I, custody, "function_packet"))
    need(same(K["programs"]["apply"], I["fixed"]["parent_program"])
         and same(K["composition_predecessor"], I["fixed"]["composition_derivation"])
         and same(D["inputs_function_packet"], I["fixed"]["function_packet"])
         and same(K["manifest"], I["fixed"]["before_manifest"])
         and same(K["final_runtime"], D["final_runtime"])
         and same(K["final_runtime"], BEFORE_RUNTIME)
         and same(K["runtime_counts"], BEFORE_COUNTS)
         and K["external_source_call_sites"] == D["external_source_calls"] == 22398,
         "exact reachable4230 parent, whole function packet and53-unit source contract")
    need(same(H["explicit_behavior_changes"], EXPECTED_BEHAVIOR_CHANGES)
         and same(L["fixed"]["before_function"], I["fixed"]["before_function"])
         and same(L["fixed"]["after_function"], I["fixed"]["after_function"])
         and same(L["fixed"]["before_unit"], I["fixed"]["before_unit"])
         and same(L["fixed"]["after_unit"], I["fixed"]["after_unit"]),
         "same original full entry and experimental replacement; no new behavior or test population")
    parent = copy.deepcopy(original70)
    parent[BUILDER] = {key: D["replacement_support"]["builder"][key]
                       for key in ("blob_sha", "bytes", "sha256")}
    need(same(D["replacement_support"]["builder"], I["fixed"]["builder"]),
         "existing metadata Owner builder remains exact")
    parent[RUNTIME] = copy.deepcopy(K["final_runtime"])
    parent[MANIFEST] = {key: K["manifest"][key] for key in ("blob_sha", "bytes", "sha256")}
    for name, pin in D["final_units"].items():
        parent[SOURCE_ROOT + "units/" + name + ".hepta"] = {
            key: pin[key] for key in ("blob_sha", "bytes", "sha256")}
    manifest = decode(fixed(repository, I, custody, "before_manifest"))
    need(len(parent) == 71 and same(parent, I["parent_source71"])
         and len(manifest["units"]) == 53
         and all(parent[SOURCE_ROOT + row["path"]]["sha256"] == row["sha256"]
                 for row in manifest["units"])
         and parent[UNIT]["bytes"] == I["fixed"]["before_unit"]["bytes"]
         and parent[UNIT]["sha256"] == I["fixed"]["before_unit"]["sha256"],
         "all71 identities and53 manifest records derived from complete fixed parent overlays")
    ownership = packet["complete_function_ownership"]
    need(len(ownership) == 4230 and len(proof["ownership"]) == 4211
         and all(ownership.get(name) == owner for name, owner in proof["ownership"].items())
         and ownership[FUNCTION] == UNIT_NAME
         and len(packet["new_functions"]) == 19 and len(packet["changed_functions"]) == 2
         and len(D["operator_three_complete_routes"]) == 3,
         "complete original4211 plus19 function ownership and all bounded operator changes")
    remaining = copy.deepcopy(K["future_original46_objects"])
    need(len(remaining) == 46 and UNIT_NAME + ".o" in remaining,
         "exact pre-existing46 original-object expectations")
    del remaining[UNIT_NAME + ".o"]
    need(len(remaining) == 45 and same(remaining, I["future_unchanged_original_objects"])
         and all(same(pin, C["products"][name]) for name, pin in remaining.items()),
         "all45 original-object expectations survive only as future physical-build gates")
    need(len(K["final_client14"]) == 14
         and same(K["final_client14"], I["parent_client14"])
         and same(I["parent_client14"], I["candidate_client14"])
         and same(K["known_unresolved_semantics"], I["parent_known_unresolved_semantics"]),
         "exact final9bf fourteen-module client and original unresolved qualifications retained")
    return C, K, D, H, packet, parent


def parent_public_context(repository, parent_scope, I, W, custody):
    fields_expected = W["public_context_fields"]
    need(fields_expected == ["GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF",
         "GITHUB_WORKFLOW", "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID",
         "GITHUB_RUN_ATTEMPT", "GITHUB_WORKSPACE", "RUNNER_TEMP"],
         "all and only the original ten public fields")
    observed = {}
    for name in fields_expected:
        value = os.environ.get(name)
        need(type(value) is str and value and "\0" not in value,
             "complete actual current public job context")
        observed[name] = value
    path = parent_scope / "current-job.json"
    raw = custody.read(path, limit=4 << 20)
    parent = decode(raw)
    need(same(parent, observed) and set(parent) == set(fields_expected)
         and parent["GITHUB_ACTIONS"] == "true"
         and parent["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and parent["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "original producer record and independently observed current context agree in the same real job")
    CW = decode(fixed(repository, I, custody, "parent_cold_workflow_input"))
    contracts = [{key: source["execution"][key] for key in
                  ("architecture", "job", "current_checkout", "retained_checkout", "scope_basename")}
                 for source in (W, CW)]
    need(same(contracts, I["parent_context_contracts"]),
         "exact two existing parent-layout contracts; no implicit job aliases")
    matching = [item for item in contracts if item["job"] == parent["GITHUB_JOB"]]
    need(len(matching) == 1, "one explicitly fixed original parent job")
    selected = matching[0]
    workspace, temporary = Path(parent["GITHUB_WORKSPACE"]), Path(parent["RUNNER_TEMP"])
    retained = workspace / selected["retained_checkout"]
    for item in (repository, parent_scope, workspace, temporary, retained):
        no_links(item)
        need(item.is_absolute() and item.resolve(strict=True) == item and item.is_dir(),
             "canonical actual current, retained and evidence roots")
    need(repository == workspace / selected["current_checkout"]
         and parent_scope.parent == temporary
         and parent_scope.name == selected["scope_basename"] + "-"
             + parent["GITHUB_RUN_ID"] + "-" + parent["GITHUB_RUN_ATTEMPT"]
         and not parent_scope.is_relative_to(workspace)
         and os.uname().sysname == "Linux" and os.uname().machine == selected["architecture"],
         "existing exact parent checkout, scope basename and real architecture")
    need(custody.read(repository / ".git/HEAD") == (parent["GITHUB_SHA"] + "\n").encode()
         and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
         "current and retained original detached checkout identities")
    return dict(parent_context_record=dict(path=str(path), **identity(raw)),
                original_parent_context=parent,
                independently_observed_current_public_context=observed,
                exact_existing_layout=selected,
                process_identity_inferred_from_public_context=False), retained


def read_parent_source(repository, I, parent_scope):
    parent_scope = Path(parent_scope).absolute()
    # This custody belongs only to the fixed parent readback. No caller-global facts
    # or new output paths can change the original506 source-output domain.
    parent_custody = Custody()
    A = load_module(fixed(repository, I, parent_custody, "parent_program"),
                    relative(repository, I["fixed"]["parent_program"]["path"]),
                    "fixed_reachable4230_parent")
    W = decode(fixed(repository, I, parent_custody, "parent_source_workflow_input"))
    root, K, _ = A.bind_input(repository, relative(repository, I["fixed"]["parent_input"]["path"]),
                             I["fixed"]["parent_input"]["sha256"], parent_custody)
    need(root == repository and same(K["programs"]["apply"], I["fixed"]["parent_program"])
         and same(W["core_input"], I["fixed"]["parent_input"]),
         "original parent bind_input executes on its exact unchanged contract")
    U = load_module(fixed(repository, I, parent_custody, "parent_source_reader"),
                    relative(repository, I["fixed"]["parent_source_reader"]["path"]),
                    "fixed_complete506_source_reader")
    R = load_module(fixed(repository, I, parent_custody, "phase_reader"),
                    relative(repository, I["fixed"]["phase_reader"]["path"]),
                    "fixed_complete_outer_receipt_reader")
    S = load_module(fixed(repository, I, parent_custody, "outer"),
                    relative(repository, I["fixed"]["outer"]["path"]),
                    "fixed_original_outer_supervisor_read_only")
    context, retained = parent_public_context(repository, parent_scope, I, W, parent_custody)
    executable = Path(sys.executable).resolve(strict=True)
    parent_custody.read(executable, limit=32 << 20)
    recovery_argv = [str(executable), "-I", "-S", "-B",
        str(relative(repository, W["recovery_programs"]["recover"]["path"])),
        "--repository", str(repository), "--input", str(relative(repository, W["recovery_input"]["path"])),
        "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
        "--output", str(parent_scope / "recovered")]
    run_argv = [str(executable), "-I", "-S", "-B",
        str(relative(repository, W["programs"]["stage"]["path"])), "run",
        "--repository", str(repository), "--input", str(relative(repository, W["core_input"]["path"])),
        "--input-sha256", W["core_input"]["sha256"], "--source", str(parent_scope / "recovered/source70"),
        "--client", str(parent_scope / "recovered/hardsigmoid-client14"),
        "--output", str(parent_scope / "repair")]
    read_argv = list(run_argv)
    read_argv[5] = "read"
    phases = {}
    for name, argv in (("recovery", recovery_argv), ("apply", run_argv), ("read", read_argv)):
        directory = parent_scope / (name + "-process")
        value = decode(parent_custody.read(directory / "runner.json", limit=4 << 20))
        phases[name] = R.stopped(A, parent_custody, S, directory, argv, 2040, value, {0})
    stages = {
        "run": U.read_stage(A, parent_custody, repository, parent_scope, W, "run", phases["apply"]),
        "read": U.read_stage(A, parent_custody, repository, parent_scope, W, "read", phases["read"])}
    recovery = U.recovered_source(A, parent_custody, R, parent_scope)
    complete = U.read_source(A, parent_custody, R, repository, parent_scope, W, K)
    need(complete["status"] == "PASS_COMPLETE_OPERATOR_INPUTS_UNION_STOPPED_SOURCE_READBACK_ONLY"
         and len(complete["exact506_output_files"]) == 506
         and set(complete["complete_final_source71"]) == set(I["parent_source71"])
         and all(same({key: complete["complete_final_source71"][name][key] for key in pin}, pin)
                 for name, pin in I["parent_source71"].items())
         and same(complete["complete_final_client14"], I["parent_client14"])
         and complete["external_source_call_sites"] == 22398,
         "complete original506 SOURCE readback and exact actual parent71/final14")
    parent_custody.stable()
    # All original reports remain complete in the untouched parent output tree.
    # Record their whole identities and full physical facts without duplicating
    # large nested original reports inside this new, separately scoped report.
    return dict(
        schema="heptatorch.operator-inputs-empty-page-reclaim.parent-admission.v1",
        status="PASS_COMPLETE_ORIGINAL506_PARENT_SOURCE_ADMISSION",
        parent_scope=str(parent_scope), actual_parent_context=context,
        parent_program=copy.deepcopy(I["fixed"]["parent_program"]),
        parent_input=copy.deepcopy(I["fixed"]["parent_input"]),
        original_reader=copy.deepcopy(I["fixed"]["parent_source_reader"]),
        original_report=copy.deepcopy(complete["original_report"]["fact"]),
        complete_original_report_identity=identity(encode(complete["original_report"]["value"])),
        complete_original_evidence_report_pins=copy.deepcopy(complete["complete_evidence_report_pins"]),
        complete_reader_return_identity=identity(A.encode(complete)),
        exact506_output_files=copy.deepcopy(complete["exact506_output_files"]),
        complete_parent71=copy.deepcopy(complete["complete_final_source71"]),
        complete_final_client14=copy.deepcopy(complete["complete_final_client14"]),
        complete_build_client14=copy.deepcopy(complete["complete_build_client14"]),
        complete_stopped_parent_phases=phases, complete_original_source_stages=stages,
        complete_recovery_report=copy.deepcopy(recovery["fact"]),
        complete_recovery_reader_identity=identity(A.encode(recovery)),
        complete_parent_read_custody=copy.deepcopy(parent_custody.files),
        original506_reader_and_stage_functions_unmodified=True,
        original_source_controls_reexecuted_by_this_reader=False,
        original_source_controls_preserved_and_whole_verified=True,
        original_stages_each600_and_run_read_outer2040_retained=True,
        original_parent_output_directory_unchanged=True,
        old_cold_source_state_not_called=True,
        environment_modified=False, compatibility_qualification=False,
        native_numeric_qualification=False)



def check_source(builder, source_root, source, custody):
    root = relative(source_root, SOURCE_ROOT.rstrip("/"))
    manifest = decode(source[MANIFEST])

    def bind(path, expected=None):
        path = Path(path)
        name = path.relative_to(source_root).as_posix()
        need(name in source, "builder requested a file outside the complete source71")
        raw = custody.read(path, identity(source[name]))
        if expected is not None:
            need(type(expected) is str and identity(raw)["sha256"] == expected,
                 "builder expected SHA equals whole physical input")
        return raw

    runtime, units, summary = builder.check_sources(manifest, root, bind)
    need(runtime == source[RUNTIME] and len(units) == summary["units_planned"] == 53
         and summary["functions"] == summary["complete_core_bodies_matched"] == 4230,
         "all53 physical units and4230 complete aggregate bodies checked by the unchanged builder")
    return runtime, units, summary


def compare_complete_sources(builder, packet, C, before, after, before_units, after_units,
                             before_summary, after_summary, expected_objects):
    old, new = builder.parse_source(before[RUNTIME]), builder.parse_source(after[RUNTIME])
    need(old["definitions"].keys() == new["definitions"].keys()
         and len(old["definitions"]) == 4230
         and same(old["signatures"], new["signatures"])
         and old["imports"] == new["imports"] == {}
         and old["exports"] == new["exports"] == [],
         "complete4230 function set, signatures/effects, and aggregate envelope retained")
    changed = [name for name in old["definitions"] if old["definitions"][name] != new["definitions"][name]]
    need(changed == [FUNCTION], "exactly one changed complete aggregate function")
    need(same({key: old[key] for key in BEFORE_COUNTS}, BEFORE_COUNTS)
         and same({key: new[key] for key in AFTER_COUNTS}, AFTER_COUNTS),
         "complete runtime function/block/instruction counts")
    for row in packet["new_functions"] + packet["changed_functions"]:
        body = row["body"].encode("ascii")
        need(identity(body) == row["identity"]
             and old["definitions"][row["name"]] == new["definitions"][row["name"]] == body,
             "all19 new and2 changed backward functions remain complete and unchanged")
    old_units = {entry["name"]: (raw, parsed) for entry, raw, parsed in before_units}
    new_units = {entry["name"]: (raw, parsed) for entry, raw, parsed in after_units}
    need(old_units.keys() == new_units.keys() and len(old_units) == 53,
         "same complete53 source-unit roster")
    ownership = {}
    for name in old_units:
        old_raw, a = old_units[name]
        new_raw, b = new_units[name]
        need(a["definitions"].keys() == b["definitions"].keys()
             and same(a["signatures"], b["signatures"])
             and same(a["imports"], b["imports"]) and a["exports"] == b["exports"],
             "every complete unit retains all declarations, ABI, imports, and exports")
        if name == UNIT_NAME:
            need(len(a["signatures"]) == len(b["signatures"]) == 256
                 and a["functions"] == b["functions"] == 94
                 and a["blocks"] == 1424 and a["instructions"] == 6671
                 and b["blocks"] == 1462 and b["instructions"] == 7010
                 and [function for function in a["definitions"]
                      if a["definitions"][function] != b["definitions"][function]] == [FUNCTION],
                 "only ua2019_entry changes in whole unit28; original capacity limits retained")
        else:
            need(old_raw == new_raw, "all other52 complete units byte-for-byte unchanged")
        for function, body in b["definitions"].items():
            if name not in builder.SUPPORT:
                need(function not in ownership and new["definitions"][function] == body,
                     "each aggregate body equals its unique full unit body")
                ownership[function] = name
    need(same(ownership, packet["complete_function_ownership"])
         and before_summary["module_dependencies"] == after_summary["module_dependencies"]
         and before_summary["global_exports"] == after_summary["global_exports"],
         "all4230 function owners, complete53-module DAG, and global exports retained")
    old_calls, new_calls = external_calls(builder, before_units), external_calls(builder, after_units)
    need(old_calls == 22398 and new_calls == 22463 and new_calls - old_calls == 65,
         "all53 units' external source call-sites; physical relocations remain unobserved")
    old_records, new_records = unit_records(builder, before_units), unit_records(builder, after_units)
    need(old_records[UNIT_NAME]["external_call_sites"] == 1285
         and new_records[UNIT_NAME]["external_call_sites"] == 1350,
         "sole changed unit accounts for the complete65 external-call delta")
    for name in old_units:
        if name != UNIT_NAME:
            need(same(old_records[name], new_records[name]), "unchanged complete unit facts")
    need(len(expected_objects) == 45, "derived45 future original-object expectations")
    for name, pin in expected_objects.items():
        need(name.endswith(".o") and name[:-2] in new_units
             and same(pin, C["products"][name]),
             "unchanged original object belongs to the actual53-unit source roster")
        path = SOURCE_ROOT + "units/" + name[:-2] + ".hepta"
        original = C["after_source70"][path]
        need(before[path] == after[path]
             and same({key: identity(after[path])[key] for key in original}, original),
             "each retained original object has its complete original source bytes")
    return dict(
        changed_functions=changed, unchanged_functions=4229,
        complete_function_ownership=ownership,
        complete_unchanged_function_identities={name: identity(raw) for name, raw in old["definitions"].items()
                                              if name != FUNCTION},
        before_function=identity(old["definitions"][FUNCTION]),
        after_function=identity(new["definitions"][FUNCTION]),
        before53_unit_facts=old_records, after53_unit_facts=new_records,
        source_external_calls_before=old_calls, source_external_calls_after=new_calls,
        source_external_calls_delta=65, unchanged_unit_count=52,
        complete_original45_object_expectations=copy.deepcopy(expected_objects),
        all_complete_signatures_imports_exports_and_module_dependencies_equal=True)



def calculate(repository, I, parent_scope, custody):
    parent_scope = Path(parent_scope).absolute()
    C, K, D, H, packet, expected_parent = source_contract(repository, I, custody)
    admission = read_parent_source(repository, I, parent_scope)
    parent_source = parent_scope / "repair/candidate"
    parent_client = parent_scope / "repair/client14"
    parent = whole_tree(custody, parent_source, expected_parent)
    client = whole_tree(custody, parent_client, I["parent_client14"])
    need(identity(parent[RUNTIME]) == BEFORE_RUNTIME
         and parent[UNIT] == fixed(repository, I, custody, "before_unit")
         and parent[MANIFEST] == fixed(repository, I, custody, "before_manifest")
         and parent[BUILDER] == fixed(repository, I, custody, "builder"),
         "actual complete acb9 aggregate, unchanged unit28,53 manifest and current builder")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER),
                          "unchanged_metadata_owner_53_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "all14 original builder and native capacity/stack limits remain unchanged")
    _, units, summary = check_source(builder, parent_source, parent, custody)
    need(same({key: summary[key] for key in BEFORE_COUNTS}, BEFORE_COUNTS)
         and summary["source_sha256"] == BEFORE_RUNTIME["sha256"]
         and external_calls(builder, units) == 22398,
         "complete exact actual reachable4230/53 parent population")
    before = fixed(repository, I, custody, "before_function")
    after = fixed(repository, I, custody, "after_function")
    need(builder.parse_source(parent[RUNTIME])["definitions"][FUNCTION] == before
         and builder.parse_source(parent[UNIT], unit=True)["definitions"][FUNCTION] == before
         and before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0],
         "same complete original6fa function preimage and full signature/effect/entry header")
    candidate = dict(parent)
    for name in (RUNTIME, UNIT):
        raw = parent[name]
        need(raw.count(before) == 1 and raw.count(after) == 0,
             "one exact full function preimage and no candidate body already present")
        changed = raw.replace(before, after, 1)
        need(changed.count(after) == 1 and changed.replace(after, before, 1) == raw,
             "complete forward and inverse replacement equals every original byte")
        candidate[name] = changed
    need(identity(candidate[RUNTIME]) == AFTER_RUNTIME
         and candidate[UNIT] == fixed(repository, I, custody, "after_unit"),
         "fixed complete candidate aggregate and full experimental unit28")
    manifest = decode(parent[MANIFEST])
    derived = copy.deepcopy(manifest)
    derived["name"] += "-empty-page-reclaim-experimental-v1"
    derived["runtime"].update(AFTER_COUNTS)
    derived["runtime"]["sha256"] = AFTER_RUNTIME["sha256"]
    rows = [row for row in derived["units"] if row["name"] == UNIT_NAME]
    need(len(rows) == 1, "unique original unit28 manifest record")
    rows[0]["sha256"] = identity(candidate[UNIT])["sha256"]
    candidate[MANIFEST] = encode(derived)
    need(candidate[MANIFEST] == fixed(repository, I, custody, "after_manifest"),
         "complete fixed derived53-unit manifest")
    inverse = copy.deepcopy(derived)
    inverse["name"] = manifest["name"]
    inverse["runtime"] = copy.deepcopy(manifest["runtime"])
    for row in inverse["units"]:
        if row["name"] == UNIT_NAME:
            row["sha256"] = identity(parent[UNIT])["sha256"]
    need(encode(manifest) == parent[MANIFEST] and encode(inverse) == parent[MANIFEST],
         "canonical full manifest inverse; every other record and expectation retained")
    need([name for name in sorted(parent) if parent[name] != candidate[name]] == list(CHANGED_FILES),
         "only runtime, unit28 and manifest change; all other68 complete source files retained")
    embedded = [name for name in parent if name.startswith("client/heptatorch/")]
    need(len(embedded) == 13 and all(parent[name] == candidate[name] for name in embedded),
         "all13 original embedded client files remain byte-identical")
    final_pins = copy.deepcopy(expected_parent)
    for name in CHANGED_FILES:
        final_pins[name] = identity(candidate[name])
    need(same(final_pins, I["candidate_source71"])
         and same({name: identity(raw) for name, raw in client.items()}, I["candidate_client14"]),
         "exact final71 identities and unchanged final9bf public14")
    definitions = builder.parse_source(candidate[RUNTIME])["definitions"]
    for row in D["operator_three_complete_routes"]:
        need(definitions[row["name"]] == row["after"]["body"].encode("ascii"),
             "all three complete operator bodies remain exact")
    custody.stable()
    scope = dict(
        fixed_handoff=I["fixed"]["handoff"],
        behavior_changes=copy.deepcopy(H["explicit_behavior_changes"]),
        historical_handoff_remaining=copy.deepcopy(H["remaining"]),
        parent_known_unresolved_semantics=copy.deepcopy(K["known_unresolved_semantics"]),
        future_unchanged_original_objects=copy.deepcopy(I["future_unchanged_original_objects"]),
        original506_source_admission=admission,
        original_family_SOURCE_controls_reexecuted_by_new_delta=False,
        original_family_native_or_oracle_populations_changed=False,
        old70_production_program_and_input_frozen=True,
        original_parent_and_new_output_domains_separate=True,
        new_protocol_or_memory_tests_added=False)
    return C, parent, candidate, client, builder, units, summary, packet, scope


def selected_custody(repository, I, input_pin, parent_scope, candidate, client14, custody):
    paths = {str(relative(repository, pin["path"])) for pin in I["files"]}
    paths.add(input_pin["path"])
    for root, values in ((parent_scope / "repair/candidate", I["parent_source71"]),
                         (parent_scope / "repair/client14", I["parent_client14"]),
                         (candidate, I["candidate_source71"]), (client14, I["candidate_client14"])):
        paths.update(str(relative(root, name)) for name in values)
    need(paths <= custody.files.keys(), "complete local fixed inputs, actual parent and output facts")
    return {path: copy.deepcopy(custody.files[path]) for path in sorted(paths)}


def verify_candidate(repository, I, input_pin, parent_scope, candidate, client14, custody):
    parent_scope, candidate, client14 = (Path(path).absolute()
                                       for path in (parent_scope, candidate, client14))
    C, parent, expected, expected_client, builder, old_units, old_summary, packet, scope = calculate(
        repository, I, parent_scope, custody)
    actual = whole_tree(custody, candidate, I["candidate_source71"])
    actual_client = whole_tree(custody, client14, I["candidate_client14"])
    need(actual == expected and actual_client == expected_client,
         "all71 physical source and14 public client files equal their exact derivations")
    runtime, units, summary = check_source(builder, candidate, actual, custody)
    need(identity(runtime) == AFTER_RUNTIME and same(builder.LIMITS, C["limits"]),
         "exact actual candidate aggregate and unchanged14 builder limits")
    complete = compare_complete_sources(builder, packet, C, parent, actual, old_units, units,
        old_summary, summary, I["future_unchanged_original_objects"])
    before = fixed(repository, I, custody, "before_function")
    after = fixed(repository, I, custody, "after_function")
    need(runtime.replace(after, before, 1) == parent[RUNTIME]
         and actual[UNIT].replace(after, before, 1) == parent[UNIT],
         "complete physical aggregate and unit28 inversion")
    custody.stable()
    return dict(
        schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        actual_CPython_source_execution=True, input=copy.deepcopy(input_pin),
        parent_scope=str(parent_scope), parent_source=str(parent_scope / "repair/candidate"),
        parent_client14=str(parent_scope / "repair/client14"),
        candidate_source=str(candidate), candidate_client14=str(client14),
        parent_source71={name: identity(raw) for name, raw in parent.items()},
        after_source71={name: identity(raw) for name, raw in actual.items()},
        complete_unchanged_client14={name: identity(raw) for name, raw in actual_client.items()},
        summary=summary, parent_summary=old_summary, all14_limits=copy.deepcopy(C["limits"]),
        changed_source_files=list(CHANGED_FILES), changed_owner_units=[UNIT_NAME],
        unchanged_source_files=68, unchanged_complete_source_units=52,
        aggregate_function_before=identity(before), aggregate_function_after=identity(after),
        complete_structural_comparison=complete, scope=scope,
        source_build_capacity_checks_complete=True,
        native_object_image_link_stack_limits_preserved_but_not_executed=True,
        physical_source_output_population=71, physical_public_client_output_population=14,
        future_build_plan=dict(source_units=53, compiler_processes=53, linker_processes=1,
                               total_tool_processes=54, compared_products=57,
                               original_objects_with_retained_expectations=45,
                               source_external_calls=22463,
                               physical_RELA_count_pending=True,
                               no_physical_build_products_observed=True),
        all13_embedded_client_files_unchanged=True,
        original506_parent_producer_and_frozen_suites_unchanged=True,
        protocol_inputs_or_stale_handle_tests_added=False,
        all_selected_bytes_and_nine_fields_unchanged=True,
        complete_selected_custody=selected_custody(repository, I, input_pin, parent_scope,
                                                 candidate, client14, custody))



def output_domains(repository, parent_scope, output):
    for path in (repository, parent_scope, output.parent):
        no_links(path)
        need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(),
             "canonical actual SOURCE roots")
    for root in (repository, parent_scope):
        need(output != root and output not in root.parents and root not in output.parents,
             "new output is outside the entire original parent scope and checkout")
    need(output.parent == parent_scope.parent
         and output.name == parent_scope.name + "-empty-page-source",
         "new SOURCE output is the exact run-and-attempt-bound sibling of the original scope")
    need(not output.is_symlink(), "ordinary output directory only")


def read_source_report(repository, I, input_pin, parent_scope, output, custody):
    parent_scope, output = Path(parent_scope).absolute(), Path(output).absolute()
    output_domains(repository, parent_scope, output)
    candidate, client14 = output / "candidate", output / "client14"
    names = ["REPORT.json"] + ["candidate/" + name for name in I["candidate_source71"]] + [
        "client14/" + name for name in I["candidate_client14"]]
    need(len(names) == 86 and inventory(output) == sorted(names),
         "exact71 candidate files,14 client files and one complete report")
    path = output / "REPORT.json"
    raw = custody.read(path, limit=REPORT_LIMIT)
    saved = decode(raw)
    reread = verify_candidate(repository, I, input_pin, parent_scope, candidate, client14, custody)
    need(same(saved, reread) and raw == encode(reread),
         "complete new SOURCE report equals full independent parent admission and physical rederivation")
    custody.read(path, identity(raw), REPORT_LIMIT)
    custody.stable()
    need(inventory(output) == sorted(names), "complete stopped output roster unchanged")
    return dict(schema="heptatorch.operator-inputs-empty-page-reclaim.stopped-source.v1",
                status=READ_STATUS, report=dict(path=str(path), **identity(raw)), value=saved,
                complete_source71={name: dict(path=str(relative(candidate, name)), **pin)
                                   for name, pin in saved["after_source71"].items()},
                complete_client14={name: dict(path=str(relative(client14, name)), **pin)
                                   for name, pin in saved["complete_unchanged_client14"].items()},
                all86_output_files_whole_read=True,
                original506_parent_outputs_whole_read=True, authority=AUTHORITY)


def run(repository, I, input_pin, parent_scope, output, custody):
    parent_scope, output = Path(parent_scope).absolute(), Path(output).absolute()
    output_domains(repository, parent_scope, output)
    need(not output.exists(), "fresh independent SOURCE output root")
    output.mkdir(parents=True, mode=0o700)
    try:
        _, _, expected, client, _, _, _, _, _ = calculate(repository, I, parent_scope, custody)
        candidate, client14 = output / "candidate", output / "client14"
        for name, raw in expected.items():
            put(relative(candidate, name), raw)
        for name, raw in client.items():
            put(relative(client14, name), raw)
        report = verify_candidate(repository, I, input_pin, parent_scope, candidate, client14, custody)
        put_report(output / "REPORT.json", report)
        return read_source_report(repository, I, input_pin, parent_scope, output, custody)
    except BaseException as error:
        failure = dict(schema=SOURCE_SCHEMA, status="FAIL", authority=AUTHORITY,
                       error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc(), input=copy.deepcopy(input_pin),
                       parent_scope=str(parent_scope), output=str(output),
                       partial_output_files=inventory(output))
        try:
            put_report(output / "FAILURE.json", failure)
        except BaseException as retention_error:
            print("failure retention error: " + repr(retention_error), file=sys.stderr, flush=True)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "parent-scope", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    custody = Custody()
    repository, I, input_pin = bind_input(args.repository, args.input, args.input_sha256,
                                        custody, __file__)
    operation = run if args.mode == "run" else read_source_report
    result = operation(repository, I, input_pin, Path(args.parent_scope).absolute(),
                       Path(args.output).absolute(), custody)
    print(json.dumps(dict(schema=result["schema"], status=result["status"],
                          report=result["report"], source_files=len(result["complete_source71"]),
                          client_files=len(result["complete_client14"]),
                          summary=result["value"]["summary"], authority=AUTHORITY),
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
