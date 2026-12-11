#!/usr/bin/env python3
"""Read actual failed1257 reference custody with an explicit complete runner-identity derivation; execute no Torch/native."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys,time,types,traceback
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
Q=R/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2"
N=B/"logsoftmax1257-original462-runtime-scoped-input-v2/native"
O=B/"logsoftmax1257-reference-supervisor-identity-readback-v1"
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
 require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure source readback")
 O.mkdir(exist_ok=False);started=time.monotonic()
 q,run=load(Q/"run.py",RUN_SHA,"actual1257_failed_reference_runner")
 original,raw=load(CUSTODY,CUSTODY_SHA,"original_pinned_custody_for_explicit_identity_readback")
 original_read=original.read;original_globals=dict(original.__dict__)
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
  require(type(relative)is str and type(pin)is str and len(pin)==64 and all(c in"0123456789abcdef"for c in pin),"explicit identity types")
  path=PurePosixPath(relative)
  require(not path.is_absolute()and str(path)==relative and ".."not in path.parts and relative.startswith("tools/current_runtime/")and relative.endswith("/run.py"),"explicit bounded producer role")
  env=dict(original.__dict__,_declared_runner_relative=relative,_declared_runner_sha256=pin)
  exec(compile(derived,str(Path(__file__).resolve())+"::whole-derived-custody-read","exec",dont_inherit=True,optimize=0),env)
  require(original.read is original_read and all(original.__dict__[k]is v for k,v in original_globals.items()),"original custody object and namespace unchanged")
  return env["read"]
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
 inputs.finish()
 require(original.read is original_read and q.module is old_module and all(original.__dict__[k]is v for k,v in original_globals.items()),"all original source objects remain unmodified")
 derivation=dict(schema="heptatorch.explicit-reference-supervisor-full-read-identity.v1",original_module_path=str(CUSTODY),
  original_module_sha256=CUSTODY_SHA,original_body_sha256=sha(body.encode()),derived_body_sha256=sha(derived.encode()),
  whole_transformed_module_sha256=sha(transformed),edits=[dict(before=b,after=a,count=1)for b,a in edits],
  complete_body_inverse=True,complete_module_inverse=True,original_source_object_modified=False,
  explicit_expected_runner_relative=RUN_REL,explicit_expected_runner_sha256=RUN_SHA)
 save("original-read.py",body.encode());save("derived-read.py",derived.encode());save("derivation.json",derivation)
 save("original-conjuncts.json",conjuncts);save("complete-original-custody-proof.json",proof);save("complete-input-manifest.json",inputs.files)
 result=dict(status="PASS_ACTUAL462_REFERENCE_FULL_CUSTODY_AND_EXPLICIT_RUNNER_IDENTITY_ONLY",cases=462,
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
