"""Reconstruct exact CDE plus one retained-row predicate, preserving all original build limits."""
import argparse,ast,base64,contextlib,hashlib,io,json,os,pathlib,re,stat,sys,types,zlib
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 p=pathlib.Path(path);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input");return b
def rel(name):
 p=pathlib.PurePosixPath(name);need(str(p)==name and not p.is_absolute()and ".."not in p.parts,"safe relative member");return p
def dump(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback")
def module(name,path,raw=None):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path)if raw is None else raw,m.__file__,"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repository",required=True,type=pathlib.Path);ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-assembly",type=pathlib.Path);ap.add_argument("--relay-relative",default="docs/recovery/r47-CDE822e-source-and-original3918-v1");a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 repo=a.repository.absolute();parent=repo/"tools/current_runtime/owned_none_offset_accumulator_updates_r47_v1";relay=repo/rel(a.relay_relative);out=a.output.absolute()
 donor=repo/"tools/current_runtime/f64_normalization_retained_row_r47_v1/source"
 need(not out.exists()and all(out!=p and p not in out.parents for p in(parent,relay,donor)),"fresh separate output")
 mb=read(parent/"PACKAGE_MANIFEST.json");lb=read(parent/"LOCK.json")
 need(pin(mb)==dict(bytes=33802,sha256="98e2a3fbe8742f77527a8fc72797f8dc2fa942f738a4667c677d582a632b943d"),"fixed CDE211 manifest")
 need(pin(lb)==dict(bytes=181,sha256="61081f38ce97b707afb9d0c0e89d12d2b41359f3ceb6c770676705d06058b652"),"fixed CDE211 lock")
 need(json.loads(lb)["manifest"]==pin(mb),"CDE211 manifest lock")
 members=dict(json.loads(mb)["files"]);members.update({"PACKAGE_MANIFEST.json":pin(mb),"LOCK.json":pin(lb)})
 need(len(members)==211 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(members),"all211 exact parent members")
 for n,e in members.items():need(pin(read(parent/rel(n)))==ident(e),"complete CDE parent "+n)
 rb=read(relay/"FILES.json");need(pin(rb)==dict(bytes=11802,sha256="42592598a31e319383d73e16aebc02c19647284843bfef4a581b0eba6d33ab12"),"fixed reachable relay index")
 relay_files=json.loads(rb)["files"];need(len(relay_files)==55,"complete relay member count")
 need({p.relative_to(relay).as_posix()for p in relay.rglob("*")if p.is_file()}==set(relay_files)|{"FILES.json"},"exact56 relay membership")
 for n,e in relay_files.items():need(pin(read(relay/rel(n)))==ident(e),"complete relay "+n)
 for name,e in {
  "TRANSFORM.py":dict(bytes=48893,sha256="e2068f2cff7c77e8b3634df0ee1b1cc513acb6083ba6ac686ef0e289256bcc47"),
  "INDEPENDENT_VERIFIER.py":dict(bytes=7165,sha256="282e30e9713535e5f5fff2209cd3d0baf9c2227031e7e1de5645e7f96dcca1d0")
 }.items():need(pin(read(donor/name))==e,"original donor "+name)
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only materializer")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical fallback")
 sys.addaudithook(audit)
 out.mkdir(parents=True,exist_ok=False)
 if a.parent_assembly is None:
  PM=module("published_CDE211_materializer",parent/"materialize.py");saved_argv=sys.argv[:];stdout=io.StringIO()
  try:
   sys.argv=[str(parent/"materialize.py"),"--output",str(out/"parent")]
   with contextlib.redirect_stdout(stdout):rc=PM.main()
   need(rc==0,"complete published CDE211 materializer")
  finally:sys.argv=saved_argv
  dump(out/"PARENT_STDOUT.log",stdout.getvalue().encode())
  parent_report=json.loads(read(out/"parent/MATERIALIZATION_REPORT.json"));need(parent_report["status"]=="PASS_C9B_D_E_SOURCE_MATERIALIZATION_AND_RECORDED_FINITE_EVIDENCE","exact parent source materialization")
  assembly=out/"parent/candidate"
 else:
  assembly=a.parent_assembly.absolute();need(assembly.exists()and assembly!=out and out not in assembly.parents,"existing separate parent assembly")
 endpoints=json.loads(read(relay/"SOURCE82_ENDPOINTS_AND_INVERSE.json"));P=json.loads(read(relay/"PARENT_SOURCE_INDEX.json"));I=json.loads(read(relay/"STATIC_SOURCE_INDEX.json"))
 need(pin(read(relay/"PARENT_SOURCE_INDEX.json"))==ident(endpoints["frozen_parent"])and pin(read(relay/"STATIC_SOURCE_INDEX.json"))==ident(endpoints["current_index"]),"original source index raw identities")
 before={k:read(assembly/"source82"/rel(k))for k in P["source82"]}
 clients={g:{k:read(assembly/d/rel(k))for k in P[g]}for g,d in(("client14","client14"),("canonical_client14","canonical-client14"))}
 for group,directory in (("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
  need({p.relative_to(assembly/directory).as_posix()for p in(assembly/directory).rglob("*")if p.is_file()}==set(P[group]),"exact parent "+group+" membership")
 need(len(before)==82 and all(len(v)==14 for v in clients.values()),"complete82/two14")
 for k,b in before.items():need(pin(b)==ident(P["source82"][k]),"parent source endpoint "+k)
 for g,rows in clients.items():
  for k,b in rows.items():need(pin(b)==ident(P[g][k])==ident(I[g][k]),"all28 original clients unchanged "+k)
 T=module("exact_CDE_retained_row_transform",relay/"SOURCE_TRANSFORM.py");V=module("independent_CDE_retained_row_verifier",relay/"SOURCE_VERIFIER.py")
 OT=module("original_feeb_retained_row_transform",donor/"TRANSFORM.py");OV=module("original_feeb_retained_row_verifier",donor/"INDEPENDENT_VERIFIER.py")
 M=module("original_unmodified_builder",assembly/"source82/tools/current_runtime/build.py")
 need(M.LIMITS==I["limits"]==P["limits"]and len(M.LIMITS)==14,"all original14 limits")
 op=M.parse_source(before[T.RUNTIME]);oldfn=op["definitions"][T.NAME];need(oldfn==T.BEFORE,"whole exact target before")
 newfn=T.function(oldfn);need(newfn==T.AFTER and T.function(newfn,True)==oldfn,"whole function double inverse")
 proof=V.verify(oldfn,newfn,op["signatures"],OT.BEFORE,OT.AFTER,OV)
 negative={}
 for label,bad in {
  "wrong_first_kind":newfn.replace(b'norm_first_kind:u64 = const() {"value":20}',b'norm_first_kind:u64 = const() {"value":19}',1),
  "one_kind_only":newfn.replace(b"compare.le(norm_kind_distance,v28)",b"compare.lt(norm_kind_distance,v28)",1),
  "remove_requires_guard":newfn.replace(b"bool.and(v44,supported_kind)",b"bool.or(v44,supported_kind)",1)
 }.items():
  try:V.verify(oldfn,bad,op["signatures"],OT.BEFORE,OT.AFTER,OV)
  except(AssertionError,ValueError,KeyError)as e:negative[label]=dict(rejected=True,error_type=type(e).__name__,error=str(e),candidate=pin(bad))
  else:raise AssertionError("negative verifier accepted "+label)
 after=T.forward(before);need(T.inverse(after)==before and T.forward(T.inverse(after))==after,"complete82 double inverse")
 need(set(after)==set(before)==set(I["source82"]),"original source82 membership")
 for k,b in after.items():need(pin(b)==ident(I["source82"][k]),"candidate complete source endpoint "+k)
 changed=[k for k in before if before[k]!=after[k]];need(set(changed)=={T.RUNTIME,T.OWNER,T.MANIFEST},"three complete source files changed")
 root=assembly/"source82/tools/current_runtime/source"
 def check(values):
  def bound(path,digest):
   name="tools/current_runtime/source/"+path.relative_to(root).as_posix();b=values[name];need(pin(b)["sha256"]==digest,"builder source digest");return b
  return M.check_sources(json.loads(values[T.MANIFEST]),root,bound)
 _,bu,bs=check(before);_,au,ass=check(after);parsed=M.parse_source(after[T.RUNTIME])
 need(len(bu)==len(au)==I["unit_count"]==P["unit_count"]==64,"original64 units")
 need(bs["module_dependencies"]==ass["module_dependencies"],"complete64 DAG unchanged")
 need(parsed["signatures"]==op["signatures"]and parsed["imports"]==op["imports"]and parsed["exports"]==op["exports"],"aggregate ABI unchanged")
 need({k for k in op["definitions"]if op["definitions"][k]!=parsed["definitions"][k]}=={T.NAME},"one complete definition changed")
 units=[]
 for (oe,ob,o),(ne,nb,n)in zip(bu,au):
  need(oe["name"]==ne["name"],"original64 order")
  for key in("signatures","imports","exports","calls"):need(o[key]==n[key],"unit ABI/call sites unchanged")
  if ne["name"]=="scan3920v1_04":need(T.function(ob)==nb and T.function(nb,True)==ob and n["instructions"]==o["instructions"]+4,"complete owner inverse")
  else:need(ob==nb,"other63 unit bodies")
  units.append(dict(name=ne["name"],before=pin(ob),after=pin(nb),functions=n["functions"],signatures=len(n["signatures"]),blocks=n["blocks"],instructions=n["instructions"]))
 external=lambda rows:sum(sum(t.decode()not in p["definitions"]for t in M.CALL.findall(body))for e,b,p in rows for body in p["definitions"].values())
 need(external(bu)==external(au)==I["external_calls"]==P["external_calls"],"original external call count")
 for k in("functions","blocks","instructions"):need(parsed[k]==I[k],"exact current count "+k)
 need(parsed["instructions"]==op["instructions"]+4 and parsed["functions"]==op["functions"]and parsed["blocks"]==op["blocks"],"only four instructions")
 pm=lambda d:{k:pin(b)for k,b in sorted(d.items())}
 inverse=dict(schema="r47.none-DE-normalization-row-retention.complete82-client28-inverse.v1",parent_index=endpoints["frozen_parent"],before82=pm(before),after82=pm(after),canonical14=pm(clients["canonical_client14"]),matching14=pm(clients["client14"]),
  changed={k:dict(before=before[k].decode(),after=after[k].decode(),before_pin=pin(before[k]),after_pin=pin(after[k]))for k in changed},unchanged_source_files=[k for k in sorted(before)if k not in changed],clients_unchanged=True)
 ir=enc(inverse);need(pin(ir)==endpoints["original_full_inverse"]["decoded"],"exact original33910742-byte full source/client inverse")
 packed=zlib.compress(ir,9);d=zlib.decompressobj();need(d.decompress(packed)+d.flush()==ir and d.eof and not d.unused_data,"complete inverse lossless")
 dump(out/"COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib",packed)
 for g,rows,directory in(("source82",after,"source82"),("client14",clients["client14"],"client14"),("canonical_client14",clients["canonical_client14"],"canonical-client14")):
  for name,b in rows.items():dump(out/"candidate"/directory/rel(name),b)
 proof.update(negative_controls=negative,complete64_before=bs,complete64_after=ass,units=units,all82_double_inverse=True,all28_clients_unchanged=True,original_whole_inverse=pin(ir))
 dump(out/"COMPLETE_SOURCE_PROOF.json",enc(proof))
 restored=json.loads(json.dumps(I))
 for g,rows,directory in(("source82",after,"source82"),("client14",clients["client14"],"client14"),("canonical_client14",clients["canonical_client14"],"canonical-client14")):
  restored[g]={name:dict(path=str(out/"candidate"/directory/rel(name)),**pin(b))for name,b in sorted(rows.items())}
 restored.update(schema="r47.CDE822e.recovered-source82-client28.v1",status="SOURCE_ONLY_RECONSTRUCTED_EXACT",recorded_source_index=endpoints["current_index"],actual_cold=None,actual_native=None,actual_source=None)
 dump(out/"RESTORED_SOURCE_INDEX.json",enc(restored))
 result=dict(status="PASS_EXACT_CDE822E_SOURCE82_CLIENT28_RECOVERY_ONLY",source_files=82,client_files=28,counts={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},original14_limits=M.LIMITS,
  parent_namespace="owned_none_offset_accumulator_updates_r47_v1",fixed_parent_manifest=pin(mb),fixed_parent_lock=pin(lb),all64_builder_checks=True,source82_double_inverse=True,client28_unchanged=True,whole_original_inverse=pin(ir),changed_functions=[T.NAME],changed_instructions=4,
  source_index=pin(enc(restored)),recorded_source_index=endpoints["current_index"],recorded_native=endpoints["native"],original_cold_build=dict(path="/home/qq/HeptaTorch-work/r47-none-DE-normalized-row-composition-precision-v1/original-cold-v1/cold/build.json",bytes=107352,sha256="124a9eca37ace83204dfc1f0e9f6f103847d47278cc3855bc7d225b217c00a9d",included=False),
  compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None,default_profile_changed=False,
  pending_original3918_collector=dict(job_id="1a2b7bfc7ff-d253-3e16e",terminal="UNREAD_WHILE_H_TUNNEL_DISCONNECTED"),base3043_missing_raw_artifacts=24,new_CI_execution_is_separate=True)
 dump(out/"REPORT.json",enc(result));dump(out/"RECOVERY_CONTROLLER.py",read(pathlib.Path(__file__).absolute()))
 print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
