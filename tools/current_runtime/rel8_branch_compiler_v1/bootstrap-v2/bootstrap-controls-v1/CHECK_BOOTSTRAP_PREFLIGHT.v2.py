#!/usr/bin/env python3
"""Read-only complete binding and original-algorithm check for one new rel8 bootstrap."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,sys,time
sys.dont_write_bytecode=True
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def defs(text):
 return {n.name:(ast.dump(n,include_attributes=False),ast.get_source_segment(text,n)) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def pins(text):
 return ast.literal_eval(next(n.value for n in ast.parse(text).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="PINS" for t in n.targets)))
def main():
 start=time.monotonic();cpu=time.process_time()
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--root",type=Path,required=True);p.add_argument("--control",type=Path,required=True);p.add_argument("--relation",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=a.output.absolute();assert not out.exists();out.mkdir(parents=True)
 root=a.root.resolve(strict=True)
 path=root/"controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py";b=path.read_bytes()
 assert pin(b)["bytes"]==8947 and pin(b)["sha256"]=="58b9cc2f545a7cbb2989acd67fe340df1c2932a79dbe1676e2cffc8d10fda48b"
 R=importlib.util.module_from_spec(importlib.util.spec_from_loader("unchanged_source_reader",loader=None));R.__file__=str(path)
 exec(compile(b,str(path),"exec",dont_inherit=True),R.__dict__)
 controller,controller_fact=R.read(a.control,(23252,"b46953a2bc447cf563039006d057cf91428990e515b5942f4af806c89281a778"))
 relation_raw,relation_fact=R.read(a.relation,(54287,"8d5365bde68e28edafe6fb13a884f416daba8bcb6a938907b36811e2fa12fca0"))
 ownraw,own=R.read(Path(__file__).resolve())
 relation=json.loads(relation_raw);before=relation["before"]["complete_utf8"];after=relation["after"]["complete_utf8"]
 assert pin(before.encode())["sha256"]==relation["before"]["sha256"]
 assert pin(after.encode())["sha256"]==relation["after"]["sha256"] and after.encode()==controller
 forward=before
 for e in relation["edits"]:
  assert forward.count(e["before"])==e["occurrences"] and e["occurrences"]>0
  forward=forward.replace(e["before"],e["after"])
 assert forward==after
 reverse=after
 for e in reversed(relation["edits"]):
  assert reverse.count(e["after"])==e["occurrences"] and e["occurrences"]>0
  reverse=reverse.replace(e["after"],e["before"])
 assert reverse==before
 olddefs,newdefs=defs(before),defs(after);assert olddefs.keys()==newdefs.keys()
 same=[]
 for name,old in olddefs.items():
  if name!="main":
   assert old==newdefs[name],name;same.append(name)
 assert "Run" in same and "limit_child" in same and "read" in same
 oldpins,newpins=pins(before),pins(after);assert len(oldpins)==20 and len(newpins)==20
 unchanged=[name for name in newpins if name in oldpins and newpins[name]==oldpins[name]];assert len(unchanged)==8
 compile(controller,str(a.control),"exec",dont_inherit=True)
 rows=[]
 for name,want in newpins.items():
  path=root/name;raw,fact=R.read(path,want)
  rows.append({"key":name,"actual_input":fact,"unchanged_original_input":name in unchanged})
 main_old=olddefs["main"][1];main_new=newdefs["main"][1]
 markers=['resource.setrlimit(resource.RLIMIT_CPU,(600,600))','resource.setrlimit(resource.RLIMIT_AS,(AS,AS))','signal.alarm(600)',
          'assert len(r.processes)==17','for n in [0,1,2]:','assert facts[1]["sha256"]==facts[2]["sha256"] and facts[1]["bytes"]==facts[2]["bytes"]',
          'assert previous.read_bytes()==Path(facts[1]["path"]).read_bytes()','assert baseline.read_bytes()==compiler.read_bytes()']
 for marker in markers:assert marker in main_old and marker in main_new
 control_inputs={"schema":"heptatorch.rel8.bootstrap.complete-fixed-inputs.v1","controller":controller_fact,"relation":relation_fact,
   "complete_inputs":rows,"count":20,"original_unchanged":8,"new_candidate_input_count":12,
   "new_output":"/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/native-bootstrap-v1","argv":[sys.executable,"-I","-S","-B",str(a.control),"--root",str(root),"--output","/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/native-bootstrap-v1"],
   "original_resources":{"per_process_CPU_seconds":60,"per_process_wall_seconds":60,"whole_CPU_seconds":600,"whole_wall_seconds":600,"AS_bytes":4294967296},
   "native_executed":False}
 controls=R.write_json(out/"CONTROL_INPUTS.json",control_inputs)
 for row in rows:assert R.read(Path(row["actual_input"]["path"]))[1]==row["actual_input"]
 assert R.read(a.control)[1]==controller_fact and R.read(a.relation)[1]==relation_fact
 assert R.read(Path(__file__).resolve())[1]==own
 report={"schema":"heptatorch.rel8.bootstrap-readonly-preflight.v2","status":"PASS","controller":own,
  "new_native_controller":controller_fact,"full_inverse":relation_fact,"control_inputs":controls,"complete_input_count":20,
  "old_and_new_complete_algorithm_functions_and_class_equal":same,"whole_forward_inverse_equal":True,
  "original17_processes":True,"original_resources_unchanged":True,"all_fixed_inputs_before_after_equal":True,
  "native_executed":False,"compiler_qualified":False,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu}
 rp=R.write_json(out/"REPORT.json",report)
 print(json.dumps({"status":"PASS","report":rp,"controls":controls,"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
