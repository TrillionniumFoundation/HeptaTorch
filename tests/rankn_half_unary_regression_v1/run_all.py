#!/usr/bin/env python3
"""Execute the entire fixed ten-family native/reference/replay population."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("binary","build-report","wheel","output"):parser.add_argument("--"+name,required=True,type=Path)
 args=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 binary=args.binary.resolve(strict=True);build=args.build_report.resolve(strict=True);wheel=args.wheel.resolve(strict=True)
 output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
 spec=importlib.util.spec_from_file_location("all_original_floats_1660",HERE/"adapters.py")
 a=importlib.util.module_from_spec(spec);exec(compile((HERE/"adapters.py").read_bytes(),str(HERE/"adapters.py"),"exec"),a.__dict__)
 frozen=a.inventory();bound=a.binding(a.PROFILE).bind_build(build,binary)
 core=("f32_binary","f64_binary","f32_div","f64_div","unary")
 families=(*core,"comparison","classification","copysign","half_compare","half_classify")
 controls=tuple(a.config()["controls"])
 plan=[]
 for family in (*families,*controls):
  for mode in ("native","replay",*(("reference",) if family in core else ())):
   destination=output/family if mode=="native" else output/(family+"-"+mode+".json")
   argv=[sys.executable,"-I","-S","-B",str(HERE/"run.py"),"--family",family,"--mode",mode,
         "--build-report",str(build),"--output",str(destination)]
   if mode=="native":argv+=["--binary",str(binary)]
   else:argv+=["--execution",str(output/family)]
   if mode=="reference":argv+=["--wheel",str(wheel)]
   plan.append(dict(family=family,mode=mode,argv=argv,output=str(destination)))
 assert len(plan)==37
 save(output/"plan.json",dict(steps=plan,build=bound,sources=frozen,native_acceptance_inherited=False))
 receipts={}
 for step in plan:
  name=step["family"]+"-"+step["mode"];started=time.time()
  with (output/(name+".stdout")).open("xb") as so,(output/(name+".stderr")).open("xb") as se:
   p=subprocess.run(step["argv"],cwd=HERE.parents[1],stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=1200)
  receipt=dict(argv=step["argv"],exit_code=p.returncode,started_epoch=started,ended_epoch=time.time())
  for stream in ("stdout","stderr"):
   raw=(output/(name+"."+stream)).read_bytes()
   receipt[stream]=dict(bytes=len(raw),sha256=sha(raw),EOF=True)
  save(output/(name+".process.json"),receipt);receipts[name]=receipt
  print(json.dumps(dict(stage=name,exit_code=p.returncode)),flush=True)
  if p.returncode:
   print((output/(name+".stderr")).read_text(),flush=True)
   raise SystemExit(p.returncode)
  assert receipt["stderr"]["bytes"]==0
  path=Path(step["output"])
  proof=path/"successor1660.json" if step["mode"]=="native" else path.with_name(path.name+".successor1660.json")
  report=json.loads(proof.read_text())
  assert report["status"]=="PASS_ORIGINAL_FLOAT_CONTRACT_ON_1660" and report["build"]==bound
 assert a.inventory()==frozen and a.binding(a.PROFILE).bind_build(build,binary)==bound
 config=a.config()
 result=dict(status="PASS_TEN_ORIGINAL_FLOAT_FAMILIES_ON_STANDALONE1660",steps=37,build=bound,
  sources=frozen,processes=receipts,
  matrix=dict(cases=sum(x["cases"] for x in config["families"].values()),
   calls=sum(x["calls"] for x in config["families"].values()),
   frames=sum(x["frames"] for x in config["families"].values()),
   owner_observations=sum(x["owner_observations"] for x in config["families"].values()),
   native_children=sum(x["native_children"] for x in config["families"].values())),
  controls=dict(frames=sum(x["frames"] for x in config["controls"].values()),
   owner_observations=sum(x["owner_observations"] for x in config["controls"].values()),
   native_children=sum(x["native_children"] for x in config["controls"].values())),
  new_native_image_actually_executed=True,reference_populations_reused_with_original_readers=True,
  torch_executed_here=False,parent_native_acceptance_inherited=False,
  raw_evidence_embedded_in_compact_report=False,full_pytorch_rewrite_complete=False)
 save(output/"combined-report.json",result)
 print(json.dumps({key:result[key] for key in ("status","steps","matrix","controls")},sort_keys=True),flush=True)
if __name__=="__main__":main()
