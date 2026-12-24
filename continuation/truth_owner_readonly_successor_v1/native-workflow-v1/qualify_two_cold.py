#!/usr/bin/env python3
"""Two fresh complete cold53 builds for the exact truth read-only Owner successor."""
import argparse
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types

BASE_ENVIRONMENT = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}


SUPPORT = {"path":"continuation/truth_owner_readonly_successor_v1/native-workflow-v1/workflow_support.py","blob_sha":"a63925e27c6fa022302ea50958321b21b3ba41e5","bytes":7426,"sha256":"02fab6c5786b8a075fea23467e397870960cbf271a328960b17f7250ef07a47d"}


def bootstrap(a):
    root = Path(a.repository)
    support_path = root / SUPPORT["path"]
    support_raw = support_path.read_bytes()
    got = dict(bytes=len(support_raw), sha256=hashlib.sha256(support_raw).hexdigest(),
               blob_sha=hashlib.sha1(b"blob " + str(len(support_raw)).encode() + b"\0" + support_raw).hexdigest())
    if any(got[key] != SUPPORT[key] for key in got):
        raise ValueError("whole fixed truth workflow support")
    F = types.ModuleType("truth_owner_cold_support")
    F.__file__ = str(support_path)
    exec(compile(support_raw, str(support_path), "exec", dont_inherit=True, optimize=0), F.__dict__)
    C, repository = F.bootstrap(a.repository)
    W, own, public, compiled = F.inputs(C, repository, a.input, a.input_sha256, "cold", __file__)
    C.need(public["GITHUB_JOB"] == "native", "same-job actual native cold build")
    I = F.document(C, repository, W["inputs"]["core"])
    C.need(I["programs"]["apply"] == W["programs"]["apply"],
           "exact current source repair entry")
    module = F.load(C, repository, W["programs"]["apply"], "truth_owner_complete_source_repair")
    custody = module.Custody()
    custody.read(Path(a.input), own["identity"], 1 << 20)
    for pin in W["files"]:
        custody.read(repository / pin["path"], pin, 1 << 20)
    custody.read(repository / ".git/HEAD", limit=1024)
    module.need(I["schema"] == "heptatorch.truth-owner.readonly.input.v1"
                and module.same(I["authority"], module.AUTHORITY), "complete source-only core input")
    return module, custody, repository, I, W

def source_state(A, custody, repository, I, repair):
    repair = Path(repair).absolute()
    report_raw = custody.read(repair / "REPORT.json", limit=4 << 20)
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


