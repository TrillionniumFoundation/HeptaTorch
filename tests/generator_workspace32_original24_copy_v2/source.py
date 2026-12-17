"""Pinned source, physical environment and original Generator input bindings."""
import contextlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
NATIVE_COMMON="b2bbb1b56c7afb09dc3c466c153122b63240e0f1c1c0cf2139eff888e78b3ad1"
NATIVE_STAGE="92615c2d7de1f4920522ccb639ea8f952e13da156e725b7dcdb1a873d7e78a46"
NATIVE_INDEX="578221a1bd1c2afa9da24b1a7144bad80e3981d8d3aa5192e57bb620a9f4b0f2"
TORCH_COMMON="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"
TORCH_INDEX="39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46"
COPY_SOURCE="67fbb70c5fff9f981c1d964210017acb2c42d8c0ff470a81e95bdbd875022cba"
TORCH_CUSTODY="80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def arguments(parser):
    for name in ("abi-repository","native-source","support","capsule","stage",
                 "fixed-torch-package","environment","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--environment-sha256",required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    return parser

def paths(args):
    for name in ("abi_repository","native_source","support","capsule","stage","fixed_torch_package","environment"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    args.output=args.output.absolute()
    return args

def load_native(directory):
    import hashlib
    path=Path(directory)/"common.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=NATIVE_COMMON:raise ValueError("entire fixed native11 source common")
    C=types.ModuleType("native131_common");C.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),C.__dict__)
    previous=sys.modules.get("common");sys.modules["common"]=C
    try:F=C.load(directory/"source_stage.py","actual_original14_source",NATIVE_STAGE)
    finally:
        if previous is None:sys.modules.pop("common",None)
        else:sys.modules["common"]=previous
    return C,F

def own(S,inputs,expected):
    raw=inputs.bind(HERE/"source-index.json",expected);index=json.loads(raw)
    S.need(index["schema"]=="heptatorch.generator131.original24-source.v2-copy"
           and index["file_count"]==len(index["files"])==7,"all exact original24 producer sources")
    S.fixed_members(HERE,index["files"],inputs,extras=("source-index.json",))
    for name in index["files"]:
        if name.endswith(".py"):compile(inputs.bind(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    return S.pin(raw)

@contextlib.contextmanager
def bindings(args):
    C,F=load_native(args.native_source)
    with C.abi(args.abi_repository) as modules:
        S=modules["support"];inputs=S.Inputs();C.rebind(S,modules["admission_inputs"],inputs)
        native_source=C.own_sources(S,inputs,NATIVE_INDEX)
        producer=own(S,inputs,args.source_manifest_sha256)
        copy=S.module(HERE/"copy_capsule.py","complete_original_copy_admission",inputs,COPY_SOURCE)
        copy.install(S,inputs,args.capsule)
        original=F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)
        T=S.module(args.fixed_torch_package/"common.py","actual_fixed215_common",inputs,TORCH_COMMON)
        pins=T.load_pins(args.fixed_torch_package)
        torch_sources=T.source_manifest(args.fixed_torch_package,TORCH_INDEX)
        for name,row in torch_sources.items():
            body=inputs.bind(name,row["sha256"]);S.need(len(body)==row["bytes"],"full fixed Torch source byte join")
        environment_raw=inputs.bind(args.environment,args.environment_sha256)
        environment=json.loads(environment_raw)
        S.need(environment["schema"]=="heptatorch.fixed215.complete-CI-physical-environment.v2"
               and environment["source_manifest_sha256"]==TORCH_INDEX,
               "original actual new private environment configuration")
        root=Path(environment["root"]).resolve(strict=True)
        prefix=Path(environment["private_prefix"]).resolve(strict=True)
        repository=Path(environment["reference_repository"]).resolve(strict=True)
        S.need(args.environment==root/"environment.json" and prefix==root/"private"
               and repository==root/"reference-repository","explicit actual original environment paths")
        metadata=dict(environment=S.pin(environment_raw),source_manifest=producer,
                      native_source=native_source,original_source_report=S.pin(inputs.bind(args.stage/"report.json")))
        yield C,F,S,T,modules,inputs,pins,environment,torch_sources,original,metadata

def original_reference_files(S,T,args,pins,environment,inputs):
    source=Path(environment["reference_repository"])
    files={}
    for name,row in pins["reference_sources"].items():
        raw=inputs.bind(source/name,row["sha256"])
        S.need(len(raw)==row["bytes"],"complete original fixed reference source")
        files[name]=(raw,(source/name).stat().st_mode&0o777)
    path=source/"build/pytorch-install.json";row=pins["install_report"]
    raw=inputs.bind(path,row["sha256"]);S.need(len(raw)==row["bytes"],"entire original actual pip receipt")
    files["build/pytorch-install.json"]=(raw,path.stat().st_mode&0o777)
    path=args.stage/"qualifier/pytorch_cpu_generator_oracle.py"
    files["tests/pytorch_cpu_generator_oracle.py"]=(inputs.bind(path),path.stat().st_mode&0o777)
    S.need(len(files)==5,"exact three fixed reference sources, original pip receipt and original Generator oracle")
    return files

def verify_collector(S,T,args,pins,environment,root,inputs):
    files=original_reference_files(S,T,args,pins,environment,inputs)
    members={name:dict(S.pin(raw),mode=mode) for name,(raw,mode) in files.items()}
    S.fixed_members(root,members,inputs)
    for name,(raw,mode) in files.items():
        S.need(inputs.bind(root/name)==raw,"whole exact new collector reference file")
    return members

def equal_files(left,right):
    with left.open("rb") as a,right.open("rb") as b:
        while True:
            x=a.read(1<<20);y=b.read(1<<20)
            if x!=y:raise ValueError("complete original before/after custody bytes differ")
            if not x:return True
