"""Whole unified3997 image admission for the public Module/Optimizer Runtime.

No producer, compiler, native image or reference process is run here. The
reader reapplies every original object/stack and shared-reference predicate
to this image's complete saved low-level gate. Public Module/Optimizer
training and state roundtrip remain separate, unqualified obligations.
"""
import hashlib
import collections
import struct
import json
import os
from pathlib import Path
import stat
import types

_COMMON = {"bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"}
_SOURCE = {"bytes":13330061,"sha256":"d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1"}
_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def _need(ok, message):
    if not ok:
        raise ValueError(message)


def _read(path, expected):
    path = Path(path).absolute()
    before = path.lstat()
    _need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
          "canonical complete admission input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        _need(all(getattr(opened, key) == getattr(before, key) for key in _FIELDS),
              "opened original admission input identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    _need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
          == getattr(final, key) for key in _FIELDS), "stable complete admission bytes")
    actual = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    _need(actual == {key:expected[key] for key in ("bytes", "sha256")},
          "source-owned admission input identity")
    return raw


def admit(gate_root, repository, expected_contract, expected_source, *, template_contract):
    _need(expected_source == _SOURCE, "only the exact unified3997 source composition")
    repository = Path(repository).resolve(strict=True)
    root = repository / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1"
    common_path = root / "common.py"
    common_raw = _read(common_path, _COMMON)
    C = types.ModuleType("module_state_public_admission_common")
    C.__file__ = str(common_path)
    exec(compile(common_raw, str(common_path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    _need(C.ROOT == repository and _read(common_path, _COMMON) == common_raw,
          "source-owned complete repository and common module")
    inputs = C.Inputs()
    spec = C.decode(inputs.bind(root / "contract.json", expected_contract))
    template = C.decode(template_contract)
    allowed = ("native_execution_enabled", "actual_source_qualification", "status")
    C.need(template["native_execution_enabled"] is False
           and template["actual_source_qualification"] is None
           and {key:value for key,value in spec.items() if key not in allowed}
               == {key:value for key,value in template.items() if key not in allowed},
           "the installed native contract changes only explicit source activation fields")
    C.need(spec["schema"] == "heptatorch.main3908.unified-f64-mse-scalar-view44-native.v1"
           and spec["profile"] == "main3908-unified-f64-mse-scalar-view44-native-v1"
           and spec["optimizer_opcodes"] == [60201, 60202]
           and spec["candidate_source"] == _SOURCE
           and spec["native_execution_enabled"] is True
           and spec["strict_external_call_limit"] == 32768
           and spec["source_population"]["candidate_core_functions"] == 4005
           and spec["source_population"]["external_calls"] == 31738
           and spec["source_population"]["qualification_only_external_calls"] == 31745
           and spec["source_population"]["all_calls"] == 45297
           and spec["source_population"]["native_defined_functions"] == 4033
           and spec["source_population"]["global_exports"] == 4016
           and spec["source_population"]["objects"] == 64
           and spec["packing_limits"] == {"functions":256,"blocks":2560,"instructions":8192}
           and spec["packing_strategy"] == {"all_original_exported_symbols_preserved":True,"body_bytes_changed_by_placement":0,"changed_units":["main_callforward_3908_v1_15","main_callforward_3908_v1_61","main_callforward_3908_v1_19","main_callforward_3908_v1_27","main_callforward_3908_v1_33","main_callforward_3908_v1_41","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_50","main_callforward_3908_v1_51","main_callforward_3908_v1_52","main_callforward_3908_v1_53","main_callforward_3908_v1_54","main_callforward_3908_v1_55","main_callforward_3908_v1_57"],"complete_function_moves":[{"ABI":{"effects":["read","trap","write"],"parameters":["mutbuf","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_50","identity":{"blob_sha":"8daff36d6d3ed12b07040a5a8b24184dfa510f8d","bytes":4236,"sha256":"7df031a83f7b06083ba03391a8f432e22c688cb86203a40d873e7f90a809a655"},"name":"tosgd_try_previous_drop","to_unit":"main_callforward_3908_v1_51"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64","u64","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_15","identity":{"blob_sha":"941297993a00ddf1bafaaed5ba3feef65531e9e3","bytes":7494,"sha256":"2fadda32a5b1439382e8fda6ad5c59fffa0894e708f74fa7d33c0dc0bb2b80ba"},"name":"native_elu_fma64","to_unit":"main_callforward_3908_v1_61"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_19","identity":{"blob_sha":"ceee0b176ccde4342c09fde5758ee3e9b280691d","bytes":45691,"sha256":"3cec26c588a70f44ae8dc168c6472ce5c59672dc9ac6be18d74f6bd966c80f4a"},"name":"f64tanh3136_previous_avx512_word","to_unit":"main_callforward_3908_v1_61"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64","u64","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_27","identity":{"blob_sha":"17cf1c6375b606ef1be9a878729a57326d6722ef","bytes":34036,"sha256":"ea3d1fe2bb97cb0c743d63d2b7872e36992b1cf675a588c68ec4e374ad946f2a"},"name":"f64tanh3136_avx2_q0","to_unit":"main_callforward_3908_v1_61"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64","u64","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_27","identity":{"blob_sha":"1073d3e8af07631313a1ba9de21254503db37bae","bytes":34613,"sha256":"81927f1e14fb1aa98881d83cc39725a39269dd876dca63c59094e9b76ace67bf"},"name":"f64tanh3136_avx2_q1","to_unit":"main_callforward_3908_v1_61"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64","u64","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_27","identity":{"blob_sha":"13f3eab96835afd9ccbad83b1999b84063c3400b","bytes":35600,"sha256":"e86051ed58b9e56ba1f89b1f45841ae35ced958bfd56712955698962819ecab7"},"name":"f64tanh3136_avx2_q2","to_unit":"main_callforward_3908_v1_61"},{"ABI":{"effects":["read","trap","write"],"parameters":["u64","u64","u64"],"results":["u64"]},"from_unit":"main_callforward_3908_v1_27","identity":{"blob_sha":"9ec71fe4a9a061267afaed00df850796a945e8c3","bytes":35469,"sha256":"2861053861e56c763d2aab587f41ae4922f41d70558d2effd41a0b1d0f3a9737"},"name":"f64tanh3136_avx2_q3","to_unit":"main_callforward_3908_v1_61"}],"complete_module_order":["rng03","main_callforward_3908_v1_00","main_callforward_3908_v1_01","main_callforward_3908_v1_02","main_callforward_3908_v1_03","main_callforward_3908_v1_04","main_callforward_3908_v1_05","main_callforward_3908_v1_06","main_callforward_3908_v1_07","main_callforward_3908_v1_08","main_callforward_3908_v1_09","main_callforward_3908_v1_10","main_callforward_3908_v1_11","main_callforward_3908_v1_12","main_callforward_3908_v1_13","main_callforward_3908_v1_14","main_callforward_3908_v1_15","main_callforward_3908_v1_16","main_callforward_3908_v1_61","main_callforward_3908_v1_17","main_callforward_3908_v1_18","main_callforward_3908_v1_19","main_callforward_3908_v1_20","main_callforward_3908_v1_21","main_callforward_3908_v1_22","main_callforward_3908_v1_23","main_callforward_3908_v1_24","main_callforward_3908_v1_25","main_callforward_3908_v1_26","main_callforward_3908_v1_27","main_callforward_3908_v1_28","main_callforward_3908_v1_29","main_callforward_3908_v1_30","main_callforward_3908_v1_31","main_callforward_3908_v1_32","main_callforward_3908_v1_33","main_callforward_3908_v1_34","main_callforward_3908_v1_35","main_callforward_3908_v1_36","main_callforward_3908_v1_37","main_callforward_3908_v1_38","main_callforward_3908_v1_39","main_callforward_3908_v1_40","main_callforward_3908_v1_41","main_callforward_3908_v1_42","main_callforward_3908_v1_43","main_callforward_3908_v1_44","main_callforward_3908_v1_45","main_callforward_3908_v1_46","main_callforward_3908_v1_47","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_50","main_callforward_3908_v1_51","main_callforward_3908_v1_52","main_callforward_3908_v1_53","main_callforward_3908_v1_54","main_callforward_3908_v1_55","main_callforward_3908_v1_56","main_callforward_3908_v1_57","main_callforward_3908_v1_58","main_callforward_3908_v1_59","main_callforward_3908_v1_60","owners"],"function_DFS":"whole aggregate-root order and complete call-site encounter order; original parent checker retains its own unchanged sorted-callee DFS","hard_limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"instructions":8192,"object_bytes":1048576,"objects":64,"signatures":256,"source_bytes":1048576,"strict_external_calls":32768},"legacy_heuristic":{"applies_to_this_strategy":False,"blocks":1000,"functions":65,"instructions":3600,"legacy_profiles_unchanged":True},"name":"preserve4005-bodies-view44-seven-intact-moves-v1","new_helper_placements":{},"old_function_moves":7,"unit_definition_order":"affected units use original-root complete-call-site-encounter-order local dependency-first DFS; unaffected units remain whole-byte identical","unit_export_order":"complete original export order, removing exact outgoing moves and appending exact incoming moves","unit_import_order":"sorted unique complete callees outside the local definition set","whole_unchanged_units":49},
           "the explicitly activated new source contract, not an old Exp/current profile")
    for name, pin in spec["local_inputs"].items():
        inputs.bind(C.relative(root, name), pin)
    for group in ("dependencies", "reference_inputs"):
        for pin in spec[group].values():
            inputs.bind(C.relative(repository, pin["path"]), pin)
    gate_root = Path(gate_root).resolve(strict=True)
    report_raw = inputs.bind(gate_root / "report.json")
    report = C.decode(report_raw)
    C.need(report["schema"] == "heptatorch.unified4005.lowlevel-actual-gate.v1"
           and report["status"] == "PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY"
           and report["candidate_source"] == _SOURCE
           and report["historical_image_qualification_transferred"] is False
           and report["actual_two_cold_processes"] == 130
           and report["actual_probe_preparation_processes"] == 2
           and report["actual_application_sessions"] == 110
           and report["actual_owned_entry_processes"] == 17
           and report["actual_owned_entry_seed_sessions"] == 2
           and report["actual_reference_processes"] == 1
           and report["actual_outer_supervised_phases"] == 5,
           "complete new low-level55x2/17/82 gate and its distinct process populations")
    labels = ["build", "application-a", "application-b", "owned-entry", "reference"]
    C.need([x["label"] for x in report["processes"]] == labels
           and set(report["results"]) == set(labels), "all five complete process phases in order")
    for row in report["processes"]:
        receipt = row["complete_receipt"]
        C.need(receipt["started"] is True and receipt["exit_code"] == 0
               and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and not receipt["forced_cleanup"] and not receipt.get("timed_out")
               and not receipt.get("execution_error") and not receipt["cleanup_errors"]
               and not receipt["running_descendants_after_cleanup"]
               and not receipt["terminated_process_groups"],
               "original process-tree/EOF/failure predicates")
        directory = gate_root / "processes" / row["label"]
        C.need(C.decode(inputs.bind(directory / "runner.json")) == receipt,
               "complete saved supervisor receipt is the actual phase receipt")
        for channel in ("stdout", "stderr"):
            raw = inputs.bind(directory / ("runner." + channel), receipt[channel + "_sha256"])
            C.need(len(raw) == receipt[channel + "_bytes"]
                   and (channel != "stderr" or raw == b""), "whole original streams and strict clean stderr")
    B = inputs.module(root / "build.py", spec["local_inputs"]["build.py"], "module_state_actual_build_reader")
    portable = inputs.module(root / "portable.py", spec["local_inputs"]["portable.py"], "module_state_actual_portable")
    inspector_pin = spec["dependencies"]["stack_inspector"]
    inspector = inputs.module(C.relative(repository, inspector_pin["path"]), inspector_pin,
                              "module_state_actual_stack")
    elf = inputs.module(root / "elf.py", spec["local_inputs"]["elf.py"], "module_state_actual_ELF")
    build = gate_root / "build"
    built_raw = inputs.bind(build / "result.json")
    built = C.decode(built_raw)
    C.need(built == report["results"]["build"]
           and built["status"] == "PASS_UNIFIED4005_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"
           and built["candidate_source"] == _SOURCE and built["actual_cold_processes"] == 130
           and len(built["private_probe_preparation_processes"]) == 2,
           "whole actual build report and complete parent association")
    C.need(built["complete_inputs_after"] == built["complete_inputs"],
           "entire original build-input population unchanged at build completion")
    for path, before in built["complete_inputs"].items():
        inputs.bind(path, before["identity"])
        C.need(inputs.rows[str(Path(path).resolve())] == before,
               "whole original tool/source/build input and seven physical fields")
    tool_matches = [path for path, row in built["complete_inputs"].items()
                    if row["identity"] == built["runtime_tool_report"]]
    C.need(len(tool_matches) == 1, "unique complete actual HIASTKR1 tool report")
    runtime_tool = C.decode(inputs.bind(tool_matches[0], built["runtime_tool_report"]))
    C.need(runtime_tool["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
           and runtime_tool["native_identity_locked"] is True
           and runtime_tool["native"] == spec["tools"]["runtime_linker"]
           and runtime_tool["original_runtime_reproduced"] is True
           and runtime_tool["complete_inputs_unchanged"] is True
           and len(runtime_tool["processes"]) == 6,
           "separate original six-process HIASTKR1 image16 lineage")
    source = Path(built["source_directory"]).resolve(strict=True)
    q = B.source_admission(spec, source, inputs)
    audits, object_sets = [], []
    for index, side in enumerate(("a", "b")):
        actual, objects, unused = B.inspect_build(portable, inspector, elf, spec, source,
                                                build / "cold" / side, inputs)
        C.need(actual == built["cold"][index]
               and C.decode(inputs.bind(build / "cold" / side / "complete-ELF-stack.json")) == actual,
               "all64 complete source/object/ELF/stack rows independently reapplied")
        audits.append(actual)
        object_sets.append(objects)
    C.need(audits[0]["image"] == audits[1]["image"] == built["image"]
           and object_sets[0] == object_sets[1], "two fresh cold images and all64 objects byte equal")
    joint = inputs.bind(source / "qualification/owners_probe.hepta", spec["owners_probe"])
    joint_parsed = portable.parse_source(joint, unit=True)
    joint_object = inputs.bind(build / "owners_probe.o", built["private_probe"]["object"])
    imports = collections.Counter(name.decode("ascii")
        for body in joint_parsed["definitions"].values() for name in portable.CALL.findall(body)
        if name.decode("ascii") in joint_parsed["imports"])
    joint_elf = elf.audit_object(joint_object, joint_parsed, imports)
    joint_stack = inspector.inspect(joint, joint_object)
    joint_budget = inspector.longest(
        [row["stack"] for row in audits[0]["complete_objects"][:-1]] + [joint_stack])
    relocations = sum(row["ELF"]["actual_relocation_count"]
                      for row in audits[0]["complete_objects"][:-1]) + joint_elf["actual_relocation_count"]
    probe_image = inputs.bind(build / "entry-probe", built["private_probe"]["image"])
    C.need(relocations == 31745 < 32768 and joint_budget["maximum_path_bytes"] <= 8384512
           and joint_budget["required_stack_bytes"] <= 8388608
           and joint_budget["reserved_helper_and_startup_bytes"] == 4096
           and probe_image[:6] == b"\x7fELF\x02\x01" and len(probe_image) <= 16777216
           and struct.unpack_from("<H", probe_image, 16)[0] == 2,
           "actual separate64-object probe ELF, unchanged strict relocations and machine stack")
    joint_audit = dict(source=C.identity(joint), object=C.identity(joint_object),
        image=C.identity(probe_image), actual_relocations=relocations, ELF=joint_elf, stack=joint_budget)
    C.need(joint_audit == built["private_probe"], "whole joint qualification audit reapplied")
    objects = object_sets[0][:-1] + [joint_object]
    request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    names = ["01-compile-original-owner-probe", "02-link-original-owner-probe"]
    for index, (name, wanted_input, wanted_output, role) in enumerate(zip(
            names, (joint, request), (joint_object, probe_image), ("compiler", "runtime_linker"))):
        row = built["private_probe_preparation_processes"][index]
        directory = build / "probe-preparation" / name
        C.need(row["name"] == name and row["started"] is True and row["exit_code"] == 0
               and row["stdout_EOF"] is True and row["stderr_EOF"] is True
               and not row.get("timed_out") and not row.get("error")
               and row["tool"] == spec["tools"][role]
               and row["input"] == C.identity(wanted_input)
               and row["stdout"] == C.identity(wanted_output)
               and row["stderr"] == C.identity(b"") and row["environment"] == {"PATH": ""}
               and row["deadline_seconds"] == 120,
               "two independent actual probe tools, unchanged environment and failure predicates")
        C.need(C.decode(inputs.bind(directory / "terminal.json")) == row
               and inputs.bind(directory / "request.bin", row["input"]) == wanted_input
               and inputs.bind(directory / "stdout.bin", row["stdout"]) == wanted_output
               and inputs.bind(directory / "stderr.bin", row["stderr"]) == b"",
               "complete original probe requests, raw outputs and terminal receipts")
    native = built["image"]
    for side in ("a", "b"):
        C.need(os.access(build / "cold" / side / "heptatorch", os.X_OK),
               "both admitted images are executable")
        row = C.decode(inputs.bind(gate_root / side / "report.json"))
        C.need(row == report["results"]["application-" + side]
               and row["native"] == native and row["candidate_source"] == _SOURCE
               and row["status"] == "PASS_STATE_COPY_NATIVE55_ONLY"
               and len(row["cases"]) == len(row["sessions"]) == 55,
               "whole actual same-image original55-case report")
    owned = C.decode(inputs.bind(gate_root / "owned-entry/report.json"))
    C.need(owned == report["results"]["owned-entry"]
           and owned["status"] == "PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY"
           and len(owned["processes"]) == 17 and len(owned["sessions"]) == 2
           and owned["probe"] == built["private_probe"]["image"],
           "all original owned-entry mutation, overflow, bounds and rollback processes")
    join_root = gate_root / "reference-join"
    joined = C.decode(inputs.bind(join_root / "report.json"))
    C.need(joined == report["results"]["reference"]
           and joined["status"] == "PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY",
           "whole pinned-reference join")
    reference = C.decode(inputs.bind(join_root / "reference/report.json"))
    runner_pin = spec["reference_inputs"]["runner"]
    R = inputs.module(C.relative(repository, runner_pin["path"]), runner_pin,
                      "module_state_original_shared_reference_reader")
    comparisons = [R.join(report["results"]["application-" + side], reference) for side in ("a", "b")]
    C.need(comparisons == joined["complete_comparisons"]
           and reference == joined["complete_actual_reference"],
           "all82 exact original cross-execution comparisons reapplied to full saved reports")
    custody = C.decode(inputs.bind(gate_root / "custody.json"))
    C.need(custody["self_exclusions"] == ["custody.json"], "only honest final custody self-exclusion")
    actual_paths = set()
    for path in gate_root.rglob("*"):
        C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
               "complete ordinary gate tree")
        if path.is_file() and path != gate_root / "custody.json":
            relative = path.relative_to(gate_root).as_posix()
            actual_paths.add(relative)
            wanted = custody["complete_files"][relative]
            value = inputs.bind(path, wanted["identity"])
            C.need(inputs.rows[str(path.resolve())] == wanted, "complete original physical custody unchanged")
    C.need(actual_paths == set(custody["complete_files"])
           and len(actual_paths) == custody["files"]
           and sum(x["identity"]["bytes"] for x in custody["complete_files"].values()) == custody["bytes"],
           "entire saved original success population with no omitted or extra files")
    return dict(schema="heptatorch.training-unified.public-native-admission.v1",
        status="PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY", source=_SOURCE, native=native,
        actual_source_qualification=q, complete_build=built, complete_cold_audits=audits,
        complete_probe_audit=joint_audit,
        actual_ELF_relocation_rows_per_cold=31738, original_strict_global_relocation_limit=32768,
        all_source_call_sites=45297, actual_cold_processes=130,
        separate_probe_preparation_processes=2, actual_application_cases=110,
        actual_owned_entry_processes=17, complete_shared_reference_comparisons=comparisons,
        complete_gate_report=C.identity(report_raw), complete_custody=custody,
        complete_inputs=inputs.rows, complete_inputs_after=inputs.recheck(),
        Module_application_qualified=False, Optimizer_application_qualified=False,
        Training_application_qualified=False,
        old_image_qualification_transferred=False,
        producer_or_native_executed_by_reader=False)
