"""Pure admission of both complete main2817 cold builds and their whole source ancestry."""
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "6ee44df1f504c408b2993cf02a5826aacbf8bcc6dff4ed7a0324687ebe5a6e01":
    raise AssertionError("complete main2817 application common source")
_spec = importlib.util.spec_from_file_location("main2817_binding_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
COLD = "tools/current_runtime/common2817_cold_v1/"
COLD_INPUTS = {
    "tools/current_runtime/common2817_cold_v1/source-contract.json": {
        "bytes": 50605,
        "sha256": "60376d58d0fe38c5ab384644581a8fa094a375605695b1ad7f0d84b33d52992b"
    },
    "tools/current_runtime/common2817_cold_v1/source-edits.json": {
        "bytes": 193700,
        "sha256": "16fca84021924d30102b709d4e044188b6f941e41654e049f751a6773af687ae"
    },
    ".github/workflows/hia-common2817-double-cold.yml": {
        "bytes": 27627,
        "sha256": "ab40827f754741af431cdff09f653544bd13f0405e66f2b6ff9eda709dbbf8c4"
    },
    "tools/current_runtime/common2817_cold_v1/workflow-edits.json": {
        "bytes": 129873,
        "sha256": "ccba09009488d3e841b7faccf62a86198214d83e27bf802497b1a44376cbcb8d"
    },
    "tools/current_runtime/common2817_cold_v1/cold.py": {
        "bytes": 42185,
        "sha256": "6137e1378317906dcc2755685d9566891ee3237aaa71a80318cbee500f4bdea5"
    },
    "tools/current_runtime/common2817_cold_v1/export.py": {
        "bytes": 3600,
        "sha256": "91d0fc8a72157984d9e65ff270181629e5d4df9ddb9f81f2608cf2f5cfe5a474"
    },
    "tools/current_runtime/common2817_cold_v1/README.md": {
        "bytes": 6845,
        "sha256": "8e8c6d337e19714c854bd3bb59f53b5058f6a074c4d5f7df5d6761af985f1308"
    }
}


def source_inputs():
    inputs = common.Inputs()
    for path, expected in COLD_INPUTS.items():
        inputs.read(common.ROOT / path, expected)
    contract = inputs.json(common.ROOT / COLD / "source-contract.json")
    need(contract["schema"] == "heptatorch.common2817.double-cold.source-contract.v1"
         and contract["functions"] == 2817 and contract["units"] == 54
         and len(contract["fixed_inputs"]) == 194,
         "entire fixed original cold and source contract")
    result = dict(contract["fixed_inputs"])
    for path, expected in COLD_INPUTS.items():
        need(path not in result or result[path] == expected, "one complete source identity per path")
        result[path] = expected
    for path, expected in result.items():
        inputs.read(common.ROOT / path, expected)
    inputs.finish()
    return result


def admit(root):
    root = Path(root).resolve(strict=True)
    source_before = source_inputs()
    cold_path = common.ROOT / COLD / "cold.py"
    cold = common.load(cold_path,"main2817_complete_original_cold_reader",COLD_INPUTS[COLD+"cold.py"])
    cold_code = common.actual_code(cold,cold_path,common.Inputs().read(cold_path))
    contract = cold.decode(cold.read(cold.CONTRACT)[0])
    fixed = cold.inputs(contract)
    original_contract = cold.original_contract(contract)
    original_recovery = cold.provenance(original_contract)
    derivation = cold.source_derivations()
    admission = root / "admission"
    output = root / "native-pair"
    source_raw, source_fact = cold.read(admission / "result.json")
    source = cold.decode(source_raw)
    native_raw, native_fact = cold.read(output / "result.json")
    native = cold.decode(native_raw)
    for report, phase, status in (
        (source,"source","PASS_COMPLETE_MAIN2817_SOURCE_READBACK_ONLY"),
        (native,"native","PASS_EXACT_MAIN2817_DOUBLE_COLD_BUILD_ONLY")):
        need(report["schema"] == "heptatorch.common2817.double-cold.v1"
             and report["phase"] == phase and report["status"] == status
             and report["complete_fixed_inputs"] == fixed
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
    proof, source_binding = cold.bind_composed(admission,contract)
    need(all(source[key] == value for key,value in source_binding.items())
         and native["complete_source_phase"] == dict(report=cold.identity(source_raw),
             binding=source_binding,supervised_processes=source["supervised_processes"]),
         "every complete source-phase file, receipt and physical admission agrees")
    candidate = admission / "composed/aggregate.hepta"
    compiler = root / "toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker = root / "linker16/generator-session-linker-image16"
    for path, expected in ((compiler,contract["compiler"]),(linker,contract["linker"])):
        need(cold.identity(cold.read(path)[0]) == expected, "whole actual cold native tool")
    tools = {}
    for name, status in (("toolchain","PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
                         ("linker32","PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"),
                         ("linker16","PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY")):
        raw, fact = cold.read(root / name / "build.json")
        report = cold.decode(raw)
        need(report["status"] == status and report["all_inputs_unchanged"] is True,
             "actual complete original toolchain result")
        for path, expected in report["inputs"].items():
            input_raw, input_fact = cold.read(Path(path))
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
            at += 1
        partitions[side] = cold.check_partition(source_directory,contract,proof,candidate)
        reports[side], snapshots[side] = cold.check_native(native_directory,contract)
        need(reports[side]["profile"] == contract["partition_name"]
             and reports[side]["manifest_sha256"]
                 == cold.identity(cold.read(source_directory / "manifest.json")[0])["sha256"]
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
        a,fa = cold.read(output / "a/native" / name)
        b,fb = cold.read(output / "b/native" / name)
        need(a == b and (fa["stat"]["st_dev"],fa["stat"]["st_ino"])
             != (fb["stat"]["st_dev"],fb["stat"]["st_ino"]),
             "every complete independent cold file and distinct inode: "+name)
        compared.append(dict(path=name,identity=cold.identity(a),distinct_inodes=True))
    total = sum(len(value["processes"]) for value in reports.values())
    expected = dict(native=dict(bytes=left["native_bytes"],sha256=left["native_sha256"]),
        source=contract["candidate"],functions=2817,units_per_cold=54,
        independently_produced_objects=108,complete_partition_files=partitions,
        application_compiler_linker_children=total,stack=left["stack"],
        complete_compared_files=compared,physical_build_files=snapshots,
        original_build_reports={side:cold.identity(cold.read(output / side / "native/build.json")[0])
                                for side in ("a","b")},
        native_tools_executed=True,application_executed=False,Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    need(total == contract["expected_application_compiler_linker_children"] == 110
         and all(native[key] == value for key,value in expected.items()),
         "all complete original native result fields and every compiler/linker child")
    runtime = output / "a/native/heptatorch"
    binary_inputs = common.Inputs()
    binary_inputs.read(runtime,expected["native"])
    need(cold.read(admission / "result.json") == (source_raw,source_fact)
         and cold.read(output / "result.json") == (native_raw,native_fact)
         and cold.bind_composed(admission,contract) == (proof,source_binding)
         and cold.inputs(contract) == fixed
         and source_inputs() == source_before
         and common.actual_code(cold,cold_path,common.Inputs().read(cold_path)) == cold_code,
         "all whole source proofs, physical files, fixed inputs and reader code unchanged")
    binary_inputs.finish()
    return dict(schema="heptatorch.main2817.coexist225.application-cold-admission.v1",
        status="PASS_COMPLETE_CURRENT_MAIN2817_SOURCE_AND_BOTH_COLD_BUILDS",
        cold_root=str(root),runtime=str(runtime),native=expected["native"],
        runtime_stat=binary_inputs.facts[str(runtime)]["stat"],
        source=contract["candidate"],functions=2817,
        original_source_report=source,original_native_report=native,
        complete_original_build_reports=reports,complete_original_toolchain_reports=tools,
        complete_source_proof_files=source_binding,
        complete_source_derivations=derivation,complete_source_recovery=original_recovery,
        complete_current_source_inputs=source_before,complete_actual_cold_reader_code=cold_code,
        selected_application_image="a",same_byte_independent_image_b_admitted=True,
        every_application_cold_source_object_ELF_and_process_stream_read=True,
        bootstrap_toolchain_reports_and_inputs_read=True,
        bootstrap_toolchain_process_streams_reread=False,
        native_executed_by_reader=False,compiler_executed_by_reader=False,
        actual_application_qualification=False,complete_3104_qualified=False,
        public_qualification="HOLD")
