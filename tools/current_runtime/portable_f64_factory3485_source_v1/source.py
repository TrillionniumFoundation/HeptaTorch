#!/usr/bin/env python3
"""Complete a7/e891 source ancestry followed by the five fixed factory3485 gates.

verify installs the original e891 producer audit hook. Invoke this entry in
its own isolated Python process before any caller intends to launch a compiler.
"""
import argparse
import ast
import gzip
import hashlib
import importlib.util
from pathlib import Path
import re
import sys
import traceback
import types
HERE=Path(__file__).resolve().parent
COMMON="dd4d6f6143ce06b35de0f8661c4714a5e05a0ac505ce86daf242f94d89b84c15"

def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=COMMON:raise AssertionError("whole fixed factory common")
    spec=importlib.util.spec_from_file_location("factory3485_common",path)
    C=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),C.__dict__)
    return C

def source_paths():
    C=common()
    return [HERE/n for n in sorted(C.CODE_FILES|{"inputs.json"})]

def integer(K,value,want,message):
    K.need(type(value) is int and value==want,message)

def e891_args(C,args):
    return types.SimpleNamespace(parent_consumer=args.parent_consumer,parent_source_package=args.parent_source_package,parent_prepared=args.parent_prepared,successor_module=args.e891_module,output=args.e891_prepared,expected_parent_report_sha256=args.expected_parent_report_sha256,expected_inputs_sha256=C.E891_LOCK)

