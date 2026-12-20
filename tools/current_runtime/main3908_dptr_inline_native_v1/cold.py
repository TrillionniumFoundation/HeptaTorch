"""Preserve all original native predicates and audit actual relocations for two exact64-object3908 builds."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

def check_native_arguments(output, report, contract):
    need(report["actual_process_recording_derivation"]["current"] == contract["recorded_builder"]
         and report["actual_process_recording_derivation"]["complete_original_source_inverse"] is True
         and report["actual_process_recording_derivation"]["all_original_native_acceptance_predicates_preserved"] is True
         and report["actual_process_recording_derivation"]["candidate_Owner_support_source"] == contract["Owner_source"]
         and report["actual_process_recording_derivation"]["original_Owner_support_source"] == contract["original_Owner_source"]
         and report["actual_process_recording_derivation"]["Owner_support_source_unchanged"] is False
         and report["actual_process_recording_derivation"]["exact_Owner_support_identity_rebound"] is True,
         "complete original native predicates with explicit argument recording")
    read(output / "complete-recorded-image16-builder.py", contract["recorded_builder"])
    need(len(report["processes"]) == 65, "all64 compiler invocations and one streamed linker")
    for row in report["processes"]:
        link = row["name"] == "link"
        tool = output / "toolchain" / ("stack-linker-session" if link else "stack-module-compiler")
        expected = contract["linker"] if link else contract["compiler"]
        need(row["argv"] == [str(tool)] and row["cwd"] == str(output)
             and row["environment"] == {"PATH": ""} and row["timeout_seconds"] == 120
             and row["tool_identity"] == expected and identity(read(tool)[0]) == expected,
             "actual argv/cwd/environment/timeout and complete selected native tool")


def execute(output, base, upstream, contract, compiler, linkers, report):
    global ROOT, UPSTREAM, SOURCE_MODULE, LINKER_MODULE, ELF_MODULE, module, relative, PARTITION, BUILDER, RNG, OWNERS, SUPERVISOR
    global check_receipt, check_partition, check_native
    ROOT, UPSTREAM = base, upstream
    inputs = common.bind_inputs(base, contract)
    LINKER_MODULE = inputs.module(HERE / "linker.py", "main3884_actual_qualified_linker_pair",
                                  contract["local_inputs"]["linker.py"])
    LINKER_MODULE.rebind(output.parent, base, upstream, contract)
    SOURCE_MODULE = inputs.module(HERE / "source.py", "public32_exact_literal_admission",
                                  contract["local_inputs"]["source.py"])
    ELF_MODULE = inputs.module(HERE / "relocations.py", "main3908_complete_actual_ELF_relocations",
                               contract["local_inputs"]["relocations.py"])
    old, _ = SOURCE_MODULE.originals(inputs, base, contract)
    module, relative = old.module, old.relative
    PARTITION, BUILDER, RNG, OWNERS, SUPERVISOR = old.PARTITION, old.BUILDER, old.RNG, old.OWNERS, old.SUPERVISOR
    check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native
    native_pair(output, contract, compiler, linkers, report)
    report["all_fixed_inputs_unchanged"] = True
    report["complete_fixed_inputs"] = inputs.finish()
    return report


def native_pair(output, contract, compiler, linkers, report):
    need(compiler is not None and set(linkers) == {"a", "b"}, "fresh fixed compiler and both independent qualified linker paths required")
    for path, expected in ((compiler, contract["compiler"]), (linkers["a"], contract["linker"]), (linkers["b"], contract["linker"])):
        raw, _ = read(path)
        need(identity(raw) == expected, "whole fresh pinned native tool")
    root = output.parent
    admission = root / "admission"
    admitted_raw, admitted_fact = read(admission / "result.json")
    proof, source_binding = SOURCE_MODULE.bind(admission, ROOT, contract)
    candidate = admission / "complete-source" / "composed.hepta"
    report["complete_source_phase"] = dict(report=identity(admitted_raw), binding=source_binding)
    tool_report = decode(read(root / "streamed-linker/toolchain/build.json")[0])
    need(tool_report["status"] == "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
         and tool_report["all_inputs_unchanged"] is True,
         "actual successful original toolchain in this same producer workspace")
    tool_binding = LINKER_MODULE.rebind(root, ROOT, UPSTREAM, contract)
    need(tool_binding["native"] == contract["linker"]
         and tool_binding["fresh_candidate_native_children"] == 8,
         "actual qualified streamed linker and both current independently built tools")
    supervisor = module(relative(SUPERVISOR), "common2778_original_process_supervisor")
    process_root = output / "processes"
    process_root.mkdir()
    snapshots = {}
    reports = {}
    partitions = {}
    audits = {}
    for side in ("a", "b"):
        linker = linkers[side]
        source = output / side / "source"
        native = output / side / "native"
        commands = (
            ("partition", [sys.executable, "-I", "-S", "-B",
                str(common.relative(common.ROOT, contract["partitioner_path"])),
                "--runtime", str(candidate),
                "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
                "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
                "--name", contract["partition_name"],
                "--prefix", contract["partition_prefix"], "--output", str(source)]),
            ("native", [sys.executable, "-I", "-S", "-B", str(HERE / "native_build.py"),
                "--base", str(ROOT), "--upstream", str(UPSTREAM),
                "--manifest", str(source / "manifest.json"), "--source-root", str(source),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(native)]),
        )
        for phase, command in commands:
            directory = process_root / (side + "-" + phase)
            directory.mkdir()
            receipt = supervisor.execute(command, directory, contract["outer_phase_timeout_seconds"], cwd=ROOT)
            report["supervised_processes"].append(dict(side=side, phase=phase, receipt=receipt))
            save(output / "result.json", report)
            check_receipt(receipt, directory)
            need(receipt["argv"] == command
                 and receipt["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
                 "actual cold command and unchanged source/native phase timeout")
            if phase == "partition":
                partitions[side] = check_partition(source, contract, proof, candidate)
        reports[side], snapshots[side] = check_native(native, contract)
        check_native_arguments(native, reports[side], contract)
        audited_plan = SOURCE_MODULE.fixed_plan(common.Inputs(), contract)
        audits[side] = ELF_MODULE.audit(native, ROOT, contract, audited_plan, reports[side])
        report["complete_actual_ELF_and_stack_audits"] = audits
        save(output / "result.json", report)
        need(reports[side]["profile"] == contract["partition_name"]
             and reports[side]["manifest_sha256"] == identity(read(source / "manifest.json")[0])["sha256"]
             and all(reports[side][key] == value for key, value in
                     proof["complete_partition"]["current"]["complete_original_source_check"].items()),
             "full actual native source admission equals the source-checked current partition")
        need(check_partition(source, contract, proof, candidate) == partitions[side],
             "all complete partition physical files unchanged through native compilation")
    left, right = reports["a"], reports["b"]
    need(all(row["actual_ELF_relocation_rows"] == 31671 < row["strict_limit"] == 32768
             and row["all_source_calls"] == 43583
             and row["status"] == "PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK"
             for row in audits.values())
         and audits["a"]["complete_forwarder_frame_records"] == audits["b"]["complete_forwarder_frame_records"]
         and audits["a"]["original_machine_stack"] == audits["b"]["original_machine_stack"],
         "both complete actual ELF populations and every original and added real machine-frame path")
    for field in ("units", "source_sha256", "functions", "blocks", "instructions", "units_planned",
                  "complete_core_bodies_matched", "global_exports", "module_dependencies", "limits",
                  "native_sha256", "native_bytes", "stack", "linker_image16_derivation",
                  "qualified_streamed_linker_derivation"):
        need(left[field] == right[field], "complete deterministic cold report field: " + field)
    compared = []
    names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]
    names += [row["name"] + suffix for row in left["units"] for suffix in (".hepta", ".o")]
    for name in names:
        a, fa = read(output / "a/native" / name)
        b, fb = read(output / "b/native" / name)
        need(a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])
             != (fb["stat"]["st_dev"], fb["stat"]["st_ino"]),
             "all independently produced cold bytes and distinct files: " + name)
        compared.append(dict(path=name, identity=identity(a), distinct_inodes=True))
    for side in ("a", "b"):
        check_native(output / side / "native", contract)
    need(read(admission / "result.json") == (admitted_raw, admitted_fact)
         and SOURCE_MODULE.bind(admission, ROOT, contract) == (proof, source_binding),
         "whole source-phase report and every generated source unchanged after both cold builds")
    total = sum(len(value["processes"]) for value in reports.values())
    need(total == contract["expected_application_compiler_linker_children"] == 130,
         "complete two-cold compiler/linker process count")
    need(LINKER_MODULE.rebind(root, ROOT, UPSTREAM, contract) == tool_binding,
         "every fresh original tool report, input and executable remains unchanged through both runtime builds")
    report.update(status="PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY",
                  native=dict(bytes=left["native_bytes"], sha256=left["native_sha256"]),
                  source=contract["candidate"],
                  functions=3908, units_per_cold=64, independently_produced_objects=128,
                  complete_qualified_streamed_linker_pair=tool_binding,
                  separately_recorded_fresh_linker_children=8,
                  original_global_source_prediction_accepted=True,
                  parent_original_global_source_prediction_accepted=True,
                  historical3884_original_global_source_prediction_accepted=False,
                  predicted_external_source_calls=31671,
                  actual_ELF_relocation_rows_independently_counted_here=True,
                  actual_ELF_relocation_rows_per_cold=31671,
                  unchanged_strict_global_relocation_limit=32768,
                  complete_actual_ELF_and_stack_audits=audits,
                  actual_numeric_or_performance_qualification_pending=True,
                  complete_partition_files=partitions,
                  application_compiler_linker_children=total, stack=left["stack"],
                  complete_compared_files=compared, physical_build_files=snapshots,
                  original_build_reports={side: identity(read(output / side / "native/build.json")[0])
                                          for side in ("a", "b")},
                  native_tools_executed=True, application_executed=False,
                  Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)

