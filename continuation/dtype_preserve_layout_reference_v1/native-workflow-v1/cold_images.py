#!/usr/bin/env python3
"""One prior raw-store image and two canonical Bool plus metadata-Owner cold53 images; compile-only evidence."""
import argparse
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

PREFIX = "continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/"
CORE_INPUT = {
    "path": "continuation/dtype_metadata_readonly_owner_v1/input.json",
    "blob_sha": "459524f14b1990f97de1dcc1428c41c322a345f5",
    "bytes": 50250,
    "sha256": "62ee605117d35361338b75d1820f5f593c7dd7a36af0114e2338c0bccaccc53d"
}
CORE_APPLY = {
    "path": "continuation/dtype_metadata_readonly_owner_v1/apply_repair.py",
    "blob_sha": "76045fb963d3a133a2174e4708dc5fe2e53624f8",
    "bytes": 39144,
    "sha256": "eb48cb372fdd15328de6d7eb66c46a49feb90e13d7e6b9f6981ac43bd47627f7"
}
SUPERVISOR = {
    "path": "tests/current_runtime_process.py",
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
}
ORIGINAL_COLD = {
    "path": "continuation/i64_incremental_native_v1/qualify_two_cold.py",
    "blob_sha": "560bddc07fac9f45443c80d45cce64571316446d",
    "bytes": 18890,
    "sha256": "fabd2eb636011991df49b67f070a52be4685d2ebed4310cd7dfb14e12ae9ea9b"
}
STAGES = ("prior-raw", "candidate-a", "candidate-b")


