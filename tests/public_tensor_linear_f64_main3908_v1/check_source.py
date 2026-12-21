#!/usr/bin/env python3
"""Compile and inspect the genuine F64 Linear component without constructing an Owner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError("Linear SOURCE: "+message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--source-lock-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"isolated unoptimized CPython3.12 -I -S -B SOURCE process")
    out=a.output.absolute()
    need(out.resolve()==out and not out.exists(),"new canonical SOURCE output")
    out.mkdir(parents=True)
    reads=[];sources={}
    report=dict(schema="heptatorch.linear-f64.actual-CPython-source-report.v1",status="FAIL",
        actual_native=False,actual_Torch=False,actual_real_Runtime_constructed=False,
        numerical_or_native_random_qualified=False,shared_image_qualified=False,
        runtime_binding=None,complete_source_controls=None)
    def read(path,pin=None):
        path=Path(path)
        need(path.is_absolute() and path.resolve(strict=True)==path,"canonical whole source path")
        before=path.lstat()
        need(stat.S_ISREG(before.st_mode),"whole regular source")
        with path.open("rb") as stream:
            opened=os.fstat(stream.fileno())
            need(all(getattr(opened,k)==getattr(before,k) for k in FIELDS),"opened source physical identity")
            raw=stream.read()
            after=os.fstat(stream.fileno())
        final=path.lstat()
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k)==getattr(final,k)
             for k in FIELDS),"whole unchanged source and original seven physical fields")
        ident=identity(raw)
        if pin is not None:
            need(ident=={k:pin[k] for k in ("bytes","sha256")},"complete source byte identity")
            need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin["blob_sha"],
                 "complete original Git blob identity")
        reads.append(dict(path=str(path),identity=ident,physical={k:getattr(final,k) for k in FIELDS}))
        return raw
    try:
        contract=ROOT/"tools/public_tensor_linear_f64_main3908_v1/contract.json"
        raw=read(contract)
        contract_raw=raw
        need(identity(raw)["sha256"]==a.contract_sha256,"exact complete component contract")
        spec=json.loads(raw)
        need(spec["schema"]=="heptatorch.linear-f64.source-component-contract.v1"
            and spec["native_execution_enabled"] is False and spec["runtime_binding"] is None
            and spec["actual_native_qualification"] is None,
            "SOURCE component cannot inherit or invent an active image")
        lock_raw=read(ROOT/"tools/public_tensor_linear_f64_main3908_v1/source-lock.json")
        need(identity(lock_raw)["sha256"]==a.source_lock_sha256,"exact complete publication source lock")
        lock=json.loads(lock_raw)
        need(lock["schema"]=="heptatorch.linear-f64.source-lock.v1"
             and {key:lock["contract"][key] for key in ("bytes","sha256")}==identity(contract_raw)
             and lock["actual_native_qualification"] is None,
             "whole contract belongs to this SOURCE-only lock")
        paths=[row["path"] for row in lock["files"]]
        need(len(paths)==len(set(paths)) and lock["files_count"]==len(paths),
             "all immutable source-lock paths are unique and counted")
        for row in lock["files"]:
            read(ROOT/row["path"],row)
        report["complete_source_lock_identity"]=identity(lock_raw)
        for role,row in spec["complete_inputs"].items():
            sources[role]=read(ROOT/row["path"],row)
        for role,raw in sources.items():
            if spec["complete_inputs"][role]["path"].endswith(".py"):
                compile(raw,spec["complete_inputs"][role]["path"],"exec",dont_inherit=True,optimize=0)
        derivation=json.loads(sources["public_derivation"])
        consumers=json.loads(sources["consumer_derivation"])
        native_derivation=json.loads(sources["native_derivation"])
        def edit_chain(before_text,after_text,edits):
            current=before_text
            for edit in edits:
                positions=edit["positions"]
                need(type(positions) is list and positions==sorted(set(positions))
                     and edit["occurrences"]==len(positions),
                     "all ordered exact substitution coordinates")
                before,after=edit["before"],edit["after"]
                for at in reversed(positions):
                    need(type(at) is int and at>=0 and current[at:at+len(before)]==before,
                         "complete original forward source span")
                    current=current[:at]+after+current[at+len(before):]
            need(current==after_text,"whole forward source equality")
            for edit in reversed(edits):
                before,after=edit["before"],edit["after"]
                for index in reversed(range(len(edit["positions"]))):
                    at=edit["positions"][index]+index*(len(after)-len(before))
                    need(current[at:at+len(after)]==after,"complete exact inverse source span")
                    current=current[:at]+before+current[at+len(after):]
            need(current==before_text,"whole original source inverse")
        need(derivation["actual_CPython"] is False and derivation["actual_native"] is False
             and derivation["actual_Torch"] is False,
             "complete frozen public derivation makes SOURCE-only claims")
        for role,ledger in (("runtime","complete_runtime_edits"),("nn","complete_nn_edits"),
                            ("initialization","complete_init_edits")):
            before=derivation["complete_before"][role]
            after=derivation["complete_files"][role]
            need(before.encode()==sources["parent_"+role] and after.encode()==sources[role],
                 "whole before and after public source: "+role)
            edit_chain(before,after,derivation[ledger])
        role_map={"common.py":"common","install.py":"installer","backends.py":"backends",
            "scenarios.py":"scenarios","regression.py":"regression","worker.py":"worker",
            "run.py":"runner","readback.py":"reader","reader_controls.py":"reader_controls",
            "source_controls.py":"controls"}
        need(len(consumers["complete_before_after"])==10
             and set(consumers["complete_files"])==set(role_map)
             and consumers["complete_shared_cases"]==70
             and consumers["required_exact_comparisons"]==140
             and consumers["actual_CPython"] is False and consumers["actual_native"] is False
             and consumers["actual_Torch"] is False,"complete finite consumer derivation")
        for row in consumers["complete_before_after"]:
            need(row["after"]==consumers["complete_files"][row["name"]]
                 and row["after"].encode()==sources[role_map[row["name"]]],
                 "complete consumer afterimage: "+row["name"])
            edit_chain(row["before"],row["after"],row["edits"])
        need(sources["scenarios"].startswith(sources["parent_scenarios"])
             and sources["scenarios"][len(sources["parent_scenarios"]):]==sources["F64_scenarios"],
             "entire original17 scenario source and exact26-case append")
        source_spec=json.loads(sources["joint_source_spec"])
        inactive=json.loads(sources["joint_runtime_profile"])
        native_spec=json.loads(sources["native_source_contract"])
        need(source_spec==derivation["complete_source_spec"]
             and source_spec["schema"]=="heptatorch.public.linear3940.source-spec.v1"
             and source_spec["source"]==spec["candidate_HIA_source"]
             and source_spec["native_image"] is None
             and source_spec["old_image_qualification_transferred"] is False
             and source_spec["module_source"]==identity(sources["nn"])
             and source_spec["helper_sources"]["initialization"]["identity"]==identity(sources["initialization"]),
             "exact own3940 image and complete public source binding")
        import ast
        assignments=[node for node in ast.parse(sources["runtime"]).body
                     if isinstance(node,ast.Assign)
                     and any(isinstance(target,ast.Name) and target.id=="_SPEC" for target in node.targets)]
        need(len(assignments)==1 and ast.literal_eval(assignments[0].value)==identity(sources["joint_source_spec"])
             and inactive["spec"]==identity(sources["joint_source_spec"])
             and inactive["activation"] is None and inactive["native"] is None,
             "one whole Runtime spec and inactive own3940 profile")
        native_identity=identity(sources["native_source_contract"])
        need(native_identity==source_spec["native_contract_template"]["identity"]
             and native_spec==native_derivation["complete_native_contract"]
             and native_spec["native_execution_enabled"] is False
             and native_spec["actual_source_qualification"] is None
             and native_spec["actual_native_image"] is None
             and native_spec["candidate_source"]==spec["candidate_HIA_source"],
             "new disabled native template does not inherit3924 image qualification")
        need(derivation["complete_files"]["admission"].encode()==sources["admission"]
             and native_derivation["complete_admission_source"].encode()==sources["admission"],
             "complete own3940 admitter matches both exact source derivations")
        need(len(source_spec["optimizer_sources"])==11,"original eleven optimizer modules retained")
        for name,pin in source_spec["optimizer_sources"].items():
            need(identity(sources["optimizer/"+name])==pin,"whole original optimizer module: "+name)
        need(source_spec["scope"]["optimizer"]["dtype"]=="F32"
             and source_spec["scope"]["Linear"]["dtype"]==["F32","F64"]
             and source_spec["scope"]["Linear"]["arbitrary_F64_DAG_qualification"] is False
             and source_spec["scope"]["Linear"]["multilayer_F64_qualification"] is False,
             "typed Linear increment does not promote F64 optimizer or arbitrary graph qualification")
        need(source_spec["linear_f64_component"]["bias_kind"]==63291
             and source_spec["linear_f64_component"]["new_node_element_work_limit"]==16777216
             and source_spec["linear_f64_component"]["original_f64binary_256_validator_unchanged"] is True,
             "new63291 node owns its work bound; original256 validator is unchanged")
        source_contract=json.loads(sources["HIA_source_contract"])
        need(source_contract["source"]==spec["candidate_HIA_source"]
             and source_contract["complete_counts"]==dict(core_functions=3940,
                 native_definitions=3968,global_exports=3951,all_calls=43937,
                 external_calls=32758,objects=64,changed_units=6,whole_unchanged_units=58)
             and native_spec["source_population"]["qualification_only_external_calls"]==32765
             and native_spec["strict_external_call_limit"]==32768
             and 32765<32768,"whole SOURCE/native population and unchanged strict call bound")
        plan=json.loads(sources["HIA_plan_manifest"])
        need(plan==json.loads(read(ROOT/source_contract["complete_plan_manifest"]["path"],
                  source_contract["complete_plan_manifest"])),
             "new plan is explicitly stored through its complete ordered physical parts")
        need(spec["original_Module_case_count"]==27 and spec["original_Linear_case_count"]==17
             and spec["new_F64_case_count"]==26 and spec["total_shared_case_count"]==70
             and spec["eventual_native_Torch_comparisons"]==140
             and len(spec["original_shared_scenarios"])==27
             and len(spec["new_shared_cases"])==43
             and spec["shared_scenarios"]==spec["original_shared_scenarios"]+spec["new_shared_cases"]
             and len(set(spec["shared_scenarios"]))==70,
             "all original27 plus17 and exact26 new actual cases remain mandatory")
        scenarios=types.ModuleType("linear_f64_scenario_population_SOURCE")
        scenarios.__file__=str(ROOT/spec["complete_inputs"]["scenarios"]["path"])
        exec(compile(sources["scenarios"],scenarios.__file__,"exec",dont_inherit=True,optimize=0),
             scenarios.__dict__)
        need(list(scenarios.CASE_NAMES)==spec["new_shared_cases"]
             and list(scenarios.F64_CASE_NAMES)==spec["new_F64_cases"],
             "population comes from complete actual shared scenario code, no execution")
        module_cases=types.ModuleType("linear_f64_original_Module_population_SOURCE")
        module_cases.__file__=str(ROOT/spec["complete_inputs"]["original_module_cases"]["path"])
        exec(compile(sources["original_module_cases"],module_cases.__file__,"exec",
                     dont_inherit=True,optimize=0),module_cases.__dict__)
        need(list(module_cases.CASE_NAMES)==spec["original_shared_scenarios"],
             "original27 Module population unchanged")
        need(spec["new_native_refusals"]=={"f64-uniform-grad-refusal":[5],
             "f64-saved-version-refusal":[6],"f64-wrong-dtype":[7],"f64-wrong-shape":[2]},
             "new refusal cases bind exact raw native statuses; old5/6 default retained")
        report["complete_joint_source_binding_verified"]=True
        report["source_only_population"]=dict(original_Module=27,original_Linear=17,
             new_F64=26,total=70,native_sides=["a","b"],future_exact_comparisons=140)
        controls=types.ModuleType("linear_named_NON_NATIVE_SOURCE_controls")
        controls.__file__=str(ROOT/spec["complete_inputs"]["controls"]["path"])
        exec(compile(sources["controls"],controls.__file__,"exec",dont_inherit=True,optimize=0),controls.__dict__)
        result=controls.verify(types.SimpleNamespace(need=need),
            sources["runtime"],sources["parent_runtime"],sources["nn"],sources["parent_nn"],
            sources["initialization"])
        need(result["status"]=="PASS_FINITE_CPYTHON_SOURCE_CONTROLS_ONLY"
            and result["actual_native"] is False and result["actual_Torch"] is False,
            "only named SOURCE controls executed")
        report["complete_source_controls"]=result
        reader=types.ModuleType("linear_complete_saved_reader_SOURCE")
        reader.__file__=str(ROOT/spec["complete_inputs"]["reader"]["path"])
        exec(compile(sources["reader"],reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
        reader_controls=types.ModuleType("linear_saved_reader_named_NON_NATIVE_models")
        reader_controls.__file__=str(ROOT/spec["complete_inputs"]["reader_controls"]["path"])
        exec(compile(sources["reader_controls"],reader_controls.__file__,"exec",dont_inherit=True,optimize=0),
             reader_controls.__dict__)
        reader_result=reader_controls.verify(types.SimpleNamespace(need=need,identity=identity),reader)
        need(reader_result["status"]=="PASS_NAMED_SAVED_READER_SOURCE_MODELS_ONLY"
             and reader_result["accepted"]==4 and reader_result["rejected"]==12
             and reader_result["actual_native"] is False and reader_result["actual_Torch"] is False,
             "only explicit new Generator/refusal reader SOURCE models")
        report["complete_saved_reader_controls"]=reader_result
        for row in tuple(reads):
            current=read(Path(row["path"]),None)
            need(identity(current)==row["identity"]
                 and reads[-1]["physical"]==row["physical"],"whole end-of-phase input custody")
        report.update(status="PASS_LINEAR_F64_COMPONENT_CPYTHON_SOURCE_ONLY",
            complete_contract_identity=identity(contract_raw),
            composed_core_functions=3940,source_native_definitions=3968,
            actual_shared_Linear_cases_executed=0,
            shared_cases_declared=spec["new_shared_case_count"],
            complete_original_Module_cases_preserved=spec["original_Module_case_count"])
    except BaseException:
        report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_input_reads"]=reads
        raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        target=out/"report.json"
        primary=sys.exception()
        try:
            with target.open("xb") as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
            need(target.read_bytes()==raw,"complete SOURCE report readback")
        except BaseException as secondary:
            if primary is None:
                raise
            primary.add_note("complete SOURCE report persistence also failed: "+repr(secondary))
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
