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
 outer=json.loads(sources["combined-v4-inverse.json"])["records"]
 common.need(len(outer)==4,"all four complete corrected-core consumer inverses")
 proofs=[inverse(sources,row) for row in outer]
 old_index_raw=sources["basis/source-lock-core3670.json"]
 common.need(common.pin(old_index_raw)=={'bytes': 4419, 'sha256': 'e0fdaf66f7c966673f2314e904c5f6817f5e18a9a231e1d5086ae868316201cf'},"complete original core3670 observer source index")
 old_index=json.loads(old_index_raw)
 mapping={row["derived_file"]:row["basis_file"] for row in outer}
 inherited={name:sources[mapping.get(name,name)] for name in old_index["files"]}
 for name,want in old_index["files"].items():common.need(common.pin(inherited[name])==want,"every complete old combined observer file retained")
 prior=common.module(HERE/"basis/check_source_core3670.py",sources["basis/check_source_core3670.py"],"public_cumsum_complete_original3670_source_check")
 result=prior.verify(inherited)
 common.need(len(result["negative_controls"])==18 and len(result["combined_negative_controls"])==8 and result["all26_source_controls_preserved"],"all twenty-six original controls actually executed")
 manifest_raw=sources["basis/production3675-native-source-manifest.json"]
 common.need(common.pin(manifest_raw)==dict(bytes=14333,sha256="8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656"),"whole immutable corrected87-file producer manifest")
 manifest=json.loads(manifest_raw)
 common.need(manifest["source"]==dict(bytes=common.SOURCE_BYTES,sha256=common.SOURCE) and manifest["functions"]==3675 and len(manifest["files"])==86,"exact corrected producer source population")
 controls=[]
 for index,row in enumerate(outer):
  for target in (row["basis_file"],row["derived_file"]):
   bad=dict(sources);bad[target]+=b"# changed input\n"
   try:inverse(bad,row)
   except ValueError:controls.append(dict(record=index,changed=target,rejected=True))
   else:raise ValueError("corrected consumer inverse accepted changed complete source")
 common.need(len(controls)==8,"all eight additional corrected-consumer whole-source rejection controls")
 result.update(complete_original3670_source_preserved=True,corrected_whole_file_inverses=proofs,
               corrected_inherited_source_files=len(inherited),source_files=len(sources),
               corrected_negative_controls=controls,all34_source_controls_preserved=True,
               corrected_core_numerical_qualification_transferred=False)
 return result
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source-only reader")
 inputs=common.Inputs();sources,lock=common.source_admission(inputs,a.source_lock_sha256);result=verify(sources);result["inputs"]=inputs.records;result["recheck"]=inputs.recheck();a.output.mkdir(parents=True,exist_ok=False);common.save(a.output/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","source_files","Torch_executed","native_executed")}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
