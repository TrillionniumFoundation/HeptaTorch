"""Build a source-only portable overlay for frozen unified68ce; the complete evidence archive remains unchanged."""
import ast,base64,hashlib,json,os,stat,sys,types,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
rawq=sys.stdin.buffer.read();q=json.loads(rawq);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
N=O/"repository"/q["namespace"];N.mkdir(parents=True,exist_ok=False)
entries={};receipts={};written={};old=None
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def physical(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");before={k:str(getattr(a,k))for k in F};b=f.read()
  need(before=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"stable file read")
 need(before=={k:str(getattr(p.lstat(),k))for k in F}and pin(b)==ident(e),"whole file identity: "+str(p));receipts[str(p)]=before;return b
def read(e):
 path=e["path"];row=dict(path=path,**ident(e));need(path not in entries or entries[path]==row,"immutable input path")
 if old is not None and path in old.table["source_paths"]:
  need(ident(old.pin_path(path))==ident(e),"old complete original path pin");b=old.read(e)
 else:b=physical(e)
 entries[path]=row;return b
def path_pin(p):
 p=str(p)
 if p in entries:return entries[p]
 if old is not None and p in old.table["source_paths"]:return old.pin_path(p)
 b=Path(p).read_bytes();e=dict(path=p,**pin(b));read(e);return e
def put(name,x,public=False):
 b=x if isinstance(x,bytes)else enc(x);p=(N if public else O)/name;p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists(),"fresh output: "+str(p))
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
 if public:written[name]=pin(b)
 return dict(path=str(p),**pin(b))
