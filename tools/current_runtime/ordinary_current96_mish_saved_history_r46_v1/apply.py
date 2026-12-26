#!/usr/bin/env python3
"""Apply the isolated Mish Saved-history query delta to a published P1 assembly."""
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
def load_module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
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
            b=files[part["path"]];need(pin(b)==identity(part),"compressed part identity");parts.append(b)
        packed=b"".join(parts);need(pin(packed)==row["base64_identity"],"base64 identity")
        data=base64.b64decode(packed,validate=True);need(pin(data)==row["zlib_identity"],"zlib identity")
        de=zlib.decompressobj();raw=de.decompress(data,row["bytes"]+1)
        need(len(raw)==row["bytes"]and de.eof and not de.unused_data and not de.unconsumed_tail,"logical extent")
        need(pin(raw)==identity(row),"logical identity");return raw
    def original(p):
        entry=art["source_paths"][p["path"]];need(identity(entry)==identity(p),"original path/identity binding")
        value=logical(entry["logical"]);need(pin(value)==identity(p),"complete original bytes");return value
    def mod(name):return load_module(files[name],name.replace(".","_"),ROOT/name)
    D=mod("delta.py");T=mod("source_transform.py");V=mod("source_verify.py");E=mod("records.py")
    need(D.LIMITS==patch["limits"],"original fourteen limits")
    base=args.base_assembly.resolve(strict=True);out=args.output.resolve()
    need(not out.exists()and not out.is_symlink(),"output must be new")
    delta=parse(original(patch["source_delta"]));spec=parse(files["PATCH_SPEC.json"])
    need(identity(patch["source_delta"])==lock["source_delta"],"full source delta identity")
    source=tree(base/"source82",delta["before"])
    clients={kind:tree(base/folder,patch["client14"][kind])for kind,folder in(("canonical","canonical-client14"),("matching","client14"))}
    bf=parse(read(base/"ASSEMBLED_FILES.json"))
    need(identities(bf["source82"])==delta["before"]and identities(bf["client14"])==patch["client14"]["matching"]and identities(bf["canonical_client14"])==patch["client14"]["canonical"],"published P1 full110 identities")
    M=D.builder(source[D.BUILDER],base/"source82"/D.BUILDER)
    after=D.apply_source(source,delta);need(D.apply_source(after,delta,reverse=True)==source,"complete source82 inverse")
    checks=D.verify_source_delta(M,source,after,delta)
    need(set(delta["functions"])=={"dropout_saved_failure_source32_r46_v1"}and set(delta["owners"])=={"layernorm_interface_r46_v1"},"one exact function/owner")
    owner=D.UNIT_PREFIX+"layernorm_interface_r46_v1.hepta"
    need(set(delta["changed_files"])=={D.RUNTIME,D.MANIFEST,owner},"only three source files")
    need(T.transform(source[owner],spec)==after[owner]and T.inverse(after[owner],spec)==source[owner],"original Mish transform/inverse")
    bounded=V.verify(source[owner],after[owner],spec,M)
    need(checks["counts"]==patch["counts"]and checks["limits"]==patch["limits"],"complete final counts/limits")
    for kind,items in clients.items():
        need(len(items)==14 and{n:pin(b)for n,b in items.items()}==patch["client14"][kind],"all P1 client bytes")
        for rel,b in items.items():ast.parse(b,filename=kind+"/"+rel)
    recorded3918=E.verify3918(original,patch["recorded3918"],patch["native"])
    six=E.verify_six(original,parse(original(patch["recorded_dtype_contract"])))
    need(set(six)==set(patch["recorded_dtype_summary"]),"six actual native groups")
    for label,actual in six.items():need(actual==patch["recorded_dtype_summary"][label],"full recorded dtype summary")
    cold=parse(original(patch["cold_report"]));need(identity(cold["native"])==patch["native"],"same original cold native")
    need(cold["compiler_processes"]==64 and cold["linker_processes"]==1 and len(cold["actual_children"])==65 and cold["objects_reused"]is False and cold["child_timeout_seconds"]==120,"original65 process records")
    need(cold["original14limits"]==patch["limits"],"original cold limits")
    original(cold["original_build_report"])
    need(pin(original(patch["native_record"]))==patch["native"],"recorded exact native bytes")
    native=original(patch["native_record"]);need(native[:4]==b"\x7fELF"and int.from_bytes(native[16:18],"little")==2,"recorded ET_EXEC")
    out.mkdir(parents=True,exist_ok=False);assembled={"source82":{},"client14":{},"canonical_client14":{}}
    for name,b in after.items():assembled["source82"][name]=write(out,"source82/"+name,b)
    for kind,folder,key in(("matching","client14","client14"),("canonical","canonical-client14","canonical_client14")):
        for name,b in clients[kind].items():assembled[key][name]=write(out,folder+"/"+name,b)
    restored={}
    for name in sorted(art["files"]):restored[name]=write(out,"records/"+name,logical(name))
    write(out,"ASSEMBLED_FILES.json",enc(assembled))
    need(tree(base/"source82",delta["before"])==source and tree(out/"source82",delta["after"])==after,"complete source input/output")
    for kind,folder in(("matching","client14"),("canonical","canonical-client14")):
        need(tree(base/folder,patch["client14"][kind])==clients[kind]and tree(out/folder,patch["client14"][kind])==clients[kind],"both P1 client14 unchanged")
    for name,b in files.items():need(read(member(ROOT,name))==b,"package unchanged")
    need(read(ROOT/"LOCK.json")==lock_raw and read(ROOT/"PACKAGE_MANIFEST.json")==mf_raw,"controls unchanged")
    report=dict(schema="heptatorch.current96.mish-saved-history.assembly.v1",status="PASS_CURRENT96_MISH_P1_ASSEMBLY",
        source_files=82,matching_client_files=14,canonical_client_files=14,all110_expected_bytes_equal=True,
        changed_source_files=delta["changed_files"],changed_functions=checks["changed_functions"],changed_owners=checks["changed_owners"],
        complete_source82_forward_inverse=True,both_P1_client14_unchanged=True,unchanged_client_files=28,
        counts=checks["counts"],original14_limits=checks["limits"],original_typed64_checked=True,bounded_static_verifier=bounded,
        recorded_native=patch["native"],recorded3918=dict(cases=recorded3918["cases"],passed=recorded3918["passed"],groups=19,actual_jobs=31),
        recorded_dtype_scope={k:{f:v[f]for f in("cases","matched","unsupported","expected_exit_code","frames","owner_reads")}for k,v in six.items()},
        logical_records_restored=len(restored),compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
        recorded_earlier_native_tests=True,actual_SOURCE_admission=None,full_PyTorch_qualification=False)
    write(out,"REPORT.json",enc(report))
    print(json.dumps(dict(status=report["status"],source_files=82,client_files=28,changed_functions=1,recorded3918_passed=3918,
                         all680_unsupported_each=200,native_executed=False,full_PyTorch_qualification=False),sort_keys=True),flush=True)
    return 0
def identity(p):return{k:p[k]for k in("bytes","sha256")}
if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc();raise SystemExit(1)
