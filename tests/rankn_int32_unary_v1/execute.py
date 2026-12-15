"""Append both complete Int32 and original I64 unary populations on admitted2371."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "sources.py": "931da9e3ceb26a38bf3a7dcbaa49f62e009d27238f598ddb62fd01e8534f4da2",
    "preflight.py": "f528ef1a0fe1dcc2a57a9127a4d5d45158b8f93b8accfe4733061c7217715b33",
    "entry.py": "4d46dede836b6b1a9ffdff611e0797e6a3d386adea4ec50c1f7b5dae321b0328",
    "build_binding.py": "dd124a0410022f4e69c5766e69fc49fff2b9fa5a02d233f40aaded722115d2d3"
}
REQUIRED = {
    "reference-int32-unary","native-int32-unary","replay-int32-unary","reader-controls-int32-unary",
    "reference-i64-unary","native-i64-unary","replay-i64-unary","reader-controls-i64-unary",
}
CONTROL_NAMES = {
    "logical-result-bit","result-reuses-input-handle","result-wrong-opcode",
    "unary-unexpected-payload","logical-read-wrong-handle","query-dtype","query-count",
    "query-offset","query-storage-size","query-version","request-invalid-action",
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def source_check(inputs=None):
    for name,pin in PINS.items():
        need(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == pin,
             "exact complete unary wrapper: "+name)
        if inputs is not None:
            inputs.read(HERE / name,dict(sha256=pin))
    if inputs is not None:
        inputs.read(HERE / "execute.py")
    return load(HERE / "preflight.py","full_unary_preflight").check(inputs)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 8, "both entire original and Int32 unary stage populations")
    preflight = source_check(inputs)
    proof = preflight["complete_source_proof"]
    source = load(HERE / "sources.py","full_unary_source_receiver")
    bridge = load(HERE / "build_binding.py","full_unary_complete2371_receiver")
    application = Path(application).resolve(strict=True)
    prefix = Path(prefix).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    wheel = Path(wheel).resolve(strict=True)
    references,native,output = Path(references),Path(native),Path(output)
    context = bridge.context(application)
    need(context["current"] == baseline and context["source_proof"] == proof
         and context["binary"] == binary == application / "native/heptatorch"
         and baseline["functions"] == 2371
         and wheel == prefix / "pytorch-reference-wheel.whl",
         "all unary stages use the same full source, primary ELF and supervised private interpreter")
    build_path,view = context["build_report"],context["build"]
    need(context["bind_build"](build_path,binary) == view, "all ten original build facts supplied by full cold admission")
    completed = set()
    def selected(label,*args,**kwargs):
        need(label in REQUIRED and label not in completed, "exact eight-stage unary census")
        result = stage(label,*args,**kwargs)
        completed.add(label)
        return result

    def inventory(directory, reader_output, admission):
        path = reader_output / "input-inventory.json"
        rows = inputs.json(path,admission["input_inventory"])
        names = {row["path"] for row in rows}
        found = set()
        for item in directory.rglob("*"):
            need(not item.is_symlink(), "ordinary immutable complete native evidence")
            if item.is_file():
                found.add(item.relative_to(directory).as_posix())
        need(len(rows) == len(names) == admission["complete_original_native_files_read"]
             and names == found, "the pure entry read every original native file without omission")
        for row in rows:
            item = (directory / row["path"]).resolve(strict=True)
            need(item.is_relative_to(directory.resolve(strict=True)), "bounded original native evidence path")
            inputs.read(item,{key:row[key] for key in ("bytes","sha256")})
        return dict(files=len(rows),inventory=source.identity(path.read_bytes()))

    populations = {}
    for dtype in ("int32","i64"):
        original = dtype == "i64"
        label = dtype+"-unary"
        folder = ROOT / "tests/rankn_i64_unary" if original else HERE
        tag = "I64" if original else "INT32"
        ref,target = references / label,native / label
        readback,controls = output / (label+"-readback"),output / (label+"-reader-controls")
        reference = selected("reference-"+label,
            (folder / "collect_reference.py").relative_to(ROOT).as_posix(),
            ["--python",prefix / "bin/python3.12","--output",ref],
            ref / "report.json","PASS_RANKN_"+tag+"_UNARY_PINNED_TORCH_REFERENCE",
            dict(cases=1295,calls=5180,torch_version="2.15.0+cpu",
                 torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
                 cpu_capability="AVX2",native_executed=False))
        runner = load(folder / "run.py","complete_"+dtype+"_unary_reference_readback")
        rebound,rows = runner.read_reference(ref)
        need(rebound == reference and len(rows) == 1295
             and Path(reference["executable"]).resolve(strict=True) ==
                 (prefix / "bin/python3.12").resolve(strict=True),
             "every actual pinned Torch observation and source came from the selected private interpreter")
        inputs.read(prefix / "bin/python3.12")
        process = inputs.json(ref / "process.json")
        need(process["command"] == [str(prefix / "bin/python3.12"),"-I","-B",
                                   str(folder / "reference.py"),"--output",str(ref.resolve())]
             and process["collector_sha256"] == source.identity((folder / "collect_reference.py").read_bytes())["sha256"],
             "the whole original reference collector executed the complete selected fresh producer")
        reference_files = {path.name for path in ref.iterdir() if path.is_file()}
        need(reference_files == {"report.json","observations.jsonl.gz","maps-before.txt","maps-after.txt",
                                 "process.json","process.stdout","process.stderr"}
             and not any(path.is_symlink() or not path.is_file() for path in ref.iterdir()),
             "all seven original actual-reference artifacts retained")
        for path in sorted(ref.iterdir()):
            inputs.read(path)
        success_rows = sum(any(item["status"] == "success" for item in row["results"]) for row in rows)
        successes = sum(item["status"] == "success" for row in rows for item in row["results"])
        errors = sum(item["status"] == "error" for row in rows for item in row["results"])
        need(successes == reference["successes"] and errors == reference["errors"]
             and successes+errors == 5180
             and all(len(row["results"]) == 4
                     and [item["action"] for item in row["results"]] == [1,2,3,4]
                     and all(item["status"] in ("success","error") for item in row["results"])
                     for row in rows),
             "fresh reference determines every action outcome without forcing old I64 refusal totals onto Int32")
        # Each matrix case has create/release; successes share one frame.
        # Original protocol/lifecycle and genuine OOM/recovery controls add97 frames.
        frames = 2*len(rows)+success_rows+errors+97
        reads = len(rows)+successes+success_rows+15
        expected_replay = dict(frames=frames,successful_operations=successes+9,
                               logical_reads=reads,rejected_transactions=errors+70,
                               physical_matrix_cases=80)
        if original:
            need((successes,errors,success_rows,frames,reads) == (5148,32,1287,4006,7745),
                 "all original I64 actual outcomes and frame/read population preserved")
        common = ["--dtype",dtype,"--binary",binary,"--build-report",build_path,"--reference",ref]
        actual = selected("native-"+label,"tests/rankn_int32_unary_v1/entry.py",
            ["--entry","native",*common,"--output",target],target / "report.json",
            "PASS_RANKN_"+tag+"_UNARY_NATIVE",
            dict(cases=1295,unary_calls=5180,full_matrix=True,native_executed=True,
                 model_execution_used=False,actual_torch_reference=True,frames=frames,native_processes=43,
                 actual_allocation_failures=4,recovery_results=4,address_limit_bytes=48 << 20),
            image_path="identity.build.native_sha256")
        need(actual["identity"]["build"] == view
             and actual["identity"]["producer_sha256"] == source.identity((folder / "run.py").read_bytes())["sha256"]
             and actual["identity"]["reference_report_sha256"] == source.identity((ref / "report.json").read_bytes())["sha256"]
             and actual["identity"]["reference_observations_sha256"] == reference["observations_sha256"]
             and [item["name"] for item in actual["runs"]] ==
                 [*(f"batch-{index:03d}" for index in range(41)),"controls","resources"]
             and all(item["exit_code"] == 0 for item in actual["runs"]),
             "every original matrix/protocol/real-resource process ran the same actual image and full fresh reference")
        replayed = selected("replay-"+label,"tests/rankn_int32_unary_v1/entry.py",
            ["--entry","replay",*common,"--native",target,"--output",readback],readback / "report.json",
            "PASS_INDEPENDENT_RANKN_"+tag+"_UNARY_REPLAY",
            dict(**expected_replay,reference_cases=1295,reference_calls=5180,
                 runtime_executed_here=False,original_native_execution_verified=True))
        need(replayed["native_report_sha256"] == source.identity((target / "report.json").read_bytes())["sha256"]
             and replayed["reference_observations_sha256"] == reference["observations_sha256"]
             and replayed["replay_source_sha256"] == source.identity((folder / "replay.py").read_bytes())["sha256"]
             and replayed["rollback_bytes"] == actual["rollback_bytes"] > 0
             and replayed["readonly_bytes"] == actual["readonly_bytes"] > 0,
             "all raw requests/responses and original complete Owner snapshots replayed against this image")
        controlled = selected("reader-controls-"+label,"tests/rankn_int32_unary_v1/entry.py",
            ["--entry","reader-controls",*common,"--native",target,"--output",controls],controls / "report.json",
            "PASS_UNARY_SEMANTIC_READER_CONTROLS",
            dict(original_record_accepted=True,rejected=11,runtime_executed_here=False))
        need(len(controlled["mutations"]) == 11 and set(controlled["mutations"]) == CONTROL_NAMES
             and controlled["reader_sha256"] == source.identity((folder / "replay.py").read_bytes())["sha256"],
             "all eleven unchanged semantic mutations rejected after admitting the original real frame")
        admissions = {}
        inventories = {}
        for entry,directory in (("native",target),("replay",readback),("reader-controls",controls)):
            admission = inputs.json(directory / "unary-entry-admission.json")
            need(admission["schema"] == "heptatorch.int32-i64-unary.complete-entry.v1"
                 and admission["status"] == "PASS_COMPLETE_UNARY_ENTRY_ON_2371"
                 and admission["dtype"] == dtype and admission["entry"] == entry
                 and admission["build"] == view and admission["full_receiving_build"] == baseline
                 and admission["complete_original_source_proof"] == proof
                 and admission["native_executed"] == (entry == "native")
                 and not admission["actual_Torch_executed"]
                 and admission["original_I64_active_producer_bytes_unchanged"] == original
                 and admission["entire_Int32_producer_inverse_checked"] == (not original)
                 and admission["old_I64_image_binding_explicitly_replaced"]
                 and admission["all_ten_original_build_fields_preserved"]
                 and admission["original_numeric_Owner_protocol_alias_resource_and_reader_predicates_preserved"]
                 and not admission["old_image_evidence_transferred"]
                 and admission["original_output_report"] == source.identity((directory / "report.json").read_bytes()),
                 "every live numerical/pure-reader producer binds its complete source and cold admission")
            inverse = admission["complete_receiving_source_and_cold_admission"]
            need(inverse["complete_corrected_source_inverses_reexecuted"]
                 and inverse["complete_two_cold_builds_compared"]
                 and inverse["complete_current_source_sha256"] == baseline["source_sha256"]
                 and inverse["complete_current_native_sha256"] == baseline["native_sha256"]
                 and admission["cold_pair"]["source_sha256"] == baseline["source_sha256"]
                 and admission["cold_pair"]["native_sha256"] == baseline["native_sha256"]
                 and admission["cold_pair"]["compared_files"] == 3*baseline["units"]+6,
                 "all complete source inverses and both actual full cold builds")
            for path,fact in admission["complete_inputs"].items():
                inputs.read(path,fact)
            for path,fact in proof["complete_inputs"].items():
                retained = directory / "producer" / Path(path).relative_to(ROOT)
                inputs.read(retained,fact)
            if entry != "native":
                inventories[entry] = inventory(target,directory,admission)
            admissions[entry] = dict(receipt=source.identity((directory / "unary-entry-admission.json").read_bytes()),
                                    complete_live_producer=admission["complete_live_producer"],
                                    complete_live_dependencies=admission["complete_live_dependencies"])
        need(inventories["replay"] == inventories["reader-controls"],
             "both pure entries consume the same complete immutable native evidence files")
        populations[dtype] = dict(actual_reference=reference,native=actual,raw_replay=replayed,
            reader_controls=controlled,complete_entry_admissions=admissions,
            complete_evidence_inventories=inventories,fresh_input_cases=1295,native_input_cases=1295,
            native_unary_matrix_calls=5180,observed_successes=successes,observed_layout_refusals=errors,
            reference_driven_exact_native_and_replay_totals=expected_replay,
            original_geometry_recipes_preserved=True,source_and_data_word_widths_separately_admitted=True)
    need(completed == REQUIRED and source_check(inputs) == preflight,
         "every full unary stage and source inverse remains admitted")
    context["inputs"].recheck()
    return dict(schema="heptatorch.complete-int32-and-i64-unary.same-image.v1",
        status="PASS_COMPLETE_INT32_AND_ORIGINAL_I64_UNARY_ON_2371",
        required=sorted(completed),functions=2371,native=baseline["artifacts"]["heptatorch"],
        source_sha256=baseline["source_sha256"],build=view,complete_source_preflight=preflight,
        populations=populations,native_unary_input_cases=2590,fresh_unary_input_cases=2590,
        native_unary_matrix_calls=10360,native_processes=86,actual_allocation_failures=8,
        same_process_recovery_results=8,semantic_reader_controls=22,
        all_original_I64_predicates_and_populations_preserved=True,
        complete_original_Int32_source_inverses_rechecked=True,
        complete_private_installation_custody_required=True,
        original_reference_core_file_identity_scope=3,
        selected_structural_matrix_Owner_cases_per_dtype=80,
        every_live_matrix_input_owned_byte_checked=True,
        every_refused_and_readonly_transaction_complete_Owner_checked=True,
        both_pure_readers_report_native_executed_false=True,
        actual_same_image_native_and_full_raw_replay_passed=True,
        old_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
