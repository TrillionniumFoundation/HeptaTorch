"""Strict complete-file helpers for the new3884 F32-step16/F64-step16 application profile."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":12706504,"sha256":"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"}
PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def state(row):return {key:getattr(row,key) for key in PHYSICAL}
def read(path,expected=None):
    path=Path(path).absolute()
    before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"canonical ordinary independent complete input: "+str(path))
    with path.open("rb") as stream:
        need(state(os.fstat(stream.fileno()))==state(before),"same opened descriptor")
        raw=stream.read()
        need(state(os.fstat(stream.fileno()))==state(before),"whole opened input through EOF")
    need(state(path.lstat())==state(before) and len(raw)==before.st_size,"complete input after EOF")
    actual=identity(raw)
    if expected is not None:need(actual=={key:expected[key] for key in ("bytes","sha256")},"whole fixed bytes/SHA: "+str(path))
    return raw,dict(path=str(path),identity=actual,physical=state(before))
def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate JSON key");result[key]=value
    return result
def decode(raw):
    def fail(value):raise ValueError("non-finite JSON: "+value)
    return json.loads(raw,object_pairs_hook=unique,parse_constant=fail)
def relative(root,name):
    need(isinstance(name,str) and "\\" not in name,"ordinary relative path")
    p=PurePosixPath(name)
    need(p.parts and not p.is_absolute() and str(p)==name and all(x not in ("",".","..") for x in p.parts),"canonical relative path")
    return Path(root).joinpath(*p.parts)
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    need(read(path)[0]==raw,"whole new report readback")
    return identity(raw)
def module(path,name,pin):
    raw,_=read(path,pin)
    result=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(read(path,pin)[0]==raw,"module unchanged through import")
    return result
def environment():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"CPython3.12 -I -S -B with assertions")
def context():
    return {key:os.environ[key] for key in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF") if key in os.environ}
def contract():
    raw,_=read(HERE/"contract.json");c=decode(raw)
    need(c["schema"]=="heptatorch.step3884.float-step32.application-contract.v1" and c["source"]==SOURCE,"new exact3884 application contract")
    return c,identity(raw)
class Inputs:
    def __init__(self):self.facts={}
    def read(self,path,expected=None):
        raw,fact=read(path,expected);key=str(Path(path).absolute())
        if key in self.facts:need(self.facts[key]==fact,"same complete physical input")
        self.facts[key]=fact;return raw
    def finish(self):
        for path,before in self.facts.items():need(read(path,before["identity"])[1]==before,"all complete bytes and physical inputs unchanged")
        return self.facts
