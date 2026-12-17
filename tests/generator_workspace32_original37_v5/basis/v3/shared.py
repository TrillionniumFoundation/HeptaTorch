"""Complete original14, ordinary207-copy and actual original59 prerequisites for original37."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
NATIVE_COMMON="b2bbb1b56c7afb09dc3c466c153122b63240e0f1c1c0cf2139eff888e78b3ad1"
NATIVE_STAGE="92615c2d7de1f4920522ccb639ea8f952e13da156e725b7dcdb1a873d7e78a46"
NATIVE_INDEX="578221a1bd1c2afa9da24b1a7144bad80e3981d8d3aa5192e57bb620a9f4b0f2"
COPY_SOURCE="67fbb70c5fff9f981c1d964210017acb2c42d8c0ff470a81e95bdbd875022cba"
COPY_INDEX="c06b6c45c98a9ba9b56dd7a68ad485ff8a077d62cc93c0650e0f5de7414919d8"
DESKTOP_CI="27bc98878fa5a990a6f8beb07b5f4d9084e0918939d11ec017253b06d84b5c32"
DESKTOP_RESUME="703ec3b07e181848cd9af7efe05bc8ddec0db6806a1086eef118476f3d063954"
DESKTOP_INDEX="6cf4080980071baf8a6fdd0f578cf49b1482b808fd35d1ab940551e8e68aaef1"
H_AUTHORITY="59c35db2cbaa50776bd184d95449223058dcfa8599eeb12101a923db5cc1c8a6"
PROJECT="03c0158c1743c698549fdac0672a92b097f84859"
ORIGINAL_CONTROLS="b6d306bcaf2d59ab93ef547d90066a6dbcbdf7019ddfa6c100771278292fed8c"

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def flags():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real assertion-enabled -I -S -B")

def pure_audit(event,args):
    if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
        raise RuntimeError("independent original37 replay forbids all process execution")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        raise RuntimeError("independent original37 replay forbids Torch")
    if event=="open" and args and isinstance(args[0],(str,bytes)):
        path=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if path=="/proc" or path.startswith("/proc/"):
            raise RuntimeError("independent original37 replay forbids live proc observations")

def arguments(parser):
    for name in ("abi-repository","native-source","support","capsule","stage","copy-source","abi-suite","abi-authority","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    return parser

def paths(args):
    for name in ("abi_repository","native_source","support","capsule","stage","copy_source","abi_suite","abi_authority"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    args.output=args.output.absolute()
    return args

def own(S,inputs,expected):
    raw=inputs.bind(HERE/"source-index.json",expected);index=json.loads(raw)
    need(index["schema"]=="heptatorch.generator131.original37-complete-source.v3"
         and index["file_count"]==len(index["files"])==7,"complete original37 and actual h-authority producer sources")
    S.fixed_members(HERE,index["files"],inputs,extras=("source-index.json",))
    for name in index["files"]:
        if name.endswith(".py"):compile(inputs.bind(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    return S.pin(raw)

def load_native(directory):
    path=directory/"common.py";raw=path.read_bytes();need(sha(raw)==NATIVE_COMMON,"whole original native common")
    C=types.ModuleType("original_native_common");C.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),C.__dict__)
    previous=sys.modules.get("common");sys.modules["common"]=C
    try:F=C.load(directory/"source_stage.py","complete_original14_source",NATIVE_STAGE)
    finally:
        if previous is None:sys.modules.pop("common",None)
        else:sys.modules["common"]=previous
    return C,F

def read_own_sources(S,inputs,directory,expected,schema,count):
    raw=inputs.bind(directory/"source-index.json",expected);index=json.loads(raw)
    need(index["schema"]==schema and index["file_count"]==len(index["files"])==count,"whole prerequisite source census")
    S.fixed_members(directory,index["files"],inputs,extras=("source-index.json",))
    return S.pin(raw)

def complete_process(C,S,path,inputs,command=None):
    receipt=C.process(S,path,inputs,command)
    need(receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
         and not receipt.get("execution_error"),"clean complete shared original process")
    return receipt

def actual59(args,C,S,modules,inputs):
    N,P=modules["native59"],modules["pure59"]
    suite_raw=inputs.bind(args.abi_suite/"report.json");suite=json.loads(suite_raw)
    need(suite["schema"]=="heptatorch.workspace32.desktop59.explicit-object-transport.v5"
         and suite["status"]=="PASS_FIXED_OBJECT_TRANSPORT_AND_COMPLETE_ORIGINAL59_PIPELINE"
         and suite["original_two_failures_preserved"] is True and suite["original_pipeline_started"] is True
         and suite["native_executed"] is True and suite["GitHub_CI_execution"] is False
         and suite["original131_qualified"] is False and suite["original35_qualified"] is False,
         "actual independently completed desktop59 suite, original network failure retained")
    root=args.abi_suite/"actual-original59"
    raw=inputs.bind(root/"ci-report.json");ci=json.loads(raw)
    need(ci==suite["actual_pipeline"] and S.pin(raw)==suite["original_pipeline_report"]
         and ci["schema"]=="heptatorch.workspace32.original59.independent-desktop.v1"
         and ci["status"]=="PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59"
         and ci["fixed_project_head_sha"]==PROJECT and ci["GitHub_CI_execution"] is False
         and ci["original131_qualified"] is False and ci["original35_qualified"] is False
         and ci["historical_full20_source_lineage_replayed"] is False,"complete exact actual original59 pipeline report")
    for key,value in (("original_bootstrap_phases",12),("original_capacity_controls",16),
       ("ABI_tool_native_processes",20),("complete_ABI_inputs",425),("complete_ABI_artifacts",108),
       ("identical_nonreport_artifact_pairs",53),("actual_tool_and_probe_processes",71),
       ("original_empty_exit2_refusals",10),("persistent_services",2),("persistent_frames",5),
       ("complete_Owner_endpoints",10),("original59_cases",59)):
        need(ci[key]==value,"all complete actual original59 denominators: "+key)
    P.full_inputs(ci["inputs"],inputs)
    H=S.module(HERE/"h_authority.py","complete_original_h_authority",inputs,H_AUTHORITY)
    outer=H.read(S,inputs,args.abi_authority,args.abi_suite,suite)
    target=Path(outer["argv"][4]);inputs.bind(target,DESKTOP_RESUME)
    read_own_sources(S,inputs,target.parent,DESKTOP_INDEX,"heptatorch.workspace32.desktop59-object-transport-source.v5",4)
    need(outer["argv"][:4]==[outer["argv"][0],"-I","-S","-B"]
         and outer["argv"][7:]==["--output",str(args.abi_suite),"--source-manifest-sha256",DESKTOP_INDEX],"actual whole desktop supervisor argv")
    pids=[]
    for stage in ci["stages"]:
        path=Path(stage["directory"])
        need(path==root/"processes"/stage["name"],"actual original stage path")
        receipt=complete_process(C,S,path,inputs,stage["request"]["argv"])
        need(receipt==stage["receipt"] and json.loads(inputs.bind(path/"request.json"))==stage["request"],"whole actual stage and request identity")
        pids.append(receipt["pid"])
    need(len(pids)==len(set(pids))==14,"all fourteen distinct original pipeline stage PIDs")
    native_stage=next(s for s in ci["stages"] if s["name"]=="original59-native")
    command=native_stage["request"]["argv"]
    need(command[:4]==[command[0],"-I","-S","-B"]
         and Path(command[4])==args.abi_repository/"tests/generator_workspace32_abi59_ci_v1/native59.py",
         "actual exact original59 executable source and real flags")
    options=command[5:]
    names=["support","capsule","stage","first","second","upstream","toolchain","output"]
    need(options[::2]==["--"+n for n in names] and len(options)==16,"entire unchanged native59 argument order")
    values=dict(zip(names,map(Path,options[1::2])))
    need(values["output"]==root/"native59" and values["capsule"]==root/"common2662"
         and values["stage"]==root/"source-stage" and values["first"]==root/"abi-first"
         and values["second"]==root/"abi-second" and values["toolchain"]==root/"toolchain",
         "same full actual original59 products and sources")
    values["records"]=values.pop("output");actual=types.SimpleNamespace(**values)
    fullstage=next(s for s in suite["stages"] if s["label"]=="original-bootstrap-double-cold-pair59-and-pure")
    process=complete_process(C,S,Path(fullstage["directory"]),inputs,fullstage["request"]["argv"])
    need(process==fullstage["receipt"],"actual original pipeline process completion")
    argv=process["argv"];inputs.bind(Path(argv[4]),DESKTOP_CI)
    expected=[argv[0],"-I","-S","-B",argv[4],"--repository",str(args.abi_repository),
       "--support",str(actual.support),"--upstream",str(actual.upstream),
       "--capsule-repository",suite["checkouts"]["capsule"]["path"],"--output",str(root),
       "--execution-id",ci["desktop_execution_id"],"--execution-attempt","1","--head-sha",PROJECT]
    need(argv==expected,"whole exact original pipeline argv and actual execution ID")
    previous_root=Path(argv[4]).parent.parent
    second_failed_root=previous_root.parent/"heptatorch-generator59-desktop-r3-v2"
    need(outer["argv"]==[outer["argv"][0],"-I","-S","-B",str(target),"--previous",str(second_failed_root),
         "--output",str(args.abi_suite),"--source-manifest-sha256",DESKTOP_INDEX],
         "entire actual outer transport-successor argv joins the same previous source root")
    before=N.whole_pair(actual,inputs)
    source=modules["stage"].verify_stage(actual.stage,actual.support,actual.capsule,inputs)
    native_raw=inputs.bind(root/"native59/report.json");native=json.loads(native_raw)
    pure_raw=inputs.bind(root/"pure59/report.json");pure=json.loads(pure_raw)
    need(native["status"]=="PASS_ORIGINAL59_ON_EXACT2662_WITH_WORKSPACE32_TOOLS"
         and native["cases"]==59 and native["source_sha256"]==S.SOURCE and native["native_sha256"]==S.IMAGE
         and pure["status"]=="PASS_ALL_ORIGINAL59_ASSERTIONS_AND_COMPLETE_OWNER_RAW_REPLAY"
         and pure["cases"]==59 and pure["native_executed"] is False and pure["Torch_executed"] is False
         and pure["native_report"]==S.pin(native_raw)==ci["native_report"]
         and S.pin(pure_raw)==ci["pure_report"],"entire same actual native59 and independent pure report join")
    P.full_inputs(native["inputs"],inputs);P.full_inputs(pure["inputs"],inputs)
    group=native["groups"]["entry59"]
    need(json.loads(inputs.bind(actual.records/"entry59/report.json"))==group,"complete actual original59 subgroup")
    with S.fixture_modules(actual.support,inputs):
        reader=S.module(actual.support/"tests/current_runtime_generator131.py","unchanged_full_original59_raw_reader",inputs,S.ORIGINAL_READER)
        with S.qualifier_modules(actual.stage/"qualifier",inputs) as originals:
            tools=N.checked_tools(group,inputs)
            for row in group["tool_and_probe_processes"]:reader.process_row(row,inputs)
            frames=reader.children(actual.records/"entry59/native",group["native_children"],originals["observe"],None,
               [S.IMAGE,group["actual_current51_reordered_image_sha256"]],inputs)
            need(frames==5,"all five actual59 frames and complete ten Owner endpoints")
            P.full_links(actual,group,originals,inputs)
    need(N.native_inventory(actual.records/"entry59",inputs)==native["native_inventory"],"every complete shared59 native evidence file")
    after=N.whole_pair(actual,inputs)
    need(before==after and modules["stage"].verify_stage(actual.stage,actual.support,actual.capsule,inputs)==source,
         "all shared59 source, artifact and physical input predicates unchanged")
    return actual,group,dict(suite=S.pin(suite_raw),pipeline=S.pin(raw),native_report=S.pin(native_raw),pure_report=S.pin(pure_raw),
       whole_pair_status=before["status"],complete_inputs=before["total_input_files"],complete_artifacts=before["total_artifacts"],
       original59_cases=59,persistent_frames=frames,complete_Owner_endpoints=10,tools=tools,
       complete_actual_h_authority=outer["authority"],
       numerical59_reexecuted_here=False,complete_native_evidence_reread=True)

@contextlib.contextmanager
def bindings(args):
    C,F=load_native(args.native_source)
    with C.abi(args.abi_repository,replay=True) as modules:
        S=modules["support"];inputs=S.Inputs();C.rebind(S,modules["admission_inputs"],inputs)
        own_native=C.own_sources(S,inputs,NATIVE_INDEX);producer=own(S,inputs,args.source_manifest_sha256)
        read_own_sources(S,inputs,args.copy_source.parent,COPY_INDEX,"heptatorch.generator131.original24-source.v2-copy",7)
        copy=S.module(args.copy_source,"original_full_copy_admission",inputs,COPY_SOURCE)
        original_capsule=S.capsule
        abi_capsule=(args.abi_suite/"actual-original59/common2662").resolve(strict=True)
        def selected_capsule(root,actual_inputs):
            root=Path(root).resolve(strict=True)
            if root==args.capsule:return copy.admit(S,root,actual_inputs)
            need(root==abi_capsule,"only the explicit ordinary copy and actual59 tar restore are admitted")
            return original_capsule(root,actual_inputs)
        S.capsule=selected_capsule
        source=F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)
        actual,group,shared=actual59(args,C,S,modules,inputs)
        inputs.bind(args.stage/"qualifier/controls.py",ORIGINAL_CONTROLS)
        metadata=dict(producer_sources=producer,native_sources=own_native,
           source14_report=S.pin(inputs.bind(args.stage/"report.json")),shared_actual59=shared)
        yield C,F,S,modules,inputs,source,actual,group,metadata

def new_probe_rows(S,reader,rows,old_group,probe,inputs):
    need(len(rows)==31 and [r["index"] for r in rows]==list(range(71,102)),"all31 original additional ABI calls after actual71")
    old_pids={r["pid"] for r in old_group["tool_and_probe_processes"]}
    pids=[]
    for row in rows:
        reader.process_row(row,inputs)
        need(row["kind"]=="qualification-owned-step-probe" and row["argv"]==[str(probe)]
             and row["binary_sha256"]==old_group["actual_current51_probe_sha256"]
             and row["exit_code"]==0 and row["stderr_bytes"]==0
             and not row["current51_object_probe_link"] and not row["current51_object_reordered_link"],
             "actual full31 calls use the same complete original52-object probe")
        pids.append(row["pid"])
    need(len(set(pids))==31 and not set(pids)&old_pids,"all actual probe PIDs independent of shared59")
    inputs.bind(probe,old_group["actual_current51_probe_sha256"])
    return dict(processes=31,same_actual_original52_object_probe=True,full_requests_and_responses=True)
