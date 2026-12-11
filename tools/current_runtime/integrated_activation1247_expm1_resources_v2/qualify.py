#!/usr/bin/env python3
"""Four actual capacity-aware resource cases only; original main/lifecycle are never rerun."""
import argparse
import fcntl
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def module(path,name,pin):
    raw=Path(path).read_bytes();need(sha(raw)==pin,"complete explicitly pinned fixture source")
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m

def run(args):
    need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.dont_write_bytecode,"actual isolated unoptimized CPython3.12 -I -B")
    need(sha(Path(__file__).read_bytes())==args.expected_qualifier_sha256,"entire new producer externally pinned")
    own_raw=(HERE/"source-contract.json").read_bytes()
    need(sha(own_raw)==args.expected_fixture_contract_sha256,"entire new resource fixture contract externally pinned")
    own=json.loads(own_raw)
    support=module(HERE/"support.py","capacity_resource_support",own["local_inputs"]["support.py"])
    need(support.fixture(args.expected_fixture_contract_sha256)==own,"complete new and original source admission")
    need(len(args.expected_native_sha256)==64 and all(c in "0123456789abcdef" for c in args.expected_native_sha256)
         and support.NATIVE is None and args.oracle_lock==support.ORACLE_LOCK
         and Path(sys.executable).absolute()==support.ORACLE,"exact actual ELF and paired existing Oracle Python/lock")
    need(own["local_inputs"]["qualify.py"]==args.expected_qualifier_sha256,"producer is part of complete fixture")
    state=native=None;processes=[];completed=[];results={"forward":{},"backward":{}};capacities={}
    try:
        original_directory,original_contract,original_producer=support.original(args.operator)
        row=support.ORIGINAL[args.operator]
        old_args=SimpleNamespace(**vars(args))
        old_args.expected_qualifier_sha256=row["qualifier_sha256"]
        old_args.expected_source_contract_sha256=row["source_contract_sha256"]
        # Expm retains its full original reference directory plus the separately frozen four-resource reference.
        state=original_producer.admit(old_args)
        need(state["profile"]["source_sha256"]==support.SOURCE
             and state["profile"]["native_sha256"]==args.expected_native_sha256
             and state["profile"]["functions"]==1247,"exact repaired1247 actual candidate, no fallback")
        strict,q,ctx,gate=(state[k] for k in ("strict","q","ctx","gate"))
        controls=module(HERE/"forward_resources.py","expm1_capacity_controls",
                        own["local_inputs"]["forward_resources.py"])
        extra=module(HERE/"backward_resources.py","expm1_capacity_resources",
                     own["local_inputs"]["backward_resources.py"])
        capacity=module(HERE/"capacity.py","capacity_resource_actual_accounting",own["local_inputs"]["capacity.py"])
        state.update(controls=controls,extra=extra,resource_capacity=capacity)
        bind=support.bind_extra(args.output,state["sources"])
        for name,pin in own["local_inputs"].items():bind(HERE/name,pin)
        bind(HERE/"source-contract.json",args.expected_fixture_contract_sha256)
        for original_operator,original_row in support.ORIGINAL.items():
            directory=support.TOOLS/original_row["directory"]
            source_contract=bind(directory/"source-contract.json",original_row["source_contract_sha256"])
            for name,pin in json.loads(source_contract)["local_inputs"].items():bind(directory/name,pin)
        need(args.expected_resource_reference_sha256==own["fixed_resource_reference_report_sha256"],
             "entire fixed four-resource reference report externally pinned")
        state["resource_reference"]=support.resource_reference(bind,args.resource_reference_directory,args.expected_resource_reference_sha256)
        for name in ("support.py","qualify.py","read_record.py","source_controls.py"):
            support.restore_framework(name,bind(HERE/name,own["local_inputs"][name]),bind)
        for name in ("capacity.py","forward_resources.py","backward_resources.py"):
            support.restore_initial(name,bind(HERE/name,own["local_inputs"][name]),bind)
        accounting=capacity.authority(state["profile"],args.expected_native_sha256,bind)
        support.dump(args.output/"capacity-source-authority.json",accounting)
        for path,raw in q.witness.source_inventory([support,capacity,controls,extra,*list(sys.modules.values())]).items():
            need(bind(path,sha(raw))==raw,"all executed repository and fixture helpers captured completely")
        support.dump(args.output/"source-input-manifest.json",state["sources"])
        strict.progress(args.output,"waiting-oracle-lock",scope="four-resource-cases-only",operator=args.operator)
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            torch=strict.start_oracle(state,args.output)
            need(torch.backends.mkldnn.enabled is False,"unchanged original strict backend")
            owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
            counters=gate.counter();controls.configure(state,counters)
            expected_resources=support.references(state,args.operator)
            for label,parameter in support.modes(args.operator):
                resource_directory=args.output/("resource-"+label);resource_directory.mkdir()
                expected=expected_resources[label]
                need(controls.resource_reference(torch,strict,parameter)==expected["forward"]
                     and extra.backward_resource_reference(torch,strict,parameter)==expected["backward"],
                     "all complete original frozen resource observations remain equal before actual pressure")
                native=Capture(args.build/"heptatorch",args.output/("resource-"+label+"-native"),owners)
                ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
                results["forward"][label]=controls.forward_resource(torch,native,ctx,resource_directory,parameter)
                need(json.loads((resource_directory/"resource-reference.json").read_bytes())==expected["forward"],
                     "actual forward recovery uses the complete original fixed reference")
                capacities["forward:"+label]=json.loads((resource_directory/"resource-capacity.json").read_bytes())
                need(results["forward"][label]["native_limit_bytes"]==capacities["forward:"+label]["native_limit_bytes"],
                     "actual forward OS limit equals only the independently captured fixed capacity formula")
                gate.audit(state,native,"real allocation refusal, recovery and final release")
                strict.finish_session(native,ctx,args.output,processes,args.operator+"-resource-"+label,0,1)
                native=None;completed.append("forward:"+label)
                native=Capture(args.build/"heptatorch",args.output/("backward-resource-"+label+"-native"),owners)
                ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
                results["backward"][label]=extra.backward_resource(state,torch,native,resource_directory,counters,parameter)
                need(json.loads((resource_directory/"backward-resource-reference.json").read_bytes())==expected["backward"],
                     "actual backward recovery uses the complete original fixed reference")
                capacities["backward:"+label]=json.loads((resource_directory/"backward-resource-capacity.json").read_bytes())
                need(results["backward"][label]["native_limit_bytes"]==capacities["backward:"+label]["native_limit_bytes"],
                     "actual backward OS limit equals only the independently captured fixed capacity formula")
                strict.finish_session(native,ctx,args.output,processes,args.operator+"-backward-resource-"+label,0,1)
                native=None;completed.append("backward:"+label);gc.collect()
            custody=strict.finish_oracle(state,args.output)
            roles=[direction+":"+label for label,_ in support.modes(args.operator) for direction in ("forward","backward")]
            need(completed==roles and len(processes)==4 and len({p["pid"] for p in processes})==4,
                 "all four exact distinct actual resource roles terminate")
            report=dict(schema="heptatorch.expm1-preserve.capacity-resource-qualification.v1",
                status="PASS_FOUR_EXPM1_C_F_CAPACITY_RESOURCE_CASES_ONLY",operator=args.operator,resource_cases=4,
                roles=roles,source_sha256=support.SOURCE,native_sha256=args.expected_native_sha256,functions=1247,
                fixture_contract_sha256=args.expected_fixture_contract_sha256,qualifier_sha256=args.expected_qualifier_sha256,
                original_source_contract_sha256=row["source_contract_sha256"],
                original_qualifier_sha256=row["qualifier_sha256"],
                original_input_contract_sha256=sha((original_directory/"input-contract.json").read_bytes()),
                source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
                capacity_source_authority_sha256=sha((args.output/"capacity-source-authority.json").read_bytes()),
                native_processes_sha256=sha((args.output/"native-processes.json").read_bytes()),native_processes=4,
                numerical_checks=counters,capacities=capacities,
                actual_forward_allocation_refusal=results["forward"],actual_backward_allocation_refusal=results["backward"],
                fixed_original_references_unchanged=True,
                reference_directories=dict(original=str(args.reference_directory),resources=str(args.resource_reference_directory)),
                resource_reference_report_sha256=args.expected_resource_reference_sha256,
                resource_input_contract_sha256=support.INPUT,
                fixed_capacity_algorithm_unchanged=True,budget_adaptive_retries_allowed=False,
                original_6394_and42_gate_unchanged=True,external_actual_native_sha256_required=True,
                all_inputs_unchanged=True,two_cold_builds_checked=True,whole_actual_to_original800_source_chain_verified=True,
                raw_F32_words_exact=True,metadata_exact=True,absolute_tolerance=0,relative_tolerance=0,
                reference_custody=custody,owner_files=owners.records,mkldnn_enabled=False,
                native_executed=True,Torch_executed=True,independent_physical_readback_completed=False,
                capacity_policy=capacity.POLICY,original_fixed_65536_window_changed=True,
                original_loop128_and_successful_pressure_requirement_unchanged=True,
                original_whole_Owner_rollback_and_exact_recovery_predicates_unchanged=True,
                main_matrix_rerun=False,lifecycle_rerun=False,rejection_matrix_rerun=False,
                original_failed_qualification_reclassified=False,qualification_of_other_candidates_transferred=False,
                full_pytorch_rewrite_complete=False)
            support.dump(args.output/"report.json",report)
            print(json.dumps({key:report[key] for key in ("status","operator","source_sha256","native_sha256","resource_cases")},sort_keys=True),flush=True)
            return report
    except BaseException:
        original_traceback=traceback.format_exc();cleanup={}
        if native is not None:
            try:native.finish();cleanup["native_finish"]="COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
        if state is not None and "wheel" in state:
            try:cleanup["strict_reference_finalization"]=state["strict"].finish_oracle(state,args.output)
            except BaseException:cleanup["strict_reference_finalization_error"]=traceback.format_exc()
        if args.output.is_dir():
            support.dump(args.output/"failure.json",dict(status="FAIL",traceback=original_traceback,
                completed_resource_roles=completed,cleanup=cleanup,partial_run_qualified=False,
                original_failed_qualification_reclassified=False))
        raise

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--operator",choices=("expm1",),required=True)
    for name in ("build","second-build","output","oracle-lock","reference-directory","resource-reference-directory"):p.add_argument("--"+name,type=Path,required=True)
    # No independent GELU or CELU reference directory belongs to this Expm supplement.
    for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256",
                 "expected-qualifier-sha256","expected-fixture-contract-sha256","expected-resource-reference-sha256"):p.add_argument("--"+name,required=True)
    run(p.parse_args())
