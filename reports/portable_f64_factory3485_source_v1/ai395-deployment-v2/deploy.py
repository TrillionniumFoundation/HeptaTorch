#!/usr/bin/env python3
"""Create-only restoration of nineteen immutable factory3485 source inputs."""
import hashlib,json,os,re,stat,sys,traceback,urllib.request,urllib.parse
from pathlib import Path
MANIFEST={"bytes":11734,"sha256":"7c8dda3a284ac0e6ee75728439d85256e5d0158e7cc91d16926caa8527f35877"}
ROOT=Path("/tmp/heptatorch-factory3485-ai395-source-inputs-c10d-v2")
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def parse(raw):
    def pairs(xs):
        out={}
        for k,v in xs:need(k not in out,"duplicate input field");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(AssertionError(x)))
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def read(path):
    path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,"canonical actual file")
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single independent regular file")
    ident={n:getattr(before,n) for n in FIELDS}
    with path.open("rb") as f:
        need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==ident,"opened actual file identity")
        raw=f.read()
        need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==ident,"stable full read")
    need({n:getattr(path.lstat(),n) for n in FIELDS}==ident and len(raw)==before.st_size,"entire unchanged file")
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=ident)
def save(path,raw):
    if type(raw) is not bytes:raw=(json.dumps(raw,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    need(path.parent.resolve(strict=True)==path.parent and not path.exists() and not path.is_symlink(),"fresh canonical source output")
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);observed,row=read(path)
    need(observed==raw and row["mode"]==0o644,"whole created output readback")
    return row
def admit(raw):
    need(same(pin(raw),MANIFEST),"whole immutable deployment manifest")
    m=parse(raw)
    need(m["schema"]=="heptatorch.factory3485.exact-source-deployment.v1" and m["repository"]=="TrillionniumFoundation/HeptaTorch" and m["output"]==str(ROOT),"fixed deployment role")
    need(len(m["files"])==19 and len({r["relative"] for r in m["files"]})==19,"all nineteen independent source inputs")
    groups={"consumer":0,"producer":0,"writer-basis":0}
    for r in m["files"]:
        p=Path(r["relative"]);need(len(p.parts)==2 and p.parts[0] in groups and not p.is_absolute() and ".." not in p.parts,"bounded flat input role")
        groups[p.parts[0]]+=1
        need(type(r["bytes"]) is int and 0<r["bytes"]<=1048576 and type(r["mode"]) is int and r["mode"]==0o644,"complete source size and mode")
        need(re.fullmatch("[0-9a-f]{64}",r["sha256"]) and re.fullmatch("[0-9a-f]{40}",r["git_blob"]) and re.fullmatch("[0-9a-f]{40}",r["ref"]),"immutable whole identities")
        q=Path(r["repository_path"]);need(not q.is_absolute() and ".." not in q.parts,"fixed repository path")
    need(groups=={"consumer":6,"producer":9,"writer-basis":4},"all complete original source roles")
    for name in ("existing_source_reprepare_required","compiler_or_native_or_Torch_executed","numerical_qualification_transferred"):need(m[name] is False,"source-only deployment")
    return m
def main():
    raw=_RAW_MANIFEST;program=_RAW_PROGRAM
    m=admit(raw);need(ROOT.parent.resolve(strict=True)==ROOT.parent and not ROOT.exists() and not ROOT.is_symlink(),"fresh source deployment root")
    need(not Path("/tmp/heptatorch-factory3485-ai395-source-inputs-c10d-v1").exists() and not Path("/tmp/heptatorch-factory3485-ai395-source-inputs-c10d-v1").is_symlink(),"fenced original output must remain absent at new deployment start")
    ROOT.mkdir()
    save(ROOT/"deployment-manifest.json",raw);save(ROOT/"executed.py",program)
    rows={}
    try:
        for spec in m["files"]:
            url="https://raw.githubusercontent.com/"+m["repository"]+"/"+spec["ref"]+"/"+spec["repository_path"]
            request=urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-fixed-source-deployment-v1"})
            with urllib.request.urlopen(request,timeout=60) as response:
                endpoint=urllib.parse.urlsplit(response.geturl())
                need(endpoint.scheme=="https" and endpoint.hostname=="raw.githubusercontent.com","fixed HTTPS source origin")
                b=response.read(spec["bytes"]+1)
            need(same(pin(b),{k:spec[k] for k in ("bytes","sha256")}),"entire immutable source download")
            need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==spec["git_blob"],"independent complete Git blob identity")
            rows[spec["relative"]]=save(ROOT/spec["relative"],b)
        for name,row in rows.items():need(same(read(ROOT/name)[1],row),"complete final source readback")
        actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
        need(actual==set(rows)|{"executed.py","deployment-manifest.json"},"exact entire new source population")
        need(read(ROOT/"executed.py")[0]==program and read(ROOT/"deployment-manifest.json")[0]==raw,"whole deployment inputs unchanged")
        need(not Path("/tmp/heptatorch-factory3485-ai395-source-inputs-c10d-v1").exists() and not Path("/tmp/heptatorch-factory3485-ai395-source-inputs-c10d-v1").is_symlink(),"fenced original output remains absent at new deployment end")
        result={"schema":"heptatorch.factory3485.complete-source-deployment.v1","status":"PASS_NINETEEN_COMPLETE_SOURCE_INPUTS_DEPLOYED_ONLY","files":rows,"source_program":pin(program),"manifest":pin(raw),"source_commands_not_executed":m["source_commands_not_executed"],"source_process_budget":m["source_process_budget"],"complete_e891_source_reprepared":False,"factory3485_source_executed":False,"compiler_or_native_or_Torch_executed":False,"numerical_qualification_transferred":False}
        row=save(ROOT/"report.json",result)
        print(json.dumps({"status":result["status"],"files":len(rows),"report":row},sort_keys=True),flush=True)
    except BaseException:
        save(ROOT/"failure.json",{"status":"FAIL_SOURCE_INPUT_DEPLOYMENT","completed_files":rows,"traceback":traceback.format_exc(),"source_program":pin(program),"manifest":pin(raw),"compiler_or_native_or_Torch_executed":False})
        raise
if __name__=="__main__":main()

