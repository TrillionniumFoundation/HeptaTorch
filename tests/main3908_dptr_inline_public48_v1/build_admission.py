"""Read every original same-workspace3908 admission/cold predicate without rebuilding or executing an image."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"
    m=importlib.util.module_from_spec(importlib.util.spec_from_file_location("step3884_binding_helpers",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);assert path.read_bytes()==raw
    return m
G=common()
def admit(producer,root,base,upstream,current_context,config):
    own=G.Inputs()
    for name,pin in config["local_inputs"].items():own.read(G.relative(HERE,name),pin)
    n=config["native_producer"];where=G.relative(producer,n["namespace"])
    raw=own.read(where/"contract.json",n["contract"]);c=G.decode(raw)
    G.need(c["candidate"]==G.SOURCE and c["functions"]==3908 and c["units"]==64 and c["Owner_source"]==config["Owner_source"],"exact independent3908 source/64 units/21-import Owner")
    G.need(c["native_execution_enabled"] is True and isinstance(c["source_preflight_actual_receipt"],dict) and bool(c["source_preflight_actual_receipt"]),"actual source-preflight admitted before current native execution")
    G.need(c["expected_application_compiler_linker_children"]==130 and c["current_fresh_linker_native_children"]==8 and c["Owner_imports"]==21,"complete separate process and Owner populations")
    C=G.module(where/"common.py","step3884_original_native_common",c["local_inputs"]["common.py"])
    G.need(C.ROOT==producer and C.SOURCE==G.SOURCE,"same producer workspace and source")
    inputs=C.bind_inputs(base,c)
    S=inputs.module(where/"source.py","step3884_original_source_binding",c["local_inputs"]["source.py"])
    L=inputs.module(where/"linker.py","step3884_original_linker_binding",c["local_inputs"]["linker.py"])
    K=inputs.module(where/"cold.py","step3884_original_complete_cold_checks",c["local_inputs"]["cold.py"])
    R=inputs.module(where/"run.py","step3884_original_actual_run_interface",c["local_inputs"]["run.py"])
    old,_=S.originals(inputs,base,c)
    E=inputs.module(where/"relocations.py","main3908_readonly_complete_ELF_audit",c["local_inputs"]["relocations.py"])
    plan=S.fixed_plan(inputs,c)
    registry_raw=inputs.read(root/"run.json");registry=C.decode(registry_raw)
    G.need(registry["schema"]=="heptatorch.main3908.dptr-inline.actual-native-build-run.v1" and registry["source"]==G.SOURCE,"complete current source run registry")
    G.need(registry["status"]=="PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY" and registry["failed_phases"]==[],"every required actual build stage succeeded")
    G.need(registry["context"]==current_context and current_context.get("GITHUB_REPOSITORY")=="TrillionniumFoundation/HeptaTorch","same actual outer workflow context passed as complete data")
    G.need([r["phase"] for r in registry["phases"]]==list(R.NORMAL) and len(R.NORMAL)==7,"all seven current normal build stages before custody")
    reports={}
    for row in registry["phases"]:
        phase=row["phase"];path=G.relative(root,row["report_path"])
        G.need((row["report_path"],row["producer_status"])==R.EXPECTED[phase] and row["status"]=="PASS" and row["all_fixed_inputs_unchanged"] is True,"complete actual phase status")
        data=inputs.read(path,row["complete_producer_report"]);report=C.decode(data)
        G.need(report["status"]==R.EXPECTED[phase][1],"full actual phase report")
        argv=R.command(phase,root,base,upstream,c)
        G.need(row["argv"]==row["process_receipt"]["argv"]==argv and row["cwd"]==str(base) and row["timeout_seconds"]==1800,"original actual argv/cwd/timeouts")
        old.check_receipt(row["process_receipt"],root/"processes"/phase)
        reports[phase]=dict(identity=C.identity(data),complete_report=report,complete_phase=row)
    proof,source_binding=S.bind(root/"admission",base,c)
    G.need(proof["source"]==G.SOURCE and proof["Owner_source"]==config["Owner_source"],"full original source and Owner proof")
    G.need(reports["source"]["complete_report"]["complete_source_proof"]==proof and reports["source"]["complete_report"]["complete_source_binding"]==source_binding,"entire original admission object revalidated")
    linker=L.rebind(root,base,upstream,c)
    cold=reports["cold"]["complete_report"]
    G.need(cold["source"]==G.SOURCE and cold["status"]==R.EXPECTED["cold"][1] and cold["complete_qualified_streamed_linker_pair"]==linker,"same current qualified tool pair and runtime source")
    G.need(cold["application_compiler_linker_children"]==130 and cold["separately_recorded_fresh_linker_children"]==8 and cold["independently_produced_objects"]==128,"complete130 runtime children distinct from8 tool children")
    G.need(cold["units_per_cold"]==64 and cold["functions"]==3908 and cold["application_executed"] is False and cold["Torch_executed"] is False and cold["runtime_qualified"] is False,"build-only original conclusion retained")
    candidate=root/"admission/complete-source/composed.hepta";inputs.read(candidate,G.SOURCE)
    builds={};physical={};partition={};images={};audits={}
    for side in ("a","b"):
        output=root/"cold"/side/"native";source=root/"cold"/side/"source"
        partition[side]=S.check_partition(source,c,proof,candidate)
        G.need(partition[side]==cold["complete_partition_files"][side],"complete actual partition physical fields "+side)
        builds[side],physical[side]=old.check_native(output,c)
        K.check_native_arguments(output,builds[side],c)
        audits[side]=E.readback(output,c,plan,builds[side],cold["complete_actual_ELF_and_stack_audits"][side])
        G.need(audits[side]["actual_ELF_relocation_rows"]==31671<audits[side]["strict_limit"]==32768,
               "entire actual original strict relocation census remains bound")
        inputs.read(output/"build.json",cold["original_build_reports"][side])
        G.need(physical[side]==cold["physical_build_files"][side],"entire original native physical file census "+side)
        G.need(all(builds[side][key]==value for key,value in proof["complete_partition"]["current"]["complete_original_source_check"].items()),"whole original source-check fields "+side)
        image=output/"heptatorch";image_raw,fact=G.read(image,cold["native"])
        G.need(builds[side]["native_bytes"]==len(image_raw) and builds[side]["native_sha256"]==G.identity(image_raw)["sha256"],"actual current image matches entire build "+side)
        images[side]=dict(path=str(image),identity=G.identity(image_raw),physical=fact["physical"],complete_build_report=cold["original_build_reports"][side])
        for p in (source/"units/owners.hepta",output/"owners.hepta"):inputs.read(p,config["Owner_source"])
    inputs.read(root/"admission/wide-source/prepared/partition/units/owners.hepta",config["Owner_source"])
    inputs.read(root/"admission/wide-source/prepared/independent-check-only/owners.hepta",config["Owner_source"])
    G.need(images["a"]["identity"]==images["b"]["identity"] and (images["a"]["physical"]["st_dev"],images["a"]["physical"]["st_ino"])!=(images["b"]["physical"]["st_dev"],images["b"]["physical"]["st_ino"]),"two distinct newly built images with identical whole bytes")
    names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"]+[r["name"]+suffix for r in builds["a"]["units"] for suffix in (".hepta",".o")]
    compared=[]
    for name in names:
        a,fa=C.read(root/"cold/a/native"/name);b,fb=C.read(root/"cold/b/native"/name)
        G.need(a==b and (fa["stat"]["st_dev"],fa["stat"]["st_ino"])!=(fb["stat"]["st_dev"],fb["stat"]["st_ino"]),"all132 distinct full products "+name)
        compared.append(dict(path=name,identity=C.identity(a),distinct_inodes=True))
    G.need(len(compared)==132 and compared==cold["complete_compared_files"],"entire paired comparison unchanged")
    G.need(sum(len(r["processes"]) for r in builds.values())==130,"all actual native children present")
    G.need(L.rebind(root,base,upstream,c)==linker and S.bind(root/"admission",base,c)==(proof,source_binding),"all original tool/source proofs unchanged through read-only admission")
    G.need(inputs.read(root/"run.json")==registry_raw,"actual registry unchanged through admission")
    return dict(schema="heptatorch.main3908.dptr-inline.same-workspace-application-image-binding.v1",
        status="PASS_CURRENT3908_DPTR_INLINE_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY",
        source=G.SOURCE,Owner_source=config["Owner_source"],native_producer_contract=G.identity(raw),
        producer_root=str(producer),gate_root=str(root),baseline_root=str(base),upstream_root=str(upstream),
        complete_original_registry=registry,complete_registry_identity=G.identity(registry_raw),
        complete_phase_reports=reports,complete_source_proof=proof,complete_source_binding=source_binding,
        complete_qualified_streamed_linker_pair=linker,complete_build_reports=builds,
        complete_physical_build_files=physical,complete_compared_files=compared,images=images,
        original_native_limits=c["limits"],original_source_packing_limits=c["source_packing_limits"],
        original_global_source_prediction=c["original_global_source_prediction"],
        fresh_linker_children=8,runtime_compiler_linker_children=130,units_per_cold=64,Owner_imports=21,
        complete_fixed_inputs=inputs.finish(),complete_application_source_inputs=own.finish(),
        native_executed_here=False,Torch_executed_here=False,compiler_executed_here=False,
        complete_actual_ELF_and_stack_audits=audits,complete_prior_ELF_and_stack_audits_revalidated=True,
        actual_ELF_relocation_rows_bound_per_cold=31671,strict_global_relocation_limit=32768,
        actual_ELF_relocation_rows_independently_counted_here=False,current_numeric_qualification=False)
def main():
    G.environment();ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","context","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);code=1
    result=dict(schema="heptatorch.step3884.image-admission-attempt.v1",status="FAIL_CURRENT3884_IMAGE_ADMISSION",native_executed_here=False,Torch_executed_here=False)
    try:
        config,_=G.contract();G.need(config["execution_enabled"] is True,"inactive application source cannot run")
        paths=[getattr(a,k).absolute() for k in ("producer_root","gate_root","base","upstream")]
        G.need(all(p.resolve(strict=True)==p for p in paths),"canonical distinct workspace inputs")
        ctx_raw,ctx_fact=G.read(a.context);ctx=G.decode(ctx_raw)
        G.need(ctx["schema"]=="heptatorch.step3884.application-outer-context.v1","exact current outer-context data")
        result=admit(*paths,ctx["context"],config)
        result["outer_context_input"]=ctx_fact;code=0
    except BaseException:result["failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",result)
        print(json.dumps({k:result.get(k) for k in ("schema","status","source","images","failure","current_numeric_qualification")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
