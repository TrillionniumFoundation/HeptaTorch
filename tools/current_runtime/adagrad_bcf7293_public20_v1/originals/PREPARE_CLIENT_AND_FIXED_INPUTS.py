#!/usr/bin/env python3
"""Freeze original Adagrad20 controls, reference and composed client without executing tensor code."""
import argparse,ast,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=B/"precision/adagrad-public-f32-v1"
CONTROLS=B/"precision/adagrad-native20-prepared-v2/controls"
COMPOSED=B/"root-composed-alpha-v1/actual/restored/client"
DELTA=B/"precision/composed-alpha-full65-ci-v1/frozen/COMPLETE113_DELTA.json"
DELTA_PIN=(213022,"b115afc436480042c1b33f253e9c2964aa165d2755375bf4b3d3ab06f4ec8985")
OLD_OPTIM=(77541,"3b0dfdb8c59137bde716645733107dae50fb4a05e1d50159ad9e657f63f0a709")
NEW_OPTIM=(77788,"821a8bbe14f31c730d0312972ca4844ebe7356ed5ee9bb68209f664414aaa3c8")
CONTROL_PINS={
"CHECK_NATIVE_ADAGRAD20.v1.py":(22129,"5dfaeb912163893102561821bc6bf36eb0266a89600467642bb7f21b2be1be4f"),
"RUN_NATIVE_ADAGRAD20_ONCE.v2.py":(4523,"2edb854f55a94155e70327874083be3c3ce5efee8ab740dc11384659c0a14556"),
"READ_COMPLETE_ADAGRAD_NATIVE_BINDING.v1.py":(12642,"f171c652d089904272f6c8968ab1fc578b772fa79218fb550cb5cf1fe0e286dd"),
"PROC_EXIT_PIPE_SUPERVISOR.v3.py":(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"),
"PROC_EXIT_NATIVE_HELPERS.v2.py":(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"),
"ADAGRAD_SCENARIOS.v1.py":(6220,"0ec679df8c6311df6006202e9379a55021218c380f58bcbbabdc8b1dfc0ed3d5")}
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique source")
 return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def read(p,w=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute original")
 s=version(p);b=p.read_bytes();need(s==version(p),"entire original physical identity")
 h=pin(b)
 if w is not None:need((h["bytes"],h["sha256"])==w,"whole exact original "+str(p))
 row={"path":str(p),"content":h,"physical_decimal_strings":s}
 if str(p)in WATCH:need(WATCH[str(p)]==row,"same original input on every read")
 WATCH[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
 return{"path":str(p),"content":pin(b)}
def same_ast(a,b):return ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();r={"status":"FAIL","native_executed":False,"Torch_reexecuted":False,"HIA_VM_executed":False,"input_cases_changed":False}
 try:
  delta=json.loads(read(DELTA,DELTA_PIN));declared={x["path"][7:]:x for x in delta["unchanged_public_client"]};need(len(declared)==15,"root all14 plus FILES census")
  cb=read(COMPOSED/"FILES.json",(declared["FILES.json"]["bytes"],declared["FILES.json"]["sha256"]));cm=json.loads(cb);need(len(cm)==14,"exact root14")
  need({p.name for p in(COMPOSED/"heptatorch").glob("*.py")}==set(cm),"complete current public client membership")
  previous=json.loads(read(OLD/"client-candidate-v1/CLIENT14_MANIFEST.json",(1787,"5f475a5a1c302919e9161f505397efb1e8d9a040c062fb29d884fa0b771f4753")))
  files=[];saved={}
  for name,p in sorted(cm.items()):
   new=read(COMPOSED/"heptatorch"/name,(p["bytes"],p["sha256"]));need(pin(new)==p=={k:declared["heptatorch/"+name][k]for k in("bytes","sha256","git_blob_sha")},"entire declared public client role")
   old=read(OLD/"client-candidate-v1/client/heptatorch"/name,(previous[name]["bytes"],previous[name]["sha256"]))
   if name!="optim.py":need(old==new,"all13 ordinary client files byte-identical")
   else:saved={"old":old,"new":new}
   ast.parse(new);compile(new,name,"exec",dont_inherit=True,optimize=0);files.append({"name":name,"before":pin(old),"after":pin(new),"entire_bytes_same":old==new})
   put(a.output/"client/heptatorch"/name,new)
  old,new=saved["old"],saved["new"];need((len(old),pin(old)["sha256"])==OLD_OPTIM and(len(new),pin(new)["sha256"])==NEW_OPTIM,"complete original/current optim")
  before,after=ast.parse(old),ast.parse(new);oi={x.name:x for x in before.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))};ni={x.name:x for x in after.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
  need(oi.keys()==ni.keys(),"all optim top-level declarations retained")
  changed=[n for n in oi if not same_ast(oi[n],ni[n])];need(changed==["Adam","AdamW"],"only previously composed unrelated Adam paths differ")
  need(same_ast(ast.Module(body=[n for n in before.body if not isinstance(n,ast.ClassDef)],type_ignores=[]),ast.Module(body=[n for n in after.body if not isinstance(n,ast.ClassDef)],type_ignores=[])),"all module globals/imports/functions unchanged")
  class_old=ast.get_source_segment(old.decode(),oi["Adagrad"]);class_new=ast.get_source_segment(new.decode(),ni["Adagrad"])
  need(class_old==class_new and not any(isinstance(x,ast.Name)and x.id in("Adam","AdamW")for x in ast.walk(ni["Adagrad"])),"entire independent Adagrad body bytes unchanged")
  relation={"schema":"heptatorch.adagrad20.composed-client.whole-source-relation.v1","client14":files,"before_optim":{"text":old.decode(),**pin(old)},"after_optim":{"text":new.decode(),**pin(new)},"only_changed_AST_classes":changed,"entire_Adagrad_body":class_new,"all_other_top_declarations_equal":True,"all_nonclass_module_statements_equal":True,"Adagrad_references_Adam_or_AdamW":False,"native_executed":False}
  put(a.output/"COMPLETE_CLIENT_RELATION.json",enc(relation));manifest=enc({name:{"bytes":p["bytes"],"sha256":p["sha256"]}for name,p in sorted(cm.items())});put(a.output/"CLIENT14_MANIFEST.json",manifest);put(a.output/"ROOT_CLIENT_FILES.json",cb)
  controls=[]
  for name,w in CONTROL_PINS.items():
   b=read(CONTROLS/name,w);ast.parse(b);compile(b,name,"exec",dont_inherit=True,optimize=0);controls.append(put(a.output/"original-controls"/name,b))
  inputs=(("PLAN.json",OLD/"PREDECLARED_ADAGRAD20.json",(48903,"2309633184a8c78e11fd3bd8465032b00d2eb945367934d681e51f12195a4e9e")),("FIXED_REFERENCE_REPORT.json",OLD/"actual-reference20-v1/result/REPORT.json",(1454466,"4ad4d27e520bfc59ca55dac60c6b67a0dbaaefe51723cd65bd9bc9bb3d50b8dc")),("FIXED_REFERENCE_TERMINAL.json",OLD/"reference20-process-v1/TERMINAL.json",(2243,"dc50391622f3ed5cf821f0c9d413c99c07e560b7e33f2896f0d04d466534cfb7")))
  fixed={}
  for name,p,w in inputs:fixed[name]=read(p,w);put(a.output/"fixed"/name,fixed[name])
  plan=json.loads(fixed["PLAN.json"]);ref=json.loads(fixed["FIXED_REFERENCE_REPORT.json"]);term=json.loads(fixed["FIXED_REFERENCE_TERMINAL.json"])
  need(len(plan["cases"])==20 and plan["expected_stages"]==180 and ref["status"]=="PASS_COMPLETE_FIXED_TORCH_ADAGRAD20_180_OBSERVATIONS"and ref["completed_cases"]==20 and ref["observed_stages"]==180,"unchanged complete actual20 reference")
  need(term["exit_code"]==0 and term["stdout_EOF"]is True and term["stderr_EOF"]is True,"actual completed old reference terminal")
  for n,x in enumerate(ref["cases"]):need(x["case"]==plan["cases"][n]["case"]and x["name"]==plan["cases"][n]["name"]and x["stages_observed"]==9 and len(x["stages"])==9,"each exact ordinary nine-stage case")
  for p,w in list(WATCH.items()):need(read(Path(p),(w["content"]["bytes"],w["content"]["sha256"]))is not None and WATCH[p]==w,"all whole original inputs rechecked")
  elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,"original full preparation budget")
  r.update(status="PASS_FIXED_ADAGRAD20_REFERENCE_AND_ROOT_CLIENT14_SOURCE_ONLY",client_manifest=pin(manifest),client_source_relation=pin(enc(relation)),client14=files,controls=controls,fixed={n:pin(b)for n,b in fixed.items()},inputs=list(WATCH.values()),all_original_inputs_unchanged=True,CPU_seconds=used,wall_seconds=elapsed,limits={"CPU":10,"wall":15,"outer":20,"AS":268435456,"nice":19},application_execution_not_started=True)
 except BaseException as e:r.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 finally:signal.alarm(0);put(a.output/"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","error")},sort_keys=True),flush=True)
 return 0 if r["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
