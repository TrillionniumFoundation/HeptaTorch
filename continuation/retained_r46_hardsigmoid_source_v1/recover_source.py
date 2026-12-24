#!/usr/bin/env python3
"""Recover fixed r46 source70/client14/toolchain bytes from retained Git source."""
import argparse,importlib.util,platform,sys,traceback,types
import hashlib,json,os,pathlib,stat
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=pathlib.Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  physical={k:str(getattr(s,k))for k in FIELDS};b=f.read()
  assert physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS}
 assert physical=={k:str(getattr(p.lstat(),k))for k in FIELDS}and len(b)==s.st_size
 if expected is not None:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":physical};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row
 return b
def stable():
 for p,row in list(watch.items()):read(p,row)
def members(p):
 result=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  assert all(not(pathlib.Path(d)/n).is_symlink()for n in ds)
  result.extend(str((pathlib.Path(d)/n).relative_to(p))for n in fs)
 return sorted(result)
def put(p,b,mode=0o644):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert read(p)==b
 return {"path":str(p),**pin(b)}

PREFIX="continuation/retained_r46_hardsigmoid_source_v1/"
def identity(raw):
 return dict(**pin(raw),blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def decode(raw):
 def pairs(items):
  result={}
  for key,value in items:
   assert key not in result,"duplicate JSON key";result[key]=value
  return result
 def constant(value):raise ValueError("non-finite JSON number: "+value)
 return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=constant)
def rel(value):
 assert type(value)is str and value and str(pathlib.PurePosixPath(value))==value
 p=pathlib.PurePosixPath(value);assert p.parts and not p.is_absolute()and".."not in p.parts and"."not in p.parts
 return value
def fact(path):
 path=pathlib.Path(path);raw=read(path)
 return dict(path=str(path),identity=identity(raw),physical=watch[str(path)]["physical"])
def fixed(path,expected):
 assert type(expected["bytes"])is int and expected["bytes"]>=0
 raw=read(path,expected)
 if"blob_sha"in expected:assert identity(raw)["blob_sha"]==expected["blob_sha"],str(path)
 return raw
def save(path,value):
 raw=enc(value);put(path,raw,0o600);assert decode(read(path))==value
 return fact(path)
def norm(value):return{k:value[k]for k in("bytes","sha256")}
def complete_roots(files,expected):
 assert type(files)is dict and type(expected)is dict and expected
 for name in files:rel(name)
 for name,e in expected.items():
  rel(name);assert type(e["bytes"])is int and e["bytes"]>=0 and type(e["sha256"])is str and len(e["sha256"])==64
 anchor=sorted(expected)[0];roots=[]
 for name,row in sorted(files.items()):
  if not name.endswith("/"+anchor)or norm(row)!=norm(expected[anchor]):continue
  prefix=name[:-len(anchor)]
  actual={key[len(prefix):]:norm(value)for key,value in files.items()if key.startswith(prefix)}
  if actual=={key:norm(value)for key,value in expected.items()}:roots.append(prefix.rstrip("/"))
 if not roots:raise ValueError("no complete exact retained source root")
 return sorted(set(roots))
def selection_controls():
 one=dict(bytes=1,sha256="a"*64);two=dict(bytes=2,sha256="b"*64);expected={"a":one,"nested/b":two};base={"public/one/a":one,"public/one/nested/b":two}
 cases=[
 ("complete-set",base,["public/one"]),
 ("complete-identical-aliases",{**base,"public/two/a":one,"public/two/nested/b":two},["public/one","public/two"]),
 ("changed-body",{**base,"public/one/nested/b":one},None),
 ("missing-leaf",{"public/one/a":one},None),
 ("unknown-extra-leaf",{**base,"public/one/unbound":one},None),
 ("partial-suffix-is-not-a-root",{"public/one/a":one,"public/elsewhere/nested/b":two},None)]
 result=[]
 for name,files,wanted in cases:
  try:observed=complete_roots(files,expected)
  except ValueError as error:
   assert wanted is None;result.append(dict(name=name,status="REJECTED",error=dict(type=type(error).__name__,message=str(error))))
  else:assert wanted==observed;result.append(dict(name=name,status="ACCEPTED",roots=observed))
 return result
def load(raw,path,name):
 module=types.ModuleType(name);module.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
def stopped(supervisor,directory,receipt,command,timeout):
 saved=decode(read(directory/"runner.json"))
 assert saved==receipt and saved["argv"]==command and saved["timeout_seconds"]==timeout
 assert saved["started"]is True and type(saved["exit_code"])is int and saved["exit_code"]==0
 assert saved["stdout_EOF"]is True and saved["stderr_EOF"]is True and saved["forced_cleanup"]is False
 assert not saved.get("timed_out")and"execution_error"not in saved
 assert saved["cleanup_errors"]==[]and saved["running_descendants_after_cleanup"]==[]and saved["terminated_process_groups"]==[]
 assert saved["termination_method"]=="exact-PID-starttime-and-pidfd-signals"
 streams={}
 for name in("stdout","stderr"):
  raw=read(directory/("runner."+name),dict(bytes=saved[name+"_bytes"],sha256=saved[name+"_sha256"]))
  streams[name]=fact(directory/("runner."+name))
  if name=="stderr":assert raw==b""
 table=supervisor.process_table()
 for row in saved["tracked_processes"]:
  now=table.get(row["pid"])
  assert now is None or now["start_ticks"]!=row["start_ticks"]or now["state"]in("Z","X")
 return dict(fact=fact(directory/"runner.json"),value=saved,streams=streams,stopped_exact_PID_incarnations=True)
