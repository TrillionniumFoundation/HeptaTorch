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
 outer=json.loads(sources["combined-inverse.json"])["records"]
 common.need(len(outer)==4,"all four complete combined-core consumer inverses")
 proofs=[inverse(sources,row) for row in outer]
 old_index_raw=sources["basis/source-lock-v2.json"]
 common.need(common.pin(old_index_raw)==dict(bytes=3551,sha256="817387ff22a355eba1752217ee465f5b8388e0702612e082114a4bfd3d1e6e35"),"complete original3607 observer source index")
 old_index=json.loads(old_index_raw)
 mapping={row["derived_file"]:row["basis_file"] for row in outer}
 inherited={name:sources[mapping.get(name,name)] for name in old_index["files"]}
 for name,want in old_index["files"].items():common.need(common.pin(inherited[name])==want,"all25 complete original3607 observer files retained")
 prior=common.module(HERE/"basis/check_source_v2.py",sources["basis/check_source_v2.py"],"public_cumsum_complete_original3607_source_check")
 result=prior.verify(inherited)
 common.need(len(result["negative_controls"])==18,"all eighteen original whole-source rejection controls executed")
 controls=[]
 for index,row in enumerate(outer):
  for target in (row["basis_file"],row["derived_file"]):
   bad=dict(sources);bad[target]+=b"# changed input\n"
   try:inverse(bad,row)
   except ValueError:controls.append(dict(record=index,changed=target,rejected=True))
   else:raise ValueError("combined consumer inverse accepted changed complete source")
 common.need(len(controls)==8,"all eight additional complete-source rejection controls")
 result.update(complete_original3607_source_preserved=True,combined_whole_file_inverses=proofs,
               inherited_source_files=len(inherited),source_files=len(sources),
               combined_negative_controls=controls,all26_source_controls_preserved=True,
               combined_core_numerical_qualification_transferred=False)
 return result
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source-only reader")
 inputs=common.Inputs();sources,lock=common.source_admission(inputs,a.source_lock_sha256);result=verify(sources);result["inputs"]=inputs.records;result["recheck"]=inputs.recheck();a.output.mkdir(parents=True,exist_ok=False);common.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","source_files","Torch_executed","native_executed")}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
