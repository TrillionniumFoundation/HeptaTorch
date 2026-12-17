#!/usr/bin/env python3
"""Whole-source and argv fixtures only; no physical build admission or numeric execution."""
import argparse,ast,copy,hashlib,importlib.util,json,subprocess,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

def identity(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")

def fixture(d,api):
    F=Path("/source-only/output")
    E=Path("/source-only/existing/execution")
    B=Path("/source-only/current/build")
    original=d.F32.read_text()
    f32_source,f32_proof=d.derive_f32()
    old_scope={};new_scope={}
    exec(compile(d.definition(original,"resource_limits"),"whole-original-resource-definition","exec"),old_scope)
    exec(compile(d.definition(f32_source,"resource_limits"),"whole-existing-resource-definition","exec"),new_scope)
    old_limits,new_limits=old_scope["resource_limits"](),new_scope["resource_limits"]()
    changed={key for key in set(old_limits)|set(new_limits) if old_limits.get(key)!=new_limits.get(key)}
    d.need(changed=={"schema","group","complete_fresh_installation_in_output_accounting",
                    "existing_immutable_installation_and_build_inputs_recorded_separately"},
           "only explicit existing-input resource scope labels differ")
    thresholds=("startup_disk_bytes","disk_reserve_bytes","startup_memory_bytes","memory_reserve_bytes",
                "group_output_cap_bytes","stop_before_group_bytes","sample_interval_seconds")
    d.need([old_limits[x] for x in thresholds]==[new_limits[x] for x in thresholds],
           "every original resource threshold preserved")
    names=("restore-parent2662","restore-inputs2671","restore-inputs2699",
           "read-official-wheel-download","read-official-wheel-completely",
           "source-donor2553","cold-common2671","cold-common2678","cold-common2699")
    original_fixture=types.SimpleNamespace(fixed_inputs=lambda:(
        {"official_wheel_url":"https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"},{}))
    prefix=types.SimpleNamespace(NAMES=names,DERIVATION={"synthetic_nonexecuted_prefix_fixture":True},
        make_plan=lambda output,lock,before:{"stages":[dict(name=n,argv=["NOT_EXECUTED"],
                   timeout_seconds=1) for n in names]})
    f32_scope=dict(Path=Path,sys=sys,ROOT=ROOT,HERE=d.F32.parent,GATES=ROOT/"tests/rankn_clone_leaf_overlap_v1",
        need=d.need,original=original_fixture,prefix=prefix,resource_limits=new_scope["resource_limits"],
        SOURCE="d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53")
    exec(compile(d.definition(original,"make_plan"),"whole-original-F32-plan-fixture","exec"),f32_scope)
    f32=types.SimpleNamespace(make_plan=f32_scope["make_plan"],fixed_inputs=lambda:({},{}))
    args=types.SimpleNamespace(binary=B/"native/heptatorch",build_report=B/"native/build.json",
        previous_build_report=E/"common2764-build/native/build.json",
        parent_source=E/"common2712-build/aggregate.hepta",parent_build_report=E/"common2712-build/native/build.json",
        seed_parent_source=E/"common2711-build/aggregate.hepta",seed_parent_build_report=E/"common2711-build/native/build.json",
        ancestor_source=E/"common2699-build/aggregate.hepta",ancestor_build_report=E/"common2699-build/native/build.json",
        base_build_report=E/"common2678-build/native/build.json",
        common_build_report=E/"common2671-build/native/build.json",
        donor_parent_source=E/"donor2553/aggregate.hepta",layout_build_report=E/"common2713-build/native/build.json")
    stages=("capture-fresh-reference8","capture-fresh-reference300","probe8-native","probe8-pure",
            "full300-native","full300-pure")
    c=types.SimpleNamespace(output=F,baseline_execution=E,candidate_binary=B/"native/heptatorch",
        baseline_root=ROOT,current_root=ROOT,oracle_python=Path("/source-only/actual-oracle/bin/python"),
        wheel=Path("/source-only/actual-wheel.whl"),pip_report=Path("/source-only/original-pip.json"),
        clone_entry=ROOT/"tests/common2778_f64_clone_v1/single.py",
        original_phase=types.SimpleNamespace(F32_STAGES=stages),args=args,profile=new_limits)
    c.build_arguments=lambda:api.Context.build_arguments(c)
    c.clone_arguments=lambda reference:api.Context.clone_arguments(c,reference)
    c.remap_f32_stage=lambda row,execution:api.Context.remap_f32_stage(c,row,execution)
    c.phase_dependency=lambda path,name:f32
    phase_source,phase_proof=d.derive_phase()
    scope=dict(__name__="source_only_existing_phase_fixture",__file__=str(d.PHASE),_CONTEXT=c)
    exec(compile(phase_source,"whole-derived-phase-fixture","exec"),scope)
    phase=scope["plan"](F,F/"coexistence")
    core_source=(HERE/"core.py").read_text()
    core_scope=dict(_CONTEXT=c,Path=Path,sys=sys,SOURCE=d.SOURCE,
        BOUNDARY=ROOT/"tests/common2764_f64_seed_boundaries_v1",
        REFERENCE=ROOT/"tests/common2712_f64_seed_reference_v3",
        NATIVE=json.loads((ROOT/"tests/common2778_native_v1/execution-lock.json").read_bytes())["native_sha256"],
        need=d.need)
    exec(compile(d.definition(core_source,"plan"),"whole-existing-core-plan-fixture","exec"),core_scope)
    core=core_scope["plan"]()
    d.need(len(core["stages"])==7 and len(phase["stages"])==14,"entire source-only21-stage population plan")
    rows=phase["stages"][2:8]
    d.need([r["name"] for r in rows]==list(stages),"all six original F32 stages in order")
    d.need([len(r["existing_physical_input_relocation"]["changes"]) for r in rows]==[1,3,7,7,7,7],
           "all exact original input argument changes")
    for row in rows:
        record=row["existing_physical_input_relocation"]
        before=record["original_argv"];after=row["argv"]
        indexes={item["index"] for item in record["changes"]}
        d.need(len(before)==len(after) and all(x==y for i,(x,y) in enumerate(zip(before,after)) if i not in indexes),
               "every unmodified original argument, including all outputs and references, is retained")
        if "pure" in row["name"]:
            d.need(row["bind_actual_native_report_sha256_at_execution"]==
                   row["name"].split("-")[0]+"-native/report.json",
                   "pure still binds the actual new full native report at execution time")
    refusals=[]
    native=copy.deepcopy(rows[2])
    native["argv"]=list(native["existing_physical_input_relocation"]["original_argv"])
    index=native["argv"].index("--parent-source")+1
    native["argv"][index]=str(F/"wrong-parent/aggregate.hepta")
    try:c.remap_f32_stage(native,F)
    except ValueError as exc:refusals.append(dict(name="unapproved-existing-parent-path",error=str(exc)))
    else:raise ValueError("unexpected physical parent accepted")
    return dict(explicit_synthetic_nonexecuted_plan_fixture=True,
        physical_inputs_or_full_original_plan_qualified=False,
        complete_original_F32_make_plan_body_used=True,
        original_nine_prefix_stages_are_nonexecuted_placeholders=True,
        core=core,phase=phase,resource_before=old_limits,resource_after=new_limits,
        all_original_numeric_resource_thresholds_equal=True,refusals=refusals)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute()
    if out.exists():raise ValueError("fresh source preflight directory")
    out.mkdir(parents=True)
    try:
        d=load(HERE/"derive.py","existing2778_source_inverses")
        api=load(HERE/"context.py","existing2778_source_context")
        lock=json.loads((HERE/"input-lock.json").read_bytes())
        paths={HERE/name for name in api.OWN}
        for group in ("prototype_files","current_gate_sources"):
            for relative,pin in lock[group].items():
                p=ROOT/relative
                d.need(identity(p)==pin,"entire source preflight fixed input "+relative)
                paths.add(p)
        before={str(p):identity(p) for p in sorted(paths)}
        proof={}
        for name in ("derive_f32","derive_phase","derive_core_check"):
            effective,value=getattr(d,name)()
            proof[name]=value
        process,qualifier,value=d.derive_core_qualifiers()
        proof["core_complete_terminal_definitions"]=value
        controls=[]
        for label,call,raw in (
            ("changed-F32-resource-floor",d.derive_f32,d.F32.read_bytes().replace(b"startup_disk_bytes=8*",b"startup_disk_bytes=7*",1)),
            ("truncated-complete-phase",d.derive_phase,d.PHASE.read_bytes()[:-1]),
            ("changed-original-comparison-census",d.derive_phase,d.PHASE.read_bytes().replace(b'"--expected-frames", "56"',b'"--expected-frames", "55"',1)),
            ("appended-original-core-byte",d.derive_core_check,d.CORE.read_bytes()+b"\n")):
            try:call(raw)
            except ValueError as exc:controls.append(dict(name=label,status="EXPECTED_REJECTION",error=str(exc)))
            else:raise ValueError("corrupt entire original producer accepted")
        value=fixture(d,api)
        for name in api.OWN:
            if name.endswith(".py"):compile((HERE/name).read_bytes(),str(HERE/name),"exec")
        argv=[sys.executable,"-I","-S","-B",str(HERE/"run.py"),"--help"]
        result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
        (out/"help.stdout").write_bytes(result.stdout);(out/"help.stderr").write_bytes(result.stderr)
        d.need(result.returncode==0 and not result.stderr
               and b"--previous-build-report" in result.stdout and b"--oracle-python" in result.stdout,
               "real complete thirteen-build-field and existing-Oracle CLI")
        after={str(p):identity(p) for p in sorted(paths)}
        d.need(after==before,"all source inputs unchanged through source-only preflight")
        report=dict(schema="heptatorch.common2778.existing-populations.source-preflight.v1",
            status="PASS_WHOLE_SOURCE_INVERSES_EXPLICIT_ARGV_FIXTURES_AND_REAL_HELP_ONLY",
            source_inputs=before,derivations=proof,controls=controls,
            explicit_source_only_plan_fixture=value,real_help=dict(argv=argv,exit_code=result.returncode,
              stdout=identity(out/"help.stdout"),stderr=identity(out/"help.stderr")),
            actual_complete_eight_build_bind_executed=False,actual_physical_plan_executed=False,
            actual_native_Torch_or_pure_executed=False,original38_corruptions_executed=False,
            existing_actual_inputs_required_before_execution=True,
            all_original35_groups_or_full_PyTorch_qualified=False)
        save(out/"report.json",report)
        print(json.dumps(dict(status=report["status"],sources=len(before),source_controls=len(controls)+1)))
    except BaseException:
        save(out/"failure.json",dict(status="FAIL_SOURCE_PREFLIGHT_PRESERVED",
            traceback=traceback.format_exc(),native_or_Torch_executed=False))
        raise

if __name__=="__main__":main()
