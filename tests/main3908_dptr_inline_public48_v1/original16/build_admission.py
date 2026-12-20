"""Read both complete actual successor cold images; no compilation or process launch."""
import hashlib
from pathlib import Path
import sys
import types

SOURCE = dict(bytes=13712857,sha256="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38")
NAMESPACE = "tools/current_runtime/main3908_dptr_inline_native_v1"
COMMON = {"bytes":6299,"sha256":"43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8"}

def need(value,message):
    if not value:
        raise ValueError("Adam successor cold admission: "+message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def common_module(producer_root):
    path=producer_root/NAMESPACE/"common.py"
    raw=path.read_bytes()
    need(pin(raw)==COMMON,"entire current producer common module")
    result=types.ModuleType("adam16_current_cold_common")
    result.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(result.ROOT==producer_root and result.SOURCE==SOURCE and result.read(path)[0]==raw,
         "same current producer and entire physical common input")
    result.environment()
    return result

def verify(build_root,producer_root,config):
    build_root,producer_root=Path(build_root).absolute(),Path(producer_root).absolute()
    need(build_root.resolve(strict=True)==build_root and producer_root.resolve(strict=True)==producer_root,
         "canonical existing current build and producer roots")
    C=common_module(producer_root)
    base,upstream=Path(config["baseline_root"]).absolute(),Path(config["upstream_root"]).absolute()
    need(base.resolve(strict=True)==base and upstream.resolve(strict=True)==upstream,
         "original baseline and upstream in the same job")
    need(config["source"]==SOURCE and config["producer_root"]==str(producer_root)
         and config["gate_root"]==str(build_root) and config["image_side"] in ("a","b")
         and config["runtime_image_inherited"] is False,
         "exact source, actual roots and image side")
    contract_raw,contract_fact=C.read(producer_root/NAMESPACE/"contract.json",config["native_contract"])
    contract=C.decode(contract_raw)
    need(contract["candidate"]==SOURCE and contract["namespace"]==NAMESPACE
         and contract["functions"]==3908 and contract["units"]==64 and contract["cold_builds"]==2
         and contract["Owner_source"]==dict(bytes=26483,sha256="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19")
         and contract["native_execution_enabled"] is True,
         "activated successor contract and complete unchanged Owner")
    inputs=C.bind_inputs(base,contract)
    def obj(path,expected=None):
        return C.decode(inputs.read(path,expected))
    source=inputs.module(producer_root/NAMESPACE/"source.py","adam16_actual_source_reader",contract["local_inputs"]["source.py"])
    cold=inputs.module(producer_root/NAMESPACE/"cold.py","adam16_actual_cold_reader",contract["local_inputs"]["cold.py"])
    linker=inputs.module(producer_root/NAMESPACE/"linker.py","adam16_actual_linker_reader",contract["local_inputs"]["linker.py"])
    run=inputs.module(producer_root/NAMESPACE/"run.py","adam16_actual_run_reader",contract["local_inputs"]["run.py"])
    original,_=source.originals(inputs,base,contract)
    ELF=inputs.module(producer_root/NAMESPACE/"relocations.py","main3908_adam16_actual_ELF_reader",contract["local_inputs"]["relocations.py"])
    plan=source.fixed_plan(inputs,contract)
    registry_raw=inputs.read(build_root/"run.json")
    registry=C.decode(registry_raw)
    current_context=run.workflow_context()
    if config["native_binding_pending"] is False:
        need(config.get("native") is not None
             and pin(registry_raw)==config["production"]["resource_report"]
             and pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"],
             "complete current run and cold bytes already verified by the outer admission")
        outer_context=config["outer_workflow_context"]
        need(type(outer_context) is dict and (not current_context or current_context==outer_context),
             "all present process context fields equal the complete verified outer context")
        current_context=outer_context
    need(type(current_context) is dict and set(current_context)=={
             "GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"}
         and all(type(value) is str and value for value in current_context.values())
         and current_context["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch",
         "complete exact official outer workflow context")
    need(registry["status"]=="PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"
         and registry["source"]==SOURCE and registry["context"]==current_context
         and registry["failed_phases"]==[] and registry["earlier_failure_conclusions_changed"] is False
         and registry["qualification"]=="HOLD" and registry["runtime_qualified"] is False
         and registry["application_executed"] is False and registry["Torch_executed"] is False
         and tuple(row["phase"] for row in registry["phases"])==run.NORMAL,
         "all seven current phases in exact order and build-only outcome")
    workflow,workflow_fact=C.read(producer_root/contract["workflow_path"])
    need(registry["complete_workflow"]==dict(identity=pin(workflow),file=workflow_fact),
         "same entire workflow file throughout producer and application")
    for row in registry["phases"]:
        expected_path,expected_status=run.EXPECTED[row["phase"]]
        need(row["status"]=="PASS" and row["report_path"]==expected_path and row["producer_status"]==expected_status
             and row["argv"]==run.command(row["phase"],build_root,base,upstream,contract)
             and row["cwd"]==str(base) and row["timeout_seconds"]==1800
             and row["controller_environment_from_fixed_supervisor"]==
                 dict(PATH=__import__("os").defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8"),
             "exact original phase command, environment and timeout")
        need(obj(build_root/expected_path,row["complete_producer_report"])["status"]==expected_status,
             "entire successful original producer report")
        original.check_receipt(row["process_receipt"],build_root/"processes"/row["phase"])
        for path,fact in row["complete_fixed_inputs"].items():
            raw,current=C.read(path)
            need(current==fact,"all original phase inputs retain complete physical identity")
    proof,source_binding=source.bind(build_root/"admission",base,contract)
    admitted_raw=inputs.read(build_root/"admission/result.json")
    actual=obj(build_root/"cold/result.json")
    need(actual["status"]=="PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"
         and actual["source"]==SOURCE and actual["functions"]==3908
         and actual["units_per_cold"]==64 and actual["independently_produced_objects"]==128
         and actual["application_compiler_linker_children"]==130 and actual["separately_recorded_fresh_linker_children"]==8
         and actual["complete_source_phase"]==dict(report=pin(admitted_raw),binding=source_binding)
         and actual["native_tools_executed"] is True and actual["application_executed"] is False
         and actual["Torch_executed"] is False and actual["runtime_qualified"] is False,
         "complete current source,130 runtime and8 separate linker children")
    link_binding=linker.rebind(build_root,base,upstream,contract)
    need(link_binding==actual["complete_qualified_streamed_linker_pair"]
         and link_binding["fresh_candidate_native_children"]==8 and link_binding["native"]==contract["linker"],
         "fresh linker pair and its fixed finite historical qualification")
    reports,snapshots,partitions,images,audits={},{},{},{},{}
    candidate=build_root/"admission/complete-source/composed.hepta"
    compiler=build_root/"streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler"
    for side in ("a","b"):
        source_dir=build_root/"cold"/side/"source";native_dir=build_root/"cold"/side/"native"
        linker_path=build_root/"streamed-linker"/("cold-"+side)/"generator-session-linker-object-stream"
        partitions[side]=source.check_partition(source_dir,contract,proof,candidate)
        reports[side],snapshots[side]=original.check_native(native_dir,contract)
        cold.check_native_arguments(native_dir,reports[side],contract)
        audits[side]=ELF.readback(native_dir,contract,plan,reports[side],actual["complete_actual_ELF_and_stack_audits"][side])
        need(audits[side]["actual_ELF_relocation_rows"]==31671<audits[side]["strict_limit"]==32768,
             "every actual relocation row remains bound below the unchanged strict gate")
        report=reports[side]
        need(report["profile"]==contract["partition_name"]
             and report["manifest_sha256"]==pin(C.read(source_dir/"manifest.json")[0])["sha256"]
             and all(report[k]==v for k,v in proof["complete_partition"]["current"]["complete_original_source_check"].items())
             and pin(C.read(native_dir/"build.json")[0])==actual["original_build_reports"][side],
             "all original native predicates and complete current source fields")
        images[side]=dict(path=str(native_dir/"heptatorch"),
            identity=dict(bytes=report["native_bytes"],sha256=report["native_sha256"]),
            physical=snapshots[side]["executable"])
        commands=(
            ("partition",[sys.executable,"-I","-S","-B",str(producer_root/contract["partitioner_path"]),
             "--runtime",str(candidate),"--rng",str(producer_root/contract["rng_path"]),
             "--owners",str(producer_root/contract["owners_path"]),"--name",contract["partition_name"],
             "--prefix",contract["partition_prefix"],"--output",str(source_dir)]),
            ("native",[sys.executable,"-I","-S","-B",str(producer_root/NAMESPACE/"native_build.py"),
             "--base",str(base),"--upstream",str(upstream),"--manifest",str(source_dir/"manifest.json"),
             "--source-root",str(source_dir),"--compiler",str(compiler),"--linker",str(linker_path),"--output",str(native_dir)]))
        for phase,argv in commands:
            rows=[r for r in actual["supervised_processes"] if (r["side"],r["phase"])==(side,phase)]
            need(len(rows)==1 and rows[0]["receipt"]["argv"]==argv and rows[0]["receipt"]["timeout_seconds"]==1800,
                 "all four original cold source/native supervised commands")
            original.check_receipt(rows[0]["receipt"],build_root/"cold/processes"/(side+"-"+phase))
    need(len(actual["supervised_processes"])==4 and snapshots==actual["physical_build_files"]
         and partitions==actual["complete_partition_files"] and images["a"]["identity"]==images["b"]["identity"]==actual["native"],
         "all complete current physical build files and independently produced images")
    for field in ("units","source_sha256","functions","blocks","instructions","units_planned",
                  "complete_core_bodies_matched","global_exports","module_dependencies","limits",
                  "native_sha256","native_bytes","stack","linker_image16_derivation","qualified_streamed_linker_derivation"):
        need(reports["a"][field]==reports["b"][field],"whole deterministic cold field "+field)
    names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"]
    names += [row["name"]+suffix for row in reports["a"]["units"] for suffix in (".hepta",".o")]
    comparisons=[]
    for name in names:
        left,lf=C.read(build_root/"cold/a/native"/name);right,rf=C.read(build_root/"cold/b/native"/name)
        need(left==right and (lf["stat"]["st_dev"],lf["stat"]["st_ino"])!=(rf["stat"]["st_dev"],rf["stat"]["st_ino"]),
             "all132 paired complete files and distinct physical identities")
        comparisons.append(dict(path=name,identity=pin(left),distinct_inodes=True))
    need(len(comparisons)==132 and comparisons==actual["complete_compared_files"],"entire current132 paired-file census")
    need(C.read(producer_root/NAMESPACE/"contract.json")==(contract_raw,contract_fact),"whole current contract unchanged")
    if config.get("native") is not None:
        need(config["native"]==actual["native"],"entire actual image bound before observations")
    facts=inputs.finish()
    return dict(schema="heptatorch.main3884-original-adam16.same-workspace-cold-binding.v1",
        status="PASS_EXACT_SUCCESSOR_TWO_COLD_BINDING_ONLY",source=SOURCE,Owner_source=contract["Owner_source"],
        native=actual["native"],images=images,side=config["image_side"],
        actual_workflow_context=current_context,
        current_run=pin(C.read(build_root/"run.json")[0]),current_cold=pin(C.read(build_root/"cold/result.json")[0]),
        source_phase=pin(admitted_raw),fresh_linker_pair=pin(C.read(build_root/"linker-bind/result.json")[0]),
        runtime_compiler_linker_children=130,separate_fresh_linker_native_children=8,
        compared_files=comparisons,complete_fixed_inputs=facts,
        complete_actual_ELF_and_stack_audits=audits,complete_prior_ELF_and_stack_audits_revalidated=True,
        actual_ELF_relocation_rows_bound_per_cold=31671,strict_global_relocation_limit=32768,
        inputs={path:{k:value[k] for k in ("bytes","sha256")} for path,value in facts.items()},
        current_build_native_executed=True,application_executed_here=False,Torch_executed_here=False,
        historical_baseline_image_inherited=False,whole_PyTorch_rewrite_complete=False,qualification="HOLD")

def admit(build_root,production_root,output,config):
    result=verify(build_root,production_root,config)
    C=common_module(Path(production_root).absolute())
    C.save(Path(output)/"production-admission.json",result)
    raw,_=C.read(Path(output)/"production-admission.json")
    return result,pin(raw)
