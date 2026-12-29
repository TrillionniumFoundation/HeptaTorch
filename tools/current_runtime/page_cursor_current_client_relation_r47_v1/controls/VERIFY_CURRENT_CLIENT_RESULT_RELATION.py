"""Read complete existing client records and support files; execute no client model."""
import argparse,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser();p.add_argument("--request",required=True);a=p.parse_args()
 qraw=Path(a.request).read_bytes();q=json.loads(qraw)
 need(q["schema"]=="r47.current-client-result-readback.request.v1","fixed readback request")
 need(q["resources"]==dict(cpu_seconds=30,wall_alarm_seconds=60,memory_bytes=1073741824),"fixed pure data resources")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 def alarm(signum,frame):raise TimeoutError("complete data readback wall bound")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
 started=time.monotonic();cpu=time.process_time();watched={};phase="inputs";out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 def read(row):
  p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular absolute source input")
  with p.open("rb")as f:
   before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular single-link input");raw=f.read();after=os.fstat(f.fileno())
  final=p.stat();need(all(getattr(before,k)==getattr(after,k)==getattr(final,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"complete stable input")
  need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole pinned input "+str(p));watched[str(p)]=(dict(row),raw);return raw
 def put(name,raw):
  if type(raw)is not bytes:raw=enc(raw)
  p=out/name
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"complete result publication");return dict(path=str(p),**pin(raw))
 R=dict(schema="r47.current-client-result-readback.actual.v1",request=dict(path=str(Path(a.request).absolute()),**pin(qraw)),model_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None,resources=q["resources"])
 try:
  controller=read(q["controller"]);need(Path(__file__).read_bytes()==controller,"exact readback controller")
  code=read(q["relation"]);custody=json.loads(read(q["custody"]));original_model=read(q["original_model"]);fixture=read(q["original_fixture"])
  need(custody["current_relation"]==pin(code),"whole relation custody subject")
  for r in custody["regions"]:
   before=r["before"].encode();after=r["after"].encode()
   need(pin(before)==r["before_pin"]and pin(after)==r["after_pin"]and code.count(after)==1,"complete callable endpoints")
   source=original_model if r["name"]=="meta"else fixture;need(source.count(before)==1,"complete original callable")
   if r["name"]in("application_trace","metadata_trace"):restored=after
   elif r["name"]=="meta":restored="\n".join("  "+l if l else l for l in after.decode().replace("def meta(module,snap):","def meta(snap):").split("\n")).encode()
   else:restored="\n".join(" "+l if l else l for l in after.decode().replace("hasattr(self.module.Tensor,","hasattr(module.Tensor,").split("\n")).encode()
   need(restored==before,"complete original callable inverse")
  M=types.ModuleType("_complete_client_result_relation");M.__file__=q["relation"]["path"];exec(compile(code,M.__file__,"exec"),M.__dict__)
  packed=read(q["current_result_zlib"]);current_raw=zlib.decompress(packed);need(pin(current_raw)==M.CURRENT_RESULT,"whole current decoded result")
  old_raw=read(q["old_envelope_zlib"]);old,_=M.unpack_old(old_raw)
  mapping=json.loads(read(q["current_member_map"]));need(len(mapping["members"])==110,"complete current map")
  seen={(r["group"],r["name"]):r for r in mapping["members"]};need(len(seen)==110,"current map bijection")
  old_groups={g:{}for g in M.ROLES};current_groups={g:{}for g in M.ROLES}
  current=json.loads(current_raw)
  for role in M.ROLES:
   previous=next(c for c in old["current"]["clients"]if c["role"]==role)
   want=next(c for c in current["clients"]if c["role"]==role)
   need(set(q["old_groups"][role])==set(previous["support_inputs"])and len(q["old_groups"][role])==14,"whole old support population")
   for name,row in q["old_groups"][role].items():
    need({k:row[k]for k in("bytes","sha256")}==previous["support_inputs"][name],"old support precise version");old_groups[role][name]=read(row)
    mapped=seen[(role,name)];need({k:mapped["desktop"][k]for k in("bytes","sha256")}==want["support_inputs"][name],"current support exact expected model input")
    current_groups[role][name]=read(mapped["desktop"])
  phase="complete result and prefix relation"
  normalized,proof=M.verify(current_raw,current_raw,old_raw,old_groups,current_groups)
  phase="independent relation rejection controls";negatives=[]
  def reject(name,call):
   try:call()
   except AssertionError as e:negatives.append(dict(name=name,rejected=True,error=str(e)))
   else:raise AssertionError("relation mutation accepted: "+name)
  canonical=current["clients"][0];module,_=M.module_view("canonical_client14",old_groups["canonical_client14"]["heptatorch/_tensor.py"],current_groups["canonical_client14"]["heptatorch/_tensor.py"])
  first=next(r for r in canonical["complete_warning_inspection_prefixes"]if r["method_role"]=="current_after")
  owned=next(r for r in canonical["complete_warning_inspection_prefixes"]if r["lease_events"])
  bad=copy.deepcopy(first);payload=bad["full_prefix"][0]["response"]["payload_hex"];bad["full_prefix"][0]["response"]["payload_hex"]=payload[:-1]+("1"if payload[-1]!="1"else"0")
  reject("alter_complete_prefix_payload",lambda:M.verify_inspection(module,bad))
  bad=copy.deepcopy(owned);bad["lease_events"].pop()
  reject("omit_temporary_lease_release",lambda:M.verify_inspection(module,bad))
  bad=copy.deepcopy(first);bad["entire_trace"][-1][-1]+=1
  reject("alter_original_application_suffix",lambda:M.verify_inspection(module,bad))
  bad=copy.deepcopy(first);bad["original_input"]["output"]["shape"][0]+=1
  reject("alter_original_input_geometry",lambda:M.verify_inspection(module,bad))
  bad=copy.deepcopy(first);bad["method_role"]="original_before"
  reject("mislabel_current_method_as_original",lambda:M.verify_inspection(module,bad))
  bad=copy.deepcopy(first);bad["entire_trace"].append(list(bad["original_main_frame"]))
  reject("duplicate_original_application_frame",lambda:M.verify_inspection(module,bad))
  reject("different_fresh_result_bytes",lambda:M.verify(b" "+current_raw,current_raw,old_raw,old_groups,current_groups))
  altered={g:dict(v)for g,v in current_groups.items()};altered["canonical_client14"]["heptatorch/_native.py"]+=b"\n"
  reject("change_unapproved_support_file",lambda:M.verify(current_raw,current_raw,old_raw,old_groups,altered))
  need(len(negatives)==8,"all eight data relation rejections")
  phase="full input reread"
  for row,raw in list(watched.values()):need(read(row)==raw,"every complete original input unchanged")
  need(Path(a.request).read_bytes()==qraw,"complete original request unchanged")
  full=enc(proof);normalized_raw=enc(normalized)
  proof_pin=put("COMPLETE_CLIENT_RESULT_RELATION.json.zlib",zlib.compress(full))
  normalized_pin=put("NORMALIZED_E09_CURRENT_RESULT.json.zlib",zlib.compress(normalized_raw))
  R.update(status="PASS_COMPLETE_CLIENT_RESULT_DATA_READBACK",complete_relation=dict(compressed=proof_pin,decoded=pin(full)),normalized_result=dict(compressed=normalized_pin,decoded=pin(normalized_raw)),inspection_count=proof["inspection_count"],full_prefix_frame_count=proof["full_prefix_frame_count"],lease_event_count=proof["lease_event_count"],all56_support_files_checked=True,all_inputs_unchanged=True,whole_original_function_inverses_checked=len(custody["regions"]),negative_controls=negatives,new_data_rejection_controls=8,original_six_semantic_mutants_per_role_retained=True,original_model_population_reexecuted=False,archive_used_only_to_validate_readonly_relation=True,inputs=[dict(path=p,**pin(raw))for p,(row,raw)in watched.items()])
 except BaseException as e:
  R.update(status="FAIL_COMPLETE_CLIENT_RESULT_DATA_READBACK",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  signal.alarm(0)
 R.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 rp=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,model_executed=False,native_executed=False,SOURCE_executed=False),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE_CLIENT_RESULT_DATA_READBACK"else 1
if __name__=="__main__":raise SystemExit(main())
