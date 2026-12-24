"""Rebuild the exact two-method assign=True client from complete source6 client14."""
import argparse,ast,hashlib,json,pathlib,shutil,stat,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from capsule import read,require,restore,sha
def materialize(here,out):
 here=pathlib.Path(here);out=pathlib.Path(out)
 require(not out.exists(),"fresh absent materialization output");out.mkdir(parents=True)
 receipt=restore(here,out/"inputs")
 payload=out/"inputs";src=payload/"evidence/intake-v1/original-client14"
 proof=json.loads((payload/"evidence/source-v1/SOURCE_PROOF.json").read_bytes())
 require(len(proof["client_before"])==len(proof["client_after"])==14,"exact client population")
 target=out/"client14";shutil.copytree(src,target)
 before=read(src/"heptatorch/nn.py",proof["client_before"]["heptatorch/nn.py"]).decode()
 after=before;changes=[]
 for name in ["load_state_dict","_load_from_state_dict"]:
  change=proof["whole_methods"][name]
  old=read(payload/("evidence/source-v1/functions/before/"+name+".py"),change["before"]).decode()
  new=read(payload/("evidence/source-v1/functions/after/"+name+".py"),change["after"]).decode()
  require(after.count(old)==1,"complete before method occurs once")
  after=after.replace(old,new,1);changes.append((old,new))
 compile(after,str(target/"heptatorch/nn.py"),"exec")
 (target/"heptatorch/nn.py").write_text(after)
 reverse=after
 for old,new in reversed(changes):
  require(reverse.count(new)==1,"complete after method occurs once");reverse=reverse.replace(new,old,1)
 require(reverse==before,"whole nn.py inverse")
 actual={p.relative_to(target).as_posix()for p in target.rglob("*")if p.is_file()}
 require(actual==set(proof["client_after"]),"exact rebuilt client14 membership")
 records={}
 for name,row in proof["client_after"].items():
  p=target/name;b=read(p,row)
  require(stat.S_IMODE(p.stat().st_mode)==row["mode"],"candidate mode")
  original=(reverse.encode()if name=="heptatorch/nn.py"else b)
  require(len(original)==proof["client_before"][name]["bytes"]and sha(original)==proof["client_before"][name]["sha256"],"all14 complete inverse")
  records[name]={"bytes":len(b),"sha256":sha(b),"mode":row["mode"]}
 require(proof["ast_outside_two_methods_unchanged"]and proof["all14_bytes_modes_inverse"],"frozen source proof")
 report={"status":"PASS_EXACT_SOURCE14_AND_TWO_METHOD_INVERSE","client14":records,
  "modified_methods":proof["modified_methods"],"parent_native":proof["native"],
  "new_native_build_performed":False,"native_image_change":False,"evidence_restoration":receipt,
  "original_source_proof":{"bytes":len((payload/"evidence/source-v1/SOURCE_PROOF.json").read_bytes()),"sha256":sha((payload/"evidence/source-v1/SOURCE_PROOF.json").read_bytes())}}
 (out/"SOURCE_REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 return report
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True,type=pathlib.Path);a=ap.parse_args()
 r=materialize(pathlib.Path(__file__).resolve().parent,a.output)
 print(json.dumps({"status":r["status"],"client_files":14,"methods":r["modified_methods"]},sort_keys=True))
