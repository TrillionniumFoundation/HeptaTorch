#!/usr/bin/env python3
"""Install a separately bound common1217 input-DAG verifier; preserve all frozen v1 files."""
import ast,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
OLD=T/"integrated_activation1217_common";NEW=T/"integrated_activation1217_common_inputs_v2";O=B/"common1217-input-sharing-install-v2"
PAY=B/"continuation-inputs/common1217-explicit-input-sharing-payload-v2.json"
PAY_SHA="86e141a38ee9d6512ffabbc393d181b6557fc5924af2133ab1902c5729eb5efd"
PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 a=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"whole physical single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete stable source identity");return raw
def save(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(path,name,pin):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12) and not sys.flags.optimize,"unchanged pure interpreter")
 O.mkdir(parents=True,exist_ok=False)
 try:
  oldraw=read(OLD/"source-contract.json","af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4");old=json.loads(oldraw);oldinputs={name:read(OLD/name,pin)for name,pin in old["local_inputs"].items()}
  need(len(oldinputs)==18 and sha(oldinputs["project.py"])=="9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a","all18 original local files")
  payload=json.loads(read(PAY,PAY_SHA));need(payload["schema"]=="heptatorch.common1217.explicit-input-sharing-production-payload.v2" and set(payload["files"])=={"project.py","input_graph.py","input-graph-derivation.json","input-sharing-project-origin.json"},"exact explicit payload")
  replacements={}
  for name,row in payload["files"].items():
   data=row["content"].encode();need(len(data)==row["bytes"] and sha(data)==row["sha256"],"whole payload file");replacements[name]=data
  need(sha(replacements["project.py"])==PROJECT,"one explicit successor project")
  newtree=ast.parse(replacements["project.py"]);localnodes=[x for x in newtree.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id=="LOCAL"]
  need(len(localnodes)==1 and isinstance(localnodes[0].value,ast.Call)and isinstance(localnodes[0].value.func,ast.Name)and localnodes[0].value.func.id=="tuple","one complete explicit role tuple")
  names=ast.literal_eval(localnodes[0].value.args[0]);need(len(names)==21 and set(names)==set(oldinputs)|{"input_graph.py","input-graph-derivation.json","input-sharing-project-origin.json"},"alloldandthree new roles")
  values=dict(oldinputs);values.update(replacements);values["roles.json"]=(json.dumps(dict(schema="heptatorch.common1217.complete-local-roles.v1",files=names),sort_keys=True,indent=2)+"\n").encode()
  values["README.md"]+=b"\n## Explicit input dependency sharing V2\n\nThe original common1217 source job reached its unchanged 1800-second local-stage limit before local controls. This directory preserves that failure and all original HIA, compiler, source-control and full800 predicates. Only repeated input ancestry is shared within one verify_inputs call. Each original component input checker runs its complete body with one declared parent-call substitution; every shared physical input is reread in full. The original project and complete component functions are recovered byte for byte by the declared inverses. No cross-process cached PASS, compiler cache, native qualification or API completion is granted.\n"
  need(set(values)==set(names),"complete new source census")
  NEW.mkdir(parents=True,exist_ok=False)
  for name,data in values.items():
   path=NEW/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb")as f:f.write(data)
   if name.endswith(".py"):compile(data,str(path),"exec",dont_inherit=True,optimize=0)
  p=load(NEW/"project.py","root_common1217_shared_inputs_install",PROJECT);contract=p.expected_contract();save(NEW/"source-contract.json",contract);need(p.contract()==contract,"complete exact new source contract")
  g=load(NEW/"input_graph.py","root_common1217_shared_graph_install",payload["files"]["input_graph.py"]["sha256"]);watched={};g.verify_project_origin(NEW/"project.py",NEW/"input-sharing-project-origin.json",read,watched)
  spec=g.validate_derivation(json.loads(read(NEW/"input-graph-derivation.json")),p.components())
  functions=[]
  for row in spec["producers"]:
   source=read(T/row["directory"]/"project.py",row["project_sha256"]);tree=ast.parse(source);fn=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="verify_inputs"];need(len(fn)==1,"one complete producer input function")
   lines=source.splitlines(keepends=True);before=b"".join(lines[fn[0].lineno-1:fn[0].end_lineno]);a=row["before"].encode();z=row["after"].encode();need(before.count(a)==1,"unique original parent call")
   after=before.replace(a,z,1);whole=b"".join(lines[:fn[0].lineno-1])+after+b"".join(lines[fn[0].end_lineno:]);need(after.count(z)==1 and after.replace(z,a,1)==before and whole.replace(after,before,1)==source,"entire original function and module inverse")
   compile(after,str(T/row["directory"]/"project.py"),"exec",dont_inherit=True,optimize=0);functions.append(dict(name=row["name"],original_module_sha256=sha(source),original_function_sha256=sha(before),derived_function_sha256=sha(after),complete_inverse=True))
  fw={};p.verify_framework(fw);need(len(functions)==6,"all six producer localfunctions")
  need(all(read(OLD/n,pin)==oldinputs[n]for n,pin in old["local_inputs"].items())and read(OLD/"source-contract.json")==oldraw,"entire original installedcommon remains unchanged")
  need(all(read(NEW/n)==data for n,data in values.items()),"every complete new source file reread")
  report=dict(status="PASS_INSTALLATION_AND_COMPLETE_DECLARED_SOURCE_INVERSES_ONLY",source_sha256=p.SOURCE,project_sha256=PROJECT,source_contract_sha256=sha(read(NEW/"source-contract.json")),source_files=len(values)+1,original_common_local_files_unchanged=18,original_source_controls_sha256=sha(read(NEW/"source_controls.py")),original_framework_bytes_unchanged=True,producer_derivations=functions,source_gate_executed=False,complete_input_graph_executed=False,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL_INSTALLATION",traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