def e891_inputs(C,K,args):
    E,PK,S,files,consumers=C.e891(K,args.e891_consumer,args.parent_consumer)
    raw,record=K.read(args.e891_prepared/"report.json",mode=0o644)
    K.need(type(args.expected_e891_report_sha256) is str and K.pin(raw)["sha256"]==args.expected_e891_report_sha256,"caller-pinned actual complete e891 source report")
    report=K.parse_json(raw)
    K.need(report["status"]==E.STATUS and report["profile"]==E.PROFILE and K.same(report["source"],C.PARENT) and K.same(report["parent_source"],C.BASE),"complete e891 ancestry remains its own source profile")
    for n,want in (("functions",3478),("units",30),("complete_parent_source_input_count",77),("original_direct_source_roles",33),("actual_admission_callees",193)):
        integer(K,report[n],want,"entire original e891 population "+n)
    for n in E.FALSE_FLAGS:K.need(report[n] is False,"no original e891 native qualification transfer")
    roles={"parent_consumer":args.parent_consumer,"parent_source_package":args.parent_source_package,"parent_prepared":args.parent_prepared,"successor_module":args.e891_module,"consumer_package":args.e891_consumer}
    for name,path in roles.items():K.need(report[name]==str(path),"exact e891 source role "+name)
    K.need(report["consumer_lock_sha256"]==C.E891_LOCK and report["expected_parent_report_sha256"]==args.expected_parent_report_sha256,"both original e891/a7 caller locks")
    base,_=S.parent_inputs(E,PK,args.parent_source_package,args.parent_prepared,args.expected_parent_report_sha256)
    K.need(K.same(base,report["parent_inputs_before"]) and K.same(base,report["parent_inputs_after"]),"all complete77 actual inputs before and after")
    K.need(K.same(consumers,report["consumer_inputs_before"]) and K.same(consumers,report["consumer_inputs_after"]),"all original actual source consumers")
    _,producer=E.module_inputs(PK,args.e891_module)
    K.need(K.same(producer,report["fixed_producer_inputs"]),"all eighteen original e891 producer inputs")
    tree=K.census(args.e891_prepared)
    K.need(set(tree)==set(report["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in tree.items() if n!="report.json"},report["output_census_before_report"]),"entire original e891 source output population and physical identities")
    return {"report":record,"source_consumers":files,"original_consumers":consumers,"base_inputs":base,"e891_producer":producer,"e891_output_census":tree},report,E,PK,S

def snapshots(C,K,args,consumers):
    parent,report,_,_,_=e891_inputs(C,K,args)
    return {"consumers":consumers,"e891":parent,"producer":C.files(K,args.successor_module,"producer"),"writers":C.files(K,args.writer_basis,"writers")},report

def plan(args,python):
    flags=[python,"-I","-S","-B"];o=args.output;p=o/"producer";b=o/"writer-basis";parent=o/"generated/parent-e891.hepta"
    dense=args.parent_prepared/"source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1"
    return {
        "e891-source-replay":[*flags,str(args.e891_consumer/"source.py"),"--parent-consumer",str(args.parent_consumer),"--parent-source-package",str(args.parent_source_package),"--parent-prepared",str(args.parent_prepared),"--successor-module",str(args.e891_module),"--expected-parent-report-sha256",args.expected_parent_report_sha256,"--expected-inputs-sha256",common().E891_LOCK,"--output",str(args.e891_prepared),"--verify","--result-output",str(o/"e891-source-replay.json")],
        "source":[*flags,str(p/"source.py"),"--parent",str(parent),"--output",str(o/"source-output")],
        "writer-routes":[*flags,str(p/"fixture_routes.py"),"--basis",str(b),"--output",str(o/"writer-output")],
        "source-relations":[*flags,str(p/"source_relations.py"),"--producer",str(p/"source.py"),"--parent",str(parent),"--candidate",str(o/"source-output/aggregate.hepta"),"--output",str(o/"relations-output")],
        "writer-controls":[*flags,str(p/"fixture_controls.py"),"--producer",str(p/"fixture_routes.py"),"--basis",str(b),"--derived",str(o/"writer-output"),"--output",str(o/"writer-controls-output")],
        "dispatch-domain":[*flags,str(p/"dispatch_domain.py"),"--producer",str(p/"source.py"),"--relations",str(p/"source_relations.py"),"--parent",str(parent),"--output",str(o/"dispatch-output")],
        "partition":[*flags,str(dense/"partition_portable.py"),"--runtime",str(o/"generated/aggregate.hepta"),"--rng",str(dense/"rng03.hepta"),"--owners",str(dense/"owners.hepta"),"--name","f64-autograd-factory3485-v1","--prefix","hiafactory3485","--output",str(o/"generated/partition")],
    }

def output_roles(C,K,output):
    output=Path(output);routes=K.load(output/"producer/fixture_routes.py","factory3485_fixed_writer_output_roles")
    writer_names={v[0] for v in routes.SPECS.values()}|{"source-admission.json"}
    K.need(len(writer_names)==5,"four complete canonical writer outputs and original admission")
    return {
        "source":(output/"source-output",C.PRODUCER_OUTPUTS),
        "writer-routes":(output/"writer-output",writer_names),
        "source-relations":(output/"relations-output",{"report.json"}),
        "writer-controls":(output/"writer-controls-output",{"report.json"}),
        "dispatch-domain":(output/"dispatch-output",{"report.json"}),
    }

def complete_factory(C,K,output,parent_report):
    output=Path(output);roles=output_roles(C,K,output)
    all_outputs={}
    for name,(directory,names) in roles.items():
        all_outputs[name]=K.census(directory)
        K.need(set(all_outputs[name])==set(names),"entire original CLI output population "+name)
        for row in all_outputs[name].values():K.need(row["mode"]==0o644,"all actual source outputs use original creation mode")
    producer=K.load(output/"producer/source.py","factory3485_complete_original_transform")
    parent=K.read(output/"generated/parent-e891.hepta",C.PARENT,0o644)[0]
    raw=K.read(output/"source-output/aggregate.hepta",C.SOURCE,0o644)[0]
    candidate,proof=producer.transform(parent)
    K.need(candidate==raw and proof["whole_parent_inverse"] is True,"whole actual e891 to3485 inverse and complete source bytes")
    source=K.parse_json(K.read(output/"source-output/source-admission.json")[0])
    gates=K.parse_json(K.read(output/"source-output/source-gates.json")[0])
    want=dict(proof,status="PASS_F64_FACTORY60029_SOURCE_ONLY",static_gates=gates)
    K.need(K.same(source,want) and gates["status"]=="PASS_ALL3485_ORIGINAL_SOURCE_SSA_ARITY_DAG_GATES","entire original source and static-gate reports")
    integer(K,gates["functions"],3485,"all original functions checked")
    K.need(K.same(gates["original_checkers"],producer.BASIS) and K.same(gates["whole_source"],C.SOURCE) and gates["native_or_Torch_executed"] is False,"fixed four original checkers and full source scope")
    before,after=producer.functions(parent),producer.functions(raw)
    delta=b"".join(after[n] for n in proof["changed_functions"]+proof["new_functions"])
    K.need(K.read(output/"source-output/complete-delta.hepta")[0]==delta,"complete changed and added HIA bodies")
    provenance={n:dict(producer.pin(b),callees=sorted(set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',b))),parent_unchanged=n in before and before[n]==b) for n,b in after.items()}
    K.need(K.same(K.parse_json(K.read(output/"source-output/function-provenance.json")[0]),provenance),"all3485 complete body/callee provenance records")
    K.need(gzip.decompress(K.read(output/"source-output/aggregate.hepta.gz")[0])==raw,"complete source gzip CRC and bytes")
    inherited=parent_report["complete_successor"]["complete_original_gates"]["kernel_admission_closure"]
    K.need(len(inherited)==193,"all inherited Int64 argument callees")
    for row in inherited:
        name=row["name"]
        K.need(before[name]==after[name] and K.same(producer.pin(after[name]),row["pin"]),"each inherited193 complete body remains unchanged")
    writers=K.parse_json(K.read(output/"writer-output/source-admission.json")[0])
    K.need(writers["status"]=="PASS_THREE_FACTORY_WRITER_FAMILIES_FOUR_WHOLE_SOURCE_INVERSES_ONLY" and writers["native_or_Torch_executed"] is False,"complete original writer source gate")
    integer(K,writers["writer_families"],3,"all three writer families");integer(K,writers["derived_source_files"],4,"all four original writer files")
    relations=K.parse_json(K.read(output/"relations-output/report.json")[0])
    K.need(relations["status"]=="PASS_SOURCE_GUARD_AND_COMPLETE_FACTORY_TRACE_RELATIONS_ONLY" and relations["native_or_Torch_executed"] is False and relations["qualification_transferred"] is False,"complete original source relation gate")
    integer(K,relations["relations"]["guards"]["classes"],42,"all U64 guards");integer(K,relations["relations"]["factory"]["complete_leaves"],192,"all complete coupled paths");integer(K,relations["semantic_rejection_count"],11,"all original semantic refusals")
    controls=K.parse_json(K.read(output/"writer-controls-output/report.json")[0])
    K.need(controls["status"]=="PASS_SOURCE_WRITER_ROUTE_AND_UNCHANGED_PREDICATE_CONTROLS_ONLY" and controls["synthetic_transport"] is True and controls["native_or_Torch_executed"] is False and controls["actual_runtime_qualification_transferred"] is False,"all source-only writer controls")
    integer(K,controls["packet_vectors"],264,"complete synthetic packet population");integer(K,controls["semantic_rejection_count"],8,"all writer mutants")
    dispatch=K.parse_json(K.read(output/"dispatch-output/report.json")[0])
    K.need(dispatch["status"]=="PASS_COMPLETE_PARENT60029_UNALLOCATED_SOURCE_DOMAIN" and dispatch["native_or_Torch_executed"] is False,"entire old route domain")
    integer(K,dispatch["original_functions"],3478,"entire old parent functions");integer(K,dispatch["proof"]["terminal"]["cases"],8,"all original refusal partitions");integer(K,dispatch["semantic_rejection_count"],7,"all dispatch semantic mutations")
    return {"complete_source":source,"complete_source_gates":gates,"complete_function_provenance":provenance,"complete_writer_source":writers,"complete_factory_relations":relations,"complete_writer_controls":controls,"complete_original_dispatch":dispatch,"inherited_all193_complete_bodies":inherited,"whole_original_output_censuses":all_outputs,"native_or_Torch_executed":False,"numerical_qualification_transferred":False}

def verify_e891_value(C,K,value,original):
    K.need(value["status"]=="PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY" and value["all_original_fields_and_physical_identities_equal"] is True and K.same(value["source"],C.PARENT) and K.same(value["parent_source"],C.BASE),"entire actual independent e891 replay")
    K.need(K.same(value["complete_original_result"],original),"all actual original e891 fields")
    for name in C.FALSE_FLAGS:K.need(value[name] is False,"original source-only scope")
    return value

def copy_inputs(C,K,args,before):
    for role,source,target in (("producer",args.successor_module,args.output/"producer"),("writers",args.writer_basis,args.output/"writer-basis")):
        target.mkdir()
        for name,row in before[role].items():K.save(target/name,K.read(source/name,row,0o644)[0])
        C.files(K,target,role,exact=True)

def argument_roles(args):
    return {name:str(getattr(args,name)) for name in ("parent_consumer","parent_source_package","parent_prepared","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis")}

def checked_roots(K,args):
    for name,path in dict(argument_roles(args),consumer_package=str(HERE)).items():
        p=Path(path);K.need(p.is_absolute() and p.resolve(strict=True)==p and p.is_dir(),"canonical input "+name)
        K.need(not args.output.is_relative_to(p) and not p.is_relative_to(args.output),"separate source output and all input roles")
    K.need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent,"canonical source output parent")


def base_composition(C, K, prepared, directory):
    prepared, directory = Path(prepared), Path(directory)
    expected_raw = gzip.decompress(K.read(prepared / "proofs/original3478-whole-parents.json.gz")[0])
    original = K.parse_json(expected_raw)
    K.need(original["status"] == "PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY", "complete original joint source proof")
    for name in ("source-admission.json", "report.json"):
        K.need(K.read(directory / name)[0] == expected_raw, "entire original actual a7 composition proof, including every field")
    raw = K.read(directory / "aggregate.hepta", C.BASE, 0o644)[0]
    K.need(raw == K.read(prepared / "generated/aggregate.hepta", C.BASE, 0o644)[0], "actual a7 reconstruction equals the complete 77-source replay")
    population = {"aggregate.hepta", "source-admission.json", "report.json"} | {"shared-training-bodies/" + name + ".hepta" for name in original["shared_training_bodies"]}
    K.need(set(K.census(directory)) == population, "all original composition outputs consumed bidirectionally")
    for name, expected in original["shared_training_bodies"].items():
        K.read(directory / "shared-training-bodies" / (name + ".hepta"), expected, 0o644)
    return original

def cold_recipe(C,K,args):
    source=args.parent_prepared/"source"
    return {"schema":"heptatorch.factory3485.fresh-cold-recipe-not-executed.v1","profile":C.COLD_PROFILE,"status":"PENDING_INDEPENDENT_FACTORY3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS","source":C.SOURCE,"parent_source":C.PARENT,"base_source":C.BASE,"functions":3485,"units":30,"compile_and_link_processes":31,"argv":[sys.executable,"-I","-S","-B",str(source/"dense-support/tools/current_runtime/linker_image16_v1/portable.py"),"--manifest",str(args.output/"generated/partition/manifest.json"),"--source-root",str(args.output/"generated/partition"),"--compiler",str(source/"toolchain/compiler"),"--linker",str(source/"toolchain/linker_image16"),"--output","FRESH_ABSOLUTE_NATIVE_DIRECTORY_REQUIRED"],"original_outer_native_timeout_seconds":1800,"original_native_process_timeout_seconds":120,"original_disk_floor_bytes":20*(1<<30),"original_initial_free_bytes":21*(1<<30),"whole_original_artifacts_required":96,"compiler_executed":False,"historical_cold_qualification_transferred":False,"native_application_executed":False,"runtime_qualified":False}

def prepare(args):
    C=common();K,consumers=C.bootstrap(args.parent_consumer,args.expected_inputs_sha256)
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python -I -S -B")
    checked_roots(K,args);out=args.output
    K.need(not out.exists() and not out.is_symlink(),"fresh complete factory source directory")
    before,parent_report=snapshots(C,K,args,consumers)
    out.mkdir()
    commands=plan(args,sys.executable);cwd=args.parent_prepared/"source/repository"
    _,python=K.read(Path(sys.executable).resolve(strict=True))
    K.save(out/"plan.json",{"commands":commands,"cwd":str(cwd),"python_argv0":sys.executable,"python_executable":python})
    copy_inputs(C,K,args,before)
    (out/"generated").mkdir()
    K.save(out/"generated/parent-e891.hepta",K.read(args.e891_prepared/"generated/aggregate.hepta",C.PARENT,0o644)[0])
    stages={}
    for name in ("e891-source-replay","source","writer-routes","source-relations","writer-controls","dispatch-domain"):
        stages[name]=C.stage(K,commands[name],cwd,out/"processes"/name)
    parent_replay=verify_e891_value(C,K,K.parse_json(K.read(out/"e891-source-replay.json",mode=0o644)[0]),parent_report)
    factory=complete_factory(C,K,out,parent_report)
    K.save(out/"generated/aggregate.hepta",K.read(out/"source-output/aggregate.hepta",C.SOURCE,0o644)[0])
    support=K.load(HERE/"support.py","factory3485_original_support_population")
    support.prepare(K,args.parent_prepared,out/"support-producer")
    supported=support.verify(K,args.parent_prepared,out/"support-producer",args.parent_prepared/"generated/aggregate.hepta",out/"generated/aggregate.hepta")
    K.save(out/"support-result.json",supported)
    stages["partition"]=C.stage(K,commands["partition"],cwd,out/"processes/partition")
    partition=support.partition(K,args.parent_prepared,out/"generated/partition",supported,out/"generated/aggregate.hepta")
    K.save(out/"partition-binding.json",partition)
    K.save(out/"unexecuted-cold-recipe.json",cold_recipe(C,K,args))
    _,current=C.bootstrap(args.parent_consumer,args.expected_inputs_sha256)
    ending,ending_parent=snapshots(C,K,args,current)
    K.need(K.same(before,ending) and K.same(parent_report,ending_parent),"whole original inputs and physical source ancestry unchanged")
    copied={"producer":C.files(K,out/"producer","producer",True),"writers":C.files(K,out/"writer-basis","writers",True)}
    result={"schema":"heptatorch.portable3485-factory.complete-source-admission.v1","status":C.STATUS,"profile":C.PROFILE,"successor_cold_profile":C.COLD_PROFILE,"source":C.SOURCE,"parent_source":C.PARENT,"base_source":C.BASE,"functions":3485,"units":30,"complete_base_source_input_count":77,"original_direct_source_roles":33,"inherited_admission_callees":193,"complete_factory_source_gates":5,"fixed_factory_producer_files":9,"original_writer_files":4,**argument_roles(args),"consumer_package":str(HERE),"consumer_lock_sha256":args.expected_inputs_sha256,"expected_parent_report_sha256":args.expected_parent_report_sha256,"expected_e891_report_sha256":args.expected_e891_report_sha256,"inputs_before":before,"inputs_after":ending,"copied_inputs":copied,"complete_original_e891_replay":parent_replay,"complete_factory":factory,"complete_support":supported,"complete_partition":partition,"source_processes":stages,"all_complete_inputs_and_outputs_unchanged":True,**{n:False for n in C.FALSE_FLAGS}}
    result["output_census_before_report"]=K.census(out)
    K.save(out/"report.json",result)
    return result

def verify(args):
    C=common();K,consumers=C.bootstrap(args.parent_consumer,args.expected_inputs_sha256)
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete source verification")
    checked_roots(K,args);out=args.output;before=K.census(out)
    result=K.parse_json(K.read(out/"report.json",mode=0o644)[0])
    K.need(result["schema"]=="heptatorch.portable3485-factory.complete-source-admission.v1" and result["status"]==C.STATUS and result["profile"]==C.PROFILE and result["successor_cold_profile"]==C.COLD_PROFILE,"independent complete factory source profile")
    for name,want in (("source",C.SOURCE),("parent_source",C.PARENT),("base_source",C.BASE)):
        K.need(K.same(result[name],want),"complete fixed source chain "+name)
    for name,want in (("functions",3485),("units",30),("complete_base_source_input_count",77),("original_direct_source_roles",33),("inherited_admission_callees",193),("complete_factory_source_gates",5),("fixed_factory_producer_files",9),("original_writer_files",4)):
        integer(K,result[name],want,"entire original population "+name)
    for name in C.FALSE_FLAGS:K.need(result[name] is False,"no numerical or historical physical qualification transfer")
    K.need(result["all_complete_inputs_and_outputs_unchanged"] is True,"complete source custody")
    for name,path in argument_roles(args).items():K.need(result[name]==path,"exact caller role "+name)
    K.need(result["consumer_package"]==str(HERE) and result["consumer_lock_sha256"]==args.expected_inputs_sha256 and result["expected_parent_report_sha256"]==args.expected_parent_report_sha256 and result["expected_e891_report_sha256"]==args.expected_e891_report_sha256,"all actual source consumers and caller report pins")
    K.need(set(before)==set(result["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in before.items() if n!="report.json"},result["output_census_before_report"]),"every original output and complete physical identity")
    inputs,parent_report=snapshots(C,K,args,consumers)
    K.need(K.same(inputs,result["inputs_before"]) and K.same(inputs,result["inputs_after"]),"whole77 ancestry and all factory source inputs")
    copied={"producer":C.files(K,out/"producer","producer",True),"writers":C.files(K,out/"writer-basis","writers",True)}
    K.need(K.same(copied,result["copied_inputs"]),"entire copied producer and writer populations")
    K.need(K.read(out/"generated/parent-e891.hepta",C.PARENT,0o644)[0]==K.read(args.e891_prepared/"generated/aggregate.hepta",C.PARENT,0o644)[0],"actual e891 source byte join")
    launch=K.parse_json(K.read(out/"plan.json",mode=0o644)[0])
    _,python=K.read(Path(launch["python_executable"]["path"]),launch["python_executable"],launch["python_executable"]["mode"])
    K.need(K.same(python,launch["python_executable"]) and Path(launch["python_argv0"]).resolve(strict=True)==Path(python["path"]),"original Python bytes mode physical identity and launch alias")
    K.need(sys.executable==launch["python_argv0"] and Path(sys.executable).resolve(strict=True)==Path(python["path"]),"same original Python for complete CLI readback")
    expected=plan(args,launch["python_argv0"]);cwd=args.parent_prepared/"source/repository"
    K.need(K.same(launch["commands"],expected) and launch["cwd"]==str(cwd) and set(result["source_processes"])==set(expected),"all seven original commands and exact arguments")
    processes={n:C.read_stage(K,out/"processes"/n,argv,cwd,result["source_processes"][n]) for n,argv in expected.items()}
    _,_,original_source,_,_=C.e891(K,args.e891_consumer,args.parent_consumer)
    parent_replay=verify_e891_value(C,K,original_source.verify(e891_args(C,args)),parent_report)
    K.need(K.same(parent_replay,result["complete_original_e891_replay"]) and K.same(parent_replay,K.parse_json(K.read(out/"e891-source-replay.json")[0])),"entire original77 and e891 producer replay; audit hook remains confined to this source process")
    replay=K.load(HERE/"replay.py","factory3485_complete_original_cli_readback")
    replayed={};roles=output_roles(C,K,out);fixed=C.fixed(K)["groups"]["producer"]
    for name,(directory,names) in roles.items():
        argv=expected[name]
        replayed[name]=replay.execute(K,Path(argv[4]),fixed[Path(argv[4]).name],argv,directory,names,K.read(out/"processes"/name/"stdout",mode=0o644)[0])
    factory=complete_factory(C,K,out,parent_report)
    K.need(K.same(factory,result["complete_factory"]),"all five complete original factory reports independently reproduced")
    K.need(K.read(out/"generated/aggregate.hepta",C.SOURCE,0o644)[0]==K.read(out/"source-output/aggregate.hepta",C.SOURCE,0o644)[0],"entire final partition source")
    support=K.load(HERE/"support.py","factory3485_readback_complete_support")
    supported=support.verify(K,args.parent_prepared,out/"support-producer",args.parent_prepared/"generated/aggregate.hepta",out/"generated/aggregate.hepta")
    K.need(K.same(supported,result["complete_support"]) and K.same(supported,K.parse_json(K.read(out/"support-result.json")[0])),"all original base and new complete support predicates")
    partition=support.partition(K,args.parent_prepared,out/"generated/partition",supported,out/"generated/aggregate.hepta")
    K.need(K.same(partition,result["complete_partition"]) and K.same(partition,K.parse_json(K.read(out/"partition-binding.json")[0])),"whole original thirty-unit parser output")
    K.need(K.same(cold_recipe(C,K,args),K.parse_json(K.read(out/"unexecuted-cold-recipe.json")[0])),"all unchanged original cold budgets, no cold executed")
    _,current=C.bootstrap(args.parent_consumer,args.expected_inputs_sha256)
    ending,ending_parent=snapshots(C,K,args,current)
    K.need(K.same(inputs,ending) and K.same(parent_report,ending_parent) and K.same(copied,{"producer":C.files(K,out/"producer","producer",True),"writers":C.files(K,out/"writer-basis","writers",True)}) and K.same(before,K.census(out)),"all original source inputs and outputs unchanged after complete readback")
    return {"schema":"heptatorch.portable3485-factory.complete-source-replay.v1","status":"PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY","profile":C.PROFILE,"source":C.SOURCE,"parent_source":C.PARENT,"base_source":C.BASE,"complete_original_result":result,"original_e891_readback":parent_replay,"all_five_original_cli_readbacks":replayed,"complete_original_source_processes":processes,"entire_source_census":before,"all_original_fields_and_physical_identities_equal":True,**{n:False for n in C.FALSE_FLAGS}}

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("parent-consumer","parent-source-package","parent-prepared","e891-consumer","e891-prepared","e891-module","successor-module","writer-basis","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-parent-report-sha256","expected-e891-report-sha256","expected-inputs-sha256"):
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--verify",action="store_true");parser.add_argument("--result-output",type=Path)
    args=parser.parse_args();C=common();K,_=C.bootstrap(args.parent_consumer,args.expected_inputs_sha256)
    if args.verify:
        K.need(args.result_output is not None and args.result_output.is_absolute() and args.result_output.parent.resolve(strict=True)==args.result_output.parent and not args.result_output.is_relative_to(args.output),"fresh independent source verification report")
        result=verify(args);K.save(args.result_output,result)
    else:
        K.need(args.result_output is None,"fixed preparation report output")
        result=prepare(args)
    print(result["status"],flush=True)

if __name__=="__main__":
    main()