def bootstrap(args):
    root, path = Path(args.repository).absolute(), Path(args.input).absolute()
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("whole caller-bound workflow input")
    W = json.loads(raw)
    program = root / CORE_APPLY["path"]
    body = program.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if actual != {key: CORE_APPLY[key] for key in actual}:
        raise ValueError("whole unchanged core source verifier")
    A = types.ModuleType("clone_triple_cold_core")
    A.__file__ = str(program)
    exec(compile(body, str(program), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    _, I = A.bind_input(root, root / CORE_INPUT["path"], CORE_INPUT["sha256"],
                        "apply", custody, program)
    A.need(path == root / PREFIX / "workflow-input.json" and Path.cwd() == root
           and W["schema"] == "heptatorch.dtype-preserve-layout.native-workflow-input.v1"
           and A.same(A.decode(custody.read(path)), W)
           and A.same(W["core_input"], CORE_INPUT)
           and A.same(W["core_program"], CORE_APPLY),
           "complete explicit same-job clone workflow/core source binding")
    own = W["programs"]["cold"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete cold entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    custody.read(root / ORIGINAL_COLD["path"], ORIGINAL_COLD, 1 << 20)
    custody.read(root / SUPERVISOR["path"], SUPERVISOR, 1 << 20)
    return A, custody, root, W, I


def source_state(A, custody, repository, I, repair):
    repair = Path(repair).absolute()
    report_raw = custody.read(repair / "REPORT.json", limit=64 << 20)
    report = A.decode(report_raw)
    parent = Path(report["parent_source"])
    original_client = Path(report["parent_client14"])
    candidate, client = repair / "candidate", repair / "client14"
    expected = A.verify_candidate(repository, I, parent, original_client, candidate, client, custody)
    A.need(set(report) == set(expected) | {"complete_input_custody",
           "all_input_bytes_and_nine_fields_unchanged"}, "exact source report schema")
    A.need(all(A.same(report[key], value) for key, value in expected.items())
           and report["all_input_bytes_and_nine_fields_unchanged"] is True, "complete actual source binding")
    for path, fact in report["complete_input_custody"].items():
        A.need(path == fact["path"], "original source custody path")
        custody.read(Path(path), fact["identity"])
        A.need(A.same(custody.files[path], fact), "original source physical custody")
    C = A.decode(custody.read(repository / I["original_contract"]["path"], I["original_contract"]))
    return C, candidate, client, expected, dict(path=str(repair / "REPORT.json"), **A.identity(report_raw))

def run_process(A, custody, supervisor, argv, directory, seconds, cwd, allowed_exits, empty_stderr):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = supervisor.execute(argv, directory, seconds, cwd=cwd, mirror_stderr=False)
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    A.need(A.same(value, returned), "entire original supervisor return and saved receipt")
    A.need(value["argv"] == [str(x) for x in argv] and type(value["timeout_seconds"]) is int
           and value["timeout_seconds"] == seconds and value["started"] is True,
           "exact supervised command and original timeout")
    A.need(value["stdout_EOF"] is True and value["stderr_EOF"] is True
           and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
           and not value.get("timed_out") and not value.get("execution_error")
           and not value["cleanup_errors"] and not value["terminated_process_groups"]
           and not value["running_descendants_after_cleanup"], "stopped complete child and exact cleanup")
    A.need(type(value["exit_code"]) is int and value["exit_code"] in allowed_exits,
           "original child exit rule")
    A.need(type(value["pid"]) is int and value["pid"] > 0
           and any(row["pid"] == value["pid"] and type(row["start_ticks"]) is int
                   for row in value["tracked_processes"]), "actual original runner incarnation")
    streams = {}
    for role in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + role),
            dict(bytes=value[role + "_bytes"], sha256=value[role + "_sha256"]), 64 << 20)
        streams[role] = dict(path=str(directory / ("runner." + role)), **A.identity(data))
    mirror_raw = custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
    A.need(mirror_raw == custody.read(directory / "runner.stdout"), "complete original mirrored stdout")
    if empty_stderr:
        A.need(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams)

def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key, value in C["build_counts"].items():
        A.need(type(B[key]) is int and B[key] == value, "all fixed build counts")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source70"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source70"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source70"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 52
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all52 units in exact original order")
    A.need(len(B["processes"]) == 53
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all53 original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all53 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 52, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 56, "all56 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(C["counts"], external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all53_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=52 - len(changed_units),
                all_current_source_external_relocations_exact=True, all56_whole_products_read=True,
                native_qualification=False)

def all_output_files(A, custody, root):
    names = A.inventory(root)
    result, total = {}, 0
    for name in names:
        data = custody.read(root / name, limit=64 << 20)
        total += len(data)
        A.need(total <= 1 << 30, "new controller whole retained output budget")
        result[name] = dict(path=str(root / name), **A.identity(data))
    A.need(A.inventory(root) == names, "stable complete original output roster")
    return dict(files=result, file_count=len(result), bytes=total,
                controller_budget_bytes=1 << 30, controller_file_budget_bytes=64 << 20,
                original_worker_limits_unchanged=True)


def build_specs(A, C, source_report):
    A.need(C["counts"]["external_calls"] == source_report["original_counts"]["external_calls"] == 22154
           and source_report["external_source_call_sites"] == 22179
           and source_report["added_calls"] == 2 and source_report["added_functions"] == 0
           and source_report["aggregate_added_calls"] == 0
           and source_report["changed_owner_units"] == ["scan3920v1_08", "owners"]
           and source_report["preserved_joint_owner_units"] == list(A.CURRENT_UNITS)
           and source_report["original_canonical_store_restored"] is True
           and source_report["full_canonical91b7_runtime_preserved"] is True
           and source_report["metadata_owner_scope_expanded_only_as_declared"] is True,
           "canonical Bool aggregate and exact metadata Owner successor; original counts retained separately")
    prior = dict(after_source70=source_report["before_source70"], external_call_sites=22177)
    candidate = dict(after_source70=source_report["after_source70"], external_call_sites=22179)
    return {"prior-raw": prior, "candidate-a": candidate, "candidate-b": candidate}


def compare_builds(A, custody, C, builds):
    A.need(len(builds) == 3 and [row["label"] for row in builds] == list(STAGES),
           "all three actual cold image groups")
    prior, left, right = [row["complete_build"] for row in builds]
    A.need(prior["unchanged_object_count"] == left["unchanged_object_count"]
           == right["unchanged_object_count"] == 48
           and set(prior["products"]) == set(left["products"]) == set(right["products"]),
           "all48 unchanged original objects and three complete56-product rosters")
    objects = sorted(name for name in prior["products"] if name.endswith(".o"))
    A.need(len(objects) == 52 and {"scan3920v1_08.o", "owners.o"} <= set(objects),
           "all52 exact observed object names")
    same_objects = [name for name in objects if name not in {"scan3920v1_08.o", "owners.o"}]
    A.need(len(same_objects) == 50, "only canonical clone and metadata Owner support can change from current baseline")
    for name in same_objects:
        a, b = prior["products"][name], left["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all50 other current joint object bytes remain exact")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all56 complete candidate product bytes agree across independent colds")
    A.need(A.same(left["stack"], right["stack"]), "complete candidate stack analysis equality")
    A.need(left["products"]["heptatorch"]["sha256"] != prior["products"]["heptatorch"]["sha256"]
           and left["products"]["scan3920v1_08.o"]["sha256"]
           != prior["products"]["scan3920v1_08.o"]["sha256"]
           and left["products"]["owners.o"]["sha256"] != prior["products"]["owners.o"]["sha256"],
           "canonical clone, metadata Owner support and native image are each distinct from the prior raw baseline")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}


