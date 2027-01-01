import argparse,hashlib,json,resource,time,types
from pathlib import Path
PINS={
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
 "TOTAL_CONSTANTS_OPTIMIZER.py":(9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868"),
 "CHECK_TOTAL_CONSTANTS_FIXTURES_V2.py":(8810,"e0e2da461393e083bc08585cb65f0ce203aa9ec048678bc69f671aaad67f990d")}
def main():
 a=argparse.ArgumentParser();a.add_argument("--controls",type=Path,required=True);a.add_argument("--vm",type=Path,required=True);a.add_argument("--graph",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 out=x.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();mods={};inputs={}
 for name,(size,sha) in PINS.items():
  path=x.vm if name=="ORIGINAL_SOURCE_VM.py" else x.graph if name=="FORWARD_TOTAL_SCALAR_CHECK.py" else x.controls/name
  raw=path.read_bytes();assert len(raw)==size and hashlib.sha256(raw).hexdigest()==sha,(name,len(raw),hashlib.sha256(raw).hexdigest())
  inputs[name]={"bytes":size,"sha256":sha};m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);mods[name]=m
 report=mods["CHECK_TOTAL_CONSTANTS_FIXTURES_V2.py"].run(mods["ORIGINAL_SOURCE_VM.py"],mods["TOTAL_CONSTANTS_OPTIMIZER.py"],mods["CHECK_TOTAL_CONSTANTS_RELATION.py"],mods["FORWARD_TOTAL_SCALAR_CHECK.py"])
 report.update(inputs=inputs,elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
 b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(out/"REPORT.json").write_bytes(b)
 print(json.dumps({"status":report["status"],"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"normal_cases":report["normal_cases"],"semantic_refusals":report["updated_pin_semantic_refusals"]}))
if __name__=="__main__":main()
