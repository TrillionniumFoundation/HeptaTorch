"""Freeze two whole parser inverses; no original parser or reader execution."""
import argparse,hashlib,json,os,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
FILES={"cache.py","derive.py","source.py","fixtures.py","controls.py","README.md",
       "provenance.json","basis-factory-source.py","basis-entry-source.py"}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
    if not ok:raise AssertionError("span parser package: "+message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def identity(path):
    need(path.is_absolute()and path.resolve(strict=True)==path,"canonical input path")
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,
         "one independent ordinary mode644 file")
    return {k:getattr(s,k)for k in FIELDS}
def read(path,want=None):
    before=identity(path)
    with path.open("rb")as stream:
        need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"opened same input")
        raw=stream.read()
        need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"entire opened input stable")
    need(identity(path)==before and len(raw)==before["st_size"],"complete stable input")
    if want is not None:need(all(pin(raw)[k]==want[k]for k in ("bytes","sha256")),"complete fixed file")
    return raw,dict(path=str(path),**pin(raw),mode=0o644,physical_identity=before)
def parse(raw):
    def pairs(rows):
        out={}
        for key,value in rows:need(key not in out,"no duplicate JSON keys");out[key]=value
        return out
    def nonfinite(value):raise ValueError("non-finite JSON "+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=nonfinite)
def bootstrap(expected):
    raw,row=read(HERE/"inputs.json")
    need(pin(raw)["sha256"]==expected,"caller-fixed whole package lock")
    lock=parse(raw)
    need(lock["schema"]=="heptatorch.noalias3485.span-match-cache-inputs.v1"
         and set(lock["files"])==FILES,"complete package population")
    payload,records={},{"inputs.json":row}
    for name,want in lock["files"].items():
        need(want["mode"]=="100644","fixed Git file mode")
        payload[name],records[name]=read(HERE/name,want)
        need(pin(payload[name])["git_blob_sha1"]==want["git_blob_sha1"],"whole Git blob")
    return payload,records
def load(raw,path,name):
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def fresh(path):
    need(path.is_absolute()and path.parent.resolve(strict=True)==path.parent and not path.exists()
         and not path.is_symlink()and not path.is_relative_to(HERE),"new output outside frozen sources")
    path.mkdir(mode=0o755)
def save(path,value):
    raw=value if type(value)is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    need(not path.exists()and not path.is_symlink(),"new evidence file")
    with path.open("xb")as stream:stream.write(raw)
    path.chmod(0o644);observed,row=read(path,pin(raw));need(observed==raw,"complete output readback")
    return row
def environment():
    need(sys.implementation.name=="cpython"and sys.version_info[:3]==(3,12,16)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"exact isolated CPython3.12.16 and active guards")
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--expected-inputs-sha256",required=True);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();environment();payload,before=bootstrap(a.expected_inputs_sha256)
    D=load(payload["derive.py"],HERE/"derive.py","_fixed_span_cache_source_deriver")
    proofs={};candidates={}
    for kind in ("factory","entry"):
        original=payload["basis-"+kind+"-source.py"];candidate,proof=D.derive(kind,original)
        need(D.inverse(kind,candidate,original)[0]==original,"entire original inverse")
        candidates[kind]=candidate;proofs[kind]=proof
    fresh(a.output)
    outputs={kind:save(a.output/(kind+"-source.py"),raw)for kind,raw in candidates.items()}
    save(a.output/"whole-inverses.json",proofs);_,after=bootstrap(a.expected_inputs_sha256)
    need(before==after,"all fixed inputs unchanged")
    report=dict(schema="heptatorch.noalias3485.span-match-cache-source-result.v1",
        status="PASS_TWO_WHOLE_SINGLE_LINE_PARSER_INVERSES_ONLY",inputs_before=before,inputs_after=after,
        proofs=proofs,outputs=outputs,original_parsers_executed=False,full_reader_executed=False,
        HIA_executed=False,native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False)
    save(a.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],candidates={k:pin(v)for k,v in candidates.items()}),sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