def read_complete(A, custody, root, W, I, output, stopped_module, outer):
    """Pure complete three-cold read; all159 original tool processes must be stopped."""
    output = Path(output).absolute()
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.dtype-metadata-owner.three-cold.v1"
           and report["status"] == "PASS_ACTUAL_PRIOR_RAW_AND_TWO_CANONICAL_METADATA_OWNER_COLD_BUILDS"
           and "error" not in report and "retention_error" not in report
           and report["actual_HIA_compilation"] is True
           and report["actual_native_application_executed"] is False
           and report["numeric_qualification"] is False
           and report["public_clone_qualification"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete bounded three-cold success with compile-only authority")
    C, candidate, client, source_report, source_pin = source_state(
        A, custody, root, I, Path(report["repair"]))
    original = Path(source_report["baseline_source"])
    A.need(A.same(report["source_report"], source_pin)
           and A.same(report["source_summary"], source_report["summary"]),
           "entire same-execution core SOURCE admission")
    specs = build_specs(A, C, source_report)
    executable = Path(sys.executable).resolve(strict=True)
    A.need(report["actual_interpreter"]["path"] == str(executable),
           "same exact original isolated interpreter")
    custody.read(executable, report["actual_interpreter"], 32 << 20)
    compiler, linker = Path(report["compiler"]), Path(report["linker"])
    custody.read(compiler, C["compiler"], 1 << 20)
    custody.read(linker, C["linker"], 1 << 20)
    builds = []
    A.need(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 3,
           "all original complete build records")
    for saved, label in zip(report["cold_builds"], STAGES):
        source = original if label == "prior-raw" else candidate
        changed_units = A.CURRENT_UNITS
        directory = output / label
        value = verify_cold(A, custody, C, source, directory / "native",
                            specs[label], changed_units=changed_units)
        A.need(saved["label"] == label and saved["source"] == str(source)
               and A.same(saved["build_spec"], specs[label])
               and A.same(saved["complete_build"], value),
               "every whole original/candidate build rederived from exact original input files")
        argv = [str(executable), "-I", "-B", "-S", str(source / A.BUILDER),
                "--manifest", str(source / A.MANIFEST), "--source-root", str(source / A.SOURCE_ROOT),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
        terminal = saved["outer_original_supervisor"]
        stored = A.decode(custody.read(directory / "supervisor/runner.json", limit=4 << 20))
        A.need(A.same(stored, terminal["value"]), "entire saved actual builder return")
        checked = stopped_module.stopped(A, custody, outer, directory / "supervisor",
                                          argv, 330, stored, {0}, True)
        A.need(A.same(checked["receipt"], terminal["receipt"])
               and A.same(checked["complete_streams"], terminal["complete_streams"])
               and custody.read(directory / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
                   == custody.read(directory / "supervisor/runner.stdout", limit=64 << 20),
               "all original builder streams/EOF/receipts and exact stopped incarnations")
        builds.append(dict(label=label, source=str(source), build_spec=specs[label],
                           complete_build=value, outer_original_supervisor=terminal))
    images = compare_builds(A, custody, C, builds)
    A.need(A.same(images, report["observed_images"])
           and report["all159_processes_executed"] is True
           and report["all56_candidate_products_equal"] is True
           and report["all50_current_other_objects_equal"] is True
           and report["all14_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True,
           "all original compilation and repeatability invariants")
    tree = report["complete_output_tree_before_terminal_report"]
    A.need(set(A.inventory(output)) == set(tree["files"]) | {"REPORT.json"},
           "complete original cold output roster")
    total = 0
    for name, pin in tree["files"].items():
        A.need(pin["path"] == str(A.relative(output, name)), "literal full cold output path")
        body = custody.read(Path(pin["path"]), pin, 64 << 20)
        total += len(body)
    A.need(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
           and type(tree["bytes"]) is int and total == tree["bytes"] <= 1 << 30
           and tree["controller_budget_bytes"] == 1 << 30
           and tree["controller_file_budget_bytes"] == 64 << 20,
           "unchanged original whole output budgets")
    for name, fact in report["complete_input_custody"].items():
        A.need(name == fact["path"], "original exact full custody path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[name], fact), "every original byte and physical field stable")
    custody.stable()
    return dict(schema="heptatorch.dtype-metadata-owner.three-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_THREE_COLD_BUILDS_ONLY",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw), value=report),
                complete_cold_builds=builds, observed_images=images, complete_output_tree=tree,
                actual_HIA_compilation=True, actual_native_application_executed=False,
                numeric_qualification=False, public_clone_qualification=False, full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "repair", "compiler", "linker", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, W, I = bootstrap(args)
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual original x86-64 native toolchain host")
    output, repair = Path(args.output).absolute(), Path(args.repair).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh three-cold output")
    for path in (root, repair):
        A.need(output != path and output not in path.parents and path not in output.parents,
               "separate exact cold build outputs")
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.dtype-metadata-owner.three-cold.v1", status="RUNNING",
                  repair=str(repair), cold_builds=[], actual_HIA_compilation=False,
                  actual_native_application_executed=False, numeric_qualification=False,
                  public_clone_qualification=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        C, candidate, client, source_report, source_pin = source_state(A, custody, root, I, repair)
        original = Path(source_report["baseline_source"])
        specs = build_specs(A, C, source_report)
        compiler, linker = Path(args.compiler).absolute(), Path(args.linker).absolute()
        custody.read(compiler, C["compiler"], 1 << 20)
        custody.read(linker, C["linker"], 1 << 20)
        report.update(compiler=str(compiler), linker=str(linker),
                      source_report=source_pin, source_summary=source_report["summary"])
        executable = Path(sys.executable).resolve(strict=True)
        report["actual_interpreter"] = dict(path=str(executable),
                                             **A.identity(custody.read(executable, limit=32 << 20)))
        supervisor = A.load_module(custody.read(root / SUPERVISOR["path"], SUPERVISOR, 1 << 20),
                                    root / SUPERVISOR["path"], "clone_original_330s_supervisor")
        for label in STAGES:
            source = original if label == "prior-raw" else candidate
            changed_units = A.CURRENT_UNITS
            directory = output / label
            directory.mkdir(mode=0o700)
            argv = [str(executable), "-I", "-B", "-S", str(source / A.BUILDER),
                    "--manifest", str(source / A.MANIFEST), "--source-root", str(source / A.SOURCE_ROOT),
                    "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
            terminal = run_process(A, custody, supervisor, argv, directory / "supervisor",
                                   330, output, {0}, True)
            value = verify_cold(A, custody, C, source, directory / "native",
                                specs[label], changed_units=changed_units)
            report["cold_builds"].append(dict(label=label, source=str(source), build_spec=specs[label],
                                              complete_build=value, outer_original_supervisor=terminal))
        images = compare_builds(A, custody, C, report["cold_builds"])
        A.need(A.same(A.verify_candidate(root, I, Path(source_report["parent_source"]), Path(source_report["parent_client14"]),
                                         candidate, client, custody), source_report),
               "all complete source70/client14 and304 SOURCE unchanged after all compilations")
        report.update(observed_images=images, all159_processes_executed=True,
                      all56_candidate_products_equal=True, all50_current_other_objects_equal=True,
                      all14_limits_unchanged=True)
        report["complete_output_tree_before_terminal_report"] = all_output_files(A, custody, output)
        custody.stable()
        report.update(status="PASS_ACTUAL_PRIOR_RAW_AND_TWO_CANONICAL_METADATA_OWNER_COLD_BUILDS",
                      actual_HIA_compilation=True)
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_METADATA_OWNER_COLD_PRESERVED",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_METADATA_OWNER_COLD_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put_complete_report(output / "REPORT.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin,
                              actual_HIA_compilation=report["actual_HIA_compilation"],
                              actual_native_application_executed=False, numeric_qualification=False,
                              public_clone_qualification=False, full_PyTorch_qualification=False),
                         sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
