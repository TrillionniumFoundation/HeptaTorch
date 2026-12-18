#!/usr/bin/env python3
"""Actual process-state controls with a synthetic backend; no compiler or native run."""
import argparse,ast,copy,hashlib,importlib.util,json,os,sys,types
from pathlib import Path
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s)
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def current_mask():
 x=os.umask(0);os.umask(x);return x
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("package","old","output"):parser.add_argument("--"+n,type=Path,required=True)
 parser.add_argument("--expected-lock-sha256",required=True);a=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 K=load(a.package/"custody.py","mode_cold_custody")
 _,before=K.bootstrap(a.package,a.expected_lock_sha256)
 B=K.load(a.package/"build.py","mode_cold_build");R=K.load(a.package/"binding.py","mode_cold_binding")
 a.output.mkdir(exist_ok=False);positive=[];negative=[]
 def good(name,value):positive.append({"name":name,"passed":True,"evidence":value})
 def reject(name,call,wanted):
  try:call()
  except BaseException as exc:
   K.need(wanted in str(exc),"intended rejection: "+name+": "+repr(exc))
   negative.append({"name":name,"exception":type(exc).__name__,"message":str(exc),"expected_gate":wanted})
  else:raise AssertionError("accepted mutation: "+name)
 for name,changed,added in (("build.py",{"preflight","execute"},{"run_backend"}),("binding.py",{"bind"},{"check_creation_receipt"}),("custody.py",set(),set()),("derivation.py",{"derive_custody"},set())):
  old=(a.old/name).read_bytes();new=(a.package/name).read_bytes();x,y=functions(old),functions(new)
  K.need(set(y)==set(x)|added and {n for n in x if x[n]!=y[n]}==changed,"exact entire Python helper bodies")
  good("complete unchanged helper population "+name,{"changed":sorted(changed),"added":sorted(added),"unchanged":sorted(set(x)-changed)})
 K.need(K.same(B.CREATION_POLICY,{"file_creation_umask":18,"scope":"dedicated_cold_backend_process","restore_original_in_finally":True}),"whole fixed creation policy")
 good("exact fixed plan and build policy",B.CREATION_POLICY)
 original_mask=current_mask();original_argv=sys.argv;receipts=[]
 try:
  for index,value in enumerate((0o000,0o022,0o027,0o077)):
   os.umask(value);argv=["synthetic-original-builder","--fixture",str(index)];p=a.output/("created-%02d"%index)
   observed={}
   def backend():
    K.need(sys.argv is argv and current_mask()==0o022,"actual backend argv and creation mask")
    p.write_bytes(b"complete actual creation-boundary control\n")
    observed.update(K.read(p,mode=0o644)[1])
   receipt=B.run_backend(K,types.SimpleNamespace(main=backend),argv)
   K.need(current_mask()==value and sys.argv is original_argv,"actual caller state restored on success")
   R.check_creation_receipt(K,receipt);K.save(a.output/("creation-receipt-%02d.json"%index),receipt)
   receipts.append(receipt)
   good("actual state boundary with parent mask "+oct(value),{"receipt":receipt,"created_file":observed})
  for index,kind in enumerate((RuntimeError,SystemExit,KeyboardInterrupt)):
   os.umask(0o077);argv=["synthetic-raising-backend",kind.__name__]
   def raising(kind=kind):
    K.need(current_mask()==0o022 and sys.argv is argv,"actual failure boundary reached")
    raise kind("preserved original backend failure")
   reject("original "+kind.__name__+" preserved",lambda:B.run_backend(K,types.SimpleNamespace(main=raising),argv),"preserved original backend failure")
   K.need(current_mask()==0o077 and sys.argv is original_argv,"caller state restored on actual exception")
   good("actual finally restoration "+kind.__name__,{"restored_umask":current_mask(),"original_argv_object":True})
  os.umask(0o027)
  def unexpected_mode():
   os.umask(0o077)
  reject("backend cannot change fixed creation policy",lambda:B.run_backend(K,types.SimpleNamespace(main=unexpected_mode),["synthetic-mask-mutation"]),"actual dedicated creation policy")
  K.need(current_mask()==0o027 and sys.argv is original_argv,"unexpected-mode rejection still restores original state")
  good("unexpected backend mask change restores parent before rejection",{"restored_umask":current_mask(),"original_argv_object":True})
 finally:
  os.umask(original_mask);sys.argv=original_argv
 K.need(current_mask()==original_mask and sys.argv is original_argv,"complete finite control leaves caller state unchanged")
 original=receipts[-1]
 for key,values,wanted in (
  ("requested_umask",(True,False,18.0,0o077,None),"exact creation mask"),
  ("mask_before_restore",(True,18.0,0o077,None),"exact creation mask"),
  ("inherited_umask",(True,-1,512,63.0,None),"actual original process umask"),
  ("observed_restored_umask",(True,63.0,0o022,None),"actual restored original umask"),
  ("original_argv_restored",(False,1,None),"original argv restored"),
  ("backend_returned_normally",(False,1,None),"original argv restored"),
  ("schema",("old",""),"creation receipt schema")):
  for value in values:
   changed=copy.deepcopy(original);changed[key]=value
   reject(key+"="+repr(value),lambda changed=changed:R.check_creation_receipt(K,changed),wanted)
 for key in original:
  changed=copy.deepcopy(original);changed.pop(key)
  reject("missing full receipt field "+key,lambda changed=changed:R.check_creation_receipt(K,changed),"complete dedicated process creation receipt")
 changed=copy.deepcopy(original);changed["unbound"]=1
 reject("extra unbound receipt field",lambda:R.check_creation_receipt(K,changed),"complete dedicated process creation receipt")
 after=K.bootstrap(a.package,a.expected_lock_sha256)[1]
 K.need(K.same(before,after),"all complete production bytes, mode and physical identities unchanged")
 result={"schema":"heptatorch.e891.cold-creation-mode.finite-controls.v1","status":"PASS_FINITE_COLD_CREATION_POLICY_AND_RESTORATION_ONLY","positive_count":len(positive),"rejection_count":len(negative),"positive_controls":positive,"rejection_controls":negative,"production_inputs_before":before,"production_inputs_after":after,"actual_ordinary_subprocesses":0,"actual_compiler_processes":0,"actual_native_application_processes":0,"synthetic_backend_substituted":True,"process_umask_restoration_actually_executed":True,"original_source_stage_or_native_recipe_executed":False,"whole_source_gate_executed":False,"runtime_qualified":False}
 K.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","positive_count","rejection_count","actual_ordinary_subprocesses")},sort_keys=True),flush=True)
if __name__=="__main__":main()
