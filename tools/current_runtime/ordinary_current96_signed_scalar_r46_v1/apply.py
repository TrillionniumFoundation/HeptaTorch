#!/usr/bin/env python3
"""Apply the checked signed-scalar client delta to the published storage assembly."""
import argparse,ast,base64,hashlib,json,os,stat,sys,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(ok,why):
    if not ok:raise ValueError(why)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
    out={}
    for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
    return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def member(root,name):
    p=PurePosixPath(name)
    need(isinstance(name,str)and name and str(p)==name and not p.is_absolute()and ".."not in p.parts and "\\"not in name,"invalid member")
    result=root
    for part in p.parts:result=result/part;need(not result.is_symlink(),"symlink member")
    return result
def read(p,expected=None):
    p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink input")
    with p.open("rb")as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input")
        b=f.read();z=os.fstat(f.fileno())
    fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(z,k)for k in fields),"changed input")
    if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"input identity: "+str(p))
    return b
def members(root):
    names=set()
    for parent,dirs,files in os.walk(root,followlinks=False):
        for n in dirs+files:need(not(Path(parent)/n).is_symlink(),"symlink tree")
        for n in files:names.add((Path(parent)/n).relative_to(root).as_posix())
    return names
def write(root,name,b):
    p=member(root,name);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"output readback");return pin(b)
def tree(root,pins):
    need(members(root)==set(pins),"complete input membership")
    return {n:read(member(root,n),p)for n,p in pins.items()}
