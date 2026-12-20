#!/usr/bin/env python3
"""Prepare the independent image16 tools and one joint object for original131."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise ValueError("complete preparation common source")
C = types.ModuleType("generator3908_preparation_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)

RUNTIME = {"bytes": 421888, "sha256": "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"}
LEGACY = {"bytes": 446464, "sha256": "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb"}
COMPILER = {"bytes": 729088, "sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"}
STATUS = "PASS_FRESH_IMAGE16_TOOLS_AND_ONE_JOINT_OBJECT_ONLY"


def whole_inverse(helper, raw):
    after = helper.functions(raw)
    before = dict(after)
    for function, variable, old, new, unused in reversed(helper.EDITS):
        left, right = helper.instruction(variable, new), helper.instruction(variable, old)
        C.need(before[function].count(left) == 1 and right not in before[function],
               "one inverse image16 constant")
        before[function] = before[function].replace(left, right, 1)
    restored = raw
    for name in after:
        if after[name] != before[name]:
            C.need(restored.count(after[name]) == 1, "one whole capacity function")
            restored = restored.replace(after[name], before[name], 1)
    C.need(C.identity(restored)["sha256"] == helper.ORIGINAL_SHA
           and helper.transform(restored)[0] == raw
           and before["f6"] == after["f6"], "complete image16 inverse and original application ABI")
    return restored, helper.transform(restored)[1]


def stage_inputs(candidate, stack, output, spec, inputs):
    fixed = output / "tool-inputs"
    C.need(not fixed.exists(), "fresh independent tool inputs")
    fixed.mkdir()
    rows = []

    def copy(source, relative, expected=None, mode=0o600):
        value = inputs.bind(source, expected)
        target = C.path(fixed, relative)
        fact = C.write_bytes(target, value, mode)
        rows.append({"original_path": str(source), "staged_path": relative,
                     "identity": C.identity(value), "staged_physical": fact})
        return value

    support = C.decode(copy(candidate.upstream / "docs/HIA_SELFHOST_CORE_SUPPORT.json",
                            "upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json",
                            "8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c"))
    official = {name: digest for name, digest in support["source_identity"]["files"].items()
                if name.startswith(("hepta/", "tools/"))}
    C.need(len(official) == 413, "complete original413 authoring input files")
    for name, digest in sorted(official.items()):
        copy(C.path(candidate.upstream, name), "upstream/" + name, digest)
    for name, pin in spec["original_stack_inputs"].items():
        copy(C.path(stack, name), "stack-build/" + name, pin,
             0o700 if name.startswith("native/stack-") else 0o600)
    copy(C.path(candidate.repository, "tools/stack_budget/startup.py"),
         "startup.py", spec["startup"])
    C.write(output / "tool-input-custody.json", {
        "schema": "heptatorch.main3908.generator131.tool-input-custody.v1",
        "complete_rows": rows, "official_upstream_files": 413,
        "current_candidate_build": candidate.proof["actual_build"],
        "copied_source_bytes_only": True, "historical_native_receipt_transferred": False,
        "original_stack_root": str(stack), "original_cold_root": str(candidate.root),
    })
    return fixed


def native(label, tool, raw, root, rows, maximum, input_limit, output_mode=0o600):
    C.need(type(raw) is bytes and len(raw) <= input_limit, "complete bounded native preparation request")
    directory = root / "processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    executable, executable_fact = C.regular(tool)
    C.write_bytes(directory / "input.bin", raw)
    row = {
        "label": label, "argv": [str(tool)], "cwd": str(root), "environment": {"PATH": ""},
        "shell": False, "tool": C.identity(executable), "input": C.identity(raw),
        "deadline_seconds": 120, "started": False, "stdout_EOF": False, "stderr_EOF": False,
        "timed_out": False, "exit_code": None, "error": None,
    }
    rows.append(row)
    C.write(directory / "request.json", row)
    process, stdout, stderr = None, b"", b""
    started = time.monotonic()
    try:
        process = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, cwd=str(root), env={"PATH": ""},
                                   shell=False)
        row.update(started=True, pid=process.pid)
        birth = (Path("/proc") / str(process.pid) / "stat").read_bytes()
        fields = birth[birth.rfind(b")") + 2:].split()
        C.need(int(birth.split(b" ", 1)[0]) == process.pid and int(fields[1]) == os.getpid(),
               "actual child process birth and parent")
        C.write_bytes(directory / "birth.proc-stat.bin", birth)
        row.update(birth=C.identity(birth), start_ticks=int(fields[19]), parent_pid=os.getpid())
        proc_exe = (Path("/proc") / str(process.pid) / "exe").read_bytes()
        C.need(proc_exe == executable, "whole actual kernel-selected executable")
        C.write_bytes(directory / "actual-exe.bin", proc_exe)
        row["actual_proc_exe"] = C.identity(proc_exe)
        stdout, stderr = process.communicate(raw, timeout=120)
        row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        C.need(process.returncode == 0 and stderr == b"" and stdout[:6] == b"\x7fELF\x02\x01"
               and len(stdout) <= maximum, "successful complete bounded native preparation")
        C.need(C.regular(tool) == (executable, executable_fact)
               and C.regular(directory / "input.bin")[0] == raw,
               "whole actual tool and request unchanged")
        return stdout
    except BaseException:
        row["error"] = traceback.format_exc()
        if isinstance(sys.exc_info()[1], subprocess.TimeoutExpired):
            row["timed_out"] = True
        if process is not None and not row["stdout_EOF"]:
            try:
                if process.poll() is None:
                    process.kill()
                stdout, stderr = process.communicate(timeout=30)
                row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                           forced_cleanup=True)
            except BaseException:
                row["cleanup_error"] = traceback.format_exc()
        raise
    finally:
        C.write_bytes(directory / "stdout.bin", stdout, output_mode)
        C.write_bytes(directory / "stderr.bin", stderr)
        row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                   elapsed_seconds=time.monotonic() - started)
        C.write(directory / "terminal.json", row)


def call_runtime_build(fixed, output, spec, inputs):
    directory = output / "runtime-image16"
    producer = C.local_module("basis/runtime_image16/build.py",
                             spec["package_inputs"]["basis/runtime_image16/build.py"],
                             inputs, "main3908_original_runtime_image16_build")
    prior, prior_path = sys.argv, list(sys.path)
    C.need(not any(name == "hepta" or name.startswith("hepta.")
                   or name == "tools" or name.startswith("tools.") for name in sys.modules),
           "fresh isolated original authoring import namespace")
    try:
        sys.argv = [str(HERE / "basis/runtime_image16/build.py"),
                    "--inputs", str(fixed), "--output", str(directory),
                    "--lock", str(HERE / "basis/runtime_image16/native-lock.json")]
        producer.main()
    finally:
        sys.argv = prior
        sys.path[:] = prior_path
        for name in tuple(sys.modules):
            if name == "hepta" or name.startswith("hepta.") or name == "tools" or name.startswith("tools."):
                sys.modules.pop(name, None)
    raw = inputs.bind(directory / "build.json")
    report = C.decode(raw)
    C.need(report["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
           and report["native_identity_locked"] is True
           and report["native"] == RUNTIME and report["original_runtime_reproduced"] is True
           and report["complete_inputs_unchanged"] is True
           and len(report["processes"]) == 6,
           "fresh original six-process HIASTKR1 image16 tool build")
    return directory, report


def parse_variant(candidate, package, spec, inputs):
    profile = candidate.profile_document
    builder = candidate.module(profile["candidate_source_builder"], "generator3908_original_builder")
    composer = C.fixed_module(candidate.repository, spec["probe64_composer"], inputs,
                              "generator3908_original_probe64_composer")
    native_contract = candidate.contract
    plan = C.decode(inputs.bind(C.path(candidate.repository, native_contract["source_plan_path"]),
                               native_contract["repository_inputs"][native_contract["source_plan_path"]]))
    manifest_raw = inputs.bind(candidate.source_root / "manifest.json", plan["manifest_identity"])
    manifest = C.decode(manifest_raw)
    source, units, summary = builder.check_sources(manifest, candidate.source_root, inputs.bind)
    C.need(C.identity(source) == spec["candidate_source"] and len(units) == 64
           and summary["functions"] == summary["complete_core_bodies_matched"] == 3908,
           "unchanged original64 source gate and complete3908 aggregate")
    records = []
    for (entry, raw, parsed), row in zip(units, plan["unit_roster"]):
        C.need(entry["name"] == row["name"] and C.identity(raw) == row["source"],
               "complete original ordered unit")
        records.append({"name": row["name"], "path": row["path"], "raw": raw, "parsed": parsed})
    C.need(records[-1]["name"] == "owners" and C.identity(records[-1]["raw"]) == spec["Owner_source"],
           "exact original last Owner unit")
    probe = inputs.bind(package / "probe.hia", spec["original_probe"])
    joint, parsed, ledger = composer.compose_sources(builder, records[-1]["raw"], probe, C)
    composer.check_inverse(joint, ledger, C)
    variant = records[:-1] + [{"name": "owners_probe", "path": "source/owners_probe.hepta",
                               "raw": joint, "parsed": parsed}]
    facts = composer.check_global(builder, variant, C, spec["packing_limits"], 32768)
    C.need(facts["total_native_defined_functions"] == 3937
           and len(facts["complete_unit_roster"]) == 64
           and facts["source_call_prediction"]["external_calls"] < 32768,
           "source-exact 63 unchanged units plus one11-function unit under all original caps")
    return builder, composer, plan, records, variant, joint, parsed, ledger, facts


def prepare(repository, context_path, stack, package, output, spec, inputs):
    source_gate = C.actual_source_gate(repository, spec, inputs)
    candidate, built = C.context(repository, context_path, inputs, spec)
    original_build_proof = C.decode(C.encode(candidate.proof))
    stack = Path(stack).resolve(strict=True)
    output = Path(output).absolute()
    C.need(output.resolve() == output and not output.exists()
           and not output.is_relative_to(candidate.root)
           and not candidate.root.is_relative_to(output)
           and not output.is_relative_to(stack) and not stack.is_relative_to(output),
           "fresh preparation outside both original cold and stack trees")
    output.mkdir(parents=True)
    result = {"schema": "heptatorch.main3908.generator131.preparation.v1",
              "status": "FAIL_PREPARATION", "context": str(context_path),
              "source": spec["candidate_source"], "native": spec["candidate_native"],
              "original64_cold_manifest_modified": False,
              "original11_compile_count_modified": False, "original71_ledger_modified": False,
              "application_executed": False, "Torch_executed": False,
              "original131_qualified": False, "full_project_status": "HOLD",
              "separate_preparation_processes": [], "error": None}
    try:
        fixed = stage_inputs(candidate, stack, output, spec, inputs)
        runtime_root, runtime_report = call_runtime_build(fixed, output, spec, inputs)
        result["complete_original_runtime_image16_build"] = runtime_report
        compiler = fixed / "stack-build/native/stack-module-compiler"
        C.need(C.identity(inputs.bind(compiler)) == COMPILER, "same whole current compiler")
        bridge = runtime_root / "processes/04-link-bootstrap/tool"
        C.need(C.identity(inputs.bind(bridge)) == runtime_report["processes"][3]["stdout"],
               "fresh wide bootstrap produced in this preparation")
        helper = C.local_module("basis/legacy_image16/source.py",
                                spec["package_inputs"]["basis/legacy_image16/source.py"],
                                inputs, "main3908_original_legacy_image16_source")
        legacy_source = inputs.bind(HERE / "basis/legacy_image16/linker.hepta",
                                   spec["package_inputs"]["basis/legacy_image16/linker.hepta"])
        original, legacy_proof = whole_inverse(helper, legacy_source)
        C.need(inputs.bind(stack / "sources/linker-session/source.hepta", helper.ORIGINAL_SHA) == original,
               "full legacy image16 source descends from this actual stack source")
        header, tail = legacy_source.split(b"\n", 1)
        C.need(b"exports(" not in legacy_source, "original legacy export declaration absent")
        legacy_compile = header + b"\nexports(f0)\n" + tail
        C.write_bytes(output / "source/legacy-image16.hepta", legacy_compile)
        C.write(output / "legacy-source-inverse.json", legacy_proof)
        rows = result["separate_preparation_processes"]
        obj = native("07-compile-legacy-image16", compiler, legacy_compile, output, rows,
                     1 << 20, 1 << 20)
        request = b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj
        legacy = native("08-link-legacy-image16", bridge, request, output, rows,
                        16 << 20, 32 << 20, 0o700)
        C.need(C.identity(legacy) == LEGACY, "whole independently pinned legacy image16 tool")
        builder, composer, plan, records, variant, joint, parsed, ledger, facts = parse_variant(
            candidate, package, spec, inputs)
        C.need(joint == source_gate["joint_source"]
               and facts == source_gate["complete_plan"]["complete_variant_source_facts"],
               "complete original source gate and native preparation compose identically")
        C.write_bytes(output / "source/owners_probe.hepta", joint)
        C.write(output / "composition.json", ledger)
        C.write(output / "variant-source-facts.json", facts)
        joint_object = native("09-compile-owners-probe", compiler, joint, output, rows,
                              spec["native_limits"]["object_bytes"], spec["native_limits"]["source_bytes"])
        C.write_bytes(output / "owners_probe.o", joint_object)
        relocations = candidate.module(candidate.profile_document["candidate_relocation_reader"],
                                       "generator3908_actual_joint_relocations")
        inspector = candidate.module(candidate.profile_document["original_stack_inspector"],
                                     "generator3908_original_stack")
        provider_objects, views, total_relocations = [], [], 0
        complete_objects = []
        for ordinal, record in enumerate(variant):
            raw, unit = record["raw"], record["parsed"]
            name = record["name"]
            if ordinal == 63:
                object_raw = joint_object
                object_path = output / "owners_probe.o"
            else:
                old = built["units"][ordinal]
                object_path = candidate.build / (name + ".o")
                object_raw = inputs.bind(object_path, {
                    "bytes": old["object_bytes"], "sha256": old["object_sha256"]})
            counts = collections.Counter()
            for body in unit["definitions"].values():
                for callee in builder.CALL.findall(body):
                    target = callee.decode("ascii")
                    if target in unit["imports"]:
                        counts[target] += 1
                    else:
                        C.need(target in unit["definitions"], "every actual local call resolves")
            elf = relocations.audit_object(object_raw, unit, counts)
            view = inspector.inspect(raw, object_raw)
            total_relocations += elf["actual_relocation_count"]
            views.append(view)
            provider_objects.append(object_raw)
            complete_objects.append({
                "ordinal": ordinal, "name": name, "path": str(object_path),
                "source": C.identity(raw), "object": C.identity(object_raw),
                "complete_ELF_relocations": elf,
                "complete_machine_frame_inspection": view,
                "original_cold_object": ordinal < 63,
            })
        stack_proof = inspector.longest(views)
        C.need(len(provider_objects) == 64 and total_relocations
               == facts["source_call_prediction"]["external_calls"] < 32768
               and stack_proof["maximum_path_bytes"] <= spec["native_limits"]["stack_path_bytes"]
               and stack_proof["required_stack_bytes"] <= spec["native_limits"]["stack_bytes"]
               and stack_proof["reserved_helper_and_startup_bytes"]
               == spec["native_limits"]["stack_reserve_bytes"],
               "all64 real ELF rows and actual machine-stack limits")
        probe_request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
        probe_request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in provider_objects)
        C.need(len(probe_request) <= spec["native_limits"]["link_bytes"], "whole64-object request bound")
        C.write_bytes(output / "probe64.request.bin", probe_request)
        runtime = inputs.bind(runtime_root / "stack-linker-runtime-image16", RUNTIME)
        for name, value in (("stack-module-compiler", inputs.bind(compiler)),
                            ("stack-linker-runtime", runtime), ("stack-linker-session", legacy)):
            C.write_bytes(output / "stack-build/native" / name, value, 0o700)
        result.update(status=STATUS, complete_current_build_admission=original_build_proof,
                      original_build_report=C.identity(inputs.bind(candidate.build / "build.json")),
                      complete_variant_objects=complete_objects,
                      complete_stack=stack_proof, actual_external_relocations=total_relocations,
                      actual_total_call_sites=facts["source_call_prediction"]["all_calls"],
                      joint_source=C.identity(joint), joint_object=C.identity(joint_object),
                      original_probe=C.identity(inputs.bind(package / "probe.hia")),
                      probe64_request=C.identity(probe_request),
                      original_separate_probe_compile_still_required=True,
                      actual_original11_compiles=0, actual_original71_processes=0,
                      actual_preparation_processes=9,
                      tool_roles={"runtime": RUNTIME, "legacy": LEGACY, "compiler": COMPILER},
                      images_executed_as_applications=0,
                      original64_reordered_link_required=True)
        candidate.recheck()
        result["input_checks_after"] = inputs.recheck()
        result["all_inputs_unchanged"] = True
    except BaseException:
        result["error"] = traceback.format_exc()
        result["status"] = "FAIL_PREPARATION"
        raise
    finally:
        result["complete_inputs"] = inputs.rows
        C.write(output / "preparation.json", result)
        custody = {}
        for filename in sorted(output.rglob("*")):
            C.need(not filename.is_symlink() and (filename.is_file() or filename.is_dir()),
                   "complete regular preparation result tree")
            if filename.is_file():
                value, fact = C.regular(filename)
                custody[filename.relative_to(output).as_posix()] = fact
        C.write(output / "custody.json", {
            "schema": "heptatorch.main3908.generator131.preparation-custody.v1",
            "self_exclusions": ["custody.json"], "complete_files": custody,
            "file_count": len(custody),
            "complete_bytes": sum(row["identity"]["bytes"] for row in custody.values()),
        })
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "candidate-context", "stack-build", "qualifier-package", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use CPython -I -S -B with assertions")
    repository = args.repository.resolve(strict=True)
    inputs = C.Inputs()
    spec = C.contract(repository, inputs)
    try:
        result = prepare(repository, args.candidate_context, args.stack_build,
                         args.qualifier_package.resolve(strict=True), args.output, spec, inputs)
    except BaseException:
        traceback.print_exc()
        return 1
    print(json.dumps({"status": result["status"], "preparation_processes": 9,
                      "original131_qualified": False, "full_project_status": "HOLD"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
