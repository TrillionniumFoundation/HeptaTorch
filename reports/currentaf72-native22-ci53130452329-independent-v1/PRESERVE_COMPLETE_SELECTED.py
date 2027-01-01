#!/usr/bin/env python3
"""Preserve all selected original native22/Owner files and complete independent evidence."""
import ast,base64,copy,hashlib,json,os,resource,signal,stat,struct,sys,time,types,zipfile,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
ART=ROOT/"ci53130452329-v2/complete"
OWN=ROOT/"owner/native22-ci53130452329-audit-v1"
OUT=OWN/"complete-preservation-v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(d):return(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary selected input")
 b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size,"whole stable selected input");return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"all output bytes");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback");return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
def timeout(s,f):raise TimeoutError("original independent packaging60 seconds")
def main():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.signal(signal.SIGALRM,timeout);signal.alarm(60);start=time.monotonic();cpu=time.process_time()
 need(not OUT.exists(),"fresh preservation output");OUT.mkdir()
 selected={}
 def add(p,name):need(name not in selected,"unique selected carrier member");selected[name]=p
 for group in("native22","native22-preparation","machine"):
  for p in sorted((ART/group).rglob("*")):
   if p.is_file():add(p,"original/"+p.relative_to(ART).as_posix())
 for group in("source","toolchain","native"):
  for p in sorted((ART/group).iterdir()):
   if p.is_file():add(p,"original/"+p.relative_to(ART).as_posix())
 for p in sorted((ART/"native/result").iterdir()):
  if p.is_file():add(p,"original/"+p.relative_to(ART).as_posix())
 for p in sorted((ART/"candidate-preparation/formal").iterdir()):
  if p.is_file():add(p,"original/"+p.relative_to(ART).as_posix())
 for n in("native/result/cold/build.json","candidate-preparation/REPORT.json","candidate-preparation/construct_af72/constructed/package/PROFILE.json"):
  add(ART/n,"original/"+n)
 add(ART.parent/"COMPLETE_ARTIFACT_READBACK.json","original/COMPLETE_ARTIFACT_READBACK.json")
 for name in("AUDIT_COMPLETE_ORIGINAL.py","AUDIT_COMPLETE_ORIGINAL.v2.py","AUDIT_COMPLETE_ORIGINAL.v3.py","EXECUTION_HISTORY.json","COMPLETE_CONTROLLER_INVERSES.json"):
  add(OWN/name,"independent/"+name)
 for group in("frozen","actual-v2","actual-v3"):
  for p in sorted((OWN/group).rglob("*")):
   if p.is_file():add(p,"independent/"+p.relative_to(OWN).as_posix())
 allraw={}
 for n,p in selected.items():allraw[n]=read(p)
 # Supplementary original pure gates over the exact emitted CI65 records.
 m=read(ART/"candidate-preparation/formal/MACHINE64.py");tree=ast.parse(m)
 wanted=("need","successful_ci65","checked_children","checked_build")
 chosen=[next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==n)for n in wanted]
 ns={"Path":Path,"REPORT_SCHEMA":"heptatorch.current110.ci-original65-build.v1","ORIGIN":"new-independent-CI-execution","BUILD_POLICY":{"authority":"external-systemd-driver","memory_max_bytes":4294967296,"timeout_seconds":600,"nice":0,"cpu_quota":None}}
 exec(compile(ast.Module(body=chosen,type_ignores=[]),"<unchanged complete CI65 pure gates>","exec",dont_inherit=True,optimize=0),ns)
 native=json.loads(read(ART/"native/result/REPORT.json"));build=json.loads(read(ART/"native/result/cold/build.json"));oldcold=Path(native["native"]["path"]).parent
 counts={"functions":4524,"blocks":44594,"instructions":210300}
 ns["successful_ci65"](native);ns["checked_children"](native["children"],oldcold);ns["checked_build"](build,native,build["limits"],counts)
 binding=[]
 for i,u in enumerate(build["units"]):
  process=build["processes"][i];name=u["name"];source=read(ART/"native/result/cold"/(name+".hepta"));obj=read(ART/"native/result/cold"/(name+".o"))
  need(process["name"]==name and pin(source)=={"bytes":process["input_bytes"],"sha256":process["input_sha256"]}and pin(obj)=={"bytes":process["stdout_bytes"],"sha256":process["stdout_sha256"]},"all65 actual input-output stream bindings")
  need(read(ART/"native/result/cold"/(name+".stderr"))==b""and process["stderr_bytes"]==0,"complete actual original compiler stderr")
  binding.append({"index":i,"name":name,"source":pin(source),"object":pin(obj),"runtime_observed_launch":native["children"][i]})
 p=build["processes"][-1];link=read(ART/"native/result/cold/link.request.bin");image=read(ART/"native/result/cold/heptatorch")
 need(pin(link)=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]}and pin(image)=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]}and read(ART/"native/result/cold/link.stderr")==b"","complete original link input/output byte join")
 sup={"schema":"heptatorch.CI53130452329.pure-original65-actual-input-output-supplement.v1","status":"PASS","machine_controller":pin(m),"unchanged_original_AST_functions":list(wanted),"units":binding,"link_input":pin(link),"link_image":pin(image),"original65_argv_cwd_env_exact":True,"compiler_or_linker_or_native_or_model_executed":False}
 put(OUT/"ORIGINAL65_PURE_GATE_SUPPLEMENT.json",enc(sup));allraw["independent/ORIGINAL65_PURE_GATE_SUPPLEMENT.json"]=enc(sup)
 # Original archive-member identities bind every original selected body.
 census=json.loads(read(ART.parent/"COMPLETE_ARTIFACT_READBACK.json"));byname={x["path"]:x for x in census["files"]}
 for n,b in allraw.items():
  if n.startswith("original/")and n!="original/COMPLETE_ARTIFACT_READBACK.json":
   c=byname[n[len("original/"):]];need(pin(b)=={k:c[k]for k in("bytes","sha256")}and git(b)==c["git_blob_sha"],"whole selected original artifact identity")
 rows=[];zp=OUT/"COMPLETE_SELECTED_ORIGINALS_AND_AUDIT.zip"
 with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
  for name,b in sorted(allraw.items()):
   info=zipfile.ZipInfo(name,(2026,12,16,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|0o644)<<16
   z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 zraw=read(zp)
 with zipfile.ZipFile(zp)as z:
  need(z.namelist()==sorted(allraw),"complete selected ZIP membership and order")
  for i in z.infolist():
   n=i.filename;b=z.read(i);need(b==allraw[n]and(zlib.crc32(b)&0xffffffff)==i.CRC,"whole member CRC and exact original body")
   at=i.header_offset;head=struct.unpack_from("<IHHHHHIIIHH",zraw,at);need(head[0]==0x04034b50 and head[2]==0 and head[3]==8,"exact own ZIP local header")
   body_at=at+30+head[-2]+head[-1];packed=zraw[body_at:body_at+i.compress_size];d=zlib.decompressobj(-15);decoded=d.decompress(packed,len(b)+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==b,"whole raw DEFLATE EOF and no surplus")
   rows.append({"path":n,**pin(b),"git_blob_sha":git(b),"CRC32":i.CRC,"compressed_bytes":i.compress_size})
 for n,p in selected.items():need(read(p)==allraw[n],"every selected source body unchanged")
 parts=[];piece=196608;joined=[]
 for i,start_at in enumerate(range(0,len(zraw),piece)):
  b=zraw[start_at:start_at+piece];doc={"schema":"heptatorch.lossless-CI53130452329-selected-originals-zip-part.v1","index":i,"offset":start_at,**pin(b),"base64":base64.b64encode(b).decode()}
  raw=enc(doc);name="transport/part-%04d.json"%i;row=put(OUT/name,raw)
  recovered=base64.b64decode(json.loads(read(OUT/name))["base64"],validate=True);need(recovered==b,"whole decoded transport piece")
  joined.append(recovered);parts.append({"path":name,**pin(raw),"git_blob_sha":git(raw),"decoded":pin(b),"offset":start_at,"index":i})
 need(b"".join(joined)==zraw,"whole ZIP carrier inverse")
 index={"schema":"heptatorch.CI53130452329-complete-selected-originals-transport.v1","archive":{"name":zp.name,**pin(zraw)},"parts":parts,"selected_members":len(rows),"selected_decoded_bytes":sum(x["bytes"]for x in rows),"complete_original_native22_files":579,"complete_original_preparation_files":56,"complete_original_machine_files":14,"full_original_artifact_archive_all_Git_preserved":False,"original_whole_artifact":{"bytes":122500140,"sha256":"cbdd42908ad5382e1c92115a8d93dbcf515ce3fd4c4bb9c667b865b2a549f1f4"}}
 put(OUT/"INDEX.json",enc(index))
 report={"schema":"heptatorch.CI53130452329-selected-originals-complete-preservation.v1","status":"PASS_COMPLETE_SELECTED_MEMBERS_CRC_GIT_SHA_EOF_AND_FULL_CARRIER_INVERSE","index":pin(enc(index)),"zip":pin(zraw),"members":rows,"member_count":len(rows),"expanded_bytes":sum(x["bytes"]for x in rows),"all_selected_original_bodies_bound_to_root_census":True,"all_raw_DEFLATE_CRC_SHA_Git_EOF":True,"whole_transport_inverse":True,"complete_original_artifact_ZIP_custody_is_separate":True,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"native_or_model_executed":False,"preservation_limits":{"CPU_seconds":30,"wall_seconds":60,"RLIMIT_AS":268435456}}
 put(OUT/"COMPLETE_PRESERVATION_REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps({"status":report["status"],"zip":report["zip"],"members":len(rows),"expanded_bytes":report["expanded_bytes"],"transport_parts":len(parts),"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
