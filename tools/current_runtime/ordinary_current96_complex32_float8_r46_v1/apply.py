#!/usr/bin/env python3
"""Assemble the fixed complex32/float8 increment and replay recorded finite checks."""
import argparse,ast,hashlib,json,os,stat,sys,types
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
def unique(pairs):
    out={}
    for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
    return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def member(root,name):
    need(type(name)is str and name and "\\"not in name,"member string")
    p=PurePosixPath(name);need(not p.is_absolute()and ".."not in p.parts and str(p)==name,"relative member")
    result=root
    for part in p.parts:
        result=result/part;need(not result.is_symlink(),"symlink member")
    return result
def read(path,expected=None):
    path=Path(path);need(not any(p.is_symlink()for p in(path,*path.parents)),"symlink input")
    with path.open("rb")as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input")
        b=f.read();z=os.fstat(f.fileno())
    fs=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(z,k)==getattr(path.lstat(),k)for k in fs),"stable complete input")
    if expected is not None:need(pin(b)==ident(expected),"input identity: "+str(path))
    return b
def members(root):
    result=set()
    for parent,dirs,files in os.walk(root,followlinks=False):
        for n in dirs+files:need(not(Path(parent)/n).is_symlink(),"symlink tree")
        result.update((Path(parent)/n).relative_to(root).as_posix()for n in files)
    return result
def tree(root,pins):
    need(members(root)==set(pins),"complete tree membership")
    return {r:read(member(root,r),p)for r,p in pins.items()}
def write(root,name,b):
    p=member(root,name);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"complete output readback");return pin(b)
def module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def audit(event,args):
    if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise ValueError("offline replay cannot execute native, compiler, Torch subprocess or network")
