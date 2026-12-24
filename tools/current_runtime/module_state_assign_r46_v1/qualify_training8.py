"""Rebuild the client and execute the fixed eight post-assignment backwards and gradient checks."""
import argparse,hashlib,json,pathlib,subprocess,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from capsule import read,require,sha
from materialize import materialize
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--image",required=True,type=pathlib.Path)
 ap.add_argument("--output",required=True,type=pathlib.Path)
 a=ap.parse_args();out=a.output.absolute();here=pathlib.Path(__file__).resolve().parent
 require(not out.exists(),"fresh absent qualification output");out.mkdir(parents=True)
 source=materialize(here,out/"source")
 data=out/"source/inputs";controls=here/"training8"
 frozen=json.loads((controls/"REPORT.json").read_bytes())
 for name,row in frozen["files"].items():read(controls/name,row)
 read(controls/"ORACLE_REPORT.json",json.loads((controls/"ORACLE_PIN.json").read_bytes()))
 original=(controls/"PLAN.json").read_bytes();plan=json.loads(original)
 require(plan["population"]==8 and plan["assignment_population"]==8 and plan["ownership_probe_population"]==0,"fixed populations")
 image=a.image.resolve(strict=True);image_bytes=read(image,plan["native"])
 read(pathlib.Path(sys.executable),plan["native_python"])
 rebound=original.decode().replace(json.dumps(plan["owner_path"]),json.dumps(str(controls/"full_owner.py")),1)
 require(rebound!=original.decode(),"explicit owner relocation")
 parsed=json.loads(rebound);old=parsed.copy();old["owner_path"]=plan["owner_path"]
 require(old==plan and parsed["cases"]==plan["cases"],"only owner path changed")
 require(rebound.replace(json.dumps(str(controls/"full_owner.py")),json.dumps(plan["owner_path"]),1).encode()==original,"whole PLAN byte inverse")
 (out/"PLAN.bound.json").write_text(rebound)
 dump(out/"PLAN_BINDING.json",{"original":{"bytes":len(original),"sha256":sha(original)},
  "bound":{"bytes":len(rebound.encode()),"sha256":sha(rebound.encode())},
  "old_owner_path":plan["owner_path"],"new_owner_path":str(controls/"full_owner.py"),
  "whole_byte_inverse":True,"cases_values_predicates_unchanged":True})
 cmd=[sys.executable,"-I","-B","-S",str(controls/"worker.py"),"--backend","native",
      "--output",str(out/"actual"),"--client",str(out/"source/client14"),"--image",str(image),
      "--expected",plan["native"]["sha256"],"--plan",str(out/"PLAN.bound.json")]
 dump(out/"COMMAND.json",cmd)
 with (out/"worker.stdout.bin").open("xb")as stdout,(out/"worker.stderr.bin").open("xb")as stderr:
  result=subprocess.run(cmd,stdout=stdout,stderr=stderr,timeout=840)
 require(result.returncode==0,"complete native observations")
 report=json.loads((out/"actual/REPORT.json").read_bytes())
 require(report["observed"]==report["population"]==8 and report["complete_native_owner_and_replay"],"every original observation/owner/replay")
 require(not report["native_forbidden_imports"],"native worker imported no oracle libraries")
 compare=[sys.executable,"-I","-B","-S",str(controls/"compare.py"),"--plan",str(out/"PLAN.bound.json"),
  "--oracle",str(controls/"ORACLE_REPORT.json"),"--actual",str(out/"actual/REPORT.json"),
  "--output",str(out/"comparison")]
 dump(out/"COMPARE_COMMAND.json",compare)
 with (out/"compare.stdout.bin").open("xb")as stdout,(out/"compare.stderr.bin").open("xb")as stderr:
  comp=subprocess.run(compare,stdout=stdout,stderr=stderr,timeout=60)
 cr=json.loads((out/"comparison/REPORT.json").read_bytes())
 require(comp.returncode==0 and cr["assignment_passed"]==8 and cr["ownership_probe_passed"]==0,"exact frozen Torch comparison")
 require(read(image,plan["native"])==image_bytes,"native image unchanged")
 for name,row in frozen["files"].items():read(controls/name,row)
 for name,row in source["client14"].items():read(out/"source/client14"/name,row)
 full={"status":"PASS_PUBLIC_POSTASSIGNMENT_TRAINING8","assignment_passed":8,"assignment_population":8,
  "ownership_passed":0,"ownership_population":0,"native":plan["native"],
  "source_report":{"bytes":(out/"source/SOURCE_REPORT.json").stat().st_size,"sha256":sha((out/"source/SOURCE_REPORT.json").read_bytes())},
  "native_report":{"bytes":(out/"actual/REPORT.json").stat().st_size,"sha256":sha((out/"actual/REPORT.json").read_bytes())},
  "comparison":{"bytes":(out/"comparison/REPORT.json").stat().st_size,"sha256":sha((out/"comparison/REPORT.json").read_bytes())},
  "owner_reads":sum(s["full_owner_reads"]for r in report["cases"]for s in r["ownership"]),
  "replay_owner_reads":sum(s["owner_reads"]for r in report["cases"]for s in r["replays"]),
  "frames":sum(s["frames"]for r in report["cases"]for s in r["replays"]),
  "fixed_original_worker_and_comparator_unchanged":True,"only_plan_owner_path_relocated":True,
  "all14_reconstruction_and_inverse":True,"native_image_and_HIA_modified":False,
  "cold_build_performed":False,"torch_reexecuted_in_public_entry":False,
  "frozen_actual_Torch_reference_used":True,"git_refs_written":False}
 dump(out/"REPORT.json",full);print(json.dumps(full,sort_keys=True))
if __name__=="__main__":main()
