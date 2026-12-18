#!/usr/bin/env python3
"""Finite actual-source and explicit synthetic boundary controls; no HIA or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,os,subprocess,sys,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 q=argparse.ArgumentParser(allow_abbrev=False)
 for x in ("package","parent-consumer","parent-prepared","source-package","successor-consumer","output"):q.add_argument("--"+x,type=Path,required=True)
 q.add_argument("--expected-lock-sha256",required=True);a=q.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);K=load(a.package/"custody.py","e891_control_custody")
 _,before=K.bootstrap(a.package,a.expected_lock_sha256)
 D=K.load(a.package/"derivation.py","e891_control_derivation");B=K.load(a.package/"build.py","e891_control_build");R=K.load(a.package/"binding.py","e891_control_binding")
 old={n:(a.parent_consumer/n).read_bytes() for n in ("custody.py","builder_adapter.py","binding.py")}
 old["build.py"]=(a.parent_prepared/"source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py").read_bytes()
 rows=[]
 def good(name,fn,scope="actual_fixed_source"):
  value=fn();rows.append(dict(name=name,result="PASS",scope=scope,observation=value));return value
 def bad(name,fn,scope="explicit_synthetic_boundary"):
  try:fn()
  except (AssertionError,ValueError,TypeError,FileNotFoundError,KeyError) as e:rows.append(dict(name=name,result="REJECTED",scope=scope,exception_type=type(e).__name__,exception=str(e)))
  else:raise AssertionError("mutation accepted: "+name)
 def derive():
  values={}
  for name,pair in (("custody",D.derive_custody(old["custody.py"])),("backend",D.derive_backend(old["build.py"],old["builder_adapter.py"])),("artifact",D.derive_artifact_reader(old["binding.py"]))):
   raw,proof=pair;compile(raw,name,"exec",dont_inherit=True,optimize=0);K.save(a.output/(name+".derived.py"),raw);values[name]=proof
  K.need((a.package/"custody.py").read_bytes()==(a.output/"custody.derived.py").read_bytes(),"whole generated custody")
  K.need(K.same(values["custody"],K.parse_json((a.package/"custody-inverse.json").read_bytes())),"whole saved custody proof")
  K.save(a.output/"complete-derivations.json",values);return values
 good("all three whole-source inverses and original complete helpers",derive)
 bad("changed old custody",lambda:D.derive_custody(old["custody.py"]+b"\n"))
 bad("changed old original builder",lambda:D.derive_backend(old["build.py"][:-1],old["builder_adapter.py"]))
 bad("changed old adapter",lambda:D.derive_backend(old["build.py"],old["builder_adapter.py"]+b"\n"))
 bad("changed old artifact reader",lambda:D.derive_artifact_reader(old["binding.py"][:-1]))
 for v in (True,False,0,-1,2,1.0):bad("strict edit count "+repr(v),lambda v=v:D.transform(b"old\n",[("old","new",v)]))
 bad("identity edit",lambda:D.transform(b"old\n",[("old","old",1)]))
 good("repeated exact edits and full inverse",lambda:D.transform(b"x x\n",[("x","long",2),("long long","done",1)])[1],"explicit_synthetic_boundary")
 lock=K.parse_json((a.package/"inputs.json").read_bytes())
 def changed_lock(field,value):
  p=a.output/("lock-"+field);p.mkdir()
  for n in lock["files"]:K.save(p/n,(a.package/n).read_bytes())
  v=copy.deepcopy(lock);v[field]=value;r=K.save(p/"inputs.json",v);return K.bootstrap(p,r["sha256"])
 for field,value in (("profile","SOURCE_DERIVED_FRESH_COLD_3478"),("schema","old"),("source_lock_sha256","0"*64),("parent_consumer_lock_sha256","0"*64),("successor_source_lock_sha256","0"*64)):
  bad("relocked wrong "+field,lambda field=field,value=value:changed_lock(field,value))
 bad("wrong caller lock",lambda:K.bootstrap(a.package,"0"*64))
 bad("duplicate JSON",lambda:K.parse_json(b'{"x":1,"x":2}'))
 bad("nonfinite JSON",lambda:K.parse_json(b'{"x":NaN}'))
 def types_():
  K.need(not K.same(True,1) and not K.same(1,1.0),"strict scalar types");return {"bool_int_distinct":True,"int_float_distinct":True}
 good("strict JSON scalar types",types_,"explicit_synthetic_boundary")
 p=a.output/"physical";p.mkdir();f=p/"ordinary";K.save(f,b"complete control input\n");_,record=K.read(f,mode=0o644)
 good("whole physical original control file",lambda:R.current_record(K,record,f),"actual_small_control_file")
 sy=p/"symlink";sy.symlink_to(f);bad("symlink rejected",lambda:K.read(sy),"actual_small_control_file")
 hard=p/"hard";os.link(f,hard);bad("hardlink rejected",lambda:K.read(f),"actual_small_control_file");hard.unlink()
 bad("whole hash mismatch",lambda:K.read(f,dict(bytes=record["bytes"],sha256="0"*64)),"actual_small_control_file")
 f.chmod(0o600);bad("wrong source mode",lambda:K.read(f,mode=0o644),"actual_small_control_file");f.chmod(0o644)
 new=p/"new";K.save(new,f.read_bytes());os.replace(new,f);bad("same-byte replacement inode",lambda:R.current_record(K,record,f),"actual_small_control_file")
 floors=[]
 for initial in (False,True):
  threshold=(21 if initial else 20)*(1<<30)
  for n in (0,threshold-1,threshold,threshold+1):
   v=B.disk_result(n,initial);K.need(v["passed"] is (n>=threshold) and v["required_free_bytes"]==threshold,"exact original floor");floors.append(v)
 good("all20GiB and21GiB exact boundary cells",lambda:floors,"synthetic_resource_measurements")
 for v in (True,False,-1,20.0,None):bad("strict resource "+repr(v),lambda v=v:B.disk_result(v,False))
 bad("strict initial bool",lambda:B.disk_result(21*(1<<30),1))
 ctx={"paths":{"parent_consumer":str(a.parent_consumer),"source_package":str(a.source_package),"prepared":str(a.parent_prepared),"successor_consumer":str(a.successor_consumer),"successor_prepared":str(a.output/"NOT_EXECUTED_successor"),"successor_module":str(a.output/"NOT_EXECUTED_module")},"parent_report_sha256":"1"*64,"successor_report_sha256":"2"*64,"consumer_lock_sha256":a.expected_lock_sha256}
 previous=K.load(a.parent_consumer/"build.py","original_exact_plan")
 expected=previous.command_plan(a.parent_prepared,a.source_package,a.output/"NOT_EXECUTED_cold","1"*64,K.PARENT_CONSUMER_LOCK,sys.executable)
 plan=B.command_plan(ctx,a.output/"NOT_EXECUTED_cold",sys.executable)
 def plans():
  for name in ("compose","partition","cold-native"):K.need(K.same(plan["commands"][name],expected["commands"][name]),"whole original native stage")
  K.need(K.same(plan["original_builder_argv"],expected["original_builder_argv"]) and plan["cwd"]==expected["cwd"],"all original argv/cwd")
  for phase in ("before","after"):
   row=plan["commands"]["source-"+phase]
   K.need(row["timeout_seconds"]==1200 and row["argv"][:4]==[sys.executable,"-I","-S","-B"] and "--verify" in row["argv"] and "--result-output" in row["argv"],"actual separate-process replay plan")
  return plan
 good("whole original3stage and isolated successor source CLI",plans,"plan_only_not_executed")
 report={"functions":3478,"units":30,"actual_admission_callees":193,"scope":"synthetic_only"}
 ctx["successor_report"]=report
 flags=("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete")
 val={"schema":"heptatorch.portable3478-int64.complete-source-replay.v1","status":"PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY","source":K.SOURCE,"parent_source":K.PARENT_SOURCE,"all_original_fields_and_physical_identities_equal":True,"complete_original_result":report,**{n:False for n in flags}}
 good("complete replay predicate",lambda:B.source_check(K,ctx,val),"explicit_synthetic_receipt")
 for name in flags:
  changed=copy.deepcopy(val);changed[name]=True
  bad("qualification pollution "+name,lambda changed=changed:B.source_check(K,ctx,changed))
 for name,v in (("schema","old"),("status","PASS"),("all_original_fields_and_physical_identities_equal",1),("source",K.PARENT_SOURCE),("complete_original_result",dict(report,functions=3478.0))):
  changed=copy.deepcopy(val);changed[name]=v
  bad("invalid full replay "+name,lambda changed=changed:B.source_check(K,ctx,changed))
 reader,proof=R.original_reader(K,a.parent_consumer,a.expected_lock_sha256)
 p=a.output/"synthetic-process";p.mkdir();argv=["/fixed/control-python","-I","-S","-B","/fixed/no-execution"]
 req={"argv":argv,"cwd":str(a.parent_prepared/"source/repository"),"timeout_seconds":1200}
 term={"argv":argv,"pid":12345,"exit_code":0,"stdout_EOF":True,"stderr_EOF":True,"timed_out":False,"stdout":pin(b""),"stderr":pin(b""),"elapsed_seconds":0.1}
 for n,v in (("request.json",req),("terminal.json",term),("stdout",b""),("stderr",b"")):K.save(p/n,v)
 read=lambda value:reader.process(K,p,argv,a.parent_prepared/"source/repository",1200,value)
 good("unchanged complete process reader",lambda:read(term),"synthetic_pid_never_executed")
 for name,v in (("exit_code",False),("exit_code",1),("pid",0),("pid",True),("stdout_EOF",False),("stderr_EOF",False),("timed_out",True)):
  changed=copy.deepcopy(term);changed[name]=v;(p/"terminal.json").write_bytes(K.json_bytes(changed))
  bad("original terminal "+name+"="+repr(v),lambda changed=changed:read(changed),"synthetic_pid_never_executed")
 (p/"terminal.json").write_bytes(K.json_bytes(term));(p/"stdout").write_bytes(b"changed")
 bad("whole process stream mismatch",lambda:read(term),"synthetic_pid_never_executed")
 children=[]
 for name in ("build.py","binding.py"):
  p=a.output/("help-"+name);p.mkdir();argv=[sys.executable,"-I","-S","-B",str(a.package/name),"--help"]
  K.save(p/"request.json",{"argv":argv,"cwd":str(a.output),"timeout_seconds":30})
  start=time.monotonic();child=subprocess.Popen(argv,cwd=a.output,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  stdout,stderr=child.communicate(timeout=30);K.save(p/"stdout",stdout);K.save(p/"stderr",stderr)
  r={"argv":argv,"pid":child.pid,"exit_code":child.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"elapsed_seconds":time.monotonic()-start,"HIA_or_Torch_or_build_started":False}
  K.save(p/"terminal.json",r);K.need(child.returncode==0 and not stderr and b"--expected-successor-report-sha256" in stdout,"complete actual CLI help")
  children.append(r)
 good("two actual isolated Python CLI help children",lambda:children,"actual_python_only")
 after=K.bootstrap(a.package,a.expected_lock_sha256)[1];K.need(K.same(before,after),"entire production closure unchanged")
 result={"schema":"heptatorch.e891.cold-source-controls.v1","status":"PASS_FINITE_SOURCE_AND_CUSTODY_CONTROLS_ONLY","profile":K.PROFILE,"positive_controls":sum(r["result"]=="PASS" for r in rows),"rejected_controls":sum(r["result"]=="REJECTED" for r in rows),"rows":rows,"production_inputs_before":before,"production_inputs_after":after,"whole_artifact_reader_inverse":proof,"actual_python_control_children":2,"actual_compiler_processes":0,"actual_native_application_processes":0,"Torch_executed":False,"full_successor_source_gate_executed":False,"native_cold_or_pair_qualified":False,"historical_qualification_transferred":False}
 K.save(a.output/"report.json",result);print(json.dumps({n:result[n] for n in ("status","positive_controls","rejected_controls","actual_python_control_children")}),flush=True)
if __name__=="__main__":main()

