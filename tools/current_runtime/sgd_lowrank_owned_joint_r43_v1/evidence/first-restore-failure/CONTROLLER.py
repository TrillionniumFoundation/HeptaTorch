import base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,zlib
from pathlib import Path
q=json.load(sys.stdin);W=Path(q["work"]);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);E=Path(q["scope"])/"evidence";E.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);st=p.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(st,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 value=dict(**pin(b),physical=ph);assert str(p)not in watched or watched[str(p)]==value;watched[str(p)]=value;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with os.fdopen(os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b),git_blob=blob(b))
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));inventory=json.loads(read(q["inventory"]["path"],q["inventory"]));assert not inventory["missing"];selected={r["path"]:W/r["path"]for r in inventory["included"]};excluded={r["path"]:r["reason"]for r in inventory["omitted"]}
for directory in("public-run-v1","public-execution-v1"):
 root=W/directory
 result=subprocess.run(["rg","--files","-uu",str(root)],capture_output=True,text=True,check=True)
 for path in sorted(result.stdout.splitlines()):
  p=Path(path);rel=p.relative_to(W).as_posix();sub=p.relative_to(root).parts;reason=None
  if directory=="public-run-v1"and len(sub)>1 and sub[0]=="build"and sub[1]in("candidate","toolchain"):reason="public source60/toolchain fully restored and independently pinned by the public build entry"
  if directory=="public-run-v1"and len(sub)>3 and sub[:3]==("build","cold-qualification-v1","cold1")and(p.name in("heptatorch","runtime.hepta","manifest.json","link.request.bin")or p.suffix in(".o",".hepta")):reason="public generated cold product; complete43 receipts/42object pins and reproducible producer retained"
  if reason:excluded[rel]=reason
  else:selected[rel]=p
for name in("CONTROLLER.py","REQUEST.json","REPORT.json"):selected["publication-producer/"+name]=W/"publication-v1"/name
payload={};members={}
for rel,p in sorted(selected.items()):
 b=read(p);payload["records/"+rel]=b;members["records/"+rel]=dict(**pin(b),git_blob=blob(b),original_path=str(p),original_mode=stat.S_IMODE(p.stat().st_mode))
omitted=[]
for rel,reason in sorted(excluded.items()):
 p=W/rel;b=read(p);omitted.append(dict(path=rel,**pin(b),git_blob=blob(b),original_mode=stat.S_IMODE(p.stat().st_mode),reason=reason))
extra={"metadata/excluded-generated-products.json":enc(dict(status="EXPLICIT_RECONSTRUCTIBLE_PRODUCT_EXCLUSIONS",files=omitted,retired_or_deleted_files=[])),"metadata/public-authority.json":enc(q["public_authority"]),"metadata/original-inventory.json":read(q["inventory"]["path"],q["inventory"])}
for name,b in extra.items():payload[name]=b;members[name]=dict(**pin(b),git_blob=blob(b),original_path=None,original_mode=0o600)
stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as tar:
 for name,b in sorted(payload.items()):
  t=tarfile.TarInfo(name);t.size=len(b);t.mode=0o600;t.uid=t.gid=t.mtime=0;t.uname=t.gname="";tar.addfile(t,io.BytesIO(b))
tarraw=stream.getvalue();packed=lzma.compress(tarraw,format=lzma.FORMAT_XZ,preset=6);encoded=base64.b64encode(packed);parts=[]
for number,start in enumerate(range(0,len(encoded),60000)):
 name="parts/%04d.b64"%number;b=encoded[start:start+60000]+b"\n";put(E/name,b);parts.append(dict(path=name,**pin(b),git_blob=blob(b)))
mr=enc(members);mz=base64.b64encode(zlib.compress(mr,9))+b"\n";put(E/"MEMBERS.json.zlib.b64",mz)
put(E/"restore.py",q["restore"].encode());history=dict(schema="heptatorch.sgd-lowrank-owned.retained-evidence.r43.v1",files=len(members),bytes=sum(x["bytes"]for x in members.values()),compressed=pin(packed),tar=pin(tarraw),members=pin(mr),members_encoded=dict(path="MEMBERS.json.zlib.b64",**pin(mz)),parts=parts,excluded_generated_files=len(omitted),all_semantic_and_lifetime_failure_evidence_preserved=True,all_recorded_raw_and_wire_bytes_preserved=True,only_generated_products_excluded=True,public_qualification=q["qualification"])
ip=put(E/"HISTORY_INPUTS.json",enc(history))
# Read every accepted original file again; no source or failed result is rewritten.
for p,v in list(watched.items()):assert pin(read(p))=={k:v[k]for k in("bytes","sha256")}
put(O/"SOURCE_INPUTS.json",enc(watched))
Q=Path(q["scope"])/"qualification";Q.mkdir()
qual=json.loads(read(q["qualification"]["path"],q["qualification"]));assert qual["status"]=="PASS_PUBLIC_SOURCE60_COLD43_SGD_LOW_RANK_SCOPE"
qfiles=dict(q["qualification_files"])
for name,key in (("SOURCE_COLD43.json","source_cold43"),("ALL60_INVERSE.json","source_restore_and_all60_reverse_forward"),("ARTIFACTS.json","native_artifacts"),("SGD82.json","original82"),("PROTOCOL25.json","protocol25"),("LOWRANK48.json","lowrank48"),("FRESH_REPLAY48.json","fresh_replay48")):qfiles[name]=qual[key]
qfiles["ORIGINAL52.json"]=qual["original52"]["report"]
for name in("matrix156","gradfn64"):qfiles[name.upper()+".json"]=qual["root220"][name]["report"]
artifacts=json.loads(read(qual["native_artifacts"]["path"],qual["native_artifacts"]));qfiles["FULL_COLD43.json"]=artifacts["cold_report"]
for rel,pinrow in qfiles.items():put(Q/rel,read(pinrow["path"],pinrow))
put(Q/"AUTHORITY.json",enc(q["public_authority"]))
argv=[q["python"],"-I","-S","-B",str(E/"restore.py"),"--output",str(O/"actual-restoration"),"--inputs-sha256",ip["sha256"]];put(O/"restore-invocation.json",enc(dict(argv=argv,timeout=1800)));started=time.monotonic()
with(O/"restore-stdout").open("xb")as so,(O/"restore-stderr").open("xb")as se:
 proc=subprocess.run(argv,stdout=so,stderr=se,timeout=1800);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
process=dict(exit_code=proc.returncode,seconds=time.monotonic()-started,stdout=pin((O/"restore-stdout").read_bytes()),stderr=pin((O/"restore-stderr").read_bytes()));put(O/"process.json",enc(process));assert proc.returncode==0
restored=json.loads(read(O/"actual-restoration/RESTORE_REPORT.json"));assert restored["status"]=="PASS_COMPLETE_RETAINED_EVIDENCE_RESTORE"and restored["files"]==len(members)and restored["bytes"]==history["bytes"]
put(Q/"EVIDENCE_RESTORE.json",enc(restored));put(Q/"EVIDENCE_RESTORE_PROCESS.json",enc(process))
report=dict(status="PASS_COMPLETE_EVIDENCE_ARCHIVE_AND_ACTUAL_RESTORE",files=len(members),bytes=history["bytes"],compressed=pin(packed),parts=len(parts),history_inputs=ip,excluded_generated_files=len(omitted),scope=q["scope"],all_original_bytes_and_nine_fields_unchanged=True,actual_restored=restored)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,history_inputs=ip,files=len(members),bytes=history["bytes"],compressed=pin(packed),parts=len(parts))),flush=True)