def mod(raw,name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
def links(x):
 if type(x)is dict:
  if type(x.get("path"))is str and x["path"].startswith("/")and type(x.get("bytes"))is int and type(x.get("sha256"))is str:yield x
  else:
   for v in x.values():yield from links(v)
 elif type(x)is list:
  for v in x:yield from links(v)
def inverse(b,a):
 i=0
 while i<min(len(b),len(a))and b[i]==a[i]:i+=1
 t=0
 while t<min(len(b)-i,len(a)-i)and b[-1-t]==a[-1-t]:t+=1
 x=b[i:len(b)-t if t else len(b)];y=a[i:len(a)-t if t else len(a)]
 need(b[:i]+y+b[i+len(x):]==a and a[:i]+x+a[i+len(y):]==b,"whole forward/inverse")
 return dict(before=pin(b),after=pin(a),offset=i,whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(a).decode(),removed_base64=base64.b64encode(x).decode(),inserted_base64=base64.b64encode(y).decode())
def members(root):
 return {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
def git_blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def git_trees(rows):
 top={}
 for path,row in rows.items():
  here=top;bits=path.split("/")
  for name in bits[:-1]:here=here.setdefault(name,{})
  need(bits[-1]not in here,"one Git path");here[bits[-1]]=row["git_blob_sha1"]
 trees={}
 def tree(value,path):
  listing=[]
  for name,v in value.items():
   isdir=type(v)is dict;sha=tree(v,path+name+"/")if isdir else v
   listing.append((name,sha,isdir))
  listing.sort(key=lambda x:(x[0]+("/"if x[2]else"")).encode())
  body=b"".join((("40000"if d else"100644")+" "+n).encode()+b"\0"+bytes.fromhex(s)for n,s,d in listing)
  digest=hashlib.sha1(b"tree "+str(len(body)).encode()+b"\0"+body).hexdigest()
  trees[path]=dict(sha=digest,entries=[dict(path=n,mode="040000"if d else"100644",type="tree"if d else"blob",sha=s)for n,s,d in listing]);return digest
 return tree(top,""),trees
def forbid(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise ValueError("package producer cannot execute native/compiler/network")
sys.addaudithook(forbid)
cp=put("PRODUCER.py",q["program"].encode());qp=put("REQUEST.raw.json",rawq)

try:
 source_inputs={name:read(e)for name,e in q["inputs"].items()}
 delta=json.loads(source_inputs["delta_handoff"]);full=json.loads(source_inputs["full_package_handoff"])
 fullpatch=json.loads(source_inputs["full_package_patch"]);scope=json.loads(source_inputs["scope"])
 A=mod(source_inputs["archive"],"original_archive",Path(q["inputs"]["archive"]["path"]))
 D=mod(source_inputs["delta"],"original_delta",Path(q["inputs"]["delta"]["path"]))
 E=mod(source_inputs["delta_overlay"],"original_complete_overlay",Path(q["inputs"]["delta_overlay"]["path"]))
 API=mod(q["apply_program"].encode(),"lean_source_entry",N/"apply.py")
 sd=json.loads(read(delta["source_delta"]));cd=json.loads(read(delta["client_delta"]));effects=json.loads(read(delta["effects"]));final=json.loads(read(delta["source_index"]))
 need(full["source_index"]==delta["source_index"]==fullpatch["source_index"]and full["native"]==ident(delta["native"]),"fixed full archive endpoint")
 need(len(D.LIMITS)==14 and D.LIMITS==fullpatch["limits"]==final["limits"],"all14 limits unchanged")
 B=Path(q["base_assembly"]);bf=json.loads(read(delta["base_assembled_files"]))
 need(D.identities(bf["source82"])==sd["before"],"exact original assembly membership")
 before=API.tree(B/"source82",sd["before"]);clients0={s:API.tree(B/f,cd["clients"][s]["before"])for s,f in(("canonical","canonical-client14"),("matching","client14"))}
 need(D.identities(bf["client14"])==cd["clients"]["matching"]["before"]and D.identities(bf["canonical_client14"])==cd["clients"]["canonical"]["before"],"complete two14 base")
 M=D.builder(before[D.BUILDER],B/"source82"/D.BUILDER)
 after=E.apply_source(D,M,before,sd);clients=D.apply_clients(clients0,cd)
 facts=E.verify_source_delta(D,M,before,after,sd)
 need(facts==effects["source"]and facts["after_counts"]==fullpatch["counts"],"whole original64 typed ABI DAG checks")
 need(E.apply_source(D,M,after,sd,True)==before and D.apply_clients(clients,cd,True)==clients0,"whole source/client forward inverse")
 need(D.pins(after)==D.identities(final["source82"]),"complete final source82 identity")
 for rel,e in final["source82"].items():need(after[rel]==read(e),"all physical final82 bytes")
 for side,key in(("canonical","canonical_client14"),("matching","client14")):
  need(len(clients[side])==14 and D.pins(clients[side])==D.identities(final[key]),"complete final14 identity")
  for rel,e in final[key].items():need(clients[side][rel]==read(e),"all physical final28 bytes")
 negatives=[]
 def reject(label,fn):
  try:fn()
  except ValueError as error:negatives.append(dict(label=label,error_type=type(error).__name__,message=str(error)))
  else:raise ValueError("incorrect source accepted "+label)
 bad=dict(before);bad[D.RUNTIME]+=b"\n";reject("wrong complete runtime preimage",lambda:E.apply_source(D,M,bad,sd))
 bad=json.loads(enc(sd));bad["template_after"]=bad["template_after"][:-2]+bad["template_after"][-1:];reject("missing complete function template record",lambda:E.apply_source(D,M,before,bad))
 bad=json.loads(enc(sd));bad["facts"]["added_functions"]=bad["facts"]["added_functions"][:-1];reject("incomplete added function accounting",lambda:E.verify_source_delta(D,M,before,after,bad))
 need(negatives==effects["negative_controls"],"all original structural negative predicates")
 payloads={}
 for name,e in(("source_delta",delta["source_delta"]),("client_delta",delta["client_delta"]),("effects",delta["effects"]),("source_index",delta["source_index"])):
  b=read(e);payloads[name]=A.payload(b,name,lambda name,raw:put(name,raw,True))
  need(A.Archive.decode(types.SimpleNamespace(member=lambda name:(N/name).read_bytes()),payloads[name])==b,"whole strict payload decoding")
 for name,key in(("archive.py","archive"),("delta.py","delta"),("delta_overlay.py","delta_overlay")):put(name,source_inputs[key],True)
 put("apply.py",q["apply_program"].encode(),True)
 for name in("apply.py","archive.py","delta.py","delta_overlay.py"):ast.parse((N/name).read_bytes())
 payp=put("PAYLOADS.json",payloads,True)
 spec=dict(schema="heptatorch.unified68ce.complete-source-overlay.v1",source_delta=ident(delta["source_delta"]),client_delta=ident(delta["client_delta"]),
  effects=ident(delta["effects"]),source_index=delta["source_index"],before_counts=facts["before_counts"],after_counts=facts["after_counts"],
  changed_functions=facts["changed_functions"],added_functions=facts["added_functions"],removed_functions=facts["removed_functions"],
  moved_functions=facts["moved_functions"],changed_source_files=facts["changed_files"],all14limits=D.LIMITS,
  source82_complete_inverse=True,client28_complete_inverse=True,original_code={k:q["inputs"][k]for k in("archive","delta","delta_overlay")})
 sp=put("SPEC.json",spec,True)

 same=json.loads(source_inputs["same_image_handoff"]);it=json.loads(source_inputs["iteration_handoff"]);cold=json.loads(source_inputs["cold_handoff"]);live=json.loads(source_inputs["live_handoff"])
 need(same["source_index"]==it["source_index"]==cold["source_index"]==live["source_index"]==delta["source_index"],"same recorded source endpoint")
 need(same["native"]==it["native"]==cold["native"]==live["native"]==delta["native"],"same recorded native endpoint")
 need(same["status"]==live["status"]=="PASS_UNIFIED68CE_BOTH_CLIENTS_35_AND_263","recorded live dtype status")
 need(cold["status"]=="PASS_UNIFIED_ED6_TWO_EXACT_FUNCTIONS_ORIGINAL64_COLD_AND_COMPLETE_READBACK_ONLY"and cold["all14limits"]==D.LIMITS,"recorded65 complete contract")
 need(all(r["cases_passed"]==r["cases_total"]==35 and r["checks_passed"]==r["checks_total"]==263 and r["exit_code"]==0 and r["complete_wire_replay"]and r["all_native_sessions_clean0"]for r in live["runs"].values())and len(live["runs"])==2,"recorded two actual35")
 need(it["total_original_frames"]==it["total_replayed_frames"]==9695 and all(r["cases"]==r["passed"]==144 and r["all_replay_bytes_equal"]and r["all_original_and_replay_terminals0"]for r in it["groups"].values()),"recorded original144 complete")
 summary=dict(schema="heptatorch.unified68ce.recorded-summary-not-replay.v1",native=ident(delta["native"]),source_index=delta["source_index"],
  original65=dict(compiler_processes=64,linker_processes=1,all_exit0=True,original_limits=D.LIMITS,outer_seconds=600,memory_bytes=4294967296,child_seconds=120,
   handoff=q["inputs"]["cold_handoff"],build=same["original65"],cold_report=same["cold_report"],actual_authorities=cold["actual_authorities"]),
  live_dtype=dict(cases_each=35,checks_each=263,frames=1581,native_processes=70,handoff=q["inputs"]["live_handoff"],
   actual_jobs={s:dict(job_id=r["authority_job"],nonce=r["nonce"],exit_code=r["exit_code"],report=r["report"])for s,r in live["runs"].items()}),
  iteration=dict(cases_each=144,original_frames=9695,fresh_replay_frames=9695,handoff=q["inputs"]["iteration_handoff"],
   original_native_processes=288,fresh_native_processes=288,report=it["report"],actual_authorities=it["actual_authorities"],full_PyTorch_qualification=False),
  full_record_archive_handoff=q["inputs"]["full_package_handoff"],raw_record_replay_performed_by_this_entry=False,
  actual_SOURCE_admission=None,full_PyTorch_qualification=False)
 sump=put("RECORDED_SUMMARY.json",summary,True)
 for name,key in(("ACTUAL_65_35_HANDOFF.json","same_image_handoff"),("ORIGINAL65_READBACK_HANDOFF.json","cold_handoff"),("ACTUAL35_HANDOFF.json","live_handoff"),("ACTUAL144_HANDOFF.json","iteration_handoff"),("FULL_ARCHIVE_HANDOFF.json","full_package_handoff")):put("history/"+name,source_inputs[key],True)
 put("QUALIFICATION_SCOPE.json",source_inputs["scope"],True)
 patch=dict(schema="heptatorch.unified68ce.lean-source-patch.v1",parent_commit=q["parent_commit"],parent_namespace_tree=delta["published_namespace_tree"],
  base_assembled_files=delta["base_assembled_files"],source_delta=delta["source_delta"],client_delta=delta["client_delta"],effects=delta["effects"],
  source_index=delta["source_index"],counts=facts["after_counts"],limits=D.LIMITS,native=ident(delta["native"]),
  full_archive_handoff=q["inputs"]["full_package_handoff"],raw_record_replay_included=False,full_SOURCE_admission=None)
 patchp=put("PATCH.json",patch,True)
 put("README.md",q["readme"].encode(),True);put("PACKAGING_PRODUCER.py",q["program"].encode(),True);put("PACKAGING_REQUEST.raw.json",rawq,True)
 mp=put("PACKAGE_MANIFEST.json",dict(schema="heptatorch.unified68ce.lean-source-manifest.v1",files=dict(sorted(written.items()))),True)
 lp=put("LOCK.json",dict(schema="heptatorch.unified68ce.lean-source-lock.v1",manifest=ident(mp),entry=written["apply.py"],patch=ident(patchp),
  payloads=ident(payp),native=ident(delta["native"]),parent_commit=q["parent_commit"],parent_namespace_tree=delta["published_namespace_tree"],
  resources=q["declared_cli_resources"],full_SOURCE_admission=None),True)
 need(members(N)==set(written),"complete lean physical membership")
 rows={}
 for name in sorted(written):
  raw=(N/name).read_bytes();need(pin(raw)==written[name],"complete lean physical bytes");rows[name]=dict(path=str(N/name),**pin(raw),git_blob_sha1=git_blob(raw))
 pp=put("PHYSICAL_FILES_INDEX.json",rows);gt,trees=git_trees(rows);tp=put("EXACT_GIT_TREES.json",trees)
 for key,b in source_inputs.items():need(read(q["inputs"][key])==b,"all original small files unchanged")
 need(API.tree(B/"source82",sd["before"])==before,"base source82 unchanged")
 for side,folder in(("canonical","canonical-client14"),("matching","client14")):need(API.tree(B/folder,cd["clients"][side]["before"])==clients0[side],"base14 unchanged")

 transport_raw=enc({name:dict(**ident(row),git_blob_sha1=row["git_blob_sha1"],whole_utf8=(N/name).read_bytes().decode())for name,row in rows.items()})
 segs=[]
 for offset in range(0,len(transport_raw),524288):
  part=transport_raw[offset:offset+524288]
  packed=A.payload(part,"public-%04d"%len(segs),lambda name,b:put("transport/"+name,b))
  segs.append(dict(offset=offset,**packed))
 tr=put("PUBLIC_FILES_TRANSPORT.json",dict(schema="heptatorch.exact-public-files.segmented.v1",part_root=str(O/"transport"),decoded=pin(transport_raw),files=len(rows),segments=segs))
 compact=put("COMPACT_INDEX.json",dict(schema="heptatorch.lean-source-package-index.v1",namespace=q["namespace"],namespace_root=str(N),
  physical_index=pp,namespace_git_tree=gt,data_git_tree=trees.get("data/",{}).get("sha"),files=len(rows),bytes=sum(r["bytes"]for r in rows.values()),
  base_published_namespace=delta["published_namespace"],base_namespace_tree=delta["published_namespace_tree"],base_assembly_required=True,
  copied_old_bundle_files=0,full_evidence_archive_unchanged=q["inputs"]["full_package_handoff"],public_transport=tr,
  code_blobs_reused={n:rows[n]["git_blob_sha1"]for n in("archive.py","delta.py")}))
 launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B",str(N/"apply.py"),"--base-assembly",q["base_assembly"],"--output",q["declared_cli_output"]],
  env={},nice=0,timeout_seconds=q["declared_cli_resources"]["timeout_seconds"],memory_max_bytes=q["declared_cli_resources"]["memory_max_bytes"],idempotency_key=q["declared_cli_key"])
 launchp=put("DECLARED_CLI_LAUNCH_UNEXECUTED.json",launch)
 inputs=put("COMPLETE_ORIGINAL_INPUTS.json",entries);put("CURRENT_INPUT_READ_RECEIPTS.json",receipts)
 rp=put("REPORT.json",dict(status="PASS_UNIFIED68CE_LEAN_SOURCE_PACKAGE_PREPARED_ONLY",namespace=q["namespace"],
  physical_files=len(rows),physical_bytes=sum(r["bytes"]for r in rows.values()),namespace_git_tree=gt,
  all110_final_physical_files_equal=True,all64_original_typed_ABI_DAG_checks=True,all14limits=D.LIMITS,
  source_delta=ident(delta["source_delta"]),client_delta=ident(delta["client_delta"]),whole_inverse=True,
  source_counts=facts["after_counts"],negative_controls=negatives,
  original65_35_144_summary_only=True,full_raw_record_replay_performed=False,full_evidence_archive_unchanged=True,
  native=ident(delta["native"]),compiler_executed=False,native_executed=False,Torch_executed=False,
  same_image_original3918=None,same_image_final_six=None,long_main="OPEN",full_SOURCE_admission=None,declared_cli_actual=None))
 hp=put("HANDOFF.json",dict(status="PASS_UNIFIED68CE_LEAN_SOURCE_PACKAGE_PREPARED_ONLY",namespace=q["namespace"],namespace_root=str(N),
  controller=cp,request=qp,report=rp,manifest=mp,lock=lp,patch=patchp,payloads=payp,spec=sp,recorded_summary=sump,
  physical_index=pp,compact_index=compact,git_trees=tp,namespace_git_tree=gt,transport=tr,complete_original_inputs=inputs,
  source_index=delta["source_index"],native=ident(delta["native"]),declared_cli=launchp,declared_cli_actual=None,
  full_evidence_archive=q["inputs"]["full_package_handoff"],full_raw_record_replay_performed=False,full_SOURCE_admission=None,
  same_image_original3918=None,same_image_final_six=None,long_main="OPEN"))
 print(json.dumps(dict(status="PASS_UNIFIED68CE_LEAN_SOURCE_PACKAGE_PREPARED_ONLY",handoff=hp,report=rp,
  files=len(rows),bytes=sum(r["bytes"]for r in rows.values()),namespace_tree=gt),sort_keys=True),flush=True)
except BaseException as error:
 f=put("FAILURE.json",dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc(),inputs=entries))
 print(json.dumps(dict(status="FAIL_UNIFIED68CE_LEAN_SOURCE_PREPARATION",failure=f)),flush=True);raise