def select_group(M,current,restored,expected,destination,role):
 roots=complete_roots(M["files"],expected);chosen=roots[0];root=restored/chosen
 assert members(root)==sorted(expected);rows=[]
 for name,e in sorted(expected.items()):
  key=chosen+"/"+name;original=M["files"][key];assert norm(original)==norm(e)
  raw=fixed(restored/key,e);before=fact(restored/key)
  assert current[key]["physical"]==before["physical"]and norm(current[key])==norm(e)
  put(destination/name,raw,int(original["physical"]["st_mode"])&0o777)
  rows.append(dict(role=role,relative_path=name,complete_retained_roots=roots,chosen_original_member=key,original_manifest_entry=original,retained_source_fact=before,current_source_fact=fact(destination/name)))
 assert members(destination)==sorted(expected)
 return rows,dict(role=role,source_roots=roots,selected_root=chosen,output=str(destination))

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("repository","input","input-sha256","retained-root","output"):ap.add_argument("--"+name,required=True)
 a=ap.parse_args()
 assert __debug__ and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 R=pathlib.Path(a.repository);T=pathlib.Path(a.retained_root);O=pathlib.Path(a.output)
 assert all(p.is_absolute()and str(p)==os.path.abspath(p)and not any(x.is_symlink()for x in(p,*p.parents))for p in(R,T,O))
 assert R.is_dir()and T.is_dir()and R!=T and pathlib.Path.cwd()==R
 assert not O.exists()and all(O!=p and O not in p.parents and p not in O.parents for p in(R,T))
 ip=pathlib.Path(a.input);assert ip==R/PREFIX/"recovery-input.json"
 ir=read(ip);assert pin(ir)["sha256"]==a.input_sha256;I=decode(ir)
 assert I["schema"]=="heptatorch.retained-r46.source-recovery-input.v1"and I["actual_native_execution_requested"]is False
 O.mkdir(parents=True,mode=0o700)
 report=dict(schema="heptatorch.retained-r46.source-recovery.v1",status="RUNNING",actual_HIA_compilation=False,actual_HIA_execution=False,historical_numerical_qualification_transferred=False,full_PyTorch_complete=False)
 try:
  own={}
  for e in I["files"]:
   name=rel(e["path"]);assert name not in own;raw=fixed(R/name,e);own[name]=raw
   if name.endswith(".py"):compile(raw,str(R/name),"exec",dont_inherit=True,optimize=0)
  assert pathlib.Path(__file__)==R/I["programs"]["recover"]["path"]
  assert identity(own[I["programs"]["recover"]["path"]])=={k:I["programs"]["recover"][k]for k in("bytes","sha256","blob_sha")}
  assert read(T/".git/HEAD")==(I["retained_commit"]+"\n").encode()
  retained={}
  for e in I["retained_files"]:
   name=rel(e["path"]);assert name not in retained;fixed(T/name,e);retained[name]=fact(T/name)
  index=decode(fixed(T/I["fixed"]["index"]["path"],I["fixed"]["index"]))
  C=decode(fixed(T/I["fixed"]["contract"]["path"],I["fixed"]["contract"]))
  assert C["after_source70"]==I["source70"]and len(I["source70"])==70
  assert C["after_client14"]==I["hardsigmoid_client14"]and len(I["hardsigmoid_client14"])==14
  assert index["archive"]==I["archive"]and index["manifest"]==I["manifest"]and len(index["parts"])==65
  assert index["files"]==I["complete_original_files"]==5771 and index["raw_bytes"]==I["complete_original_file_bytes"]==213102862
  assert index["unique_contents"]==I["complete_unique_contents"]==2708 and index["unique_bytes"]==I["complete_unique_content_bytes"]==136045862
  for row in index["parts"]:
   name=I["retained_prefix"]+rel(row["file"]);assert name in retained and norm(retained[name]["identity"])==row["encoded"]
  assert index["restore_entry"]==norm(I["fixed"]["restore"])
  python=pathlib.Path(sys.executable).resolve();read(python)
  invocation=dict(argv=sys.argv,cwd=str(R),interpreter=fact(python),python_version=sys.version,architecture=platform.machine(),isolated=True,no_site=True,no_bytecode=True,retained_checkout_head=fact(T/".git/HEAD"),input=fact(ip),old_development_interpreter=I["original_native_interpreter"],historical_interpreter_identity_is_not_claimed=True)
  save(O/"invocation.json",invocation);controls=selection_controls()
  sp=I["programs"]["supervisor"];supervisor=load(own[sp["path"]],R/sp["path"],"_retained_source_supervisor")
  restored_output=O/"original-restore";runner=O/"restore-process";runner.mkdir(mode=0o700)
  command=[str(python),"-I","-S","-B",str(T/I["fixed"]["restore"]["path"]),"--archive","public","--archive-index-sha256",I["fixed"]["index"]["sha256"],"--output",str(restored_output)]
  receipt=supervisor.execute(command,runner,I["retained_restore_timeout_seconds"],cwd=T,mirror_stderr=False)
  complete_receipt=stopped(supervisor,runner,receipt,command,I["retained_restore_timeout_seconds"])
  original=decode(read(restored_output/"REPORT.json"))
  assert original["schema"]=="heptatorch.complete-byte-evidence-restore.r46.v1"and original["status"]=="PASS_ACTUAL_COMPLETE_RESTORE"
  assert original["archive_group"]=="public"and original["archive"]==I["archive"]and original["manifest"]==I["manifest"]
  assert original["files"]==5771 and original["bytes"]==213102862
  for key in("all_raw_bytes_modes_and_membership_equal","all_original_physical_metadata_preserved_in_manifest","restored_physical_metadata_independently_measured","all_restored_files_nlink1","all_bound_input_and_restored_bytes_and9_fields_unchanged","original_failures_unmodified"):assert original[key]is True,key
  assert original["numerical_cases_reexecuted"]is False
  M=decode(fixed(restored_output/"ORIGINAL_FILES.json",I["manifest"]))
  current=decode(fixed(restored_output/"RESTORED_FILES.json",original["restored_files"]))
  assert original["restored_files"]["path"]==str(restored_output/"RESTORED_FILES.json")
  assert set(current)==set(M["files"])and len(current)==5771
  assert sum(e["bytes"]for e in current.values())==213102862 and all(norm(e)==norm(M["files"][name])for name,e in current.items())
  restored=restored_output/"restored";selected=[];groups=[]
  for role,expected,directory in(("source70",I["source70"],I["source_output_directory"]),("hardsigmoid-client14",I["hardsigmoid_client14"],I["client_output_directory"])):
   rows,group=select_group(M,current,restored,expected,O/rel(directory),role);selected.extend(rows);groups.append(group)
  for role,e in sorted(I["toolchain"].items()):
   assert norm(e)==C[role]
   aliases=sorted(name for name,row in M["files"].items()if norm(row)==norm(e));assert aliases,"complete fixed retained toolchain body"
   chosen=aliases[0];body=fixed(restored/chosen,e);before=fact(restored/chosen);assert before["physical"]==current[chosen]["physical"]
   target=O/rel(I["toolchain_output_directory"])/rel(e["file"]);put(target,body,0o755)
   selected.append(dict(role=role,relative_path=e["file"],complete_original_aliases=aliases,chosen_original_member=chosen,original_manifest_entry=M["files"][chosen],retained_source_fact=before,current_source_fact=fact(target)))
  assert len(selected)==86
  compiled=[]
  for row in selected:
   if row["relative_path"].endswith(".py"):
    path=pathlib.Path(row["current_source_fact"]["path"]);body=fixed(path,row["current_source_fact"]["identity"])
    compile(body,str(path),"exec",dont_inherit=True,optimize=0);compiled.append(fact(path))
  priority=[]
  for name in I["priority_source_paths"]:
   path=O/rel(I["source_output_directory"])/rel(name);fixed(path,I["source70"][name])
   priority.append(dict(relative_path=name,complete_original_source=fact(path)))
  stable()
  readback=save(O/"complete-current-readback.json",dict(schema="heptatorch.retained-r46.complete-current-readback.v1",files=dict(watch)))
  report.update(status="PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY",input=fact(ip),invocation=invocation,fixed_retained_git_inputs=retained,original_restore=dict(report=dict(fact=fact(restored_output/"REPORT.json"),value=original),manifest=fact(restored_output/"ORIGINAL_FILES.json"),restored_files=fact(restored_output/"RESTORED_FILES.json"),receipt=complete_receipt),selected_file_count=86,source70_count=70,hardsigmoid_client14_count=14,retained_toolchain_count=2,selected_rows=selected,complete_source_groups=groups,complete_current_readback=readback,complete_compiled_source_files=compiled,selector_controls=controls,selector_control_count=len(controls),priority_source_readback=priority,all_selected_bytes_and_physical_facts_rechecked=True,actual_original_restore_executed=True,retained_HIA_image_executed=False)
 except BaseException as error:
  report.update(status="FAIL_COMPLETE_RETAINED_CURRENT_SOURCE_PRESERVED",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 rp=save(O/"report.json",report)
 summary=dict(schema="heptatorch.retained-r46.source-recovery-summary.v1",status=report["status"],report=rp,source70_count=report.get("source70_count",0),hardsigmoid_client14_count=report.get("hardsigmoid_client14_count",0),retained_toolchain_count=report.get("retained_toolchain_count",0),selector_control_count=report.get("selector_control_count",0),actual_HIA_compilation=False,actual_HIA_execution=False,historical_numerical_qualification_transferred=False,error=report.get("error"))
 save(O/"summary.json",summary);print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
