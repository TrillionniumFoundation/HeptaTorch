#!/usr/bin/env python3
"""Verify the explicit complete supervisor-identity layer using unchanged actual462 reference bytes; no Torch/native execution."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,subprocess,sys,time,types,traceback
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
Q=R/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2"
N=B/"logsoftmax1257-original462-runtime-scoped-input-v2/native"
O=None
Q3=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v3")
ADAPTER_SHA="b575b0a5900bee46ec93f2edbb9add26400e7d9094860b942a9074130086065a"
PROFILE_SHA="4d8b069fcbb3a27dd14201e6fc6011ec08aedb4c2cdc8115291ba3bb71a564ba"
NEW_RUN_SHA="991a09845da977281d8f5e0ffb7ccd51111a87f290cab8925ef8c4136ce514d1"
CUSTODY=R/"tests/pinned_reference_custody.py";CUSTODY_SHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
RUN_SHA="67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760"
RUN_REL=Q.relative_to(R).as_posix()+"/run.py"
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(name,value):raw=value if type(value)is bytes else enc(value);p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def load(path,pin,name):
 raw=path.read_bytes();require(sha(raw)==pin,"complete original module pin")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,raw
def main():
 global O
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--expected-contract-sha256",required=True);args=parser.parse_args();O=args.output
 require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure source readback")
 O.mkdir(exist_ok=False);started=time.monotonic()
 q,run=load(Q/"run.py",RUN_SHA,"actual1257_failed_reference_runner")
 original,raw=load(CUSTODY,CUSTODY_SHA,"original_pinned_custody_for_explicit_identity_readback")
 original_read=original.read;original_globals=dict(original.__dict__)
 adapter,_=load(Q3/"custody_reader.py",ADAPTER_SHA,"explicit1257_production_custody_identity")
 profile,_=load(Q3/"source_profile.py",PROFILE_SHA,"explicit1257_production_source_identity")
 current,newrun=load(Q3/"run.py",NEW_RUN_SHA,"explicit1257_production_runtime")
 framework_inputs=q.Inputs();contract_bytes=framework_inputs.bind(Q3/"source-contract.json",args.expected_contract_sha256)
 c,parent,baseline,identity=profile.verify_framework(framework_inputs.bind)
 require(adapter.enc(c)==contract_bytes and identity["runtime_source_contract_sha256"]==args.expected_contract_sha256,
  "complete mandatory external contract and actual declared runtime")
 olddefs={n.name:ast.get_source_segment(run.decode(),n)for n in ast.parse(run).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 newdefs={n.name:ast.get_source_segment(newrun.decode(),n)for n in ast.parse(newrun).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 require(set(olddefs)==set(newdefs)and all(olddefs[n]==newdefs[n]for n in olddefs if n not in{"reference","qualify","main"}),
  "all other complete original functions including profile and physical Inputs unchanged")
 require(len(current.CASES)==462 and current.CASES==q.CASES and current.CASE_SHA256==q.CASE_SHA256,
  "all original462 literal cases and exact old case identity")
 inherited_started=time.monotonic()
 inherited_argv=[sys.executable,"-I","-S","-B",str(Q/"source_controls.py"),"--output",str(O/"parent117"),
  "--expected-contract-sha256",adapter.PARENT_CONTRACT,"--local-only"]
 inherited_process=subprocess.run(inherited_argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 save("parent117.stdout",inherited_process.stdout);save("parent117.stderr",inherited_process.stderr)
 inherited_receipt=dict(argv=inherited_argv,returncode=inherited_process.returncode,seconds=time.monotonic()-inherited_started,
  stdout_bytes=len(inherited_process.stdout),stdout_sha256=sha(inherited_process.stdout),
  stderr_bytes=len(inherited_process.stderr),stderr_sha256=sha(inherited_process.stderr))
 save("parent117-process.json",inherited_receipt)
 require(inherited_process.returncode==0 and inherited_process.stderr==b"","all original source controls actually completed")
 inherited=json.loads((O/"parent117/report.json").read_bytes())
 require(inherited["status"]=="PASS_ORIGINAL1257_RUNTIME_SCOPED_INPUT_LOCAL_SOURCE_ONLY"
  and inherited["all47_original_refusals"]is True and inherited["scoped_input_refusals"]==26
  and inherited["scoped_input_positives"]==3 and inherited["new_contract_refusals"]==34
  and inherited["new_whole_inverse_refusals"]==9 and inherited["new_actual_capture_refusals"]==1
  and inherited["profiles"]==[],"complete unchanged47+26+44 source refusals and3 positives; no extra800 run")
 reader_ast=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name=="read")
 lines=raw.decode().splitlines(keepends=True);body="".join(lines[reader_ast.lineno-1:reader_ast.end_lineno])
 edits=[
 ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))","parent_script==bind(repo/_declared_runner_relative,_declared_runner_sha256)"),
 ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))","parent['script']['path']==paths['repository']+'/'+_declared_runner_relative")]
 derived=body
 for before,after in edits:require(derived.count(before)==1,"one original full identity expression");derived=derived.replace(before,after)
 inverse=derived
 for before,after in reversed(edits):require(inverse.count(after)==1,"one derived identity expression");inverse=inverse.replace(after,before)
 require(inverse==body,"entire original read body inverse")
 transformed=raw.replace(body.encode(),derived.encode())
 require(transformed.count(derived.encode())==1 and transformed.replace(derived.encode(),body.encode())==raw,"entire original module inverse")
 def make_reader(relative=RUN_REL,pin=RUN_SHA):
  return adapter.derive_reader(original,raw,relative,pin)
 inputs=q.Inputs();report_raw=inputs.bind(N/"reference/report.json");reference=json.loads(report_raw)
 intent_raw=inputs.bind(N/"reference-execution/reference-intent.json","cc8183b6b56864affb78efc03371538a6da7c7bb4b5a302112ee958bade4c048")
 context_raw=inputs.bind(N/"reference/reference-custody/context.json","515bde754a93355487d8f5c60ae5a0e87b92f4b2aa84e8247e861bf5528babce")
 intent=json.loads(intent_raw);context=json.loads(context_raw);parent=intent["supervisor"]
 env=dict(original.__dict__,repo=R,script_relative="tests/forward_nograd/reference.py",paths=context["paths"],
  actual=context["initialized_process"],parent=parent,bind=inputs.bind,
  parent_python=inputs.bind(N/"reference-execution/supervisor-python.bin",parent["python"]["sha256"]),
  parent_script=inputs.bind(N/"reference-execution/supervisor-script.py",parent["script"]["sha256"]))
 check=next(n for n in ast.walk(reader_ast)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="require"
  and len(n.args)==2 and isinstance(n.args[1],ast.Constant)and n.args[1].value=="actual supervising Python process and complete runner executable/source entities")
 require(isinstance(check.args[0],ast.BoolOp)and isinstance(check.args[0].op,ast.And),"exact original conjunction")
 conjuncts=[]
 for n in check.args[0].values:
  expression=ast.get_source_segment(raw.decode(),n);value=eval(compile(ast.Expression(body=n),str(CUSTODY)+"::original-conjunct","eval"),env)
  conjuncts.append(dict(expression=expression,value=bool(value)))
 require([x["expression"]for x in conjuncts if not x["value"]]==[x[0]for x in edits],"only the exact two fixed old runner identities differ")
 try:original.read(R,N/"reference",N/"reference-execution",reference,inputs.bind,"tests/forward_nograd/reference.py",False)
 except ValueError as e:require(str(e)=="actual supervising Python process and complete runner executable/source entities","same actual original failure")
 else:raise AssertionError("original wrong-role reader unexpectedly accepted")
 fn=make_reader()
 proof=fn(R,N/"reference",N/"reference-execution",reference,inputs.bind,"tests/forward_nograd/reference.py",False)
 require(proof["installed_wheel_members_verified"]==12567 and all(proof["original_checks"].values())and len(proof["original_checks"])==11,"complete actual original custody gates")
 # Execute the entire unchanged reference function with one explicitly declared reader-role substitution.
 # All report/case/blob predicates remain the original function code; no current source object is modified.
 old_module=q.module;replacement_count=[]
 def explicit_module(path,name,bind):
  if Path(path)==CUSTODY and name=="forward_nograd_reference_custody_reader":
   bind(CUSTODY,CUSTODY_SHA);replacement_count.append(name);return types.SimpleNamespace(read=fn,source_files=original.source_files)
  return old_module(path,name,bind)
 ref_env=dict(q.reference.__globals__,module=explicit_module)
 copied_reference=types.FunctionType(q.reference.__code__,ref_env,q.reference.__name__,q.reference.__defaults__,q.reference.__closure__)
 complete=copied_reference(R,N/"reference",N/"reference-execution",inputs,False)
 require(replacement_count==["forward_nograd_reference_custody_reader"]and complete["custody"]==proof
  and complete["report"]==reference and len(reference["rows"])==462 and q.module is old_module,"whole original462 reference function passed without changing source objects")
 refusals=[]
 def refused(label,action):
  try:action()
  except(ValueError,AssertionError,KeyError,TypeError,FileNotFoundError)as e:refusals.append(dict(label=label,error_type=type(e).__name__,error=str(e)));return
  raise AssertionError("missing actual refusal "+label)
 refused("wrong complete runner SHA",lambda:make_reader(pin="0"*64)(R,N/"reference",N/"reference-execution",reference,inputs.bind,"tests/forward_nograd/reference.py",False))
 refused("wrong declared runner path",lambda:make_reader(relative="tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v1/run.py",pin="1660976035cd7330ac8d9b4634cec0d51f0796d1ba4ab3f50c54ba74039a2cbc")(R,N/"reference",N/"reference-execution",reference,inputs.bind,"tests/forward_nograd/reference.py",False))
 for label,relative in[("absolute runner","/tmp/run.py"),("parent escape","tools/current_runtime/../run.py"),("wrong role","tests/forward_nograd/run.py")]:
  refused(label,lambda relative=relative:make_reader(relative=relative))
 def changed_bind(target,value):
  def bind(path,pin=None):
   raw=inputs.bind(path,pin)
   if Path(path)==target:
    raw=enc(value)
    require(pin is None or sha(raw)==pin,"complete expected digest unchanged under negative mutation")
   return raw
  return bind
 def check_bad(label,target,value):
  refused(label,lambda:fn(R,N/"reference",N/"reference-execution",reference,changed_bind(target,value),"tests/forward_nograd/reference.py",False))
 for field,value in[("schema","unknown"),("name","unknown"),("environment",{}),("pid",parent["pid"]+1),("ppid",0)]:
  bad=copy.deepcopy(intent);bad["supervisor"][field]=value;check_bad("actual supervisor "+field,N/"reference-execution/reference-intent.json",bad)
 for field,value in[("bytes",parent["python"]["bytes"]+1),("mode",0),("sha256","0"*64)]:
  bad=copy.deepcopy(intent);bad["supervisor"]["python"][field]=value;check_bad("actual complete Python "+field,N/"reference-execution/reference-intent.json",bad)
 for field,value in[("bytes",parent["script"]["bytes"]+1),("path",str(R/"tests/forward_nograd/run.py")),("sha256","0"*64)]:
  bad=copy.deepcopy(intent);bad["supervisor"]["script"][field]=value;check_bad("actual complete runner "+field,N/"reference-execution/reference-intent.json",bad)
 bad=copy.deepcopy(intent);bad["supervisor"]["flags"]["optimize"]=1;check_bad("optimized supervisor",N/"reference-execution/reference-intent.json",bad)
 for field,value in[("timeout_seconds",301),("started",True),("stdout_EOF",True),("stderr_EOF",True),("cwd","/tmp")]:
  bad=copy.deepcopy(intent);bad[field]=value;check_bad("actual reference intent "+field,N/"reference-execution/reference-intent.json",bad)
 for field,value in[("sha256","0"*64),("path",str(Q/"custody_reader.py"))]:
  bad=copy.deepcopy(context);bad["helper"][field]=value;check_bad("actual original reference helper "+field,N/"reference/reference-custody/context.json",bad)
 bad=copy.deepcopy(context);bad["initialized_process"]["environment"]["ATEN_CPU_CAPABILITY"]="default"
 check_bad("wrong actual reference CPU capability",N/"reference/reference-custody/context.json",bad)
 identity_refusals_before_contract=len(refusals)
 require(identity_refusals_before_contract==25,"all25 original explicit physical identity refusals")
 for key,value in[
 ("schema","unknown"),("source_sha256","0"*64),("functions",1255),("functions",True),("build_sha256","0"*64),
 ("native_sha256","0"*64),("canonical800_sha256","0"*64),("parent_runtime_directory","/wrong"),
 ("parent_runtime_contract_sha256","0"*64),("parent_runtime_profile_sha256","0"*64),("parent_runtime_run_sha256","0"*64),
 ("reference_custody_path","/wrong"),("reference_custody_sha256","0"*64),("runner_relative",RUN_REL),
 ("original_cases",461),("original_actual_autograd_cases",242),("original_protocol_controls",36),
 ("original_allocation_recoveries",2),("original_native_sessions",464),("whole_runtime_timeout_seconds",1801),
 ("reference_timeout_seconds",301),("independent_complete_source_recomputations",1),("source_proof_results_cached",True),
 ("cross_profile_input_cache",True),("source_admission_moved_outside_runtime_deadline",True),("original_reference_modified",True),
 ("native_execution_performed",True),("native_qualification_transferred",True),("full_pytorch_rewrite_complete",True),
 ("publication_scope","PASS_NATIVE")]:
  bad=copy.deepcopy(c);bad[key]=value;refused("new contract "+key+" "+repr(value),lambda bad=bad:adapter.validate_contract(bad))
 bad=copy.deepcopy(c);del bad["runner_relative"];refused("missing declared runner role",lambda:adapter.validate_contract(bad))
 bad=copy.deepcopy(c);bad["unknown"]=False;refused("unknown contract role",lambda:adapter.validate_contract(bad))
 bad=copy.deepcopy(c);del bad["local_inputs"]["custody_reader.py"];refused("missing complete custody source",lambda:adapter.validate_contract(bad))
 bad=copy.deepcopy(c);bad["local_inputs"]["run.py"]="short";refused("malformed complete runner source",lambda:adapter.validate_contract(bad))
 bad=copy.deepcopy(c);bad["local_inputs"]["origin/pinned_reference_custody.py"]="0"*64
 refused("changed original full reference helper",lambda:adapter.validate_contract(bad))
 contract_refusals=len(refusals)-identity_refusals_before_contract
 refused("new production identity must reject the actual old supervisor",lambda:adapter.read(original,R,N/"reference",N/"reference-execution",
  reference,framework_inputs.bind,"tests/forward_nograd/reference.py",False,identity))
 for field,value in[("runtime_source_contract_sha256","0"*64),("runner_sha256","0"*64),("runner_relative",RUN_REL),
 ("reference_custody_sha256","0"*64),("original_module_or_function_modified",True)]:
  bad=copy.deepcopy(identity);bad[field]=value
  refused("complete production declaration "+field,lambda bad=bad:adapter.read(original,R,N/"reference",N/"reference-execution",
   reference,framework_inputs.bind,"tests/forward_nograd/reference.py",False,bad))
 bad=copy.deepcopy(identity);bad["extra"]=True
 refused("unknown production declaration field",lambda:adapter.read(original,R,N/"reference",N/"reference-execution",
  reference,framework_inputs.bind,"tests/forward_nograd/reference.py",False,bad))
 refused("exploratory production reference forbidden",lambda:adapter.read(original,R,N/"reference",N/"reference-execution",
  reference,framework_inputs.bind,"tests/forward_nograd/reference.py",True,identity))
 record=adapter.decode(framework_inputs.bind(Q3/"run-derivation.json"))
 refused("changed entire production runner inverse",lambda:adapter.inverse(newrun+b"\n",run,record))
 bad=copy.deepcopy(record);bad["edits"].pop()
 refused("omitted complete runner inverse anchor",lambda:adapter.inverse(newrun,run,bad))
 bad=copy.deepcopy(record);bad["edits"][0]["new"]+="#unrecognized"
 refused("changed complete runner inverse anchor",lambda:adapter.inverse(newrun,run,bad))
 framework_inputs.finish();save("complete-framework-input-manifest.json",framework_inputs.files)
 save("actual-runtime-identity.json",identity)
 inputs.finish()
 require(original.read is original_read and q.module is old_module and all(original.__dict__[k]is v for k,v in original_globals.items()),"all original source objects remain unmodified")
 derivation=dict(schema="heptatorch.explicit-reference-supervisor-full-read-identity.v1",original_module_path=str(CUSTODY),
  original_module_sha256=CUSTODY_SHA,original_body_sha256=sha(body.encode()),derived_body_sha256=sha(derived.encode()),
  whole_transformed_module_sha256=sha(transformed),edits=[dict(before=b,after=a,count=1)for b,a in edits],
  complete_body_inverse=True,complete_module_inverse=True,original_source_object_modified=False,
  explicit_expected_runner_relative=RUN_REL,explicit_expected_runner_sha256=RUN_SHA)
 save("original-read.py",body.encode());save("derived-read.py",derived.encode());save("derivation.json",derivation)
 save("original-conjuncts.json",conjuncts);save("complete-original-custody-proof.json",proof);save("complete-input-manifest.json",inputs.files)
 result=dict(status="PASS_ORIGINAL1257_EXPLICIT_SUPERVISOR_IDENTITY_SOURCE_ONLY",cases=462,
  runtime_source_contract_sha256=args.expected_contract_sha256,source_sha256=adapter.SOURCE,
  parent_refusals=117,parent_positive_controls=3,original_identity_refusals=identity_refusals_before_contract,
  new_contract_refusals=contract_refusals,new_production_refusals=len(refusals)-identity_refusals_before_contract-contract_refusals,
  whole_original_runner_inverse=True,original_runtime_budget=1800,original_reference_budget=300,
  source_admission_moved_outside_runtime_deadline=False,complete_framework_inputs=len(framework_inputs.files),
  complete_framework_input_manifest_sha256=sha(enc(framework_inputs.files)),
  original_reference_report_sha256=sha(report_raw),actual_original_false_conjuncts=2,original_conjuncts=len(conjuncts),
  original_eleven_checks_passed=11,official_installed_members_verified=12567,actual_identity_refusals=len(refusals),refusals=refusals,
  complete_original_reference_function_code_unchanged=True,complete_original_read_body_inverse=True,
  complete_original_module_inverse=True,all_actual_reference_inputs_unchanged=True,physical_input_records=len(inputs.files),
  complete_input_manifest_sha256=sha(enc(inputs.files)),complete_original_custody_proof_sha256=sha(enc(proof)),
  derivation_sha256=sha(enc(derivation)),source_objects_unchanged=True,native_executed=False,Torch_executed=False,
  source_800_recomputed=False,runtime_qualification_granted=False,seconds=time.monotonic()-started)
 save("report.json",result);print(json.dumps({k:result[k]for k in("status","cases","actual_original_false_conjuncts","actual_identity_refusals","physical_input_records","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as e:
  if O.is_dir():save("failure.json",dict(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),native_executed=False,Torch_executed=False))
  raise
