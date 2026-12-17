"""Append both full binary matrices and all original geometry gates to admitted2487."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "sources.py": "b2e7c863655af4c474260eff55919518396824adb6f50030001cd18d25bd34be",
    "preflight.py": "36c1f3b63dc8adff855f7d86f141bd69f15ae81915c797a44135ce8d23604aa6",
    "entry.py": "a3b77116050ccb35ddab0293a6a861d8bdd5077fbeaef50042b1d7e430d67999",
    "build_binding.py": "603c4a4c4dc9704db974fb94dad0a055d436db1fc620e0679daf6e39f1cf65a4"
}
REQUIRED = {
    "reference-int32-binary","native-int32-binary","replay-int32-binary",
    "reference-int32-binary-huge","native-int32-binary-geometry","compare-int32-binary-huge",
    "reference-i64-binary","native-i64-binary","replay-i64-binary",
    "reference-i64-binary-huge","native-i64-binary-geometry","compare-i64-binary-huge",
}


def need(ok,reason):
    if not ok:
        raise AssertionError(reason)


def load(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def source_check(inputs=None):
    for name,pin in PINS.items():
        need(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == pin,
             "complete binary integration helper: "+name)
        if inputs is not None:
            inputs.read(HERE / name,dict(sha256=pin))
    if inputs is not None:
        inputs.read(HERE / "execute.py")
    return load(HERE / "preflight.py","complete_binary_preflight").check(inputs)


def execute(stage,inputs,application,prefix,wheel,binary,baseline,references,native,output):
    need(__debug__ and len(REQUIRED) == 12,"both complete original and Int32 six-stage populations")
    preflight = source_check(inputs)
    proof = preflight["complete_source_proof"]
    source = load(HERE / "sources.py","binary_integration_full_source_receiver")
    bridge = load(HERE / "build_binding.py","binary_integration_full2487_receiver")
    application,prefix,wheel,binary = (Path(p).resolve(strict=True) for p in (application,prefix,wheel,binary))
    references,native,output = (Path(p) for p in (references,native,output))
    context = bridge.context(application)
    need(context["current"] == baseline and context["source_proof"] == proof
         and context["binary"] == binary == application / "cold-a/heptatorch"
         and baseline["functions"] == 2487 and wheel == prefix / "pytorch-reference-wheel.whl",
         "one complete current source, both cold builds and one fully supervised private oracle")
    build_path,view = context["build_report"],context["build"]
    completed = set()
    def selected(label,*args,**kwargs):
        need(label in REQUIRED and label not in completed,"complete twelve-stage census without duplicate gates")
        value = stage(label,*args,**kwargs)
        completed.add(label)
        return value

    def inventory(directory,reader_output,receipt):
        rows = inputs.json(reader_output / "input-inventory.json",receipt["input_inventory"])
        actual = {path.relative_to(directory).as_posix() for path in directory.rglob("*") if path.is_file()}
        need(not any(path.is_symlink() for path in directory.rglob("*"))
             and len(rows) == len({row["path"] for row in rows}) == receipt["complete_original_native_files_read"]
             and {row["path"] for row in rows} == actual,"every complete original native evidence file read")
        for row in rows:
            path = (directory / row["path"]).resolve(strict=True)
            need(path.is_relative_to(directory.resolve(strict=True)),"bounded original native evidence member")
            inputs.read(path,{key:row[key] for key in ("bytes","sha256")})
        return dict(files=len(rows),inventory=source.identity((reader_output / "input-inventory.json").read_bytes()))

    def reference_receipt(folder,ref,producer,collector,report):
        process = inputs.json(ref / "process.json")
        need(process["command"] == [str(prefix / "bin/python3.12"),"-I","-B",
                                   str(folder / producer),"--output",str(ref.resolve())]
             and process["collector_sha256"] == source.identity((folder / collector).read_bytes())["sha256"]
             and process["exit_code"] == 0 and process["stderr_bytes"] == 0,
             "exact original collector and fresh full producer ran in the selected private interpreter")
        files = {path.name for path in ref.iterdir() if path.is_file()}
        need(files == {"report.json","observations.jsonl","process.json","process.stdout","process.stderr","provenance.json"}
             and not any(path.is_symlink() or not path.is_file() for path in ref.iterdir()),
             "all six complete original reference artifacts retained")
        need(Path(report["executable"]).resolve(strict=True) == (prefix / "bin/python3.12").resolve(strict=True)
             and report["torch_version"] == "2.15.0+cpu"
             and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and report["cpu_capability"] == "AVX2" and not report["native_executed"],
             "actual selected private fixed CPU Torch identity")
        for path in sorted(ref.iterdir()):
            inputs.read(path)
        raw = inputs.read(ref / "observations.jsonl")
        need(source.identity(raw)["sha256"] == report["observations_sha256"],"entire original observation stream")
        stdout,stderr = inputs.read(ref / "process.stdout"),inputs.read(ref / "process.stderr")
        need(len(stdout) == process["stdout_bytes"] and len(stderr) == process["stderr_bytes"] == 0
             and json.loads(stdout.splitlines()[-1]) == report,"complete successful original process streams")
        provenance = inputs.json(ref / "provenance.json")
        need(provenance["observations_sha256"] == report["observations_sha256"]
             and provenance["process_sha256"] == source.identity((ref / "process.json").read_bytes())["sha256"],
             "complete original transfer provenance")
        return [json.loads(line) for line in raw.splitlines()]

    def entry_receipt(directory,dtype,entry,result):
        receipt = inputs.json(directory / "binary-entry-admission.json")
        need(receipt["status"] == "PASS_COMPLETE_BINARY_ENTRY_ON_2487"
             and receipt["dtype"] == dtype and receipt["entry"] == entry
             and receipt["build"] == view and receipt["full_receiving_build"] == baseline
             and receipt["complete_receiving_source_and_cold_admission"] == context["inverse"]
             and receipt["cold_pair"] == context["cold"]
             and receipt["complete_original_source_proof"] == proof
             and receipt["current_constructor_policy"] == proof["current_constructor_policy"]
             and receipt["empty_layout_contract_migration"] == proof["empty_layout_contract_migration"]
             and receipt["original_I64_B_C_expectations_explicitly_migrated"]
             and receipt["original_main_numeric_Owner_protocol_alias_and_resource_predicates_preserved"]
             and receipt["original_output_report"] == source.identity((directory / "report.json").read_bytes())
             and receipt["native_executed"] == (entry in ("native","geometry"))
             and not receipt["actual_Torch_executed"] and not receipt["old_image_evidence_transferred"]
             and inputs.json(directory / "report.json") == result,
             "complete actual producer, source, native image and both cold builds retained")
        physical = receipt["complete_receiving_physical_admissions"]
        need(type(physical) is list and len(physical) == 1
             and receipt["complete_physical_admissions_retained"] is True
             and receipt["physical_stat_fields_are_host_local"] is True
             and context["paired_content_receipt"](physical[0]) ==
                 context["inverse"]["complete_paired_build_admission_content"],
             "entire actual binary entry physical admission and exact source/cold content preserved")
        for path,fact in receipt["complete_inputs"].items():
            inputs.read(path,fact)
        return receipt

    wire = load(HERE / "wire.py","binary_integration_complete_raw_transport_reader")
    populations = {}
    for dtype in ("int32","i64"):
        original = dtype == "i64"
        tag = "I64" if original else "INT32"
        label = dtype+"-binary"
        folder = ROOT / "tests/rankn_i64_default_binary" if original else HERE
        ref,target = references / label,native / label
        readback = output / (label+"-readback")
        fresh = selected("reference-"+label,(folder / "collect_reference.py").relative_to(ROOT).as_posix(),
            ["--python",prefix / "bin/python3.12","--output",ref],ref / "report.json",
            "PASS_RANKN_"+tag+"_DEFAULT_BINARY_PINNED_TORCH_REFERENCE",
            dict(cases=2559,calls=7677,successes=7485,expected_broadcast_errors=192,
                 torch_version="2.15.0+cpu",torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
                 cpu_capability="AVX2",native_executed=False))
        rows = reference_receipt(folder,ref,"reference.py","collect_reference.py",fresh)
        qualifier = load(HERE / ("i64_qualify.py" if original else "qualify.py"),"binary_full_reference_reader_"+dtype)
        rebound,reference_binding = qualifier.bind_reference(ref)
        need(rebound == rows and len(rows) == 2559
             and sum(len(row["results"]) for row in rows) == 7677,
             "every actual original paired fixture and all actions admitted by the complete native producer")
        common = ["--dtype",dtype,"--binary",binary,"--build-report",build_path,"--reference",ref]
        frames,refusals = (8109,368) if original else (8130,386)
        actual = selected("native-"+label,"tests/scoped_complete2487_binary_v1/entry.py",
            ["--entry","native",*common,"--output",target],target / "report.json",
            "PASS_RANKN_"+tag+"_DEFAULT_BINARY_NATIVE_TORCH_AND_LIFECYCLE",
            dict(cases=2559,calls=7677,full_matrix=True,frames=frames,native_processes=82,
                 native_executed=True,torch_executed_separately=True,model_execution_used=False,
                 lifecycle_cases=12,positive_local_reference_chains=3,late_failure_transactions=8,
                 resource_refusals=3,resource_address_limit_bytes=56 << 20),
            image_path="identity.build.native_sha256")
        need(actual["identity"]["build"] == view
             and actual["identity"]["reference"] == reference_binding
             and actual["default_stride_differences"] == fresh["default_stride_differences"],
             "whole same-image execution compares the selected fresh actual default output layout")
        native_admission = entry_receipt(target,dtype,"native",actual)
        replay = selected("replay-"+label,"tests/scoped_complete2487_binary_v1/entry.py",
            ["--entry","replay",*common,"--native",target,"--output",readback],readback / "report.json",
            "PASS_INDEPENDENT_RANKN_"+tag+"_DEFAULT_BINARY_EVIDENCE_REPLAY",
            dict(native_cases=2559,native_processes=82,torch_calls=7677,frames=frames,
                 successful_operations=7527,rejected_transactions=refusals,readonly_transactions=25,
                 physical_matrix_cases=172,physical_lifecycles=12,runtime_executed_here=False,
                 original_native_execution_verified=True,original_reference_execution_verified=True))
        need(replay["native_report_sha256"] == source.identity((target / "report.json").read_bytes())["sha256"]
             and replay["torch_observations_sha256"] == fresh["observations_sha256"]
             and replay["default_stride_differences"] == fresh["default_stride_differences"]
             and replay["rollback_bytes"] == actual["rollback_bytes"]
             and replay["readonly_bytes"] == actual["readonly_bytes"],
             "complete original raw replay covers every requested operation, input and Owner predicate")
        replay_admission = entry_receipt(readback,dtype,"replay",replay)
        main_files = inventory(target,readback,replay_admission)
        resource = target / "resource-failure"
        requests = wire.split(inputs.read(resource / "transport/requests.frames.bin"),b"HTOWNR01")
        responses = wire.split(inputs.read(resource / "transport/responses.frames.bin"),b"HTOWNS01")
        observations = inputs.json(resource / "observations.json")
        transport = inputs.json(resource / "transport/transport.json")
        need(len(requests) == len(responses) == len(observations["frames"]) == transport["frames"]
             and transport["executable_sha256"] == view["native_sha256"]
             and transport["exit_code"] == 0 and transport["responses_before_stdin_eof"],
             "entire actual fixed-budget native transport and clean exit")
        failed,recovered = [],[]
        for req,res,observed in zip(requests,responses,observations["frames"]):
            commands = wire.request(req)
            status,records = wire.response(res)
            need(source.identity(req)["sha256"] == observed["request_sha256"]
                 and source.identity(res)["sha256"] == observed["response_sha256"]
                 and status == observed["observed_status"] == observed["expected_status"],
                 "actual full resource frame identities and transaction statuses")
            if observed["label"].startswith("resource-failure-action-"):
                need(len(commands) == 1 and commands[0][0] == 150
                     and status == 3 and records == [],"real constrained native allocation failure")
                failed.append(commands[0][2])
            elif observed["label"] == "resource-recovery-operations":
                need(status == 0 and len(commands) == len(records) == 9,"complete real same-process recovery frame")
                recovered += [command[2] for command in commands if command[0] == 150]
        need(failed == recovered == [1,2,3],"all original add/sub/mul allocations fail and recover in the same process")
        limits = inputs.read(resource / "child-limits.txt").decode()
        line = next(line for line in limits.splitlines() if line.startswith("Max address space"))
        need(line.split()[-3:-1] == [str(56 << 20)]*2,"unchanged actual56MiB soft and hard address limit")
        huge_ref,geometry = references / (label+"-huge"),native / (label+"-geometry")
        comparison_output = output / (label+"-huge-comparison")
        huge_status = "PASS_RANKN_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE" if original else "PASS_RANKN_INT32_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
        fresh_huge = selected("reference-"+label+"-huge",
            (folder / "collect_huge_empty_reference.py").relative_to(ROOT).as_posix(),
            ["--python",prefix / "bin/python3.12","--output",huge_ref],huge_ref / "report.json",huge_status,
            dict(cases=6,calls=15,successes=12,operation_errors=3,construction_errors=1,
                 layout_conversion_used=False,native_executed=False))
        huge_rows = reference_receipt(folder,huge_ref,"huge_empty_reference.py",
                                      "collect_huge_empty_reference.py",fresh_huge)
        huge_source = load(folder / "huge_empty_reference.py","complete_huge_recipe_reader_"+dtype)
        need([row["id"] for row in huge_rows] == [row[0] for row in huge_source.CASES]
             and len(huge_rows) == 6,"all six original huge-empty constructions in their original order")
        huge_common = ["--dtype",dtype,"--binary",binary,"--build-report",build_path,"--reference",huge_ref]
        successes,failures = (12,6)
        geometric = selected("native-"+label+"-geometry","tests/scoped_complete2487_binary_v1/entry.py",
            ["--entry","geometry",*huge_common,"--output",geometry],geometry / "report.json",
            "PASS_GEOMETRY_BOUNDARIES",
            dict(native_executed=True,torch_executed=False,inputs_unchanged=True,
                 input_immutability_successes=successes,complete_rollback_refusals=failures,
                 empty_result_owner_reclamations=successes,temporary_permutation_hold_checks=successes,
                 input_construction_refusals=1,executed_operator_actions=18,
                 current_constructor_prefix_overflow_refusal_checked=True),
            image_path="build.native_sha256",count=("cases",7))
        geometry_admission = entry_receipt(geometry,dtype,"geometry",geometric)
        need(sum(len(row["actions"]) for row in geometric["cases"]) == 18
             and geometric["build"] == view,"all three operations for six constructible original geometry fixtures")
        constructor = geometric["current_constructor_policy"]
        need(constructor["rule"] == proof["current_constructor_policy"]["rule"]
             and constructor["source_sha256"] == baseline["source_sha256"]
             and constructor["complete_native_helpers"] == {
                 name:{key:fact[key] for key in ("bytes","sha256")}
                 for name,fact in proof["current_constructor_policy"]["native_helpers"].items()},
             "entire actual composed constructor bodies bind the explicit current input domain")
        refused_inputs = [row for row in geometric["cases"] if row.get("input_construction_status") == "error"]
        need(len(refused_inputs) == 1
             and refused_inputs[0]["id"] == proof["current_constructor_policy"]["migrated_fixture"]
             and refused_inputs[0]["actions"] == []
             and refused_inputs[0]["expected_input_construction_status"] == refused_inputs[0]["actual_input_construction_status"] == 2
             and refused_inputs[0]["complete_owner_rollback"]
             and refused_inputs[0]["input_construction_before_sha256"] == refused_inputs[0]["input_construction_after_sha256"]
             and refused_inputs[0]["valid_right_operand_unchanged"] and refused_inputs[0]["all_case_owners_released"],
             "one complete constructor refusal and surviving-operand lifetime check per dtype")
        compare_status = "PASS_HUGE_EMPTY_RECEIPT_COMPARISON_CURRENT_DOMAIN" if original else "PASS_INT32_HUGE_EMPTY_RECEIPT_COMPARISON_CURRENT_DOMAIN"
        compared = selected("compare-"+label+"-huge","tests/scoped_complete2487_binary_v1/entry.py",
            ["--entry","huge-comparison",*huge_common,"--native",geometry,"--output",comparison_output],
            comparison_output / "report.json",compare_status,
            dict(matching_empty_operations=12,both_reject_operations=3,
                 native_narrower_domain_operations=0,torch_input_construction_failures=1,
                 matching_native_input_construction_refusals=1,current_constructor_policy_verified=True,
                 default_layout_compatibility_universal=False,runtime_executed_here=False,
                 native_control_frames_replayed_here=False,original_torch_process_verified=True),
            count=("cases",6))
        need(compared["observations_sha256"] == fresh_huge["observations_sha256"]
             and compared["native_control_report_sha256"] == source.identity((geometry / "report.json").read_bytes())["sha256"],
             "fresh huge-empty comparison binds this exact current geometry execution and actual Torch stream")
        compare_admission = entry_receipt(comparison_output,dtype,"huge-comparison",compared)
        geometry_files = inventory(geometry,comparison_output,compare_admission)
        populations[dtype] = dict(actual_reference=fresh,native=actual,complete_raw_replay=replay,
            actual_huge_reference=fresh_huge,geometry=geometric,huge_comparison=compared,
            native_entry=native_admission,replay_entry=replay_admission,
            geometry_entry=geometry_admission,comparison_entry=compare_admission,
            complete_main_evidence=main_files,complete_geometry_evidence=geometry_files,
            actual_resource_allocation_failure_actions=failed,same_process_recovery_actions=recovered,
            geometry_transport_independent_replay_claimed=False)
    need(completed == REQUIRED,"all twelve complete numerical and geometry stages finished")
    need(context["inputs"].recheck() and source.check(inputs) == proof,
         "entire source and actual receiving build inputs stable after all original gates")
    return dict(schema="heptatorch.int32-i64-binary.same2487-integration.v1",
        status="PASS_COMPLETE_INT32_AND_ORIGINAL_I64_BINARY_ON_2487",required=sorted(completed),
        functions=2487,native=baseline["artifacts"]["heptatorch"],source_sha256=baseline["source_sha256"],
        build=view,complete_source_preflight=preflight,populations=populations,
        native_binary_input_pairs=5118,fresh_binary_input_pairs=5118,native_binary_matrix_calls=15354,
        original_geometry_cases=14,fresh_huge_empty_cases=12,actual_native_child_processes=166,
        geometry_operator_actions=36,native_input_construction_refusals=2,
        matching_reference_input_construction_refusals=2,
        current_constructor_policy=proof["current_constructor_policy"],
        actual_allocation_failures=6,same_process_recovery_results=6,
        actual_address_limit_bytes=56 << 20,all_original_I64_matrix_and_nonmain_Owner_bodies_preserved=True,
        original_full2559_and7677_populations_preserved=True,
        original_full64bit_geometry_and_all_huge_empty_fixtures_preserved=True,
        complete_original_Int32_source_inverses_rechecked=True,
        complete_private_installation_custody_required=True,
        default_layout_compatibility_universal=False,huge_empty_native_domain_gaps_retained=False,
        Int32_C_empty_boundary_matched_actual_Torch=True,
        I64_B_C_original_contract_verified=True,
        empty_layout_contract_migration=proof["empty_layout_contract_migration"],
        geometry_receipt_comparisons_not_independent_geometry_transport_replays=True,
        original_source_before_after=True,old_numerical_qualification_transferred=False,
        general_dtype_promotion_qualified=False,general_autograd_qualified=False,
        original_I64_geometry_expectations_modified=True,
        full_binary_compatibility_contract="HOLD",
        Int32_empty_byte2pow63_result_domain_extended=True,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
