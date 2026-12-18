"""Complete fixed inputs for the final FE/rank source chain.

The original factory consumer and its bounded supervisor are imported only
after their complete immutable six-file closure has been checked.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
PROFILE='SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY'
COLD_PROFILE='SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS'
STATUS='PASS_COMPLETE_PORTABLE3485_NOALIAS_SOURCE_ONLY'
VERIFY_STATUS='PASS_COMPLETE_NOALIAS3485_SOURCE_REPLAY_ONLY'
SCHEMA='heptatorch.portable3485-noalias.complete-source-admission.v1'
BASE={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
PARENT={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
FACTORY={"bytes":11574785,"sha256":"97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"}
FE={"bytes":11581825,"sha256":"d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787"}
ARGUMENT={"bytes":11582508,"sha256":"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"}
ENTRY={"bytes":11582524,"sha256":"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8"}
SOURCE={"bytes":11598882,"sha256":"e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"}
FACTORY_LOCK="1d60bd3a227cbb10bb788a2e5e4ac151a219868c0e9081f2bc3c9a9d724caad8"
COMPATIBILITY_LOCK="b67cd7bf820c397fbb8771df75c8f4a9b6c0c79385916bccdfdc8312bc0bab73"
PARENT_LOCK="939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"
E891_LOCK="2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828"
CODE_FILES={'basis-entry/basis-factory-common.py','basis-entry/basis-factory-support.py','basis-entry/basis-v1-common.py','basis-entry/basis-v1-layers.py','basis-entry/basis-v1-source.py','basis-entry/basis-v2/basis-factory-common.py','basis-entry/basis-v2/basis-factory-support.py','basis-entry/basis-v2/basis-v1-common.py','basis-entry/basis-v2/basis-v1-layers.py','basis-entry/basis-v2/basis-v1-source.py','basis-entry/basis-v2/common.py','basis-entry/basis-v2/consumer-inverse.json','basis-entry/basis-v2/control_order.py','basis-entry/basis-v2/final_replay.py','basis-entry/basis-v2/fixed-inputs.json','basis-entry/basis-v2/inputs.json','basis-entry/basis-v2/layers.py','basis-entry/basis-v2/source.py','basis-entry/basis-v2/source_stage.py','basis-entry/basis-v2/stage-inverse.json','basis-entry/basis-v2/support-inverse.json','basis-entry/basis-v2/support.py','basis-entry/common.py','basis-entry/consumer-inverse.json','basis-entry/control_order.py','basis-entry/entry-consumer-inverse.json','basis-entry/entry_layer.py','basis-entry/entry_replay.py','basis-entry/final_replay.py','basis-entry/fixed-inputs.json','basis-entry/inputs.json','basis-entry/layers.py','basis-entry/source.py','basis-entry/source_stage.py','basis-entry/stage-inverse.json','basis-entry/support-inverse.json','basis-entry/support.py','basis-factory-common.py','basis-factory-support.py','basis-v1-common.py','basis-v1-layers.py','basis-v1-source.py','basis-v2/basis-factory-common.py','basis-v2/basis-factory-support.py','basis-v2/basis-v1-common.py','basis-v2/basis-v1-layers.py','basis-v2/basis-v1-source.py','basis-v2/common.py','basis-v2/consumer-inverse.json','basis-v2/control_order.py','basis-v2/final_replay.py','basis-v2/fixed-inputs.json','basis-v2/inputs.json','basis-v2/layers.py','basis-v2/source.py','basis-v2/source_stage.py','basis-v2/stage-inverse.json','basis-v2/support-inverse.json','basis-v2/support.py','common.py','consumer-inverse.json','control_order.py','entry-consumer-inverse.json','entry_layer.py','entry_replay.py','final_replay.py','fixed-inputs.json','layers.py','noalias-consumer-inverse.json','noalias_layer.py','noalias_replay.py','source.py','source_stage.py','stage-inverse.json','support-inverse.json','support.py'}
FALSE_FLAGS=("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete")
GROUPS={'factory_consumer': 6, 'fe': 33, 'fe_basis': 5, 'argument': 12, 'argument_controls': 1, 'compatibility': 3, 'entry': 11, 'noalias': 23}
COPY_GROUPS={'fe': 'fe-producer', 'fe_basis': 'fe-basis', 'argument': 'argument-producer', 'argument_controls': 'argument-controls', 'compatibility': 'compatibility-producer', 'entry': 'entry-producer', 'noalias': 'noalias-producer'}
FIELDS=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def raw_fixed(path,want=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete bootstrap input")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644,"single regular bootstrap input mode644")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,n)==getattr(after,n) for n in FIELDS),"stable complete bootstrap read")
    if want is not None:need(pin(raw)=={n:want[n] for n in ("bytes","sha256")},"whole bootstrap input")
    return raw

def source_paths():return [HERE/n for n in sorted(CODE_FILES|{"inputs.json"})]

def fixed(K):
    data=K.parse_json(K.read(HERE/"fixed-inputs.json",mode=0o644)[0])
    need(data["schema"]=="heptatorch.portable3485-final.fixed-source-inputs.v1" and K.same(data["source"],SOURCE),"fixed complete final source input manifest")
    need(set(data["groups"])==set(GROUPS),"all final producer groups")
    for name,count in GROUPS.items():need(len(data["groups"][name])==count,"entire fixed source population "+name)
    return data

def files(K,directory,group,exact=False):
    directory=Path(directory)
    need(directory.is_absolute() and directory.resolve(strict=True)==directory and directory.is_dir(),"canonical complete source directory")
    rows={}
    for name,want in fixed(K)["groups"][group].items():
        need((name and not Path(name).is_absolute() and ".." not in Path(name).parts and "." not in Path(name).parts) if group=="noalias" else (Path(name).name==name and name not in (".","..")),"explicit fixed source input spelling")
        raw,rows[name]=K.read(directory/name,want,0o644)
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob"],"whole immutable source Git object")
    if exact:need(set(K.census(directory))==set(rows),"complete copied source population "+group)
    return rows

def bootstrap(parent_consumer,factory_consumer,expected_lock):
    lock_raw=raw_fixed(HERE/"inputs.json")
    need(type(expected_lock) is str and len(expected_lock)==64 and pin(lock_raw)["sha256"]==expected_lock,"caller-fixed final source consumer lock")
    lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.portable3485-final.source-inputs.v1" and lock["profile"]==PROFILE,"independent final source profile")
    need(set(lock["files"])==CODE_FILES and lock["factory_consumer_lock_sha256"]==FACTORY_LOCK,"all final source consumer inputs and original factory lock")
    for name,want in lock["files"].items():raw_fixed(HERE/name,want)
    need(lock["source_chain"]==dict(base=BASE,e891=PARENT,factory=FACTORY,fe=FE,argument=ARGUMENT,entry=ENTRY,final=SOURCE),"seven complete source identities")
    config=json.loads(raw_fixed(HERE/"fixed-inputs.json",lock["files"]["fixed-inputs.json"]))
    raw=raw_fixed(Path(factory_consumer)/"common.py",config["groups"]["factory_consumer"]["common.py"])
    spec=importlib.util.spec_from_file_location("_final3485_original_factory_common",Path(factory_consumer)/"common.py")
    F=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(spec.origin),"exec",dont_inherit=True,optimize=0),F.__dict__)
    K,original=F.bootstrap(parent_consumer,FACTORY_LOCK)
    need(F.SOURCE==FACTORY and F.PARENT==PARENT and F.BASE==BASE and F.PARENT_LOCK==PARENT_LOCK and F.E891_LOCK==E891_LOCK,"all unchanged original factory and ancestor identities")
    producer=files(K,factory_consumer,"factory_consumer")
    need(K.same(producer,original["current"]),"all six actual original factory source files")
    own={n:K.read(HERE/n,lock["files"].get(n),0o644)[1] for n in sorted(CODE_FILES|{"inputs.json"})}
    entry=K.load(HERE/"noalias_layer.py","_noalias3485_complete_consumer_inverse")
    entry.consumer_inverse(K,HERE)
    S=K.load(Path(factory_consumer)/"source.py","_final3485_original_complete_factory_source")
    return K,F,S,dict(current=own,original_factory=original)

def immutable(K,rows):
    for name,row in rows.items():need(K.same(K.read(Path(row["path"]),row,row["mode"])[1],row),"all complete bytes mode and physical identity unchanged: "+name)

def extra_inputs(K,args):
    result={}
    for group,attribute in (("fe","fe_module"),("fe_basis","fe_basis"),("argument","argument_module"),("compatibility","compatibility_module"),("entry","entry_module"),("noalias","noalias_module")):
        result[group]=files(K,getattr(args,attribute),group)
    want=fixed(K)["groups"]["argument_controls"]["controls.py"]
    raw,row=K.read(args.argument_controls,want,0o644)
    need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob"],"whole original argument control Git object")
    result["argument_controls"]={"controls.py":row}
    return result

def copy_inputs(K,args,before):
    for group,target in COPY_GROUPS.items():
        folder=args.output/target;folder.mkdir()
        for name,row in before[group].items():
            target=folder/name;target.parent.mkdir(parents=True,exist_ok=True)
            K.save(target,K.read(Path(row["path"]),row,0o644)[0])
        files(K,folder,group,exact=True)

def copied_inputs(K,output):return {group:files(K,Path(output)/name,group,exact=True) for group,name in COPY_GROUPS.items()}
