#!/usr/bin/env python3
"""Fresh fixed tools, exact3204 baseline, and two independent bounded3205 cold builds."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON_PATH = ROOT / "tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"
COMMON = {"bytes":9237,"sha256":"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
PORTABLE = "tools/current_runtime/linker_image16_v1/portable.py"
INSPECTOR = "tools/stack_budget/inspect_stack.py"
PROCESS = "tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
BOOTSTRAP = "tools/current_runtime/rankn_toolchain/bootstrap.py"
INPUT32 = "tools/current_runtime/linker_input32_v1/build.py"
IMAGE16 = "tools/current_runtime/linker_image16_v1/build.py"
UPSTREAM = "f33d8da316de8fdf27b504371f1a5310997ff548"


def load_common():
    raw = COMMON_PATH.read_bytes()
    if dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != COMMON:
        raise ValueError("exact original source-validation custody helper")
    spec = importlib.util.spec_from_file_location("smallreduce_cold_custody", COMMON_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.need(module.read(COMMON_PATH)[0] == raw, "complete helper reread")
    return module


def derived_code(C, module, raw, filename):
    tree = ast.parse(raw, filename=filename)
    names = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    C.need(not any(isinstance(node, ast.ClassDef) for node in tree.body), "original derived builder has no classes")
    compiled = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    expected = {item.co_name: item for item in compiled.co_consts
                if isinstance(item, types.CodeType) and item.co_name in names}
    actual = {name: value for name, value in vars(module).items()
              if isinstance(value, types.FunctionType) and value.__module__ == module.__name__}
    C.need(set(expected) == set(actual) == names, "complete actual original derived function census")
    proof = {}
    for name in sorted(names):
        wanted = C.code_value(expected[name])
        C.need(C.code_value(actual[name].__code__) == wanted, "actual complete derived19-field code " + name)
        proof[name] = wanted
    return proof


def original_host_input(C, custody, rows, path, expected):
    """Retain the original bootstrap host-file rule, including legitimate hard links."""
    C.need(path.is_absolute() and path == path.resolve(strict=True), "canonical original host input")
    before = path.lstat()
    C.need(stat.S_ISREG(before.st_mode) and before.st_nlink >= 1, "original regular host input")
    raw = path.read_bytes()
    after = path.lstat()
    physical = {key: getattr(before, key) for key in C.PHYSICAL_FIELDS}
    C.need(physical == {key: getattr(after, key) for key in C.PHYSICAL_FIELDS}
           and len(raw) == before.st_size, "stable entire original host input")
    C.need(C.identity(raw) == {key: expected[key] for key in ("bytes", "sha256")}
           and stat.S_IMODE(before.st_mode) == expected["mode"], "whole original host identity and mode")
    snapshot = custody.snapshots / (expected["sha256"] + ".bin")
    if not snapshot.exists():
        with snapshot.open("xb") as stream:
            stream.write(raw)
        snapshot.chmod(0o400)
    copied, copied_physical = C.read(snapshot)
    C.need(copied == raw and stat.S_IMODE(copied_physical["st_mode"]) == 0o400,
           "entire original host snapshot")
    row = dict(identity=C.identity(raw), physical=physical, snapshot=str(snapshot.relative_to(custody.root)))
    C.need(rows.setdefault(str(path), row) == row, "original host physical identity unchanged")
    return raw


def bind_report_inputs(C, custody, report, roots, host_paths, host_rows, with_mode):
    C.need(type(report["inputs"]) is dict, "complete actual input map")
    for label, expected in sorted(report["inputs"].items()):
        path = Path(label)
        C.need(path.is_absolute() and path == path.resolve(strict=True)
               and (any(path.is_relative_to(root) for root in roots) or path in host_paths),
               "explicit original input role without guessed path translation")
        fields = {"bytes", "sha256", "mode"} if with_mode else {"bytes", "sha256"}
        C.need(set(expected) == fields and type(expected["bytes"]) is int
               and type(expected["sha256"]) is str
               and (not with_mode or type(expected["mode"]) is int),
               "exact actual input identity field types")
        if path in host_paths:
            C.need(with_mode, "original host inputs have the original three-field report")
            original_host_input(C, custody, host_rows, path, expected)
        else:
            custody.bind(path, {key: expected[key] for key in ("bytes", "sha256")})
            if with_mode:
                C.need(stat.S_IMODE(C.read(path)[1]["st_mode"]) == expected["mode"],
                       "original executed input mode preserved")
    return len(report["inputs"])


def tool_reports(C, custody, root, kind, roots, host_paths, host_rows, contract):
    raw = custody.bind(root / "build.json")
    report = C.parse(raw)
    expected = contract["tool_statuses"][kind]
    C.need(report["schema"] == expected["schema"] and report["status"] == expected["status"]
           and report["all_inputs_unchanged"] is True and report["upstream_commit"] == UPSTREAM,
           "entire actual successful original tool report")
    bind_report_inputs(C, custody, report, roots, host_paths, host_rows, True)
    if kind == "bootstrap":
        labels = ["seed", "capacity-source", "capacity-packer", "capacity-native", "capacity-controls",
                  "module-compiler-source", "module-linker-source", "modules-native", "owned-native",
                  "sessions-native", "stack-native", "entropy-native"]
        C.need([row["label"] for row in report["processes"]] == labels
               and report["original_capacity_controls"] == 16
               and report["native_application_built"] is False
               and report["native_application_executed"] is False
               and report["runtime_qualified"] is False, "all original bootstrap stages and scope")
        for row in report["processes"]:
            C.need(row["returncode"] == 0 and row["both_stream_eof"] is True
                   and row["timed_out"] is False and row["timeout_seconds"] == 600,
                   "whole actual original600-second phase")
            C.need(C.parse(custody.bind(root / "processes" / (row["label"] + ".json"))) == row,
                   "whole original bootstrap phase receipt")
            for channel in ("stdout", "stderr"):
                data = custody.bind(root / "processes" / (row["label"] + "." + channel + ".bin"))
                C.need(C.identity(data) == dict(bytes=row[channel + "_bytes"], sha256=row[channel + "_sha256"]),
                       "whole original bootstrap phase stream")
                if channel == "stderr":
                    C.need(data == b"", "original empty bootstrap stderr")
        capacity = C.parse(custody.bind(root / "hepta-capacity-review/summary.json"))
        full_capacity = C.parse(custody.bind(root / "hepta-capacity-review/boundary-results.json"))
        C.need(capacity["pass"] is True and capacity["passed"] == capacity["total"] == 16
               and full_capacity["pass"] is True and full_capacity["passed"] == full_capacity["total"] == 16
               and len(full_capacity["cases"]) == 16 and all(row["pass"] is True for row in full_capacity["cases"]),
               "all original sixteen compiler capacity controls retained")
        for name, fact in report["tools"].items():
            C.need(set(fact) == {"path", "bytes", "sha256", "mode"}, "complete actual tool identity")
            path = Path(fact["path"])
            C.need(path.is_relative_to(root), "freshly built actual tool belongs to this bootstrap")
            data = custody.bind(path, {key: fact[key] for key in ("bytes", "sha256")})
            C.need(stat.S_IMODE(C.read(path)[1]["st_mode"]) == fact["mode"]
                   and data.startswith(b"\x7fELF"), "whole actual bootstrap executable")
    else:
        C.need([row["name"] for row in report["processes"]]
               == ["compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy"],
               "all four complete original tool children")
        for row in report["processes"]:
            C.need(row["started"] is True and row["exit_code"] == 0
                   and row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["timed_out"] is False,
                   "whole successful actual original tool child")
            directory = root / row["name"]
            data = custody.bind(directory / "input.bin")
            C.need(C.identity(data) == dict(bytes=row["stdin_bytes"], sha256=row["stdin_sha256"]),
                   "whole original child input")
            for channel in ("stdout", "stderr"):
                data = custody.bind(directory / (channel + ".bin"))
                C.need(C.identity(data) == dict(bytes=row[channel + "_bytes"], sha256=row[channel + "_sha256"]),
                       "whole original child stream")
                if channel == "stderr":
                    C.need(data == b"", "original empty child stderr")
        C.need(report["application_executed"] is False and report["candidate_executed"] is False
               and report["acceptance_qualified"] is False
               and report["input_bytes"] == 32 << 20 and report["stack_bytes"] == 8 << 20,
               "original tool scope and resource limits")
        product = root / ("generator-session-linker32" if kind == "input32" else "generator-session-linker-image16")
        data = custody.bind(product)
        C.need(type(report["native_bytes"]) is int and report["native_bytes"] > 0
               and C.identity(data) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
               and report["native_sha256"] == expected["native_sha256"],
               "whole actual declared tool product and original fixed digest")
        if "native" in expected:
            C.need(C.identity(data) == expected["native"], "complete independently recorded tool identity")
        if kind == "image16":
            C.need(report["native_identity_locked"] is True and report["application_image_limit"] == 16 << 20
                   and report["workspace_bytes"] == 32 << 20,
                   "original independently locked image16 tool")
            snapshots = report["complete_input_snapshots"]
            C.need(set(snapshots) == set(report["inputs"]), "all original tool input snapshots")
            for name, item in snapshots.items():
                wanted = report["inputs"][name]
                C.need(set(item) == {"path", "bytes", "sha256", "mode"}
                       and {key: item[key] for key in wanted} == wanted
                       and item["path"] == "input-snapshots/" + wanted["sha256"] + ".bin",
                       "exact original snapshot and original mode record")
                path = root / item["path"]
                copied = custody.bind(path, {key: wanted[key] for key in ("bytes", "sha256")})
                C.need(copied == C.read(Path(name))[0]
                       and stat.S_IMODE(C.read(path)[1]["st_mode"]) == 0o400,
                       "every entire original read-only snapshot")
    return report


def partition_readback(C, custody, directory, runtime, baseline, builder, expected_source, expected_functions):
    manifest_raw = custody.bind(directory / "manifest.json")
    manifest = C.parse(manifest_raw)
    def bound(path, expected=None):
        raw = custody.bind(path)
        C.need(expected is None or C.identity(raw)["sha256"] == expected, "whole original partition input")
        return raw
    source, units, summary = builder.check_sources(manifest, directory, bound)
    C.need(source == custody.bind(runtime) and C.identity(source) == expected_source
           and summary["functions"] == expected_functions, "entire actual partition source and original unit gate")
    inputs = {}
    for path in (baseline / PARTITION,
                 baseline / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
                 runtime, baseline / "tools/current_runtime/source/units/rng03.hepta",
                 baseline / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"):
        inputs[str(path)] = C.identity(custody.bind(path))["sha256"]
    expected = dict(schema="heptatorch.complete-runtime-partition.v1", status="SOURCE_CHECKED_NATIVE_NOT_RUN",
                    **summary, manifest_sha256=C.identity(manifest_raw)["sha256"],
                    compiler_executed=False, runtime_executed=False, original_unit_pins_reproduced=False,
                    inputs=inputs)
    report = C.parse(custody.bind(directory / "partition.json"))
    C.need(report == expected, "entire original partition report including five original string-valued input pins")
    expected_paths = {"manifest.json", "runtime.hepta", "partition.json"}
    expected_paths.update(entry["path"] for entry, _, _ in units)
    actual = set()
    for path in directory.rglob("*"):
        C.need(not path.is_symlink(), "no partition output symlink")
        if path.is_file():
            actual.add(path.relative_to(directory).as_posix())
        else:
            C.need(path.is_dir(), "no special partition output")
    C.need(actual == expected_paths, "all original partition files retained")
    return report


def native_readback(C, custody, root, partition, builder, inspector, contract, expected_source, expected_functions):
    raw = custody.bind(root / "build.json")
    report = C.parse(raw)
    C.need(report["schema"] == "heptatorch.complete-runtime-build.v1"
           and report["status"] == "PASS_NATIVE_BUILD_ONLY"
           and report["all_inputs_unchanged"] is True
           and report["limits"] == builder.LIMITS == contract["native_limits"]
           and report["compiler_sha256"] == contract["compiler"]["sha256"]
           and report["linker_sha256"] == contract["linker"]["sha256"]
           and report["stack_inspector_sha256"] == contract["stack_inspector_sha256"]
           and report["link_exit"] == 0 and report["native_basename"] == "heptatorch"
           and all(report[key] is False for key in
                   ("objects_reused", "historical_runtime_executed", "result_executable_executed",
                    "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")),
           "complete actual original native-build predicates and scope")
    manifest_raw = custody.bind(partition / "manifest.json")
    manifest = C.parse(manifest_raw)
    def bound(path, expected=None):
        data = custody.bind(path)
        if expected is not None:
            C.need(C.identity(data)["sha256"] == expected, "whole original builder source pin")
        return data
    source, units, summary = builder.check_sources(manifest, partition, bound)
    C.need(C.identity(source) == expected_source and summary["functions"] == expected_functions
           and report["manifest_sha256"] == C.identity(manifest_raw)["sha256"]
           and report["profile"] == manifest["name"]
           and all(report[key] == value for key, value in summary.items()),
           "whole original source/module/ABI gate replay on actual build")
    C.need(len(report["units"]) == len(units) and len(report["processes"]) == len(units) + 1,
           "all actual compiler and linker children")
    products = {"manifest.json": manifest_raw, "runtime.hepta": source}
    C.need(custody.bind(root / "manifest.json") == manifest_raw
           and custody.bind(root / "runtime.hepta") == source, "whole built source copies")
    objects, views = [], []
    for (entry, unit_source, parsed), unit_report, child in zip(units, report["units"], report["processes"][:-1]):
        name = entry["name"]
        C.need(custody.bind(root / (name + ".hepta")) == unit_source, "whole actual unit source")
        obj = custody.bind(root / (name + ".o"))
        C.need(len(obj) >= 64 and obj[:6] == b"\x7fELF\x02\x01"
               and struct.unpack_from("<H", obj, 16)[0] == 1
               and struct.unpack_from("<H", obj, 18)[0] == 62
               and len(obj) <= builder.LIMITS["object_bytes"], "complete actual original relocatable ELF")
        wanted = dict(name=name, source_sha256=C.identity(unit_source)["sha256"],
                      object_sha256=C.identity(obj)["sha256"], object_bytes=len(obj),
                      functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                      compiler_exit=0, compiler_stderr_bytes=0)
        C.need(unit_report == wanted, "entire original per-unit build record")
        C.need(child["name"] == name and child["input_bytes"] == len(unit_source)
               and child["input_sha256"] == C.identity(unit_source)["sha256"]
               and child["stdout_bytes"] == len(obj) and child["stdout_sha256"] == C.identity(obj)["sha256"],
               "complete actual compiler stdin/stdout")
        stderr = custody.bind(root / (name + ".stderr"))
        C.need(stderr == b"" and child["stderr_bytes"] == 0
               and child["stderr_sha256"] == C.identity(stderr)["sha256"], "whole compiler stderr")
        products.update({name + ".hepta": unit_source, name + ".o": obj, name + ".stderr": stderr})
        objects.append(obj)
        views.append(inspector.inspect(unit_source, obj))
    for child in report["processes"]:
        C.need(child["started"] is True and child["exit_code"] == 0
               and child["stdout_EOF"] is True and child["stderr_EOF"] is True
               and not child.get("timed_out"), "original successful complete native child")
    budget = inspector.longest(views)
    C.need(report["stack"] == {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
           and budget["maximum_path_bytes"] <= builder.LIMITS["stack_path_bytes"],
           "every original source edge and decoded native stack frame")
    request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    C.need(custody.bind(root / "link.request.bin") == request
           and len(request) <= builder.LIMITS["link_bytes"], "entire original linker request and all objects")
    native = custody.bind(root / "heptatorch")
    C.need(len(native) >= 64 and native[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", native, 16)[0] == 2 and struct.unpack_from("<H", native, 18)[0] == 62
           and C.identity(native) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
           and len(native) <= builder.LIMITS["image_bytes"]
           and stat.S_IMODE(C.read(root / "heptatorch")[1]["st_mode"]) == 0o500,
           "entire actual original-format image16 executable")
    child = report["processes"][-1]
    stderr = custody.bind(root / "link.stderr")
    C.need(child["name"] == "link" and child["input_bytes"] == len(request)
           and child["input_sha256"] == C.identity(request)["sha256"]
           and child["stdout_bytes"] == len(native) and child["stdout_sha256"] == C.identity(native)["sha256"]
           and child["stderr_bytes"] == 0 and child["stderr_sha256"] == C.identity(b"")["sha256"]
           and stderr == b"", "whole actual linker input/output/error channels")
    products.update({"link.request.bin": request, "link.stderr": stderr, "heptatorch": native})
    for name, expected in (("stack-module-compiler", contract["compiler"]), ("stack-linker-session", contract["linker"])):
        path = root / "toolchain" / name
        data = custody.bind(path, expected)
        C.need(stat.S_IMODE(C.read(path)[1]["st_mode"]) == 0o500, "original readonly executable tool snapshot")
        products["toolchain/" + name] = data
    actual_files = set()
    for path in root.rglob("*"):
        C.need(not path.is_symlink(), "no native product symlink")
        if path.is_file():
            actual_files.add(path.relative_to(root).as_posix())
        else:
            C.need(path.is_dir(), "no special native output")
    C.need(actual_files == set(products) | {"build.json"} and len(products) == 3 * len(units) + 7,
           "all actual native output files accounted for")
    return report, products, views


def main():
    C = load_common()
    C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "actual isolated CPython3.12 cold gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("baseline", "upstream", "source-evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    baseline, upstream, source_evidence = [getattr(args, name).resolve(strict=True)
                                           for name in ("baseline", "upstream", "source_evidence")]
    output = args.output.resolve()
    C.need(not any(output.is_relative_to(root) for root in (baseline, upstream, ROOT, source_evidence)),
           "fresh cold root outside original inputs")
    output.mkdir(parents=True, exist_ok=False)
    custody = C.Custody(output)
    host_rows = {}
    result = dict(schema="heptatorch.current-f32-opcode69-view.cold-validation.v1",
                  status="FAIL_COLD_VALIDATION", native_application_executed=False,
                  Torch_executed=False, runtime_qualified=False, numerical_qualified=False,
                  previous_qualification_transferred=False, qualification="HOLD",
                  full_pytorch_rewrite_complete=False)
    try:
        contract = C.parse(custody.bind(HERE / "contract.json"))
        C.need(contract["schema"] == "heptatorch.current-f32-opcode69-view.cold-contract.v1"
               and contract["qualification"] == "HOLD"
               and contract["candidate_sha256"] is None
               and contract["candidate_units"] is None
               and contract["native_application_executed"] is False
               and contract["Torch_executed"] is False
               and set(contract["local_inputs"]) ==
                   {"cold.py", "seal.py", "fixed-inputs.json", "source-provenance.json", "README.md"}
               and len(contract["current_inputs"]) == 32, "complete explicit cold-only contract")
        for name, fact in sorted(contract["local_inputs"].items()):
            custody.bind(HERE / name, fact)
        fixed = C.parse(custody.bind(HERE / "fixed-inputs.json"))
        C.need(fixed["schema"] == "heptatorch.current-f32-small-reduce.cold-fixed-inputs.v1"
               and fixed["commit"] == contract["baseline_commit"]
               == "efc7dff6c52bcc0021f2aaa618b54f226c55f02d"
               and len(fixed["files"]) == contract["fixed_baseline_files"] == 625,
               "fixed complete baseline source inventory")
        for relative, fact in fixed["files"].items():
            path = Path(relative)
            C.need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
                   "canonical fixed source path")
            custody.bind(baseline / path, fact)
        for relative, fact in contract["current_inputs"].items():
            custody.bind(ROOT / relative, fact)
        supervisor, supervisor_code = C.load_actual(baseline / PROCESS, "smallreduce_cold_original_process",
                                                     fixed["files"][PROCESS])
        for label, root, commit in (("fixed-main", baseline, fixed["commit"]), ("fixed-Hepta", upstream, UPSTREAM)):
            C.stage(supervisor, root, output, label, ["/usr/bin/git", "rev-parse", "HEAD"], 20)
            C.need(C.read(output / "processes" / label / "runner.stdout")[0] == (commit + "\n").encode(),
                   "actual fixed source checkout")
        source_report = C.parse(custody.bind(source_evidence / "validation.json"))
        C.need(source_report["status"] == "PASS_FRESH_EXACT3204_THROUGH_OPCODE69_VIEW3206_SOURCE_ONLY"
               and source_report["qualification"] == "HOLD"
               and source_report["complete_original_source_stages_reexecuted"] is True
               and source_report["complete_opcode69_source_stage_reexecuted"] is True,
               "complete actual preceding source gate")
        for path, row in source_report["original_input_custody"].items():
            raw = custody.bind(Path(path), row["identity"])
            C.need(C.read(Path(path))[1] == row["physical"]
                   and C.read(source_evidence / row["snapshot"])[0] == raw
                   and stat.S_IMODE(C.read(source_evidence / row["snapshot"])[1]["st_mode"]) == 0o400,
                   "whole actual preceding original source custody")
        producer_path = ROOT / "tools/current_runtime/current_f32_small_reduce_order_v1/compose.py"
        producer, producer_code = C.load_actual(producer_path, "smallreduce_cold_actual_source",
                                                contract["current_inputs"][str(producer_path.relative_to(ROOT))])
        candidate, parent, candidate_proof = producer.compose(source_evidence / "current3204/aggregate.hepta")
        C.need(candidate == custody.bind(source_evidence / "candidate3205/aggregate.hepta")
               and parent == custody.bind(source_evidence / "candidate3205/parent3204.hepta")
               and candidate_proof == source_report["complete_bounded3205_admission"]
               == C.parse(custody.bind(source_evidence / "candidate3205/source-admission.json")),
               "whole actual constructor source and entire original source proof reproduced")
        bridge_path = ROOT / "tools/current_runtime/current_f32_opcode69_view_v1/compose.py"
        bridge, bridge_code = C.load_actual(bridge_path, "opcode69_cold_actual_source",
                                            contract["current_inputs"][str(bridge_path.relative_to(ROOT))])
        view, retained_candidate, view_proof = bridge.compose(source_evidence / "candidate3205/aggregate.hepta")
        C.need(retained_candidate == candidate
               and retained_candidate == custody.bind(source_evidence / "candidate3206/parent3205.hepta")
               and view == custody.bind(source_evidence / "candidate3206/aggregate.hepta")
               and view_proof == source_report["complete_opcode69_view3206_admission"]
               == C.parse(custody.bind(source_evidence / "candidate3206/source-admission.json")),
               "whole actual bridge source and complete strict new admission reproduced")
        candidate = view
        parent_fact, candidate_fact = C.identity(parent), C.identity(candidate)
        C.need(parent_fact == contract["parent_source"] and candidate_fact == contract["candidate_source"],
               "exact actual original3204 parent and fixed3206 whole candidate")
        python = [sys.executable, "-I", "-S", "-B"]
        C.stage(supervisor, baseline, output, "bootstrap",
                python + [str(baseline / BOOTSTRAP), "--upstream", str(upstream),
                          "--output", str(output / "toolchain")], contract["supervision_seconds"]["bootstrap"])
        host_paths = {Path(sys.executable).resolve(strict=True)}
        for name in ("git", "ld", "bash", "sha256sum", "cmp"):
            path = shutil.which(name, path=os.defpath)
            C.need(path is not None, "original fixed bootstrap host tool")
            host_paths.add(Path(path).resolve(strict=True))
        roots = (baseline, upstream, output)
        bootstrap = tool_reports(C, custody, output / "toolchain", "bootstrap", roots, host_paths, host_rows, contract)
        stack_build = output / "toolchain/hepta-stack-budget"
        tool_records = {"bootstrap": bootstrap}
        for kind, script in (("input32", INPUT32), ("image16", IMAGE16)):
            C.stage(supervisor, baseline, output, kind,
                    python + [str(baseline / script), "--upstream", str(upstream),
                              "--stack-build", str(stack_build), "--output", str(output / kind)],
                    contract["supervision_seconds"][kind])
            tool_records[kind] = tool_reports(C, custody, output / kind, kind, roots, host_paths, host_rows, contract)
        compiler = stack_build / "native/stack-module-compiler"
        linker = output / "image16/generator-session-linker-image16"
        custody.bind(compiler, contract["compiler"])
        custody.bind(linker, contract["linker"])
        wrapper, wrapper_code = C.load_actual(baseline / PORTABLE, "smallreduce_original_image16_wrapper",
                                              fixed["files"][PORTABLE])
        builder, derived, derivation = wrapper.module()
        builder_code = derived_code(C, builder, derived,
                                    str(baseline / "tools/current_runtime/linker_input32_v1/portable.py")
                                    + ":explicit-image16-linker")
        C.dump(output / "actual-portable-code.json",
               dict(wrapper=wrapper_code, complete_actual_derived_code=builder_code, derivation=derivation))
        with (output / "derived-portable.py").open("xb") as stream:
            stream.write(derived)
        inspector, inspector_code = C.load_actual(baseline / INSPECTOR, "smallreduce_original_stack_inspector",
                                                  fixed["files"][INSPECTOR])
        result["actual_original_CodeType"] = dict(supervisor=supervisor_code, producer=producer_code,
                                                   bridge_producer=bridge_code, inspector=inspector_code)
        old_build = C.parse(custody.bind(baseline / "reports/rankn_leaf_matmul_ad3204_v4/cold-first-build.json"))
        paired = C.parse(custody.bind(baseline / "reports/rankn_leaf_matmul_ad3204_v4/paired-cold.json"))
        partitions, partition_reports = {}, {}
        for name, source, prefix, profile in (
            ("parent", source_evidence / "current3204/aggregate.hepta", "ranknmmad3204", "rankn-leaf-matmul-ad3204-v4"),
            ("candidate", source_evidence / "candidate3206/aggregate.hepta", "f32view3206", "current-f32-opcode69-view3206-v1")):
            partition = output / ("partition-" + name)
            C.stage(supervisor, baseline, output, "partition-" + name,
                    python + [str(baseline / PARTITION), "--runtime", str(source),
                              "--rng", str(baseline / "tools/current_runtime/source/units/rng03.hepta"),
                              "--owners", str(baseline / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"),
                              "--prefix", prefix, "--name", profile, "--output", str(partition)],
                    contract["supervision_seconds"]["partition"])
            manifest_raw = custody.bind(partition / "manifest.json")
            if name == "parent":
                C.need(C.identity(manifest_raw) == paired["all_artifacts"]["manifest.json"],
                       "entire original3204 manifest reproduced without changing its expectations")
            partition_reports[name] = partition_readback(
                C, custody, partition, source, baseline, builder,
                parent_fact if name == "parent" else candidate_fact, 3204 if name == "parent" else 3206)
            partitions[name] = partition
        all_builds, product_sets = {}, {}
        for label, kind, functions, fact in (
            ("parent", "parent", 3204, parent_fact),
            ("candidate-a", "candidate", 3206, candidate_fact),
            ("candidate-b", "candidate", 3206, candidate_fact)):
            destination = output / ("native-" + label)
            C.stage(supervisor, baseline, output, "native-" + label,
                    python + [str(baseline / PORTABLE), "--manifest", str(partitions[kind] / "manifest.json"),
                              "--source-root", str(partitions[kind]), "--compiler", str(compiler),
                              "--linker", str(linker), "--output", str(destination)], 1800)
            report, products, views = native_readback(C, custody, destination, partitions[kind], builder,
                                                       inspector, contract, fact, functions)
            C.need(report["linker_image16_derivation"] == derivation, "whole actual derived builder proof")
            bind_report_inputs(C, custody, report, roots, host_paths, host_rows, False)
            C.dump(output / ("complete-native-stack-" + label + ".json"), views)
            if label == "parent":
                C.need({name: C.identity(raw) for name, raw in products.items()} == paired["all_artifacts"]
                       and len(products) == paired["artifact_count"] == 187,
                       "all187 historical original3204 products reproduced from actual source")
                C.need(report["units"] == old_build["units"] and report["stack"] == old_build["stack"],
                       "all original60 objects and decoded native stack agree")
            all_builds[label], product_sets[label] = report, products
        first, second = all_builds["candidate-a"], all_builds["candidate-b"]
        C.need({key: value for key, value in first.items() if key != "processes"}
               == {key: value for key, value in second.items() if key != "processes"},
               "all actual cold report fields except independently timed process observations agree")
        C.need(set(product_sets["candidate-a"]) == set(product_sets["candidate-b"]), "complete paired product census")
        pairs = {}
        for name, raw in product_sets["candidate-a"].items():
            other = product_sets["candidate-b"][name]
            left_path, right_path = output / "native-candidate-a" / name, output / "native-candidate-b" / name
            left, right = C.read(left_path), C.read(right_path)
            C.need(raw == other == left[0] == right[0]
                   and (left[1]["st_dev"], left[1]["st_ino"]) != (right[1]["st_dev"], right[1]["st_ino"]),
                   "whole independently built paired bytes and distinct physical files")
            pairs[name] = dict(identity=C.identity(raw), first_physical=left[1], second_physical=right[1])
        for name, row in list(host_rows.items()):
            original_host_input(C, custody, host_rows, Path(name),
                                dict(**row["identity"], mode=stat.S_IMODE(row["physical"]["st_mode"])))
        result.update(status="PASS_FRESH_PARENT3204_AND_PAIRED3206_NATIVE_BUILD_ONLY",
                      parent_source=parent_fact, source=candidate_fact,
                      parent_native=paired["native"], native=dict(bytes=first["native_bytes"], sha256=first["native_sha256"]),
                      candidate_units=first["units_planned"], actual_candidate_products=len(pairs),
                      complete_tool_reports=tool_records, complete_partition_reports=partition_reports,
                      complete_native_build_reports=all_builds, original_host_input_custody=dict(sorted(host_rows.items())),
                      paired_actual_products=pairs, original_input_custody=custody.unchanged())
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        result["captured_input_custody"] = dict(sorted(custody.rows.items()))
        result["captured_host_input_custody"] = dict(sorted(host_rows.items()))
        result["actual_outer_process_receipts"] = {
            path.parent.name: C.parse(C.read(path)[0])
            for path in sorted((output / "processes").glob("*/runner.json"))}
        C.dump(output / "cold-validation.json", result)
        print(json.dumps({key: result[key] for key in
                          ("schema", "status", "qualification", "native_application_executed", "Torch_executed")}),
              flush=True)


if __name__ == "__main__":
    main()
