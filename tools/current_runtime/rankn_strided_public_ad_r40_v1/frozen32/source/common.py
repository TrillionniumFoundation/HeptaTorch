"""Strict source and identity checks for the independent frozen rankN as_strided32 tools."""
import hashlib, importlib.util, json, os, stat, sys
from pathlib import Path

def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def line(value):return(json.dumps(value,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(value):
    return {key:str(getattr(value,key))for key in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(path,pin=None):
    path=Path(path);first=path.lstat()
    need(path.is_absolute()and stat.S_ISREG(first.st_mode)and first.st_nlink==1,"absolute regular single-link input")
    need(not any(item.is_symlink()for item in(path,*path.parents)),"no input symlink")
    raw=path.read_bytes();last=path.lstat();need(physical(first)==physical(last),"stable complete input read")
    result={"path":str(path),"bytes":len(raw),"sha256":sha(raw),"physical":physical(last)}
    if pin:need(result["bytes"]==pin["bytes"]and result["sha256"]==pin["sha256"],"complete pinned input "+str(path))
    return raw,result
def put(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;spec.loader.exec_module(module);return module
def guard(site=False):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated -B and nonoptimized Python required")
    need(bool(sys.flags.no_site)!=bool(site),"-S required for native tools; site required for the actual Torch reference")
def fixture(root,inputs_sha256):
    root=Path(root);raw,index_record=read(root/"FIXTURE_INPUTS.json")
    need(sha(raw)==inputs_sha256,"exact external fixture-index SHA256")
    index=json.loads(raw);need(index["schema"]=="heptatorch.rankn_asstrided32.fixture-inputs.r40.v1","fixture schema")
    watch={index_record["path"]:index_record};seen=set()
    for row in index["files"]:
        rel=Path(row["path"])
        need(not rel.is_absolute()and ".."not in rel.parts and rel.as_posix()==row["path"]and row["path"]not in seen,"unique exact relative fixture path")
        seen.add(row["path"]);_,current=read(root/rel,row);watch[current["path"]]=current
    need(seen=={"plan.json","contract.json","source/observer.py","source/generate_plan.py",
                "source/reference.py","source/common.py"},"complete fixed fixture executable contract")
    plan=json.loads((root/"plan.json").read_bytes());contract=json.loads((root/"contract.json").read_bytes())
    need(len(plan)==32 and len({case["id"]for case in plan})==32,"complete fixed 32 cases")
    need({dtype:sum(case["dtype"]==dtype for case in plan)for dtype in contract["groups"]}==contract["groups"],"exact fixed dtype groups")
    for dtype in contract["groups"]:
        need([case["scenario"]["name"]for case in plan if case["dtype"]==dtype]==contract["scenario_order"],"exact fixed scenario ordering")
    return plan,contract,watch
def unchanged(watch):
    result={}
    for path,old in watch.items():
        _,now=read(path,old);need(now==old,"whole bytes and nine physical fields unchanged "+path);result[path]=now
    return result
