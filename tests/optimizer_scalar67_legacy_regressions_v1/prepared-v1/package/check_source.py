#!/usr/bin/env python3
"""Read-only complete source, byte inverses and existing cold-image gate."""
import argparse,ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("root","build-basis","parent","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source gate")
 inputs={}
 def read(path,want=None):
  path=Path(path);raw=path.read_bytes();actual=pin(raw)
  if want is not None:need(actual==want,"whole expected input "+str(path))
  key=str(path.resolve())
  if key in inputs:need(inputs[key]==actual,"same whole input throughout")
  inputs[key]=actual;return raw
 A=module(HERE/"admission.py","scalar67legacy_whole_admission")
 accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.parent.resolve(),read)
 proof=json.loads(read(HERE/"derivation.json"));need(len(proof["changes"])==8,"all8 source binding inverses")
 for row in proof["changes"]:
  before=read(HERE/"basis"/row["path"],row["before"]);after=read(HERE/row["path"],row["after"]);text=before.decode()
  for e in row["edits"]:
   need(text.count(e["before"])==e["count"],"whole counted forward edit");text=text.replace(e["before"],e["after"])
  need(text.encode()==after,"complete forward source equality")
  for e in reversed(row["edits"]):
   need(text.count(e["after"])==e["count"],"whole counted inverse edit");text=text.replace(e["after"],e["before"])
  need(text.encode()==before,"entire original consumer recovered")
 for row in json.loads(read(HERE/"controller-inverses.json"))["files"]:
  before=read(HERE/row["basis"],row["before"]);after=read(HERE/row["path"],row["after"]);text=before.decode()
  for e in row["edits"]:
   need(text.count(e["before"])==e["count"],"whole controller forward");text=text.replace(e["before"],e["after"])
  need(text.encode()==after,"whole controller derived bytes")
  for e in reversed(row["edits"]):
   need(text.count(e["after"])==e["count"],"whole controller inverse");text=text.replace(e["after"],e["before"])
  need(text.encode()==before,"whole previous controller recovered")
 def definitions(raw):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 for component in("public48","wide8","beta27"):
  for name in("cases.json","public_wire.py","reader.py","compare_component.py"):need(read(HERE/component/name)==read(HERE/"basis"/component/name),"complete old plan/wire/reader/numeric policy")
  need(definitions(read(HERE/component/"native.py"))==definitions(read(HERE/"basis"/component/"native.py")),"all original observation function/class ASTs")
 def case(raw):return ast.dump(next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="case"),include_attributes=False)
 need(case(read(HERE/"boundary88/qualify.py"))==case(read(HERE/"basis/boundary88/qualify.py")),"all original88 case assertions")
 for name in("plan.json","basis.py","public_wire.py"):
  if(HERE/"boundary88"/name).exists():need(read(HERE/"boundary88"/name)==read(HERE/"basis/boundary88"/name),"complete88 plan/wire")
 A.recheck_modes(accepted)
 for name,want in inputs.items():need(pin(Path(name).read_bytes())==want,"all whole inputs unchanged")
 report=dict(schema="heptatorch.scalar67.legacy-frozen-regression-source.v1",status="PASS_COMPLETE_SOURCE_EXISTING_COLD_BUILD_AND_ORIGINAL_CONSUMER_INVERSES",admission=accepted,inputs=inputs,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,old_HTOPT065_HTOPT066_wire_unchanged=True,all_original_plans_observations_readers_comparisons_assertions_unchanged=True,original14_qualification_inherited=False,original35_qualified=False)
 with a.output.open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],files=len(inputs),source=accepted["source"],native=accepted["native"],cold_files=accepted["cold_files"],products=accepted["products"])),flush=True)
if __name__=="__main__":main()
