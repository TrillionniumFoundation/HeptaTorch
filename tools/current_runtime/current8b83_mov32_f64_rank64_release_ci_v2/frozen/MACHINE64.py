#!/usr/bin/env python3
"""Independently read all64 machine objects from a new canonical CI65 build.

No compiler, linker, native application, or network operation is executed here.
The original four complete computational blocks and all14 limits are retained.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import struct
import sys
import time
import traceback
import types
import zlib

EXPECTED_ENTRY = {"bytes":11422,"sha256":"7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e"}
EXPECTED_SUPERVISOR = {"bytes":22748,"sha256":"6bac886d4864b14f1e3eea94b9985baaff397c2ee3c369f1f83aaff36f2355d9"}
EXPECTED_PROFILE = {"bytes":129472,"sha256":"6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"}
EXPECTED_COUNTS = {"functions":4540,"blocks":44506,"instructions":210363,"external_calls":26770,"unit_count":64}
EXPECTED_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BUILD_POLICY = {"authority": "external-systemd-driver", "memory_max_bytes": 4294967296, "timeout_seconds": 600, "nice": 0, "cpu_quota": None}
ORIGIN = "new-independent-CI-execution"
REPORT_SCHEMA = "heptatorch.current110.ci-original65-build.v1"
MACHINE_SCHEMA = "heptatorch.current110.ci-machine64.v1"

def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}


def unique(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


WATCH = {}


def read(row):
    path = Path(row["path"])
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "ordinary absolute pinned path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link pinned input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(current, key)
             for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "complete input stable during read")
    need(pin(raw) == ident(row), "complete input identity: " + str(path))
    need(str(path) not in WATCH or ident(WATCH[str(path)]) == ident(row),
         "one identity for each physical input")
    WATCH[str(path)] = dict(row)
    return raw


def put(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete durable output")
    return {"path": str(path), **pin(raw)}


def module(name, row, expected):
    raw = read(row)
    need(pin(raw) == expected, "unchanged original verification module")
    ast.parse(raw)
    value = types.ModuleType(name)
    value.__file__ = row["path"]
    sys.modules[name] = value
    exec(compile(raw, row["path"], "exec"), value.__dict__)
    return value


def audit(event, args):
    if (event == "subprocess.Popen" or event in ("os.system", "os.fork", "os.forkpty")
            or event.startswith(("socket.connect", "os.exec", "os.spawn"))):
        raise AssertionError("machine readback must not execute a child or network operation")


def clean(value):
    path = Path(os.path.abspath(value))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "ordinary canonical CI path")
    return path


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


VERSIONS = {}


def observed(path, limit=8388608):
    """Acquire a new local CI metadata identity; no historical identity is substituted."""
    path = clean(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        a = os.fstat(fd)
        need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and 0 <= a.st_size <= limit,
             "bounded ordinary single-link CI metadata")
        pieces, total = [], 0
        while total <= a.st_size:
            block = os.read(fd, min(65536, a.st_size - total + 1))
            if not block:
                break
            pieces.append(block)
            total += len(block)
        raw = b"".join(pieces)
        b = os.fstat(fd)
        need(version(a) == version(b) == version(path.lstat()) and len(raw) == a.st_size,
             "complete CI metadata stable during initial acquisition")
    finally:
        os.close(fd)
    row = {"path": str(path), **pin(raw)}
    need(read(row) == raw, "new CI metadata whole-byte readback")
    previous = VERSIONS.setdefault(str(path), (row, version(a)))
    need(previous == (row, version(a)), "one CI metadata version")
    return row, raw


def document(raw):
    result = parse(raw)
    need(type(result) is dict, "CI metadata JSON object")
    encode(result)
    return result


def exact_row(row, path, expected=None):
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256"}, "exact CI file row")
    need(row["path"] == str(clean(path)) and type(row["bytes"]) is int and row["bytes"] >= 0
         and type(row["sha256"]) is str and len(row["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in row["sha256"]), "canonical complete CI file identity")
    if expected is not None:
        need(ident(row) == expected, "fixed whole CI input identity")
    return row


def metadata(row, path):
    exact_row(row, path)
    need(row["bytes"] <= 8388608, "bounded complete CI metadata")
    actual, raw = observed(path)
    need(actual == row, "CI report points to this exact actual file")
    return document(raw), raw


def successful_ci65(S):
    need(S["schema"] == REPORT_SCHEMA and S["status"] == "PASS_CI_FRESH_ORIGINAL65_BUILD"
         and S["error"] is None and S["preserved_build_status"] == "PASS_NATIVE_BUILD_ONLY",
         "successful complete new CI65 report")
    need(S["execution_origin"] == ORIGIN and S["historical_H_job_completion_claimed"] is False
         and S["outer_resource_policy"] == BUILD_POLICY
         and S["outer_cgroup_verified_by_this_controller"] is False,
         "new CI origin with explicit external original resource policy")
    for key in ("all110_source_pins_verified", "all14_limits_unchanged", "all64_original_source_checks",
                "all65_products_fully_read", "all65_children_completed", "all28_clients_bound",
                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",
                "complete64_machine_replay_required", "all70_builder_inputs_exactly_bound",
                "all_canonical_input_versions_unchanged"):
        need(S[key] is True, "complete CI65 assertion: " + key)
    for key in ("previous_native_identity_inherited", "native_execution", "torch_execution",
                "whole_machine_readback", "runtime_qualified", "full_pytorch_rewrite_complete"):
        need(S[key] is False, "CI build does not transfer qualification: " + key)
    need(S["full_SOURCE_admission"] is None and S["qualification"] is None,
         "CI build leaves SOURCE and numerical qualification open")


def checked_children(children, cold):
    need(type(children) is list and len(children) == 65, "all65 runtime-observed child records")
    expected = []
    for i in range(65):
        tool = str(cold / "toolchain" / ("stack-module-compiler" if i < 64 else "stack-linker-session"))
        expected.append({"executable": tool, "argv": [tool], "cwd": str(cold), "env": {"PATH": ""}})
    need(children == expected, "all65 exact observed argv/executable/cwd/env in original order")
    return expected


def checked_build(J, S, limits, counts):
    need(J["schema"] == "heptatorch.complete-runtime-build.v1"
         and J["status"] == "PASS_NATIVE_BUILD_ONLY" and J["all_inputs_unchanged"] is True
         and J["objects_reused"] is False and J["limits"] == limits,
         "new successful original cold build with unchanged limits")
    for key in ("historical_runtime_executed", "result_executable_executed", "torch_executed",
                "runtime_qualified", "full_pytorch_rewrite_complete"):
        need(J[key] is False, "original build does not execute or qualify an image")
    need(type(J["units"]) is list and len(J["units"]) == J["units_planned"] == 64
         and type(J["processes"]) is list and len(J["processes"]) == 65,
         "complete original64 unit and65 process populations")
    need(J["complete_core_bodies_matched"] == 4540
         and all(J[k] == counts[k] for k in ("functions", "blocks", "instructions"))
         and J["link_exit"] == 0, "exact current full-source counts and successful link")
    need(S["preserved_original_process_records"] == J["processes"],
         "CI report retains every original process record unchanged")
    for process in J["processes"]:
        need(process["started"] is True and type(process["exit_code"]) is int
             and process["exit_code"] == 0 and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and not process.get("timed_out", False)
             and process["stderr_bytes"] == 0, "complete original process succeeded with both EOFs")


def original_header_helper(supervisor_raw, supervisor_path):
    names = ("need", "pin", "ident", "unique", "parse", "enc", "module", "fresh_image_stack")
    tree = ast.parse(supervisor_raw, filename=str(supervisor_path))
    selected = []
    for name in names:
        matches = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(matches) == 1, "one fixed supervisor header helper: " + name)
        selected.append(matches[0])
    body = supervisor_raw.decode()
    start = body.index("def fresh_image_stack(")
    end = body.index("\nassert sys.flags.isolated", start)
    need(pin(body[start:end].encode()) == {"bytes": 4475, "sha256": "fa2b8e21b81d1d6d7845a51dcb2e6cb25c1bb8064aba5995f8cae1f91b711259"},
         "entire unchanged original startup verifier")
    m = types.ModuleType("_fixed_ci65_startup_replay")
    m.__dict__.update(ast=ast, types=types, hashlib=hashlib, json=json, struct=struct)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(supervisor_path), "exec",
                 dont_inherit=True, optimize=0), m.__dict__)
    return m


need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize, "isolated assertion-enabled Python required")
parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
for name in ("package", "report", "output"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
PACKAGE, BUILD_REPORT, OUT = clean(args.package), clean(args.report), clean(args.output)
need(BUILD_REPORT.name == "REPORT.json", "exact completed CI65 report filename")
BUILD_ROOT = BUILD_REPORT.parent
SELF = clean(__file__)
ENTRY = SELF.with_name("ENTRY.py")
need(not OUT.exists() and OUT != PACKAGE and OUT != BUILD_ROOT
     and PACKAGE not in OUT.parents and OUT not in PACKAGE.parents
     and BUILD_ROOT not in OUT.parents and OUT not in BUILD_ROOT.parents
     and not SELF.is_relative_to(OUT) and not ENTRY.is_relative_to(OUT),
     "fresh machine output outside every input root")
OUT.mkdir(parents=True, exist_ok=False)
started, cpu = time.monotonic(), time.process_time()
Q = {"native": None, "source_index": None}
R = {"schema": MACHINE_SCHEMA, "status": "READING_NEW_CI65", "units_decoded": 0,
     "error": None, "execution_origin": ORIGIN, "historical_H_job_completion_claimed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None,
     "native_execution": False, "torch_execution": False, "compiler_execution": False,
     "linker_execution": False, "runtime_qualified": False,
     "full_pytorch_rewrite_complete": False, "cgroup_qualification": None,
     "resource_enforcement_authority": "external-systemd-driver",
     "rlimit_as_used_as_memorymax": False, "cpu_quota_added": False,
     "ci_identifiers": {k: os.environ[k] for k in
                       ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REPOSITORY")
                       if k in os.environ}}
context = None
sys.addaudithook(audit)
try:
    self_row, self_raw = observed(SELF, 1048576)
    put("CONTROLLER.py", self_raw)
    invocation = {"schema": "heptatorch.current110.ci-machine64-request.v1",
                  "package": str(PACKAGE), "actual_ci65_report": str(BUILD_REPORT), "output": str(OUT),
                  "controller": self_row, "argv": list(sys.argv), "execution_origin": ORIGIN,
                  "fixed_entry": EXPECTED_ENTRY, "fixed_supervisor": EXPECTED_SUPERVISOR,
                  "original14_limits": EXPECTED_LIMITS, "historical_H_job_completion_claimed": False,
                  "outer_resource_authority": "external-systemd-driver",
                  "required_memory_max_bytes": 4294967296, "required_timeout_seconds": 600,
                  "cpu_quota_added": False, "native_execution": False, "qualification": None}
    invocation_row = put("REQUEST.json", encode(invocation))
    R["request"] = invocation_row
    E = module("_canonical_current110_machine_binding",
               {"path": str(ENTRY), **EXPECTED_ENTRY}, EXPECTED_ENTRY)
    context = E.load(PACKAGE)
    profile = context["profile"]
    need(E.EXPECTED_PROFILE == EXPECTED_PROFILE
         and profile["source_counts"] == {"functions": 4540, "blocks": 44506, "instructions": 210363, "units_planned": 64}
         and profile["source_origin_index"] is None
         and profile["original14_limits"] == EXPECTED_LIMITS,
         "fixed isolated final candidate with absent historical origin and original14 limits")
    need(profile["original_supervised_gate"] == {"memory_max_bytes": 4294967296, "timeout_seconds": 600}
         and profile["original_tool_calls"] == {"compiler": 64, "linker": 1, "per_call_timeout_seconds": 120}
         and profile["expected_native_sha256"] is None, "unchanged original build limits without an inherited image")
    source_rows = {}
    for group, prefix, count in (("source82", "source82", 82), ("client14", "client14", 14),
                                 ("canonical_client14", "canonical-client14", 14)):
        rows = {}
        for name, identity in profile["files"].items():
            if name.startswith(prefix + "/"):
                relative = name[len(prefix) + 1:]
                rows[relative] = {"path": str(E.relative(PACKAGE, name)), **identity}
        need(len(rows) == count, "all fixed canonical members in this group")
        source_rows[group] = rows
    projection = {"schema": "heptatorch.current110.ci-machine64.canonical-source-projection.v1",
                  **source_rows, "counts": EXPECTED_COUNTS, "original_limits": EXPECTED_LIMITS,
                  "canonical_profile": {"path": str(PACKAGE / "PROFILE.json"), **EXPECTED_PROFILE},
                  "source_origin_index": profile["source_origin_index"],
                  "execution_origin": ORIGIN, "historical_H_source_index_fabricated": False}
    Q.update(source_index=put("CANONICAL_SOURCE_INDEX.json", encode(projection)),
             expected_source_counts=EXPECTED_COUNTS, limits=EXPECTED_LIMITS)
    report_row, report_raw = observed(BUILD_REPORT)
    S = document(report_raw)
    successful_ci65(S)
    request_row, request_raw = observed(BUILD_ROOT / "REQUEST.json")
    request = document(request_raw)
    need(request["schema"] == "heptatorch.current110.ci-original65-request.v1"
         and request["package"] == str(PACKAGE) and request["output"] == str(BUILD_ROOT)
         and request["execution_origin"] == ORIGIN and request["historical_H_job_completion_claimed"] is False
         and request["outer_resource_policy"] == BUILD_POLICY and request["qualification"] is None,
         "exact new CI65 request and original resource policy")
    exact_row(request["controller"], request["controller"]["path"], EXPECTED_SUPERVISOR)
    SUPERVISOR = clean(request["controller"]["path"])
    need(not SUPERVISOR.is_relative_to(OUT), "actual CI65 controller outside machine output")
    supervisor_raw = read(request["controller"])
    exact_row(request["entry"], request["entry"]["path"], EXPECTED_ENTRY)
    need(read(request["controller"]) == supervisor_raw
         and read({"path": str(BUILD_ROOT / "CONTROLLER.py"), **EXPECTED_SUPERVISOR}) == supervisor_raw
         and read(request["entry"]) == read({"path": str(ENTRY), **EXPECTED_ENTRY})
         and read({"path": str(BUILD_ROOT / "current110.py"), **EXPECTED_ENTRY}) == read(request["entry"]),
         "entire actual CI65 controller and entry equal the approved originals")
    need(type(request["argv"]) is list and len(request["argv"]) == 9
         and all(type(x) is str for x in request["argv"])
         and set(request["argv"][1::2]) == {"--package", "--compiler", "--linker", "--output"},
         "complete original CI65 invocation is retained")
    for role in ("compiler", "linker"):
        path = clean(request[role])
        need(str(path) == request[role] and not path.is_relative_to(OUT), "canonical tool input path")
        Q[role] = {"path": str(path), **profile["toolchain"][role]}
        read(Q[role])
    tool_root = Path(Q["linker"]["path"]).parent
    need(Path(Q["compiler"]["path"]) == tool_root / "inputs" / "mov32-module-compiler",
         "same explicit four-process toolchain layout")
    COLD = BUILD_ROOT / "cold"
    exact_row(S["native"], COLD / "heptatorch")
    exact_row(S["build"], COLD / "build.json")
    Q.update(native=S["native"], build=S["build"])
    J, build_raw = metadata(Q["build"], COLD / "build.json")
    checked_build(J, S, EXPECTED_LIMITS, EXPECTED_COUNTS)
    need(J["compiler_sha256"] == Q["compiler"]["sha256"]
         and J["linker_sha256"] == Q["linker"]["sha256"]
         and J["stack_inspector_sha256"] == profile["stack_inspector"]["sha256"]
         and J["native_basename"] == "heptatorch", "entire original build uses the fixed actual tools")
    children = checked_children(S["children"], COLD)
    product, product_raw = metadata(S["product_readback"], BUILD_ROOT / "ORIGINAL65_PRODUCT_READBACK.json")
    need(set(product) == {"units", "link_payload", "native", "all65_original_records", "children"}
         and product["all65_original_records"] == J["processes"]
         and product["children"] == children and product["native"] == Q["native"],
         "complete actual product readback and observed process records")
    binding, binding_raw = metadata(S["source_binding"], BUILD_ROOT / "COMPLETE110_INPUT_BINDING.json")
    need(set(binding) == {"schema", "profile", "source_origin_index", "rows", "original14_limits",
                         "source_summary", "all64_imported_call_occurrences", "versions_before",
                         "ignored_generated_bytecode_caches", "runtime_qualified", "qualification"}
         and binding["schema"] == "heptatorch.current110.ci-original65.complete110-binding.v1"
         and binding["profile"] == projection["canonical_profile"]
         and binding["source_origin_index"] == profile["source_origin_index"]
         and binding["rows"] == source_rows and binding["original14_limits"] == EXPECTED_LIMITS
         and binding["all64_imported_call_occurrences"] == EXPECTED_COUNTS["external_calls"]
         and binding["versions_before"] == parse(encode(context["versions"]))
         and binding["ignored_generated_bytecode_caches"] == context["ignored"] == []
         and binding["runtime_qualified"] is False and binding["qualification"] is None,
         "all110 source identities and original CI input versions")
    need(S["source_counts"] == profile["source_counts"]
         and S["source_origin_index"] == profile["source_origin_index"]
         and S["all64_imported_call_occurrences"] == EXPECTED_COUNTS["external_calls"],
         "actual CI65 complete population matches this canonical package")
    input_readback, input_readback_raw = metadata(S["complete_input_readback"], BUILD_ROOT / "COMPLETE_INPUT_READBACK.json")
    need(set(input_readback) == {"schema", "watched_inputs", "canonical_versions_before",
                               "all_watched_rechecks_completed", "readback_error"}
         and input_readback["schema"] == "heptatorch.current110.ci-original65.input-readback.v1"
         and input_readback["canonical_versions_before"] == binding["versions_before"]
         and input_readback["all_watched_rechecks_completed"] is True
         and input_readback["readback_error"] is None, "complete CI65 final input readback")
    I = parse(read(Q["source_index"]))
    expected_counts = Q["expected_source_counts"]
    need(set(expected_counts) == {"functions", "blocks", "instructions", "external_calls", "unit_count"}
         and all(type(value) is int and value > 0 for value in expected_counts.values())
         and expected_counts["unit_count"] == 64, "explicit whole expected source population")
    for key, value in expected_counts.items():
        if key in I:
            need(I[key] == value, "source index count agrees with explicit request: " + key)
        if "counts" in I and key in I["counts"]:
            need(I["counts"][key] == value, "nested source count agrees with explicit request: " + key)
    groups = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
        need(len(I[group]) == count, "complete physical source/client population")
        groups[group] = {name: read(row) for name, row in I[group].items()}
        root = Path(next(iter(I[group].values()))["path"])
        first = next(iter(I[group]))
        for part in Path(first).parts:
            root = root.parent
        found = set()
        for path in root.rglob("*"):
            need(not path.is_symlink(), "no symlink in source/client tree")
            if path.is_file():
                need(stat.S_ISREG(path.lstat().st_mode), "ordinary physical member")
                found.add(path.relative_to(root).as_posix())
        need(found == set(I[group]), "exact source/client tree membership")
    need(sum(map(len, groups.values())) == 110, "all110 complete physical input files")
    M = module("_channels_original_builder", I["source82"]["tools/current_runtime/build.py"],
               {"bytes": 18797, "sha256": "96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"})
    inspector_row = I["source82"]["tools/stack_budget/inspect_stack.py"]
    inspector = module("_channels_original_stack_inspector", inspector_row,
                       {"bytes": 4962, "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"})
    need(M.LIMITS == Q["limits"] and len(M.LIMITS) == 14, "all14 unchanged original limits")
    for key in ("limits", "original_limits", "all14limits"):
        if key in I:
            need(I[key] == M.LIMITS, "source index retains original limits: " + key)
    original_builder = groups["source82"]["tools/current_runtime/build.py"]
    builder_row = {"path": str(E.relative(PACKAGE, profile["builder"]["path"])),
                   **ident(profile["builder"])}
    derived_builder = read(builder_row)
    before_constant = b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after_constant = b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    before_compiler = b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
    after_compiler = b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
    need(original_builder.count(before_constant) == derived_builder.count(after_constant) == 1
         and original_builder.count(before_compiler) == derived_builder.count(after_compiler) == 1,
         "both unique fixed compiler and linker bindings")
    linker_bound = original_builder.replace(before_constant, after_constant, 1)
    need(linker_bound.replace(before_compiler, after_compiler, 1) == derived_builder
         and derived_builder.replace(after_compiler, before_compiler, 1).replace(after_constant, before_constant, 1) == original_builder,
         "entire builder forward and inverse retain every algorithm and limit outside the two tool identities")
    builder_edits = [
        {"role": "linker", "before_utf8": before_constant.decode(), "after_utf8": after_constant.decode(),
         "offset": original_builder.index(before_constant)},
        {"role": "compiler", "before_utf8": before_compiler.decode(), "after_utf8": after_compiler.decode(),
         "offset": linker_bound.index(before_compiler)}]
    derived_inspector_row = {"path": str(E.relative(PACKAGE, profile["stack_inspector"]["path"])),
                             **ident(profile["stack_inspector"])}
    need(read(derived_inspector_row) == groups["source82"]["tools/stack_budget/inspect_stack.py"],
         "entire executed and independently reused stack inspectors are identical")
    expected_relation = {"original": pin(original_builder), "derived": pin(derived_builder),
                         "edits": builder_edits, "before_complete_utf8": original_builder.decode(),
                         "after_complete_utf8": derived_builder.decode(),
                         "forward_complete_bytes_equal": True, "reverse_complete_bytes_equal": True,
                         "stack_inspector": pin(groups["source82"]["tools/stack_budget/inspect_stack.py"])}
    relation, relation_raw = metadata(S["executed_builder_relation"],
                                     BUILD_ROOT / "COMPLETE_EXECUTED_BUILDER_RELATION.json")
    need(relation_raw == encode(expected_relation) and S["executed_builder"] == builder_row,
         "whole original executed-builder relation is independently reconstructed")
    fixed_header = {
        "header_parent_source": {"path": str(tool_root / "sources" / "parent-linker.hepta"),
                                 "bytes": 307129, "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},
        "header_candidate_source": {"path": str(tool_root / "sources" / "candidate-linker.hepta"),
                                    "bytes": 309879, "sha256": "0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},
        "header_source_derivation": {"path": str(tool_root / "sources" / "page_stack_source.py"),
                                     "bytes": 7824, "sha256": "d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"},
        "header_model": {"path": str(Path(request["controller"]["path"]).with_name("CHECK_COMPLETE_ORIGINAL_HEADER.py")),
                         "bytes": 24974, "sha256": "039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"}}
    Q.update(fixed_header)
    expected_watch = {row["path"]: row for rows in source_rows.values() for row in rows.values()}
    for row in (request["controller"], request["entry"], Q["compiler"], Q["linker"],
                builder_row, derived_inspector_row, *fixed_header.values()):
        need(row["path"] not in expected_watch or expected_watch[row["path"]] == row,
             "one approved CI65 input identity")
        expected_watch[row["path"]] = row
    need(len(expected_watch) == 120 and S["watched_inputs"] == expected_watch
         and input_readback["watched_inputs"] == expected_watch, "exact complete120-input CI65 read catalog")
    for row in expected_watch.values():
        read(row)
    mr = "tools/current_runtime/source/manifest.json"
    rt = "tools/current_runtime/source/runtime.hepta"
    source_manifest = parse(groups["source82"][mr])
    expected_build_inputs = {builder_row["path"]: ident(builder_row),
                             derived_inspector_row["path"]: ident(derived_inspector_row),
                             source_rows["source82"][mr]["path"]: pin(groups["source82"][mr]),
                             source_rows["source82"][rt]["path"]: pin(groups["source82"][rt]),
                             Q["compiler"]["path"]: ident(Q["compiler"]),
                             Q["linker"]["path"]: ident(Q["linker"])}
    need(len(source_manifest["units"]) == 64, "complete original manifest unit population")
    for unit in source_manifest["units"]:
        row = source_rows["source82"]["tools/current_runtime/source/" + unit["path"]]
        need(row["path"] not in expected_build_inputs, "no duplicated original build input")
        expected_build_inputs[row["path"]] = ident(row)
    need(len(expected_build_inputs) == 70 and J["inputs"] == expected_build_inputs,
         "all70 actual original-builder inputs exactly bound to canonical files")
    for path, identity in expected_build_inputs.items():
        read({"path": path, **identity})
    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    physical = {row["path"]: row for row in I["source82"].values()}

    def bind(path, expected=None):
        need(str(path) in physical, "source validator reads only indexed physical members")
        row = physical[str(path)]
        if expected is not None:
            need(row["sha256"] == expected, "manifest source identity")
        return read(row)

    manifest_raw = groups["source82"]["tools/current_runtime/source/manifest.json"]
    manifest = parse(manifest_raw)
    runtime, checked_units, source_summary = M.check_sources(manifest, source_root, bind)
    need(all(J[key] == value for key, value in source_summary.items()),
         "complete source/runtime/ABI/module-DAG checks match original build")
    need(all(source_summary[key] == expected_counts[key] for key in ("functions", "blocks", "instructions")),
         "complete core counts match exact expected source population")
    C = Path(Q["build"]["path"]).parent
    need(read({"path": str(C / "manifest.json"), **pin(manifest_raw)}) == manifest_raw,
         "cold manifest has all original bytes")
    need(read({"path": str(C / "runtime.hepta"), **pin(runtime)}) == runtime,
         "cold aggregate runtime has all original bytes")
    views, units, objects = [], [], []
    imported_calls = 0
    whole_counts = {"functions": 0, "blocks": 0, "instructions": 0}
    for number, ((entry, source, parsed), row, process) in enumerate(
            zip(checked_units, J["units"], J["processes"][:64])):
        name = entry["name"]
        need(row["name"] == process["name"] == name, "complete unit ordering")
        tool = str(C / "toolchain/stack-module-compiler")
        launch_contract = {"argv": [tool], "executable": tool, "cwd": str(C), "env": {"PATH": ""},
                           "basis": "pinned_original_builder_source", "runtime_observed": False}
        need(process["started"] is True and type(process["exit_code"]) is int
             and process["exit_code"] == 0 and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and not process.get("timed_out", False),
             "complete actual compiler terminal state")
        need(pin(source) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
             and row["source_sha256"] == pin(source)["sha256"], "whole original source input")
        need(all(parsed[key] == row[key] for key in whole_counts), "original unit source counts")
        for key in whole_counts:
            whole_counts[key] += parsed[key]
        imports = set(parsed["imports"])
        unit_imported_calls = sum(target.decode() in imports for target in M.CALL.findall(source))
        imported_calls += unit_imported_calls
        original_row = I["source82"]["tools/current_runtime/source/units/" + name + ".hepta"]
        source_row = {"path": str(C / (name + ".hepta")), **pin(source)}
        need(read(source_row) == source, "whole cold source snapshot")
        object_row = {"path": str(C / (name + ".o")), "bytes": row["object_bytes"],
                      "sha256": row["object_sha256"]}
        obj = read(object_row)
        need(pin(obj) == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
             and len(obj) <= M.LIMITS["object_bytes"], "whole compiler object stdout")
        need(obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62),
             "original x86-64 relocatable object")
        error_row = {"path": str(C / (name + ".stderr")), "bytes": process["stderr_bytes"],
                     "sha256": process["stderr_sha256"]}
        need(read(error_row) == b"", "complete empty compiler stderr")
        view = inspector.inspect(source, obj)
        need(view["source_sha256"] == original_row["sha256"]
             and view["object_sha256"] == object_row["sha256"], "complete decoded source/object pairing")
        views.append(view)
        objects.append(obj)
        units.append({"name": name, "original_source": original_row, "cold_source": source_row,
                      "object": object_row, "stderr": error_row, "counts": {k: parsed[k] for k in whole_counts},
                      "imported_call_occurrences": unit_imported_calls, "decoded": view,
                      "pinned_builder_launch_contract": launch_contract})
        R["units_decoded"] = len(units)
    need(imported_calls == expected_counts["external_calls"], "independent all64 imported-call census")
    budget = inspector.longest(views)
    stack = {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
    need(stack == J["stack"] and stack["maximum_path_bytes"] <= M.LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"] <= M.LIMITS["stack_bytes"],
         "all64 independent complete machine stack longest path")
    link = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    lp = J["processes"][-1]
    lt = str(C / "toolchain/stack-linker-session")
    linker_launch_contract = {"argv": [lt], "executable": lt, "cwd": str(C), "env": {"PATH": ""},
                              "basis": "pinned_original_builder_source", "runtime_observed": False}
    need(lp["name"] == "link" and type(lp["exit_code"]) is int and lp["exit_code"] == 0
         and lp["started"] is True and lp["stdout_EOF"] is True and lp["stderr_EOF"] is True
         and not lp.get("timed_out", False), "complete original linker terminal state")
    need(pin(link) == {"bytes": lp["input_bytes"], "sha256": lp["input_sha256"]}
         and len(link) <= M.LIMITS["link_bytes"], "all64 linker payload reconstructed")
    need(read({"path": str(C / "link.request.bin"), **pin(link)}) == link, "every original linker input byte")
    image = read(Q["native"])
    need(pin(image) == {"bytes": lp["stdout_bytes"], "sha256": lp["stdout_sha256"]}
         == {"bytes": J["native_bytes"], "sha256": J["native_sha256"]}, "complete image and stdout identity")
    need(image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", image, 16) == (2, 62)
         and len(image) <= M.LIMITS["image_bytes"], "original executable ELF and 16-MiB bound")
    need(read({"path": str(C / "link.stderr"), "bytes": lp["stderr_bytes"],
               "sha256": lp["stderr_sha256"]}) == b"", "whole original linker stderr")
    for name, row in (("stack-module-compiler", Q["compiler"]), ("stack-linker-session", Q["linker"])):
        tool = read(row)
        need(read({"path": str(C / "toolchain" / name), **pin(tool)}) == tool,
             "unchanged original tool snapshot")
    expected_products = [{"name": row["name"], "source": ident(row["original_source"]),
                          "object": ident(row["object"]), "stderr": ident(row["stderr"])} for row in units]
    need(product["units"] == expected_products and product["link_payload"] == pin(link),
         "every actual CI65 product equals independent full machine readback")
    need(source_summary == binding["source_summary"], "whole CI65 source summary recomputed independently")
    H = original_header_helper(supervisor_raw, SUPERVISOR)
    H.FRESH_STARTUP_FROZEN = fixed_header
    H.EXPECTED_FILES = {"PARENT_SOURCE.hepta": ident(fixed_header["header_parent_source"]),
                        "CANDIDATE_SOURCE.hepta": ident(fixed_header["header_candidate_source"]),
                        "page_stack_source.py": ident(fixed_header["header_source_derivation"])}
    startup = H.fresh_image_stack(read, Q, image, stack["maximum_path_bytes"], stack["required_stack_bytes"])
    actual_startup, actual_startup_raw = metadata(S["complete_current_image_startup_stack"],
                                                BUILD_ROOT / "COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json")
    need(actual_startup == startup and actual_startup_raw == encode(startup),
         "entire current startup proof independently re-executed and byte-identical")
    startup_row = put("COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json", encode(startup))
    ci_binding = {"schema": "heptatorch.current110.ci-machine64.actual65-binding.v1",
                  "execution_origin": ORIGIN, "report": report_row, "request": request_row,
                  "source_binding": S["source_binding"], "product_readback": S["product_readback"],
                  "executed_builder": builder_row, "executed_builder_relation": S["executed_builder_relation"],
                  "complete_input_readback": S["complete_input_readback"],
                  "complete_startup_proof": S["complete_current_image_startup_stack"],
                  "original_process_records": J["processes"], "runtime_observed_children": children,
                  "all120_original_watched_inputs": expected_watch, "all70_original_build_inputs": expected_build_inputs,
                  "all_canonical_input_versions": context["versions"],
                  "original_build_resource_policy": S["outer_resource_policy"],
                  "original_build_cgroup_verified_by_this_reader": False,
                  "historical_H_job_completion_claimed": False,
                  "original65_child_argv_cwd_env_runtime_observed": True,
                  "native_executed": False, "qualification": None}
    ci_binding_row = put("COMPLETE_CI65_ACTUAL_BINDING.json", encode(ci_binding))
    proof = {"schema": "heptatorch.current110.ci-machine64.complete-proof.v1",
             "execution_origin": ORIGIN, "source_index": Q["source_index"], "native": Q["native"],
             "original_build": Q["build"], "original_inspector": inspector_row,
             "executed_builder": builder_row, "original_limits": M.LIMITS,
             "units": units, "complete_stack": budget, "original_processes": J["processes"],
             "complete_link_payload": pin(link), "pinned_builder_linker_launch_contract": linker_launch_contract,
             "original65_child_argv_cwd_env_runtime_observed": True, "runtime_observed_children": children,
             "complete_ci65_binding": ci_binding_row, "complete_current_startup": startup,
             "all64_call_matrices_recomputed": True, "all64_machine_frames_decoded": True,
             "original_cold_resource_policy": S["outer_resource_policy"],
             "outer_cgroup_verified_by_this_reader": False,
             "historical_H_job_completion_claimed": False, "full_SOURCE_admission": None,
             "native_executed": False, "numerical_qualification": None}
    raw = encode(proof)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete proof compression is lossless")
    proof_pin = {"compressed": put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib", packed), "decoded": pin(raw)}
    E.recheck(context)
    for path, (row, before) in VERSIONS.items():
        _, after = E.read(Path(path), row)
        need(tuple(after) == before, "all newly observed CI metadata versions unchanged")
    R.update(status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY", source_index=Q["source_index"],
             native=Q["native"], original65=Q["build"], complete_ci65_binding=ci_binding_row,
             complete_current_image_startup_stack=startup_row, actual_ci65_report=report_row,
             expected_source_counts=expected_counts, source_summary=source_summary,
             whole_machine_counts=whole_counts, imported_call_occurrences=imported_calls,
             stack=stack, original_limits=M.LIMITS, complete_machine_proof=proof_pin,
             all110_files_fully_read=True, all65_products_fully_read=True,
             all64_call_matrices_recomputed=True, all64_machine_frames_decoded=True,
             whole_stack_longest_path_recomputed=True,
             image_headroom_bytes=M.LIMITS["image_bytes"] - len(image),
             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True,
             original65_process_records_fully_verified=True,
             original65_child_argv_cwd_env_basis="exact_new_CI65_runtime_observation_and_pinned_original_builder",
             original65_child_argv_cwd_env_runtime_observed=True,
             all_canonical_input_versions_unchanged=True, all_ci_metadata_versions_unchanged=True,
             observed_nice=os.getpriority(os.PRIO_PROCESS, 0),
             maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" else 1)
