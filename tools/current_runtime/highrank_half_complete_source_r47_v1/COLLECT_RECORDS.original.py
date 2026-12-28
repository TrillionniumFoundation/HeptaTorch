"""Preserve exact HIGH196 source/model history; no SOURCE/compiler/native execution."""
import base64,hashlib,json,lzma,os,stat,sys,zlib
from pathlib import Path
K=Path("/home/qq/HeptaTorch-work/r47-highrank-half-adjoint-precision-v1")
O=K/"high196-complete-publication-v1"
def need(x,m):
 if not x:raise ValueError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(x):return{k:x[k]for k in("bytes","sha256")}
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(t.is_symlink()for t in(p,*p.parents)),"ordinary absolute input "+str(p))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link file");b=f.read();c=os.fstat(f.fileno())
 d=p.stat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 if e is not None:need(pin(b)==ident(e),"exact input "+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback");return dict(path=str(p),**pin(b))
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python flags")
need(not O.exists(),"fresh output");O.mkdir()
objects={};files={};external=[];history=[]
def capture(p,e=None):
 p=Path(p);b=read(p,e);h=pin(b);key=h["sha256"]
 if key not in objects:
  try:s=b.decode("utf-8");encoding="utf-8"
  except UnicodeDecodeError:s=base64.b64encode(b).decode("ascii");encoding="base64"
  objects[key]=dict(**h,encoding=encoding,content=s)
 else:
  old=objects[key];raw=old["content"].encode()if old["encoding"]=="utf-8"else base64.b64decode(old["content"],validate=True)
  need(raw==b,"whole duplicate equality")
 row=dict(path=str(p),**h,object_sha256=key)
 need(str(p)not in files or files[str(p)]==row,"stable original mapping");files[str(p)]=row
 if p.name in("REPORT.json","FINAL_REPORT.json"):
  try:j=json.loads(b);history.append(dict(path=str(p),**h,status=j.get("status"),failure=j.get("failure"),error=j.get("error")))
  except(ValueError,UnicodeDecodeError):pass
 return b
P=K/"high196-complete-proposal-v1";A=K/"actual-high196-complete-source-v1";D=K/"high196-complete-controls-v1"
H=json.loads(capture(P/"HANDOFF.json",dict(bytes=2968,sha256="cd2e098ca6c4d794268a9e63cf0442fb09d9ba885c5ad07db30d767e2eeac0c8")))
R=json.loads(capture(P/"REPORT.json",H["report"]));I=json.loads(capture(P/"STATIC_SOURCE_INDEX.json",H["source_index"]))
need(H["status"]==R["status"]==I["status"]=="PASS_HIGH196_COMPLETE_SOURCE_ONLY","SOURCE terminal")
need(R["counts"]==dict(functions=4456,blocks=44734,instructions=211978,external_calls=25347,unit_count=64),"exact counts")
need(R["bounded_layout_model_controls"]==1755 and R["bounded_outer_model_controls"]==6613,"original models")
need(R["original196_case_count"]==196 and R["original196_backward_count"]==588,"original population")
need(R["complete82_forward_inverse"]and R["complete28_forward_inverse"]and R["other24_clients_unchanged"]and R["all28_clients_unchanged"]is False,"full source/client inverse")
need(R["all64_original14_passed"]and R["all_functions_and64_native_ssa_passed"]and R["all_declarations_unique"],"original gates")
AH=json.loads(capture(A/"HANDOFF.json",dict(bytes=1185,sha256="2fa8047bdefdb13e4cad743029859747c654b48c17923e13beec714eae7cea43")))
AR=json.loads(capture(AH["report"]["path"],AH["report"]));receipt=json.loads(capture(AH["actual_receipt"]["path"],AH["actual_receipt"]))
AI=json.loads(capture(AH["artifacts"]["path"],AH["artifacts"]))
need(AH["status"]==AR["status"]=="PASS_ACTUAL_HIGH196_COMPLETE_SOURCE_ONLY","actual terminal")
need(receipt["exit_code"]==0 and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None,"complete actual exit")
need(receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648,"original budget")
for row in AI["files"].values():capture(row["path"],row)
for key in("launch","observed_cgroup","request","unit_before","unit_after","stdout","stderr"):
 row=receipt[key];capture(row["path"],row)
manifest=json.loads(capture(D/"CONTROL_MANIFEST.json"))
for name,row in manifest["files"].items():capture(D/name,row)
for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
 need(len(I[group])==count,"candidate population")
 for name,row in I[group].items():read(P/"candidate"/directory/name,row)
ir=H["full_source_inverse"];ib=read(ir["file"]["path"],ir["file"]);raw=zlib.decompress(ib)
need(pin(raw)==ident(ir["decoded"]),"decoded inverse");inv=json.loads(raw);need(inv["after_index"]==I,"inverse final I")
n=0
for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
 need(len(inv["groups"][group])==count,"inverse population")
 for name,row in inv["groups"][group].items():
  for side in("before","after"):need(pin(row[side+"_utf8"].encode())==ident(row[side]),"inverse member")
  need(ident(row["after"])==ident(I[group][name]),"inverse final mapping");n+=1
need(n==110,"whole110")
external.append(dict(path=ir["file"]["path"],**ident(ir["file"]),codec="zlib",decoded=ir["decoded"],complete_decoded_member_verification=True,member_count=110,reason="Large duplicate110 source archive retained at fixed host path; exact generator and whole specifications embedded."))
for key in("bounded_layout_model","bounded_outer_model"):
 row=H[key];b=capture(row["file"]["path"],row["file"]);need(pin(zlib.decompress(b))==ident(row["decoded"]),"decoded model "+key)
roots=[D,P,A,K/"high196-outer41fa-exact-v1",K/"high196-reference-projection-v1"]
for pat in("high196-inner-controls-v[1-6]","high196-inner-proposal-v[1-6]","actual-high196-inner-source-v[1-6]","high196-outer-model-controls-v[1-8]","high196-outer-model-v[1-8]","actual-high196-outer-model-v[1-8]"):roots.extend(sorted(K.glob(pat)))
for root in roots:
 need(root.is_dir()and not root.is_symlink(),"record root "+str(root))
 for dpath,dirs,names in os.walk(root,followlinks=False):
  dirs[:]=[d for d in dirs if d!="candidate"]
  for d in dirs:need(not(Path(dpath)/d).is_symlink(),"symbolic directory")
  for name in sorted(names):
   p=Path(dpath)/name
   if name=="COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib":
    if str(p)!=ir["file"]["path"]:external.append(dict(path=str(p),**pin(read(p)),reason="Historical duplicate110 source archive external; original controls/report/index embedded."))
    continue
   capture(p)
for pat in("HIGH196_INNER*.json","HIGH196_OUTER_DRAFT_v*.json","HIGH196_CLIENT_DRAFT_v*.json","high196-complete-preparation-v1.json"):
 for p in sorted(K.glob(pat)):capture(p)
capture(Path("/home/qq/HeptaTorch-work/r47-highrank-half-autograd-cast-v1/contracts-v2/POPULATION196.json"),dict(bytes=314228,sha256="136ddcbdd163dd15afe2346aca485b2f52ec600a353b87eb1529f77cbb7c8161"))
capture(K/"ssa-repair-proposal-v1"/"STATIC_SOURCE_INDEX.json",dict(bytes=38745,sha256="41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"))
capture(Path(__file__))
payload=dict(schema="r47.high196.complete-source-frozen-records.v1",source_only=True,native_qualification=None,compiler_executed=False,native_executed=False,files=files,objects=objects,external_files=external,history_statuses=history)
decoded=enc(payload);packed=lzma.compress(decoded,format=lzma.FORMAT_XZ,preset=6);archive=put(O/"COMPLETE_RECORDS.json.xz",packed)
need(lzma.decompress(read(archive["path"],archive))==decoded,"complete archive roundtrip")
check=json.loads(lzma.decompress(packed))
for name,row in check["objects"].items():
 body=row["content"].encode()if row["encoding"]=="utf-8"else base64.b64decode(row["content"],validate=True)
 need(pin(body)==ident(row)and name==row["sha256"],"all decoded objects")
for path,row in check["files"].items():need(ident(row)==ident(check["objects"][row["object_sha256"]]),"all original mappings")
parts=[put(O/"parts"/("%04d.b64"%i),base64.b64encode(packed[at:at+196608])+b"\n")for i,at in enumerate(range(0,len(packed),196608))]
index=dict(schema="r47.high196.complete-source-record-index.v1",archive=archive,decoded=pin(decoded),files=files,object_count=len(objects),parts=parts,external_files=external,source_handoff=dict(path=str(P/"HANDOFF.json"),**pin(read(P/"HANDOFF.json"))),actual_handoff=dict(path=str(A/"HANDOFF.json"),**pin(read(A/"HANDOFF.json"))),all110_source_inverse_validated=True,complete_archive_readback=True,all_objects_verified=len(objects))
ip=put(O/"RECORD_INDEX.json",enc(index))
report=dict(status="PASS_COMPLETE_HIGH196_SOURCE_AND_HISTORY_ARCHIVE",record_index=ip,archive=archive,decoded=pin(decoded),files=len(files),objects=len(objects),parts=len(parts),source_counts=R["counts"],source_delta=R["delta"],source_gate_status=R["status"],actual_source_status=AR["status"],elapsed_seconds=receipt["elapsed_seconds"],stdout=receipt["stdout"],stderr=receipt["stderr"],models=dict(inner=1755,outer=6613,original196=196,backward588=588),source_or_native_reexecuted=False,all110_inverse_verified=True,large_inverse_embedded=False,native_qualification=None)
rp=put(O/"REPORT.json",enc(report));hp=put(O/"HANDOFF.json",enc(dict(status=report["status"],report=rp,record_index=ip,archive=archive,parts=parts,large_inverse_embedded=False,source_handoff=index["source_handoff"],actual_handoff=index["actual_handoff"],source_or_native_reexecuted=False)))
print(json.dumps(dict(status=report["status"],handoff=hp,record_index=ip,archive=archive,files=len(files),objects=len(objects),parts=len(parts)),sort_keys=True),flush=True)
