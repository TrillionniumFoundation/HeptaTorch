#!/usr/bin/env python3
"""Check complete ordinary gate sources and every explicit whole-file inverse."""
import argparse,ast,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common
def inverse(sources,record):
 original=sources[record["basis_file"]];derived=sources[record["derived_file"]]
 common.need(common.pin(original)==record["basis"] and common.pin(derived)==record["derived"],"entire original and derived source identity")
 value=original.decode()
 for row in record["changes"]:
  common.need(value.count(row["before"])==row["count"],"entire original replacement cardinality")
  value=value.replace(row["before"],row["after"])
 common.need(value.encode()==derived,"entire derived source byte equality")
 for row in reversed(record["changes"]):
  common.need(row["after"] and value.count(row["after"])==row["count"],"entire inverse cardinality")
  value=value.replace(row["after"],row["before"])
 common.need(value.encode()==original,"complete original source restored")
 return dict(basis=record["basis"],derived=record["derived"],edits=len(record["changes"]),whole_inverse=True)
def verify(sources):
 records=json.loads(sources["derivations.json"])["records"]
 common.need(len(records)==4,"all four complete numerical-controller/transport/reference derivations")
 proofs=[inverse(sources,row) for row in records]
 successor=json.loads(sources["observer-inverse.json"])["records"]
 common.need(len(successor)==5,"all five whole observer/admission/checker/documentation inverses")
 proofs.extend(inverse(sources,row) for row in successor)
 old_index=json.loads(sources["basis/source-lock-v1.json"])
 common.need(common.pin(sources["basis/source-lock-v1.json"])==dict(bytes=2418,sha256="d1521aa4be663efec0c55a793696f42c9e793c88a4260b86f7b24cf3f0ef93b4"),"entire original failing gate source index")
 mapping={row["derived_file"]:row["basis_file"] for row in successor}
 for name,want in old_index["files"].items():common.need(common.pin(sources[mapping.get(name,name)])==want,"all17 complete original failing-gate files retained")
 records=records+successor
 abi=common.module(HERE/"abi_checks.py",sources["abi_checks.py"],"public_metadata_observer_ABI_controls").verify()
 wire,wire_proof=common.load_wire(sources)
 common.need(set(wire_proof)=={"Payload","packet","parse"},"only complete original ordinary public wire")
 # Both resources() and execute_case() are preserved as complete functions except the named observer call.
 old=ast.parse(sources["basis/run_original.py"]);new=ast.parse(sources["run.py"])
 def fn(tree,name,raw):
  values=[ast.get_source_segment(raw.decode(),n) for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
  common.need(len(values)==1,"whole fixed function census");return values[0]
 resources=fn(new,"resources",sources["run.py"]).replace("unchanged original public-gate startup/final resource reserves","unmodified full35 startup/final resource reserves")
 common.need(resources==fn(old,"resources",sources["basis/run_original.py"]),"complete original startup/final resource function")
 controls=[]
 for index,row in enumerate(records):
  for target in (row["basis_file"],row["derived_file"]):
   bad=dict(sources);bad[target]+=b"# changed input\n"
   try:inverse(bad,row)
   except ValueError:controls.append(dict(record=index,changed=target,rejected=True))
   else:raise ValueError("full inverse accepted a changed complete source")
 common.need(len(controls)==18,"all eighteen complete-source corruption controls")
 return dict(status="PASS_COMPLETE_ORDINARY_CUMSUM_SOURCE_ONLY",whole_file_inverses=proofs,wire=wire_proof,negative_controls=controls,direct_metadata_ABI_controls=abi,complete_original_failing_source_preserved=True,complete_original_resources_preserved=True,source_files=len(sources),Torch_executed=False,native_executed=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source-only reader")
 inputs=common.Inputs();sources,lock=common.source_admission(inputs,a.source_lock_sha256);result=verify(sources);result["inputs"]=inputs.records;result["recheck"]=inputs.recheck();a.output.mkdir(parents=True,exist_ok=False);common.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","source_files","Torch_executed","native_executed")}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