def identities(records):return {n:{k:p[k]for k in("bytes","sha256")}for n,p in records.items()}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-assembly",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
    need(not sys.flags.optimize,"assertions must remain enabled")
    lock_raw=read(ROOT/"LOCK.json");lock=parse(lock_raw)
    mf_raw=read(ROOT/"PACKAGE_MANIFEST.json",lock["manifest"]);mf=parse(mf_raw)
    need(members(ROOT)==set(mf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package membership")
    files={n:read(member(ROOT,n),p)for n,p in mf["files"].items()}
    need(pin(files["apply.py"])==lock["entry"]and read(Path(__file__).resolve())==files["apply.py"],"running entry")
    need(pin(files["PATCH.json"])==lock["patch"]and pin(files["ARTIFACTS.json"])==lock["artifacts"],"package controls")
    patch=parse(files["PATCH.json"]);art=parse(files["ARTIFACTS.json"])
    def logical(name):
        row=art["files"][name];parts=[]
        for part in row["parts"]:
            b=files[part["path"]];need(pin(b)=={k:part[k]for k in("bytes","sha256")},"part identity");parts.append(b)
        packed=b"".join(parts);need(pin(packed)==row["base64_identity"],"base64 identity")
        data=base64.b64decode(packed,validate=True);need(pin(data)==row["zlib_identity"],"zlib identity")
        de=zlib.decompressobj();raw=de.decompress(data,row["bytes"]+1)
        need(len(raw)==row["bytes"]and de.eof and not de.unused_data and not de.unconsumed_tail,"logical extent")
        need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"logical identity")
        return raw
    base=args.base_assembly.resolve(strict=True);out=args.output.resolve()
    need(not out.exists()and not out.is_symlink(),"output must be new")
    source=tree(base/"source82",patch["source82"])
    old={kind:tree(base/folder,patch["before_client14"][kind])for kind,folder in(("canonical","canonical-client14"),("matching","client14"))}
    bf=parse(read(base/"ASSEMBLED_FILES.json"))
    need(identities(bf["source82"])==patch["source82"]and identities(bf["client14"])==patch["before_client14"]["matching"]and identities(bf["canonical_client14"])==patch["before_client14"]["canonical"],"base assembly identities")
    inv=parse(logical("CLIENT28_FORWARD_INVERSE.json"));new={kind:dict(g)for kind,g in old.items()}
    need(identities(inv["before_client14"]["canonical"])==patch["before_client14"]["canonical"]and identities(inv["before_client14"]["matching"])==patch["before_client14"]["matching"],"complete inverse base")
    for kind,row in inv["inverse"].items():
        rel=row["relative_path"];b=old[kind][rel];need(b.decode()==row["whole_before"],"whole client preimage")
        value=b.decode()
        for edit in row["edits"]:
            need(value.count(edit["before"])==1,"exact edit preimage");value=value.replace(edit["before"],edit["after"],1)
        need(value==row["whole_after"],"whole client endpoint")
        new[kind][rel]=value.encode()
        need(files["clients/"+kind+"/"+rel]==new[kind][rel],"readable client endpoint")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"])==1,"exact edit inverse");value=value.replace(edit["after"],edit["before"],1)
        need(value.encode()==b,"complete client inverse")
    changed=[]
    for kind in old:
        need(len(new[kind])==14 and {n:pin(b)for n,b in new[kind].items()}==patch["after_client14"][kind],"all fourteen client identities")
        for name,b in new[kind].items():
            ast.parse(b,filename=kind+"/"+name)
            if b!=old[kind][name]:changed.append(kind+"/"+name)
    need(set(changed)=={"canonical/heptatorch/_tensor.py","matching/heptatorch/_tensor.py"},"exact two changed files")
    builder_rel="tools/current_runtime/build.py";need(pin(source[builder_rel])==patch["builder"],"original builder")
    M=types.ModuleType("original_current96_builder");M.__file__=str(base/"source82"/builder_rel);exec(compile(source[builder_rel],M.__file__,"exec"),M.__dict__)
    need(M.LIMITS==patch["limits"],"original fourteen limits")
    virtual=Path("/__fixed_signed_scalar_source__")
    def bound(path,expected=None):
        rel="tools/current_runtime/source/"+path.relative_to(virtual).as_posix();raw=source[rel]
        need(expected is None or pin(raw)["sha256"]==expected,"typed source binding");return raw
    runtime,units,summary=M.check_sources(parse(source["tools/current_runtime/source/manifest.json"]),virtual,bound)
    need(runtime==source["tools/current_runtime/source/runtime.hepta"]and len(units)==64,"complete original source")
    parsed=M.parse_source(runtime)
    counts={k:parsed[k]for k in("functions","blocks","instructions")}
    counts["external_calls"]=sum(target.decode()not in unit["definitions"]for entry,raw,unit in units for target in M.CALL.findall(raw))
    need(counts==patch["counts"],"unchanged source counts")
    observations=parse(logical("COMPLETE_OBSERVATIONS.json"))
    need(observations["status"]=="VERIFIED_SIGNED_SCALAR1464_WITH_ALL680_AND_HALF444_REGRESSIONS"and {k:observations["native"][k]for k in("bytes","sha256")}==patch["native"],"observed native identity")
    for kind in("canonical","matching"):
        need(observations["integer1464"][kind]["matched"]==1464 and observations["integer1464"][kind]["previous_matches_retained"]==1020 and observations["integer1464"][kind]["previous_differences_repaired"]==444,"integer observed scope")
        need(observations["half444"][kind]["matched"]==444,"half observed scope")
        need(observations["all680"][kind]["matched"]==480 and observations["all680"][kind]["unsupported"]==200 and observations["all680"][kind]["original_exit_code"]==1,"original680 observed scope")
    out.mkdir(parents=True,exist_ok=False);assembled={"source82":{},"client14":{},"canonical_client14":{}}
    for name,b in source.items():assembled["source82"][name]=write(out,"source82/"+name,b)
    for kind,folder,key in(("matching","client14","client14"),("canonical","canonical-client14","canonical_client14")):
        for name,b in new[kind].items():assembled[key][name]=write(out,folder+"/"+name,b)
    restored={}
    for name in sorted(art["files"]):restored[name]=write(out,"records/"+name,logical(name))
    write(out,"ASSEMBLED_FILES.json",enc(assembled))
    need(tree(base/"source82",patch["source82"])==source,"source input unchanged")
    for kind,folder in(("matching","client14"),("canonical","canonical-client14")):
        need(tree(base/folder,patch["before_client14"][kind])==old[kind],"client input unchanged")
        need(tree(out/folder,patch["after_client14"][kind])==new[kind],"client output")
    need(tree(out/"source82",patch["source82"])==source,"source output")
    for name,b in files.items():need(read(member(ROOT,name))==b,"package unchanged")
    need(read(ROOT/"LOCK.json")==lock_raw and read(ROOT/"PACKAGE_MANIFEST.json")==mf_raw,"package controls unchanged")
    report={"schema":"heptatorch.current96.signed-scalar.assembly.v1","status":"PASS_CURRENT96_SIGNED_SCALAR_ASSEMBLY","counts":counts,"source_files":82,"matching_client_files":14,"canonical_client_files":14,"source82_unchanged":True,"all110_expected_bytes_equal":True,"two_client_inverses_verified":True,"original_typed64_checked":True,"original14_limits":M.LIMITS,"changed_client_files":sorted(changed),"unchanged_client_files":26,"recorded_native":patch["native"],"recorded_scope":patch["scope"],"logical_records_restored":len(restored),"compiler_executed":False,"linker_executed":False,"native_executed":False,"torch_executed":False,"new_SOURCE_admission":None,"full_PyTorch_qualification":False}
    write(out,"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"source_files":82,"client_files":28,"changed_client_files":2,"native_executed":False,"full_PyTorch_qualification":False},sort_keys=True),flush=True)
    return 0
if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(1)