def inverse_bytes(row):
    import base64
    b=base64.b64decode(row["whole_before_base64"],validate=True);a=base64.b64decode(row["whole_after_base64"],validate=True)
    x=base64.b64decode(row["removed_base64"],validate=True);y=base64.b64decode(row["inserted_base64"],validate=True);i=row["offset"]
    need(pin(b)==row["before"]and pin(a)==row["after"]and b[i:i+len(x)]==x and a[i:i+len(y)]==y,"complete inverse endpoints")
    need(b[:i]+y+b[i+len(x):]==a and a[:i]+x+a[i+len(y):]==b,"complete forward and reverse")
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-assembly",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(not sys.flags.optimize,"original assertions must be enabled");sys.addaudithook(audit)
    lockraw=read(ROOT/"LOCK.json");lock=parse(lockraw)
    mfraw=read(ROOT/"PACKAGE_MANIFEST.json",lock["manifest"]);mf=parse(mfraw)
    need(members(ROOT)==set(mf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package membership")
    files={r:read(member(ROOT,r),p)for r,p in mf["files"].items()}
    need(files["apply.py"]==read(Path(__file__).resolve())and pin(files["apply.py"])==lock["entry"],"exact executing entry")
    need(pin(files["PATCH.json"])==lock["patch"]and pin(files["ARCHIVE.json"])==lock["archive"],"exact controls")
    patch=parse(files["PATCH.json"]);envelope=parse(files["ARCHIVE.json"])
    mods={n:module(files[n+".py"],"fixed_"+n,ROOT/(n+".py"))for n in("archive","delta","replay","checks")}
    A,D,R,K=(mods[n]for n in("archive","delta","replay","checks"))
    archive=A.Archive(envelope,lambda r:files[r]);original=archive.read;path_pin=archive.pin_path
    prepared=parse(original(patch["prepared_report"]));Q=parse(original(patch["preparation_request"]))
    need(prepared["status"]=="PASS_PORTABLE_RECORD_PREPARATION_ONLY"and prepared["actual_SOURCE"]is None,"explicit finite preparation")
    need(D.LIMITS==patch["limits"]and len(D.LIMITS)==14,"all original limits")
    base=args.base_assembly.resolve(strict=True);out=args.output.absolute()
    need(not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"new output")
    bf=parse(read(base/"ASSEMBLED_FILES.json",patch["base_assembled_files"]))
    sd=parse(original(prepared["source_delta"]));cd=parse(original(prepared["client_delta"]))
    need(D.identities(bf["source82"])==sd["before"],"exact published parent source82")
    before=tree(base/"source82",sd["before"])
    clients0={kind:tree(base/folder,cd["clients"][kind]["before"])for kind,folder in(("canonical","canonical-client14"),("matching","client14"))}
    need(D.identities(bf["canonical_client14"])==cd["clients"]["canonical"]["before"]and D.identities(bf["client14"])==cd["clients"]["matching"]["before"],"exact both published parent14")
    M=D.builder(before[D.BUILDER],base/"source82"/D.BUILDER)
    source=D.apply_source(before,sd);clients=D.apply_clients(clients0,cd)
    need(D.apply_source(source,sd,reverse=True)==before and D.apply_clients(clients,cd,reverse=True)==clients0,"whole82 and both14 inverse")
    source_effects=D.verify_source_delta(M,before,source,sd)
    need(len(sd["functions"])==7 and len(sd["owners"])==5 and all(not x["added_imports"]and not x["removed_imports"]for x in sd["owners"].values()),"seven bodies in five fixed owners, zero imports")
    need(source_effects["counts"]==patch["counts"]and source_effects["unchanged_functions"]==4408,"complete4415 endpoint")
    final=parse(original(patch["final_source_index"]))
    need(D.pins(source)==D.identities(final["source82"])and final["limits"]==D.LIMITS,"final exact82")
    for kind,key in(("canonical","canonical_client14"),("matching","client14")):
        need(D.pins(clients[kind])==D.identities(final[key]),"final exact14: "+kind)
    old_index=parse(original(Q["static_handoff"]))["source_index"]
    overlay=R.verify_item_overlay(original,old_index,Q["final_index"],Q["index_inverse"],Q["item_handoff"])
    need(overlay["clients"]==clients,"two exact127-byte item patches")
    auth=parse(original(prepared["authorities"]));replayed={}
    for kind,key,authkey in(("root_static","root_static","root_static"),("scalar6714","scalar6714","scalar_collector"),("final_six","final_six","six_collector"),("fp8_reference","fp8",None)):
        row=prepared[key];kw={}
        if kind=="final_six":kw["historical_watch"]=parse(original(row["historical_watch"]))
        if kind=="fp8_reference":kw["historical_python"]=row["historical_python"]
        if kind in("root_static","final_six"):kw["expected_stdout"]=auth[authkey]["whole_six_utf8"]["stdout.log"].encode()
        rr=R.replay(kind,original(row["controller"]),original(row["request"]),original,path_pin,**kw)
        need(rr["summary"]==row["summary"]and rr["derivation"]==parse(original(row["derivation"])),"unchanged original replay: "+kind)
        replayed[key]=rr["summary"]
    need(sum(v["matched"]for v in replayed["final_six"]["observations"].values())==5176,"all six original populations")
    need({k:v["matched"]for k,v in replayed["scalar6714"]["runs"].items()if v["stage"]=="after"}=={"canonical-after":6714,"matching-after":6714},"both6714 exact")
    F=parse(original(Q["fp8_handoff"]));FP=parse(original(F["proposal"]))
    B0=module(original(FP["files"]["inputs/build.py"]),"pure_fp8_builder","<original-builder>")
    P0=module(original(FP["files"]["inputs/HIA_CFG.py"]),"pure_fp8_parser","<original-parser>")
    V0=module(original(FP["files"]["code/PURE_HIA_CHECK.py"]),"pure_fp8_checker","<original-checker>")
    FS=parse(original(FP["files"]["REPORT.json"]));_,fc=V0.check(original(F["whole_unit"]),P0,B0)
    need(fc==FS["checks"],"original pure typed checks")
    for n in FS["negative_controls"]:
        try:V0.check(original(n["source"]),P0,B0)
        except ValueError as e:need(type(e).__name__==n["error"]["type"]and str(e)==n["error"]["message"],"original negative complete error")
        else:raise ValueError("original typed negative accepted")
    cold=K.verify_cold(original,path_pin,source,D,Q["cold_report"],Q["cold_job"])
    need(cold==parse(original(prepared["cold_readback"]))and cold["native"]==patch["native"],"complete original65 ELF/stack/link")
    reference=K.verify_reference_only(original,Q["reference_handoff"])
    need(reference==prepared["numerical_reference_only"]and reference["reference_only"]and not reference["native_comparison_for_all32190"],"32190 explicitly reference only")
    def check_authority(row):
        directory=str(Path(row["six"]["request.json"]["path"]).parent)
        need(K.authority(original,path_pin,directory,row["exit_code"])==row,"complete original six authority")
    for k,row in auth.items():
        if k=="root_failures":
            for x in row.values():check_authority(x)
        else:check_authority(row)
    for row in parse(original(prepared["root_repair_inverses"])).values():
        for inv in row.values():inverse_bytes(inv)
    preparation_authorities=parse(original(patch["preparation_authorities"]))
    for row in preparation_authorities["jobs"].values():check_authority(row)
    for inv in preparation_authorities["whole_repairs"].values():inverse_bytes(inv)
    recorded3918=None
    if patch["recorded3918"]is not None:
        adapter=module(files["recorded3918.py"],"original3918_records",ROOT/"recorded3918.py")
        recorded3918=adapter.verify(original,path_pin,patch["recorded3918"],source,clients,patch["native"])
        need(recorded3918["cases"]==recorded3918["passed"]==3918,"complete original3918")
    out.mkdir(parents=True,exist_ok=False)
    assembled=dict(source82={},client14={},canonical_client14={})
    for r,b in source.items():assembled["source82"][r]=write(out,"source82/"+r,b)
    for kind,folder,key in(("matching","client14","client14"),("canonical","canonical-client14","canonical_client14")):
        for r,b in clients[kind].items():assembled[key][r]=write(out,folder+"/"+r,b)
    def record_order(key):
        segments=archive.table["records"][key]["segments"]
        if not segments:return ("",-1,key)
        first=archive.table["chunks"][segments[0]];return(first["bundle"],first["offset"],key)
    for key in sorted(archive.table["records"],key=record_order):write(out,"records/"+key,archive.record(key))
    write(out,"ORIGINAL_RECORD_PATH_INDEX.json",enc(archive.table["source_paths"]))
    write(out,"ASSEMBLED_FILES.json",enc(assembled))
    need(tree(base/"source82",sd["before"])==before and tree(out/"source82",sd["after"])==source,"whole source input/output readback")
    for kind,folder in(("canonical","canonical-client14"),("matching","client14")):
        need(tree(base/folder,cd["clients"][kind]["before"])==clients0[kind]and tree(out/folder,cd["clients"][kind]["after"])==clients[kind],"whole client input/output readback")
    for r,b in files.items():need(read(member(ROOT,r))==b,"package file unchanged")
    need(read(ROOT/"LOCK.json")==lockraw and read(ROOT/"PACKAGE_MANIFEST.json")==mfraw,"package controls unchanged")
    need(members(ROOT)==set(mf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete final package membership")
    report=dict(schema="heptatorch.current96.complex32-float8.assembly.v1",status="PASS_COMPLEX32_FLOAT8_FINITE_OFFLINE_ASSEMBLY",
        source_files=82,matching_client_files=14,canonical_client_files=14,all110_expected_bytes_equal=True,
        source_effects=source_effects,item_effects=overlay["effects"],counts=patch["counts"],original14limits=patch["limits"],
        exact_whole_forward_inverse=True,recorded_native=patch["native"],recorded_original65=cold,
        recorded_scalar6714=replayed["scalar6714"],recorded_final_six=replayed["final_six"],recorded3918=recorded3918,
        pure_fp8_original_checks=fc,numerical_reference_only=reference,
        source_paths_restored=len(archive.table["source_paths"]),content_records_restored=len(archive.table["records"]),
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
        actual_SOURCE_admission=None,full_PyTorch_qualification=False,public_Tensor_to_in_this_increment=False)
    rp=write(out,"REPORT.json",enc(report))
    print(json.dumps(dict(status=report["status"],source82=82,client28=28,recorded_six_matches=5176,
        recorded_scalar6714_each=6714,recorded3918=None if recorded3918 is None else recorded3918["passed"],
        native_executed=False,actual_SOURCE_admission=None,report=rp),sort_keys=True),flush=True)
    return 0
if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc();raise SystemExit(1)