def verify_cold(A, custody, C, candidate, directory, source_report):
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
        if name != "owners":
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all51 unchanged original object bytes")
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
           and source_report["changed_owner_units"] == ["owners"]
           and source_report["external_calls"] == 22176
           and relocations == source_report["external_calls"],
           "all22176 physical external relocations match the complete current source")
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
                products=products, counts=dict(C["counts"], external_calls=relocations),
                original_counts=C["counts"], limits=C["limits"], stack=B["stack"],
                all53_started_exit_zero_full_streams=True, all51_unchanged_objects_exact=True,
                all22176_relocations_exact=True, all56_whole_products_read=True,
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


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("mode", choices=("run",))
    for key in ("repository", "input", "input-sha256", "repair", "compiler", "linker", "output"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    A, custody, repository, I, W = bootstrap(a)
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual native x86-64 Linux process required")
    output, repair = Path(a.output).absolute(), Path(a.repair).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh two-cold output")
    for root in (repository, repair):
        A.need(output != root and output not in root.parents and root not in output.parents,
               "separate two-cold output root")
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.truth-owner.actual-two-cold.v1",
                  status="RUNNING", actual_HIA_compilation=False,
                  actual_native_application_executed=False,
                  original_truth79_not_run_by_cold_entry=True,
                  native_numeric_qualification_granted=False,
                  full_pytorch_rewrite_complete=False,
                  historical_qualification_transferred=False,
                  source_only_checks_are_not_runtime_qualification=True)
    result_code = 1
    try:
        C, candidate, client, source_report, source_pin = source_state(A, custody, repository, I, repair)
        compiler, linker = Path(a.compiler).absolute(), Path(a.linker).absolute()
        custody.read(compiler, C["compiler"], 1 << 20)
        custody.read(linker, C["linker"], 1 << 20)
        executable = Path(sys.executable).resolve(strict=True)
        interpreter_raw = custody.read(executable, limit=32 << 20)
        report["actual_interpreter"] = dict(path=str(executable), **A.identity(interpreter_raw))
        report["source_report"] = source_pin
        report["source_summary"] = source_report["summary"]
        supervisor_pin = W["programs"]["supervisor"]
        supervisor_path = repository / supervisor_pin["path"]
        supervisor = A.load_module(custody.read(supervisor_path, supervisor_pin, 1 << 20),
                                   supervisor_path, "original_truth_owner_cold_supervisor")
        cold = []
        for label in ("cold-a", "cold-b"):
            directory = output / label
            directory.mkdir(mode=0o700)
            argv = [sys.executable, "-I", "-B", "-S", str(candidate / A.BUILDER),
                    "--manifest", str(candidate / A.MANIFEST), "--source-root",
                    str(candidate / A.SOURCE_ROOT), "--compiler", str(compiler),
                    "--linker", str(linker), "--output", str(directory / "native")]
            process = run_process(A, custody, supervisor, argv, directory / "supervisor", 330,
                                  output, {0}, True)
            actual = verify_cold(A, custody, C, candidate, directory / "native", source_report)
            actual["outer_original_supervisor"] = process
            cold.append(actual)
        A.need(len(cold) == 2 and set(cold[0]["products"]) == set(cold[1]["products"]),
               "two complete independent build product rosters")
        for name in cold[0]["products"]:
            left = custody.read(Path(cold[0]["products"][name]["path"]), cold[0]["products"][name])
            right = custody.read(Path(cold[1]["products"][name]["path"]), cold[1]["products"][name])
            A.need(left == right, "two complete independent cold products differ")
        A.need(A.same(cold[0]["stack"], cold[1]["stack"]), "two complete stack analyses")
        report["cold_builds"] = cold
        report["two53_processes_executed"] = True
        report["all56_products_identical_between_colds"] = True
        report["observed_patched_native"] = cold[0]["products"]["heptatorch"]
        report["old_native_image_identity_used_as_acceptance"] = False
        verified_again = A.verify_candidate(repository, I, Path(source_report["parent_source"]),
            Path(source_report["parent_client14"]), candidate, client, custody)
        A.need(A.same(verified_again, source_report), "whole source and client unchanged after compilation")
        report["complete_output_tree_before_terminal_report"] = all_output_files(A, custody, output)
        custody.stable()
        report.update(status="PASS_ACTUAL_TRUTH_OWNER_TWO_COLD_BUILD_ONLY",
                      actual_HIA_compilation=True,
                      all_bound_inputs_unchanged=True,
                      all14_original_limits_unchanged=True,
                      all51_unchanged_original_objects_exact_each=True,
                      all22176_external_relocations_exact_each=True,
                      all56_complete_products_read_each=True)
        result_code = 0
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_TRUTH_OWNER_COLD_PRESERVED",
                      error=dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc()))
        result_code = 1
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as exc:
            report["retention_error"] = dict(type=type(exc).__name__, message=str(exc),
                                            traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_TRUTH_OWNER_COLD_CUSTODY_PRESERVED"
            result_code = 1
        report_pin = A.put(output / "REPORT.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=report_pin,
                              actual_HIA_compilation=report["actual_HIA_compilation"],
                              actual_native_application_executed=False,
                              original_truth79_not_run_by_cold_entry=True,
                              native_numeric_qualification_granted=False,
                              full_pytorch_rewrite_complete=False), sort_keys=True), flush=True)
    return result_code


if __name__ == "__main__":
    raise SystemExit(main())
