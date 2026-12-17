"""Pure admission of both complete typed2877 cold builds and their whole source ancestry."""
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "384f49f24c58b0fdbc2ce9bbca1063fce1fee9751779ab1d85569417ab3fe6bf":
    raise AssertionError("complete typed2877 groups common source")
_spec = importlib.util.spec_from_file_location("typed2877_aux_binding_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
physical = common.load(HERE / "physical.py", "typed2877_groups_exact_physical_schemas",
    "9652e3fdcf0d23bfc18b2d92d009b427d5dd9c52ab73c3d8fde8b6dccf8e2b6c")
COLD = "tools/current_runtime/scoped_main_typed_triangle_cold_v1/"
COLD_INPUTS = {
    ".github/workflows/hia-scoped-main-typed-triangle-cold.yml": {
        "bytes": 29962,
        "sha256": "a8f69c343aa8e798918e8edf2316f9f34633f72a96d4b97bbdcd4eeae304ec54"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py": {
        "bytes": 47620,
        "sha256": "17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/export.py": {
        "bytes": 3618,
        "sha256": "37cf2f16fb8a2fffa1c55a43f1cf21f6289914bb130a5b0fd78dbae4374495fd"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/README.md": {
        "bytes": 8291,
        "sha256": "6d341936f2935568e1f08277784f0d6a61dbe8a5bc9194e50b01d8517475de70"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/source-contract.json": {
        "bytes": 56233,
        "sha256": "ca14181c836e62792ed239cb799bb294a71003c59a914bbd6e0a2fb64d0c9132"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/source-edits.json": {
        "bytes": 321353,
        "sha256": "16d57d3f4532758813a0e1217a5fbf14244d01d055499b8749e50a57ac810afa"
    },
    "tools/current_runtime/scoped_main_typed_triangle_cold_v1/workflow-edits.json": {
        "bytes": 203930,
        "sha256": "d45f5baefc19a21543eb78002a8ca9cf9996e0f8016dd021e47a05b62eb78d5e"
    }
}


def source_inputs():
    inputs = common.Inputs()
    for path, expected in COLD_INPUTS.items():
        inputs.read(common.ROOT / path, expected)
    contract = inputs.json(common.ROOT / COLD / "source-contract.json")
    need(contract["schema"] == "heptatorch.scoped-main-typed-triangle.double-cold.source-contract.v1"
         and contract["functions"] == 2877 and contract["units"] == 55
         and len(contract["fixed_inputs"]) == 213,
         "entire fixed original cold and source contract")
    result = dict(contract["fixed_inputs"])
    for path, expected in COLD_INPUTS.items():
        need(path not in result or result[path] == expected, "one complete source identity per path")
        result[path] = expected
    for path, expected in result.items():
        inputs.read(common.ROOT / path, expected)
    inputs.finish()
    return result


def capture_file_map(inputs, directory, rows):
    physical.file_map(rows, physical.COLD_STAT, False, "current physical file map")
    for name, expected in rows.items():
        path = directory / name
        inputs.read(path, {key:expected[key] for key in ("bytes", "sha256")})
        fact = inputs.facts[str(path)]
        actual = dict(bytes=fact["bytes"], sha256=fact["sha256"], mode=fact["mode"],
            stat={key:fact["stat"][key] for key in physical.COLD_STAT})
        need(actual == expected, "whole current physical file snapshot agrees after original reader")


def capture_native_files(inputs, directory, report):
    names = {"build.json", "runtime.hepta", "manifest.json", "heptatorch",
             "link.request.bin", "link.stderr"}
    names.update(row["name"] + suffix for row in report["units"]
                 for suffix in (".hepta", ".o", ".stderr"))
    for name in sorted(names):
        inputs.read(directory / name)
    for path, expected in report["inputs"].items():
        inputs.read(Path(path), expected)


def capture_receipt(inputs, directory):
    for name in ("runner.json", "runner.stdout", "runner.stderr"):
        inputs.read(directory / name)


def admit(root):
    root = Path(root).resolve(strict=True)
    source_before = source_inputs()
    custody = common.Inputs()
    for name, expected in source_before.items():
        custody.read(common.ROOT / name, expected)
    def current_read(path):
        path = Path(path).absolute()
        raw = custody.read(path)
        original = custody.facts[str(path)]
        fact = dict(bytes=original["bytes"], sha256=original["sha256"], mode=original["mode"],
                    stat={key:original["stat"][key] for key in physical.COLD_STAT})
        return raw, fact
    cold_path = common.ROOT / COLD / "cold.py"
    cold = common.load(cold_path,"typed2877_complete_original_cold_reader",COLD_INPUTS[COLD+"cold.py"])
    cold_code = common.actual_code(cold,cold_path,common.Inputs().read(cold_path))
    physical_path = HERE / "physical.py"
    physical_code = common.actual_code(physical, physical_path, current_read(physical_path)[0])
    contract = cold.decode(current_read(cold.CONTRACT)[0])
    fixed = cold.inputs(contract)
    original_contract = cold.original_contract(contract)
    original_recovery = cold.provenance(original_contract)
    derivation = cold.source_derivations()
    admission = root / "admission"
    output = root / "native-pair"
    source_raw, source_fact = current_read(admission / "result.json")
    source = cold.decode(source_raw)
    native_raw, native_fact = current_read(output / "result.json")
    native = cold.decode(native_raw)
    for report, phase, status in (
        (source,"source","PASS_COMPLETE_TYPED_MAIN2877_SOURCE_READBACK_ONLY"),
        (native,"native","PASS_EXACT_TYPED_MAIN2877_DOUBLE_COLD_BUILD_ONLY")):
        need(report["schema"] == "heptatorch.scoped-main-typed-triangle.double-cold.v1"
             and report["phase"] == phase and report["status"] == status
             and physical.same_file_map(report["complete_fixed_inputs"], fixed,
                 physical.COLD_STAT, False, "original source/native fixed inputs", fixed)
             and report["complete_receiving_source_derivations"] == derivation
             and report["original_source_recovery"] == original_recovery
             and report["all_fixed_inputs_unchanged"] is True
             and report["application_executed"] is False and report["Torch_executed"] is False
             and report["runtime_qualified"] is False
             and report["full_pytorch_rewrite_complete"] is False,
             "whole actual source/cold report and unchanged source-only qualification scope")
    expected_source_commands = cold.source_commands(admission,contract)
    need(len(source["supervised_processes"]) == len(expected_source_commands) == 2,
         "one actual complete checker and one actual complete constructor")
    for item, (phase, command) in zip(source["supervised_processes"],expected_source_commands):
        need(set(item) == {"phase","receipt"} and item["phase"] == phase
             and item["receipt"]["argv"] == command
             and item["receipt"]["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
             "entire original actual source command and unchanged deadline")
        cold.check_receipt(item["receipt"],admission / "processes" / phase)
        capture_receipt(custody, admission / "processes" / phase)
    proof, source_binding = cold.bind_composed(admission,contract)
    historical_source_binding = {key:source[key] for key in source_binding}
    need(physical.generated_files(historical_source_binding, "historical source phase")
             == physical.generated_files(source_binding, "current source phase")
         and native["complete_source_phase"] == dict(report=cold.identity(source_raw),
             binding=historical_source_binding,supervised_processes=source["supervised_processes"]),
         "whole historical source phase is retained and every current source byte/mode agrees")
    capture_file_map(custody, admission, source_binding["complete_generated_source_files"])
    candidate = admission / "composed/aggregate.hepta"
    compiler = root / "toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker = root / "linker16/generator-session-linker-image16"
    for path, expected in ((compiler,contract["compiler"]),(linker,contract["linker"])):
        need(cold.identity(current_read(path)[0]) == expected, "whole actual cold native tool")
    tools = {}
    for name, status in (("toolchain","PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
                         ("linker32","PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"),
                         ("linker16","PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY")):
        raw, fact = current_read(root / name / "build.json")
        report = cold.decode(raw)
        need(report["status"] == status and report["all_inputs_unchanged"] is True,
             "actual complete original toolchain result")
        for path, expected in report["inputs"].items():
            input_raw, input_fact = current_read(Path(path))
            need(dict(**cold.identity(input_raw),mode=input_fact["mode"]) == expected,
                 "every full original toolchain input preserves all bytes, digest and mode")
        tools[name] = dict(report=report,physical_report=fact)
    need(len(native["supervised_processes"]) == 4,
         "all actual partition/native host children from both colds")
    reports, snapshots, partitions = {}, {}, {}
    at = 0
    for side in ("a","b"):
        source_directory, native_directory = output / side / "source", output / side / "native"
        commands = (
            ("partition",[sys.executable,"-I","-S","-B",str(cold.relative(cold.PARTITION)),
                "--runtime",str(candidate),"--rng",str(cold.relative(cold.RNG)),
                "--owners",str(cold.relative(cold.OWNERS)),"--name",contract["partition_name"],
                "--prefix",contract["partition_prefix"],"--output",str(source_directory)]),
            ("native",[sys.executable,"-I","-S","-B",str(cold.relative(cold.BUILDER)),
                "--manifest",str(source_directory / "manifest.json"),"--source-root",str(source_directory),
                "--compiler",str(compiler),"--linker",str(linker),"--output",str(native_directory)]))
        for phase, command in commands:
            row = native["supervised_processes"][at]
            need(set(row) == {"side","phase","receipt"} and row["side"] == side and row["phase"] == phase
                 and row["receipt"]["argv"] == command
                 and row["receipt"]["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
                 "entire original cold command and unchanged budget")
            cold.check_receipt(row["receipt"],output / "processes" / (side+"-"+phase))
            capture_receipt(custody, output / "processes" / (side+"-"+phase))
            at += 1
        partitions[side] = cold.check_partition(source_directory,contract,proof,candidate)
        reports[side], snapshots[side] = cold.check_native(native_directory,contract)
        capture_file_map(custody, source_directory, partitions[side])
        capture_native_files(custody, native_directory, reports[side])
        capture_file_map(custody, native_directory, {
            "heptatorch":snapshots[side]["executable"],
            **{name+".o":fact for name,fact in snapshots[side]["objects"].items()}})
        need(reports[side]["profile"] == contract["partition_name"]
             and reports[side]["manifest_sha256"]
                 == cold.identity(current_read(source_directory / "manifest.json")[0])["sha256"]
             and all(reports[side][key] == value for key,value in
                 proof["complete_partition"]["current"]["complete_original_source_check"].items()),
             "entire actual native source admission equals the full checked current partition")
    left,right = reports["a"],reports["b"]
    for field in ("units","source_sha256","functions","blocks","instructions","units_planned",
                  "complete_core_bodies_matched","global_exports","module_dependencies","limits",
                  "native_sha256","native_bytes","stack","linker_image16_derivation"):
        need(left[field] == right[field], "whole deterministic original cold field: "+field)
    compared = []
    names = ["heptatorch","runtime.hepta","manifest.json","link.request.bin"]
    names += [row["name"]+suffix for row in left["units"] for suffix in (".hepta",".o")]
    for name in names:
        a,fa = current_read(output / "a/native" / name)
        b,fb = current_read(output / "b/native" / name)
        need(a == b and (fa["stat"]["st_dev"],fa["stat"]["st_ino"])
             != (fb["stat"]["st_dev"],fb["stat"]["st_ino"]),
             "every complete independent cold file and distinct inode: "+name)
        compared.append(dict(path=name,identity=cold.identity(a),distinct_inodes=True))
    total = sum(len(value["processes"]) for value in reports.values())
    expected = dict(native=dict(bytes=left["native_bytes"],sha256=left["native_sha256"]),
        source=contract["candidate"],functions=2877,units_per_cold=55,
        independently_produced_objects=110,complete_partition_files=partitions,
        application_compiler_linker_children=total,stack=left["stack"],
        complete_compared_files=compared,physical_build_files=snapshots,
        original_build_reports={side:cold.identity(current_read(output / side / "native/build.json")[0])
                                for side in ("a","b")},
        native_tools_executed=True,application_executed=False,Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    need(total == contract["expected_application_compiler_linker_children"] == 112
         and all(native[key] == value for key,value in expected.items()
                 if key not in {"complete_partition_files", "physical_build_files"})
         and physical.partition_files(native["complete_partition_files"], "historical partitions")
             == physical.partition_files(partitions, "current partitions")
         and physical.build_files(native["physical_build_files"], "historical native files")
             == physical.build_files(snapshots, "current native files"),
         "all original native fields, all112 children and every cold file byte/mode remain exact")
    historical_physical = dict(
        source_fixed_inputs=source["complete_fixed_inputs"],
        native_fixed_inputs=native["complete_fixed_inputs"],
        source_generated_files=historical_source_binding,
        native_generated_files=native["complete_source_phase"]["binding"],
        partition_files=native["complete_partition_files"],
        build_files=native["physical_build_files"])
    current_physical = dict(fixed_inputs=fixed, generated_source_files=source_binding,
                            partition_files=partitions, build_files=snapshots)
    physical.history_matches(current_physical, historical_physical, "complete cold custody")
    runtime = output / "a/native/heptatorch"
    binary_inputs = common.Inputs()
    binary_inputs.read(runtime,expected["native"])
    need(current_read(admission / "result.json") == (source_raw,source_fact)
         and current_read(output / "result.json") == (native_raw,native_fact)
         and cold.bind_composed(admission,contract) == (proof,source_binding)
         and cold.inputs(contract) == fixed
         and source_inputs() == source_before
         and common.actual_code(cold,cold_path,common.Inputs().read(cold_path)) == cold_code
         and common.actual_code(physical, physical_path, current_read(physical_path)[0]) == physical_code,
         "all whole source proofs, physical files, fixed inputs and reader code unchanged")
    binary_inputs.finish()
    complete_current_inputs = custody.finish()
    need(physical.file_map(complete_current_inputs, physical.INPUT_STAT, True,
                          "all complete current files"),
         "all current inputs retain exact seven-field physical custody")
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-cold-admission.v1",
        status="PASS_COMPLETE_CURRENT_TYPED2877_SOURCE_AND_BOTH_COLD_BUILDS",
        cold_root=str(root),runtime=str(runtime),native=expected["native"],
        runtime_file=binary_inputs.facts[str(runtime)],
        source=contract["candidate"],functions=2877,
        original_source_report=source,original_native_report=native,
        complete_original_build_reports=reports,complete_original_toolchain_reports=tools,
        complete_source_proof_files=source_binding,
        complete_historical_physical_receipts=historical_physical,
        complete_current_physical_readback=current_physical,
        complete_current_input_custody=complete_current_inputs,
        complete_source_derivations=derivation,complete_source_recovery=original_recovery,
        complete_current_source_inputs=source_before,complete_actual_cold_reader_code=cold_code,
        complete_actual_physical_schema_code=physical_code,
        selected_application_image="a",same_byte_independent_image_b_admitted=True,
        every_application_cold_source_object_ELF_and_process_stream_read=True,
        bootstrap_toolchain_reports_and_inputs_read=True,
        bootstrap_toolchain_process_streams_reread=False,
        native_executed_by_reader=False,compiler_executed_by_reader=False,
        actual_application_qualification=False,complete_3104_qualified=False,
        public_qualification="HOLD")
