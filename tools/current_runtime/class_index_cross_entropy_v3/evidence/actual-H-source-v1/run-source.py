#!/usr/bin/env python3
"""Complete new public source gate on the original physical H parent."""
import hashlib,json,os,pathlib,stat,subprocess,sys,time
P=payload
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=pathlib.Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"single-link regular physical input")
    b=p.read_bytes();c=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),"complete input stable during read")
    return b
def write(p,b):
    with pathlib.Path(p).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"complete create-only output readback")
root=pathlib.Path(P["root"]);root.mkdir(parents=True,exist_ok=False)
repo=root/"repository";repo.mkdir()
write(root/"run-source.py",P["driver"].encode())
for row in P["files"]:
    rel=pathlib.PurePosixPath(row["name"])
    need(not rel.is_absolute() and len(rel.parts) in (1,2) and all(p not in ("",".","..") for p in rel.parts)
         and (len(rel.parts)==1 or rel.parts[0]=="predecessor"),"exact current and complete predecessor source namespace")
    (repo/rel).parent.mkdir(parents=True,exist_ok=True)
    b=row["content"].encode();need(pin(b)==row["pin"],"frozen complete source input")
    write(repo/row["name"],b)
parent=pathlib.Path(P["parent"]);before=read(parent)
need(pin(before)==P["parent_pin"],"full original qualified3410 physical source")
argv=[sys.executable,"-I","-S","-B","-u",str(repo/"compose.py"),"--parent",str(parent),"--output",str(root/"source")]
start=time.monotonic();timed_out=False
try:
    r=subprocess.run(argv,cwd=str(root),env=dict(PYTHONHASHSEED="0",PYTHONDONTWRITEBYTECODE="1",LC_ALL="C"),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=150,check=False)
    rc,stdout,stderr=r.returncode,r.stdout,r.stderr
except subprocess.TimeoutExpired as e:
    rc,stdout,stderr,timed_out=124,e.stdout or b"",e.stderr or b"",True
elapsed=time.monotonic()-start
write(root/"source.stdout",stdout);write(root/"source.stderr",stderr)
report=dict(schema="heptatorch.class-index-ce.actual-public-source-process.v1",status="FAIL",argv=argv,returncode=rc,timed_out=timed_out,elapsed_seconds=elapsed,stdout=pin(stdout),stderr=pin(stderr),parent=dict(path=str(parent),**P["parent_pin"]),source_inputs={r["name"]:r["pin"] for r in P["files"]},native_compilation_executed=False,fixed_torch_reference_executed=False,numerically_qualified=False)
failure=None
try:
    need(rc==0 and not timed_out,"complete original source process succeeded")
    proofraw=read(root/"source"/"source-admission.json");proof=json.loads(proofraw)
    need(proof["status"]=="PASS_COMPLETE_CLASS_INDEX_CE_SOURCE_ONLY" and proof["candidate"]==P["candidate"],"actual complete public source proof")
    need(proof["proof"]["candidate_functions"]==3432 and proof["proof"]["whole_parent_inverse"] is True and len(proof["negative_controls"])==14,"full function census/inverse/negative population")
    need(all(x["status"]=="REJECTED" for x in proof["negative_controls"]),"all real corruptions rejected")
    need(proof["proof"]["complete_dense_source_envelope"] is True and proof["proof"]["semantic_repair"]["complete_previous_source_proof"]["serialization_repair"]["all_function_bodies_identical"] is True,"original complete dense grammar and unchanged original predecessor bodies")
    need(len(proof["previous_original_negative_controls"])==9 and all(x["status"]=="REJECTED" for x in proof["previous_original_negative_controls"]),"all nine complete unchanged predecessor controls")
    need(all(r["whole_file_inverse"] for r in proof["proof"]["semantic_repair"]["whole_generator_inverses"].values()),"every original generator whole inverse")
    need(pin(read(root/"source"/"aggregate.hepta"))==P["candidate"],"whole physical new candidate")
    need(read(parent)==before,"full physical original parent unchanged")
    for row in P["files"]:need(read(repo/row["name"])==row["content"].encode(),"all source input bytes unchanged")
    report.update(status="PASS_COMPLETE_CLASS_INDEX_CE_SOURCE_ONLY",source_admission=pin(proofraw),candidate=P["candidate"],all_inputs_unchanged=True)
except Exception as e:failure=type(e).__name__+": "+str(e);report["failure"]=failure
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();write(root/"report.json",raw)
print(json.dumps(dict(status=report["status"],report=pin(raw),candidate=report.get("candidate"),elapsed_seconds=elapsed,native_compilation_executed=False)),flush=True)
need(failure is None,failure or "source gate")
