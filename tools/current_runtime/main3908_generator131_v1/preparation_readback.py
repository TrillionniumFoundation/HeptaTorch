"""Independently reread the nine preparation processes and all64 variant objects."""
import hashlib
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != COMMON_SHA:
    raise ValueError("complete Generator131 readback common")
C = types.ModuleType("generator3908_preparation_readback_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def process(root, row, expected_label, expected_tool, expected_input, inputs, original=False):
    directory = root / "processes" / expected_label
    need = C.need
    need(row["label"] == expected_label
         and row["started"] is True and row["exit_code"] == 0
         and row["stdout_EOF"] is True and row["stderr_EOF"] is True
         and not row.get("timed_out") and not row.get("error")
         and not row.get("forced_cleanup") and not row.get("cleanup_error")
         and row["deadline_seconds"] == 120 and row["environment"] == {"PATH": ""},
         "complete real preparation process exit/EOF/deadline")
    if not original:
        need(row["shell"] is False and row["cwd"] == str(root), "explicit new preparation cwd/shell")
    terminal = C.decode(inputs.bind(directory / "terminal.json"))
    need(terminal == row, "entire original process terminal")
    initial = C.decode(inputs.bind(directory / "request.json"))
    for name in ("label", "argv", "environment", "tool", "input", "deadline_seconds"):
        need(initial[name] == row[name], "unchanged prelaunch request " + name)
    need(initial["started"] is False and initial["stdout_EOF"] is False
         and initial["stderr_EOF"] is False and initial["exit_code"] is None,
         "actual independent prelaunch record")
    tool = inputs.bind(expected_tool)
    need(row["argv"] == [str(expected_tool)] and row["tool"] == C.identity(tool)
         and row["actual_proc_exe"] == C.identity(tool)
         and inputs.bind(directory / "actual-exe.bin") == tool,
         "whole original executable selected by the kernel")
    birth = inputs.bind(directory / "birth.proc-stat.bin")
    fields = birth[birth.rfind(b")") + 2:].split()
    need(C.identity(birth) == row["birth"]
         and int(birth.split(b" ", 1)[0]) == row["pid"]
         and int(fields[1]) == row["parent_pid"]
         and int(fields[19]) == row["start_ticks"], "whole actual process birth identity")
    raw = inputs.bind(directory / "input.bin")
    stdout = inputs.bind(directory / "stdout.bin")
    stderr = inputs.bind(directory / "stderr.bin")
    need(raw == expected_input and row["input"] == C.identity(raw)
         and row["stdout"] == C.identity(stdout)
         and row["stderr"] == C.identity(stderr) and stderr == b""
         and stdout[:6] == b"\x7fELF\x02\x01"
         and len(raw) <= (1 << 20 if "compile-" in expected_label else 32 << 20)
         and len(stdout) <= (1 << 20 if "compile-" in expected_label else 16 << 20),
         "entire actual native streams and original source/object/request/image bounds")
    return stdout, (row["pid"], row["start_ticks"])


def runtime_tools(root, spec, inputs):
    runtime_root, fixed = root / "runtime-image16", root / "tool-inputs"
    report = C.decode(inputs.bind(runtime_root / "build.json"))
    helper = C.local_module("basis/runtime_image16/source.py",
                            spec["package_inputs"]["basis/runtime_image16/source.py"],
                            inputs, "generator3908_original_runtime_source_reader")
    producer = C.local_module("basis/runtime_image16/build.py",
                              spec["package_inputs"]["basis/runtime_image16/build.py"],
                              inputs, "generator3908_original_runtime_build_reader")
    lock = C.decode(inputs.bind(HERE / "basis/runtime_image16/native-lock.json",
                               spec["package_inputs"]["basis/runtime_image16/native-lock.json"]))
    C.need(report["schema"] == "heptatorch.runtime-linker-image16.cold-build.v1"
           and report["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
           and report["native"] == lock["native"] == spec["runtime_tool"]
           and report["native_identity_locked"] is True
           and report["lock"] == lock and report["original_runtime_reproduced"] is True
           and report["complete_inputs_unchanged"] is True
           and report["application_startup_and_packed_abi_unchanged"] is True
           and report["numerical_qualification_transferred"] is False
           and report["original35_qualification"] is False
           and report["official_upstream_file_count"] == 413,
           "whole successful fresh HIASTKR1 image16 build contract")
    for key, value in (("input_bytes", 32 << 20), ("image_bytes", 16 << 20),
                       ("workspace_bytes", 32 << 20), ("stack_bytes", 8 << 20)):
        C.need(report[key] == lock[key] == value, "independent runtime tool original bound " + key)
    for filename, expected in report["inputs"].items():
        raw = inputs.bind(Path(filename), expected["sha256"])
        unused, physical = C.regular(Path(filename))
        C.need(C.identity(raw)["bytes"] == expected["bytes"] and physical["mode"] == expected["mode"],
               "every complete original runtime builder input")
    original = inputs.bind(fixed / "stack-build/sources/linker-runtime/source.hepta",
                           helper.ORIGINAL_SHA)
    candidate, proof = helper.transform(original)
    C.need(C.identity(candidate) == spec["runtime_source"]
           and helper.functions(candidate)["f6"] == helper.functions(original)["f6"]
           and proof == report["source_admission"]
           and C.decode(inputs.bind(runtime_root / "source-admission.json")) == proof
           and inputs.bind(runtime_root / "runtime-without-exports.hepta") == candidate,
           "all44 functions and exact nine-constant source derivation")
    compiled = producer.export(candidate)
    C.need(inputs.bind(runtime_root / "runtime.hepta") == compiled
           and report["runtime_compilation_source"] == C.identity(compiled),
           "complete explicit runtime f0 export")
    compiler = fixed / "stack-build/native/stack-module-compiler"
    bootstrap = fixed / "stack-build/native/stack-linker-linker"
    rows = report["processes"]
    labels = ["01-compile-original-runtime", "02-link-original-runtime",
              "03-compile-bootstrap", "04-link-bootstrap",
              "05-compile-runtime-image16", "06-link-runtime-image16"]
    C.need(len(rows) == 6 and [row["label"] for row in rows] == labels,
           "all six original runtime tool processes")
    requests = [inputs.bind(fixed / "stack-build/native/linkers-generation-1/runtime.hepta"),
                None, inputs.bind(runtime_root / "bootstrap.hepta"), None, compiled, None]
    outputs, births = [], []
    for ordinal, label in enumerate(labels):
        request = requests[ordinal] if ordinal % 2 == 0 else producer.request(outputs[-1])
        tool = compiler if ordinal % 2 == 0 else (
            bootstrap if ordinal in (1, 3) else runtime_root / "processes/04-link-bootstrap/tool")
        value, birth = process(runtime_root, rows[ordinal], label, tool, request, inputs, True)
        outputs.append(value)
        births.append(birth)
        leaf = "object.o" if ordinal % 2 == 0 else "tool"
        C.need(inputs.bind(runtime_root / "processes" / label / leaf) == value,
               "whole original process product")
    C.need(outputs[1] == inputs.bind(fixed / "stack-build/native/stack-linker-runtime")
           and C.identity(outputs[-1]) == lock["native"]
           and inputs.bind(runtime_root / "stack-linker-runtime-image16") == outputs[-1],
           "original runtime reproduced and entire new runtime tool locked")
    prefix = inputs.bind(runtime_root / "tool-startup-prefix.bin")
    binding = report["new_tool_startup_binding"]
    C.need(producer.prefix_binding(outputs[-1], prefix, binding["call_hole"]) == binding,
           "whole actual native prefix with only original three relocation fields")
    return report, outputs[-1], births


def readback(repository, context_path, package, root, spec, inputs, expected=None):
    source_gate = C.actual_source_gate(repository, spec, inputs)
    root = Path(root).resolve(strict=True)
    raw = inputs.bind(root / "preparation.json", expected)
    report = C.decode(raw)
    C.need(report["schema"] == "heptatorch.main3908.generator131.preparation.v1"
           and report["status"] == "PASS_FRESH_IMAGE16_TOOLS_AND_ONE_JOINT_OBJECT_ONLY"
           and report["source"] == spec["candidate_source"]
           and report["native"] == spec["candidate_native"]
           and report["context"] == str(context_path)
           and report["application_executed"] is False and report["Torch_executed"] is False
           and report["original131_qualified"] is False and report["error"] is None
           and report["original64_cold_manifest_modified"] is False
           and report["original11_compile_count_modified"] is False
           and report["original71_ledger_modified"] is False
           and report["actual_preparation_processes"] == 9
           and report["actual_original11_compiles"] == report["actual_original71_processes"] == 0,
           "separate preparation never impersonates original tool or application records")
    candidate, built = C.context(repository, context_path, inputs, spec)
    C.need(C.canonical(candidate.proof) == C.canonical(report["complete_current_build_admission"])
           and C.identity(inputs.bind(candidate.build / "build.json")) == report["original_build_report"],
           "same complete actual cold build admission")
    prep = C.local_module("preparation.py", spec["package_inputs"]["preparation.py"],
                          inputs, "generator3908_preparation_definition_reader")
    runtime_report, runtime, births = runtime_tools(root, spec, inputs)
    C.need(runtime_report == report["complete_original_runtime_image16_build"],
           "complete original runtime build report preserved")
    helper = C.local_module("basis/legacy_image16/source.py",
                            spec["package_inputs"]["basis/legacy_image16/source.py"],
                            inputs, "generator3908_legacy_source_reader")
    source = inputs.bind(HERE / "basis/legacy_image16/linker.hepta",
                         spec["package_inputs"]["basis/legacy_image16/linker.hepta"])
    original, proof = prep.whole_inverse(helper, source)
    C.need(inputs.bind(root / "tool-inputs/stack-build/sources/linker-session/source.hepta") == original
           and C.decode(inputs.bind(root / "legacy-source-inverse.json")) == proof,
           "full legacy nine-edit source inverse to actual current stack source")
    header, tail = source.split(b"\n", 1)
    legacy_compile = header + b"\nexports(f0)\n" + tail
    C.need(inputs.bind(root / "source/legacy-image16.hepta") == legacy_compile,
           "whole actual legacy compilation source")
    rows = report["separate_preparation_processes"]
    C.need([row["label"] for row in rows] == [
        "07-compile-legacy-image16", "08-link-legacy-image16", "09-compile-owners-probe"],
        "exact three remaining separate preparation processes")
    compiler = root / "tool-inputs/stack-build/native/stack-module-compiler"
    bridge = root / "runtime-image16/processes/04-link-bootstrap/tool"
    obj, birth = process(root, rows[0], rows[0]["label"], compiler, legacy_compile, inputs)
    births.append(birth)
    request = b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj
    legacy, birth = process(root, rows[1], rows[1]["label"], bridge, request, inputs)
    births.append(birth)
    C.need(C.identity(legacy) == spec["legacy_tool"], "whole independently fixed legacy image16 tool")
    builder, composer, plan, originals, variant, joint, parsed, ledger, facts = prep.parse_variant(
        candidate, Path(package), spec, inputs)
    C.need(joint == source_gate["joint_source"]
           and facts == source_gate["complete_plan"]["complete_variant_source_facts"],
           "actual preparation and full source receipt compose identically")
    C.need(C.decode(inputs.bind(root / "composition.json")) == ledger
           and C.decode(inputs.bind(root / "variant-source-facts.json")) == facts
           and inputs.bind(root / "source/owners_probe.hepta") == joint,
           "entire actual composed source and all64 source facts recomputed")
    joint_object, birth = process(root, rows[2], rows[2]["label"], compiler, joint, inputs)
    births.append(birth)
    C.need(len(set(births)) == len(births) == 9 and inputs.bind(root / "owners_probe.o") == joint_object
           and C.identity(joint_object) == report["joint_object"]
           and len(joint_object) <= spec["native_limits"]["object_bytes"],
           "nine unique actual births and bounded complete joint object")
    relocations = candidate.module(candidate.profile_document["candidate_relocation_reader"],
                                   "generator3908_prepared_relocations")
    inspector = candidate.module(candidate.profile_document["original_stack_inspector"],
                                 "generator3908_prepared_stack")
    import collections
    actual_rows, objects, views = [], [], []
    total = 0
    for ordinal, unit in enumerate(variant):
        name, source_raw, parsed = unit["name"], unit["raw"], unit["parsed"]
        if ordinal == 63:
            object_path, object_raw = root / "owners_probe.o", joint_object
        else:
            expected = built["units"][ordinal]
            object_path = candidate.build / (name + ".o")
            object_raw = inputs.bind(object_path, {
                "bytes": expected["object_bytes"], "sha256": expected["object_sha256"]})
        counts = collections.Counter(
            token.decode("ascii") for body in parsed["definitions"].values()
            for token in builder.CALL.findall(body) if token.decode("ascii") in parsed["imports"])
        elf = relocations.audit_object(object_raw, parsed, counts)
        view = inspector.inspect(source_raw, object_raw)
        total += elf["actual_relocation_count"]
        objects.append(object_raw)
        views.append(view)
        actual_rows.append({"ordinal": ordinal, "name": name, "path": str(object_path),
                            "source": C.identity(source_raw), "object": C.identity(object_raw),
                            "complete_ELF_relocations": elf,
                            "complete_machine_frame_inspection": view, "original_cold_object": ordinal < 63})
    stack = inspector.longest(views)
    C.need(C.canonical(actual_rows) == C.canonical(report["complete_variant_objects"])
           and C.canonical(stack) == C.canonical(report["complete_stack"])
           and total == report["actual_external_relocations"]
           == facts["source_call_prediction"]["external_calls"] < 32768
           and facts["source_call_prediction"]["all_calls"] == report["actual_total_call_sites"]
           and stack["maximum_path_bytes"] <= spec["native_limits"]["stack_path_bytes"]
           and stack["required_stack_bytes"] <= spec["native_limits"]["stack_bytes"]
           and stack["reserved_helper_and_startup_bytes"] == spec["native_limits"]["stack_reserve_bytes"],
           "every actual object relocation and complete stack path recomputed")
    request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    C.need(inputs.bind(root / "probe64.request.bin") == request
           and C.identity(request) == report["probe64_request"]
           and len(request) <= spec["native_limits"]["link_bytes"], "entire64-object request")
    for name, expected in (("stack-module-compiler", spec["compiler"]),
                           ("stack-linker-runtime", spec["runtime_tool"]),
                           ("stack-linker-session", spec["legacy_tool"])):
        inputs.bind(root / "stack-build/native" / name, expected)
    for filename, before in report["complete_inputs"].items():
        value, current = C.regular(Path(filename), before["identity"])
        C.need(current == before and inputs.bind(Path(filename)) == value,
               "all original preparation inputs physically unchanged")
    C.need(report["all_inputs_unchanged"] is True
           and set(report["complete_inputs"]) == set(report["input_checks_after"])
           and all(value is True for value in report["input_checks_after"].values()),
           "full preparation before/after input census")
    custody = C.decode(inputs.bind(root / "custody.json"))
    actual = set()
    for filename in root.rglob("*"):
        C.need(not filename.is_symlink() and (filename.is_file() or filename.is_dir()),
               "regular complete preparation population")
        if filename.is_file():
            actual.add(filename.relative_to(root).as_posix())
    C.need(custody["self_exclusions"] == ["custody.json"]
           and actual == set(custody["complete_files"]) | {"custody.json"}
           and custody["file_count"] == len(custody["complete_files"]),
           "whole result tree with one exact custody self exclusion")
    for relative, before in custody["complete_files"].items():
        value, fact = C.regular(C.path(root, relative), before["identity"])
        C.need(fact == before and inputs.bind(C.path(root, relative)) == value,
               "whole preparation result custody " + relative)
    C.need(custody["complete_bytes"] == sum(row["identity"]["bytes"]
                                          for row in custody["complete_files"].values()),
           "entire preparation result byte census")
    candidate.recheck()
    return {
        "schema": "heptatorch.main3908.generator131.preparation-readback.v1",
        "status": "PASS_COMPLETE_NINE_PREPARATION_PROCESSES_ONLY",
        "preparation": C.identity(raw), "source": spec["candidate_source"],
        "native": spec["candidate_native"], "actual_preparation_processes": 9,
        "joint_source": C.identity(joint), "joint_object": C.identity(joint_object),
        "probe64_request": C.identity(request), "actual_objects": 64,
        "actual_external_relocations": total, "complete_stack": stack,
        "tools": {"runtime": spec["runtime_tool"], "legacy": spec["legacy_tool"],
                  "compiler": spec["compiler"]},
        "original_cold_manifest_modified": False, "original11_compiles_claimed": 0,
        "original71_processes_claimed": 0, "original131_qualified": False,
    }
