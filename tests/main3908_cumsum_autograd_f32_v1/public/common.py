"""Shared exact SOURCE, build, installation and original process custody."""
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
NS="tests/main3908_cumsum_autograd_f32_v1/public"
FORWARD=HERE.parent/"forward224"
FORWARD_COMMON={"bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"}
FORWARD_CONTRACT={"bytes":46980,"sha256":"4c21a97bdacb51772f41f6cbe34cded2b6547e0abcc549ad9cd3ad727cd7b075"}

def boot(path,pin,name):
    import hashlib
    raw=path.read_bytes()
    assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==pin
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    assert path.read_bytes()==raw
    return m

F=boot(FORWARD/"common.py",FORWARD_COMMON,"cumsum_ad_exact_forward_common")
need,identity,canonical,decode,write,save,error,environment=(
    F.need,F.identity,F.canonical,F.decode,F.write,F.save,F.error,F.environment)
SOURCE=F.SOURCE
Inputs=F.Inputs

def load(repository,contract_sha,torch=False):
    environment(torch)
    repo=Path(repository).absolute()
    need(repo.resolve(strict=True)==repo and HERE==repo/NS,"canonical own public cumsum SOURCE")
    forward=F.load(repo,FORWARD_CONTRACT["sha256"],active=True,torch=torch)
    inputs=forward["inputs"]
    raw=inputs.bind(HERE/"contract.json",contract_sha);c=decode(raw)
    need(c["schema"]=="heptatorch.cumsum-ad-f32.public-contract.v1" and c["source"]==SOURCE
         and c["execution_enabled"] is True and c["forward_contract"]==FORWARD_CONTRACT
         and c["native_contract"]==forward["config"]["native_contract"]
         and c["dtype_source_files"] and c["comparison"]["exact_binary32_words"] is True
         and c["comparison"]["signed_zero_exact"] is True
         and c["historical_AD_qualification_inherited"] is False,
         "exact candidate public contract with real original dtype and no inherited AD status")
    for name,pin in c["local_inputs"].items():inputs.bind(forward["G"].relative(HERE,name),pin)
    for name,pin in c["original_inputs"].items():inputs.bind(forward["G"].relative(repo,name),pin)
    return dict(forward=forward,producer=repo,G=forward["G"],inputs=inputs,config=c,
                contract=identity(raw),contract_sha256=contract_sha)

def module(env,path,name):
    path=Path(path).absolute()
    if path.is_relative_to(HERE):pin=env["config"]["local_inputs"][path.relative_to(HERE).as_posix()]
    else:pin=env["config"]["original_inputs"][path.relative_to(env["producer"]).as_posix()]
    env["inputs"].bind(path,pin)
    return env["G"].module(path,name,pin)

def binding(env,gate,base,upstream,context):
    return F.binding(env["forward"],gate,base,upstream,context)

def check_process(env,directory,row,argv,timeout,cwd):
    return F.check_process(env,directory,row,argv,timeout,cwd)

def recorded_inputs(env,rows):
    need(type(rows) is dict and rows,"entire input custody")
    for path,wanted in rows.items():
        _,got=env["G"].read(Path(path),wanted["identity"])
        need(canonical(got)==canonical(wanted),"every whole input byte and physical field unchanged")
        env["inputs"].bind(Path(path),wanted["identity"])

def bounded_save(env,path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    need(len(raw)<=env["config"]["member_raw_limit"],"complete new record fits original16MiB cap")
    return write(path,raw)

def installation(env,path):
    path=Path(path).absolute();raw=env["inputs"].bind(path);r=decode(raw)
    need(r["schema"]=="heptatorch.cumsum-ad-f32.public-installation.v1"
         and r["status"]=="PASS_ORIGINAL_DTYPE_AND_TENSOR15_PLUS_CUMSUM2_INSTALLATION_UNEXECUTED"
         and r["contract"]==env["contract"] and r["source"]==SOURCE
         and r["native_executed"] is False and r["public_cumsum_executed"] is False,
         "real complete prior installation; install is not numeric qualification")
    root=Path(r["package_root"])
    need(root.is_absolute() and root.resolve(strict=True)==root,"actual installed root")
    need(set(r["candidate_files"])==set(env["config"]["installed_candidate_files"])
         and len(r["original_Tensor_files"])==15 and len(r["unchanged_dtype_files"])==4,
         "all fifteen original Tensor files, four dtype and two candidate additions")
    for field in ("candidate_files","original_Tensor_files","unchanged_dtype_files"):
        for name,wanted in r[field].items():
            _,got=env["G"].read(root/name,wanted["identity"])
            need(canonical(got)==canonical(wanted),"whole installed content and physical custody")
            env["inputs"].bind(root/name,wanted["identity"])
    for name,pin in env["config"]["installed_candidate_files"].items():
        need(r["candidate_files"][name]["identity"]==pin,"complete exact installed candidate bytes")
    recorded_inputs(env,r["complete_source_custody"])
    installer=module(env,HERE/"install.py","cumsum_saved_complete_original_installation")
    checked=installer.validate_existing(env,r)
    need(canonical(checked)==canonical(r["complete_original_installation_readback"]),
         "full original dtype and Tensor15 admission rederived from original bytes")
    return r,identity(raw)

def import_public(env,installed):
    import importlib
    need("heptatorch" not in sys.modules,"isolated actual public module import")
    root=Path(installed["package_root"]);sys.path.insert(0,str(root))
    m=importlib.import_module("heptatorch.cumsum_autograd")
    need(Path(m.__file__).resolve()==root/"heptatorch/cumsum_autograd.py",
         "actual installed normal package entry")
    return m
