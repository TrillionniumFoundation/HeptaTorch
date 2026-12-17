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
H_AUTHORITY="774c01964b72069c5b6712400e5c1d6319b4881e6d33a7afdceae5d0d1e220fb"
RESOURCE_JOIN="9735857342c751849f91b15679f58b0f391472a25ccaa9de38b0203cc3d7c7b8"
RESOURCE_ORIGINAL_ROOT=Path("/data/heptatorch-generator59-desktop-r3-v5/execution-v5/actual-original59")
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
    need(index["schema"]=="heptatorch.generator131.original37-complete-source.v5-reordered300"
         and index["file_count"]==len(index["files"])==18,"all new sources and complete original v3 sources")
    S.fixed_members(HERE,index["files"],inputs,extras=("source-index.json",))
    for name in index["files"]:
        if name.endswith(".py"):compile(inputs.bind(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    basis=HERE/"basis/v3"
    original=json.loads(inputs.bind(basis/"source-index.json",
        "4ad79adcc0dc8adbebe54567b7452763a9daa510315a2b01f43e28ae8c01ced1"))
    need(original["file_count"]==len(original["files"])==7,"complete immutable original v3 source index")
    S.fixed_members(basis,original["files"],inputs,extras=("source-index.json",))
    proof=json.loads(inputs.bind(HERE/"whole-source-inverses.json"))
    need(proof["original_source_index"]==S.pin(inputs.bind(basis/"source-index.json"))
         and set(proof["changed"])=={"shared.py","h_authority.py","README.md"}
         and proof["unchanged"]==["native37.py","pure37.py","replay.py","run.py"],
         "only explicit prerequisite binding changes; all four numerical/replay programs unchanged")
    for name in proof["unchanged"]:
        need(inputs.bind(HERE/name)==inputs.bind(basis/name),"every original control, transport and replay byte unchanged")
    for name,row in proof["changed"].items():
        before=inputs.bind(basis/name);after=inputs.bind(HERE/name)
        need(S.pin(before)==row["original"] and S.pin(after)==row["derived"],"entire inverse source pins")
        restored=after
        for change in reversed(row["changes"]):
            old,new=change["before"].encode(),change["after"].encode()
            need(restored.count(new)==change["count"]==1,"exact counted whole-source inverse")
            restored=restored.replace(new,old)
        need(restored==before,"every original v3 source byte recovered")
        if name.endswith(".py"):
            left,right=S.definitions(before),S.definitions(after)
            need(left.keys()==right.keys()
              and sorted(n for n in left if left[n]!=right[n])==row["changed_function_ASTs"],
              "only explicitly enumerated prerequisite functions changed")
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
    reader=S.module(HERE/"resource_join.py","same_actual_reordered300_complete_reader",inputs,RESOURCE_JOIN)
    return reader.read(HERE,args,C,S,modules,inputs,H_AUTHORITY)

@contextlib.contextmanager
def bindings(args):
    C,F=load_native(args.native_source)
    with C.abi(args.abi_repository,replay=True) as modules:
        S=modules["support"];inputs=S.Inputs();C.rebind(S,modules["admission_inputs"],inputs)
        own_native=C.own_sources(S,inputs,NATIVE_INDEX);producer=own(S,inputs,args.source_manifest_sha256)
        read_own_sources(S,inputs,args.copy_source.parent,COPY_INDEX,"heptatorch.generator131.original24-source.v2-copy",7)
        copy=S.module(args.copy_source,"original_full_copy_admission",inputs,COPY_SOURCE)
        original_capsule=S.capsule
        abi_capsule=(RESOURCE_ORIGINAL_ROOT/"common2662").resolve(strict=True)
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
