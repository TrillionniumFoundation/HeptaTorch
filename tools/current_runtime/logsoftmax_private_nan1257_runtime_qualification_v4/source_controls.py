#!/usr/bin/env python3
"""Run all inherited source controls and explicit two-literal fixture/refusal controls; no native/Torch."""
import argparse,ast,copy,hashlib,json,struct,subprocess,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
PARENT=R/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v3"
ADAPTER="90faf5230da5feb75d51e97ad979090142619a6a2d56ae3d635cf4f6b9e1c358"
RUN="45355325128cc20327d04612bc88bf837cbe51f1e281cca334267fbeb122e59a"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,s):
 if not ok:raise ValueError(s)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(x if type(x)is bytes else enc(x))
def load(path,pin,name):
 raw=path.read_bytes();need(sha(raw)==pin,"complete declared source "+str(path))
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--expected-contract-sha256",required=True)
 ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure source flags")
 out=args.output;out.mkdir(exist_ok=False);started=time.monotonic()
 adapter=load(HERE/"fixture_adapter.py",ADAPTER,"explicit1257_fixture_production_adapter")
 runtime=load(HERE/"run.py",RUN,"explicit1257_fixture_runtime_for_source_check")
 inputs=runtime.Inputs();c,identity,fixture,parent,files=adapter.framework(inputs.bind,args.expected_contract_sha256)
 need(c["local_inputs"]["run.py"]==RUN and len(runtime.CASES)==462,"same original case census")
 argv=[sys.executable,"-I","-S","-B",str(PARENT/"source_controls.py"),"--expected-contract-sha256",adapter.PARENT_CONTRACT,
 "--output",str(out/"parent188")]
 tick=time.monotonic();process=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 emit(out/"parent188.stdout",process.stdout);emit(out/"parent188.stderr",process.stderr)
 receipt=dict(argv=argv,returncode=process.returncode,seconds=time.monotonic()-tick,stdout_bytes=len(process.stdout),
 stdout_sha256=sha(process.stdout),stderr_bytes=len(process.stderr),stderr_sha256=sha(process.stderr))
 emit(out/"parent188-process.json",receipt)
 need(process.returncode==0 and process.stderr==b"","all188 original source refusals actually pass")
 inherited=json.loads((out/"parent188/report.json").read_bytes())
 need(inherited["status"]=="PASS_ORIGINAL1257_EXPLICIT_SUPERVISOR_IDENTITY_SOURCE_ONLY"
 and inherited["parent_refusals"]==117 and inherited["actual_identity_refusals"]==71
 and inherited["parent_positive_controls"]==3,"all old47+26+44+71 refusals and3 positives retained")
 refusals=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError,TypeError,SyntaxError)as e:refusals.append(dict(label=label,type=type(e).__name__,message=str(e)))
  else:raise AssertionError("accepted corruption "+label)
 for k in c:
  if k=="local_inputs":continue
  x=copy.deepcopy(c);del x[k];reject("contract-delete-"+k,lambda x=x:adapter.validate_contract(x))
  x=copy.deepcopy(c);x[k]=not x[k]if type(x[k])is bool else x[k]+1 if type(x[k])is int else x[k]+"-corrupted"
  reject("contract-change-"+k,lambda x=x:adapter.validate_contract(x))
 x=copy.deepcopy(c);x["unknown_extra"]=False;reject("contract-unknown-key",lambda:adapter.validate_contract(x))
 for name in("run.py","migrated_native.py","origin/native.py","route-report.json"):
  x=copy.deepcopy(c);del x["local_inputs"][name];reject("missing-local-"+name,lambda x=x:adapter.validate_contract(x))
 for name in("migrated_native.py","origin/native.py","route-report.json","route-authority.json"):
  x=copy.deepcopy(c);x["local_inputs"][name]="0"*64;reject("wrong-fixed-local-"+name,lambda x=x:adapter.validate_contract(x))
 for name,origin,derivation in[("migrated_native.py","origin/native.py","native-derivation.json"),
  ("run.py","origin/run.py","run-derivation.json"),("route-checker.py","origin/route-checker-v1.py","route-checker-derivation.json")]:
  d=json.loads(files[derivation]);mutated=files[name]+b"\n";d["derived_sha256"]=sha(mutated)
  reject("whole-inverse-extra-byte-"+name,lambda mutated=mutated,origin=origin,d=d:adapter.inverse(mutated,files[origin],d))
 native=files["migrated_native.py"]
 for before,after in[
 (b"status,4)",b"status,1)"),
 (b"n.s.maps(),maps)",b"maps,maps)"),
 (b"n.values('complete '+label+' actual Torch nonuniform VJP'",b"n.values('changed '+label+' actual Torch nonuniform VJP'"),
 (b"if error>spec['atol']+spec['rtol']*abs(b)",b"if error>2*spec['atol']+spec['rtol']*abs(b)"),
 (b"if mode=='suffix':commands.append((65535",b"if mode=='suffix':commands.append((125")]:
  need(before in native,"real complete original semantic mutation anchor")
  bad=native.replace(before,after,1);d=json.loads(files["native-derivation.json"]);d["derived_sha256"]=sha(bad)
  reject("native-whole-inverse-"+before.decode(),lambda bad=bad,d=d:adapter.inverse(bad,files["origin/native.py"],d))
 for name in("Observer","expected_status","compare","allocation","recipes"):
  tree=lambda raw:ast.parse(raw)
  find=lambda raw:next(ast.get_source_segment(raw.decode(),n)for n in tree(raw).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))and n.name==name)
  need(find(native)==find(files["origin/native.py"]),"complete original function/class byte identity "+name)
 oldmods={}
 for tag,raw in[("old",files["origin/native.py"]),("new",native)]:
  m=types.ModuleType("fixture_transaction_"+tag);m.__file__=str(HERE/(tag+"-source"))
  exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);oldmods[tag]=m
 wire=runtime.load_wire(R,inputs.bind);observer=types.SimpleNamespace(wire=wire);packets=[]
 for index in(456,458,460):
  path=B/"logsoftmax1257-original462-runtime-custody-identity-v3/native/reference"/("case-%04d.json"%index)
  row=json.loads(inputs.bind(path))
  need(row["index"]==index and row["spec"]==runtime.CASES[index]and row["spec"]["controls"],"actual unchanged original control case")
  for mode in("success","suffix","self","future","invalid"):
   old=oldmods["old"].transaction(observer,row,mode);new=oldmods["new"].transaction(observer,row,mode)
   if mode=="suffix":
    count=struct.unpack_from("<Q",old,8)[0];at=32+64*(count-1)
    need(struct.unpack_from("<Q",old,at)[0]==125 and struct.unpack_from("<Q",new,at)[0]==65535
     and old[:at]==new[:at]and old[at+8:]==new[at+8:]and len(old)==len(new),
     "only actual unknown opcode word changes; all factory/data/FE bytes preserved")
   else:need(old==new,"all original successful/self/future/invalid bytes unchanged")
   packets.append(dict(index=index,mode=mode,old_sha256=sha(old),new_sha256=sha(new),bytes=len(new)))
 run_d=json.loads(files["run-derivation.json"])
 olddefs={n.name:ast.get_source_segment(files["origin/run.py"].decode(),n)for n in ast.parse(files["origin/run.py"]).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
 newdefs={n.name:ast.get_source_segment(files["run.py"].decode(),n)for n in ast.parse(files["run.py"]).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
 need(set(newdefs)==set(olddefs)|{"fixture_recipes"}and all(newdefs[n]==olddefs[n]for n in olddefs if n not in("qualify","main")),
  "all original runner helpers including reference/profile/Inputs full byte identity")
 inputs.finish()
 report=dict(schema="heptatorch.logsoftmax1257.explicit-unknown-suffix-source-controls.v4",
 status="PASS_ORIGINAL462_EXPLICIT_UNKNOWN65535_SOURCE_ONLY",
 source_sha256=adapter.SOURCE,runtime_source_contract_sha256=args.expected_contract_sha256,
 parent_runtime_source_contract_sha256=adapter.PARENT_CONTRACT,old_literal=125,new_literal=65535,literal_sites=2,
 parent_refusals=188,parent_positive_controls=3,new_refusals=len(refusals),refusals=refusals,
 packet_comparisons=packets,whole_original_native_inverse=True,whole_original_runner_inverse=True,
 complete_actual_source_route_report_sha256=adapter.ROUTE_REPORT,actual_route_rows=12,
 original462_cases=462,actual_autograd_cases=243,protocol_controls=37,allocation_recoveries=3,native_sessions=465,
 original_runtime_budget=1800,original_reference_budget=300,independent_source_recomputations_required=2,
 complete_framework_inputs=inputs.files,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,
 complete800_recomputed=False,runtime_qualification_granted=False,seconds=time.monotonic()-started)
 emit(out/"report.json",report)
 print(json.dumps({k:report[k]for k in("status","source_sha256","parent_refusals","new_refusals","seconds")},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
