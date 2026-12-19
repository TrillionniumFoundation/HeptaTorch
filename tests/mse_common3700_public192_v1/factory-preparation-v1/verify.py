#!/usr/bin/env python3
"""Check the full original MSE factory and the new complete cold-source adapter."""
import ast,contextlib,hashlib,importlib.util,io,json,stat,subprocess,sys,textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary whole source")
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole source physically stable")
 need(stat.S_IMODE(a.st_mode)==0o644,"all frozen sources mode0644")
 return raw
def literal(raw,name):
 for node in ast.parse(raw).body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):return ast.literal_eval(node.value)
 raise ValueError("missing whole source literal "+name)
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==1,"isolated complete factory source check")
 raw_lock=read(HERE/"source-lock.json");lock=json.loads(raw_lock);inputs={}
 paths=list(HERE.rglob("*"))
 need(all(not p.is_symlink() for p in paths) and {p.relative_to(HERE).as_posix() for p in paths if p.is_file()}==set(lock["files"])|{"source-lock.json"},"whole closed factory package")
 for name,wanted in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary relative frozen source")
  raw=read(HERE/rel);need(pin(raw)==wanted,"complete frozen factory source "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 prior=module(HERE/"basis-common3692/verify.py","mse3700_complete_original_factory")
 stream=io.StringIO()
 with contextlib.redirect_stdout(stream):prior.main()
 inherited=json.loads(stream.getvalue())
 need(inherited["status"]=="PASS_COMPLETE_COMMON3692_MSE_FACTORY_SOURCE_ONLY" and inherited["files"]==20 and
      inherited["whole_factory_inverses"]==4 and inherited["identical_full_rank_predicates"]==2 and
      inherited["original_comparer_bytes"]==14817 and not inherited["native_executed"] and
      not inherited["Torch_executed"] and not inherited["numerical_qualification"],"entire original factory checker and complete source fixture")
 inverse=json.loads(inputs["whole-factory-inverses.json"]);need(len(inverse["records"])==4,"all four new factory inverses")
 reports=[]
 for record in inverse["records"]:
  before=inputs[record["basis"]];after=inputs[record["target"]]
  need(pin(before)==record["original"] and pin(after)==record["derived"],"whole factory inverse endpoints")
  forward=before.decode();reverse=after.decode()
  for edit in record["changes"]:
   need(forward.count(edit["before"])==edit["count"],"exact whole forward span")
   forward=forward.replace(edit["before"],edit["after"])
  for edit in reversed(record["changes"]):
   need(reverse.count(edit["after"])==edit["count"],"exact whole reverse span")
   reverse=reverse.replace(edit["after"],edit["before"])
  need(forward.encode()==after and reverse.encode()==before,"every previous factory byte restored")
  reports.append(dict(target=record["target"],original=record["original"],derived=record["derived"],changes=len(record["changes"]),complete_inverse=True))
 for name in ("templates/native-factory.py","templates/source-check.py","templates/pure-factory.py","bind.py","joint_source_binding.py"):
  need(literal(inputs[name],"SOURCE")==SOURCE,"exact joint source literal "+name)
 binder=module(HERE/"joint_source_binding.py","mse3700_checked_joint_source_binding")
 need(binder.SOURCE_FLAGS==("--parent","--basis-package","--actual-parent","--adam-package","--mse-package","--output"),"all six unchanged actual source arguments")
 need(pin(inputs["joint_source_admission.py"])==binder.JOINT_ADMISSION and
      pin(inputs["basis-adam-source-admission.py"])==binder.ADAM_ADMISSION and
      pin(inputs["frozen-cold-manifest.json"])==binder.COLD_MANIFEST,"all complete original physical reader and manifest pins")
 cold=json.loads(inputs["frozen-cold-manifest.json"])
 need(cold["source"]==SOURCE and cold["functions"]==3700 and len(cold["files"])==15 and
      cold["files"]["source_admission.py"]==binder.JOINT_ADMISSION and
      cold["files"]["basis-adam-source-admission.py"]==binder.ADAM_ADMISSION,"all16 complete actual cold source contracts")
 need(literal(inputs["templates/native-factory.py"],"SOURCE_PROOF")=={"bytes":0,"sha256":"__ACTUAL_JOINT_SOURCE_PROOF_SHA256__"},"whole actual source proof remains unbound until physical admission")
 def ranks(raw):
  text=raw.decode();begin="need(rankproof['schema']";end="'complete leading-rank source proof and original limits')";out=[];offset=0
  while True:
   start=text.find(begin,offset)
   if start<0:break
   stop=text.index(end,start)+len(end);node=ast.parse(textwrap.dedent(text[start:stop])).body[0]
   need(isinstance(node,ast.Expr) and isinstance(node.value,ast.Call),"whole original rank predicate")
   out.append(ast.dump(node.value.args[0],include_attributes=False));offset=stop
  return out
 oldranks=ranks(inputs["basis-common3692/templates/native-factory.py"]);newranks=ranks(inputs["templates/native-factory.py"])
 need(len(oldranks)==2 and oldranks==newranks and newranks[0]==newranks[1],"both entire original rank gates at preparation and native observation")
 original=inputs["basis-common3692/basis/original3608-native.py"].decode()
 start=original.index("    need(proof['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY'")
 stop=original.index("    maps=[]\n",start)
 priorproof=original[start:stop].replace("proof[","previous[")
 tree=ast.parse(inputs["templates/native-factory.py"])
 first=[node for node in ast.walk(tree) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="newproof" for t in node.targets)][0]
 generated=eval(compile(ast.Expression(body=first.value),"<original-and-joint-proof-source>","eval"),{"__builtins__":{}},{"priorproof":priorproof})
 need(generated.count("__JOINT_BINDER_PIN__")==1 and generated.count("__JOINT_PROOF_PIN__")==1,"single complete unbound observer source substitutions")
 generated=generated.replace("__JOINT_BINDER_PIN__",repr(pin(inputs["joint_source_binding.py"]))).replace("__JOINT_PROOF_PIN__",repr(literal(inputs["templates/native-factory.py"],"SOURCE_PROOF")))
 ast.parse(textwrap.dedent(generated),filename="generated-native-admission-source.py")
 for name in ("native-controller.py","pure-controller.py","basis-compare.py","previous-compare.py","previous-inverse.json"):
  need(inputs["basis/"+name]==inputs["basis-common3692/basis/"+name],"complete original controller or strict numerical source "+name)
 helps=[]
 for name in ("bind.py","templates/native-factory.py","templates/pure-factory.py"):
  argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
  done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
  need(done.returncode==0 and not done.stderr and b"--output" in done.stdout,"actual isolated factory CLI "+name)
  helps.append(dict(script=name,exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr)))
 for name,raw in inputs.items():need(read(HERE/name)==raw,"all complete source inputs unchanged")
 need(read(HERE/"source-lock.json")==raw_lock,"whole source lock unchanged")
 result=dict(schema="heptatorch.common3700.MSE192.factory-source-check.v1",status="PASS_COMPLETE_COMMON3700_MSE_FACTORY_SOURCE_ONLY",
      source=SOURCE,source_files=len(inputs)+1,complete_original_factory_result=inherited,
      whole_new_factory_inverses=reports,identical_complete_original_rank_gates=2,
      generated_native_admission_AST_checked=True,all_original_controller_and_comparer_bytes_unchanged=True,
      actual_cli_help=helps,closed_source_population=True,all_source_modes_0644=True,all_inputs_unchanged=True,
      source_lock=pin(raw_lock),cases=192,cycles=288,snapshots=1680,frames=6624,
      actual_joint_cold_admission_still_required=True,native_executed=False,Torch_executed=False,
      numerical_qualification=False,original_fourteen_field_qualification=False,full35_status="OPEN")
 print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False));return result
if __name__=="__main__":main()
