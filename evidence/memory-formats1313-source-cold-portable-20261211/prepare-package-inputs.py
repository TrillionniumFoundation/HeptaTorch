#!/usr/bin/env python3
"""Freeze complete stable file identities for one source/build publication."""
from pathlib import Path
import argparse,hashlib,json
PACKAGER=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-memory-formats1313-source-cold-portable-v1.py")
PACKAGER_SHA="bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--seed",type=Path,required=True)
 ap.add_argument("--expected-seed",required=True)
 ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args()
 pr=PACKAGER.read_bytes()
 assert hashlib.sha256(pr).hexdigest()==PACKAGER_SHA,"pinned stable reader"
 ns={"__name__":"publication_inventory","__file__":str(PACKAGER)}
 exec(compile(pr,str(PACKAGER),"exec"),ns)
 read,need,sha,js=(ns[k]for k in("read","need","sha","js"))
 sr,_=read(a.seed);need(sha(sr)==a.expected_seed,"whole seed")
 seed=json.loads(sr);need(seed["schema"]=="heptatorch.memoryformats1313.package-seed.v1","seed schema")
 cfg={k:seed[k]for k in("output","evidence_prefix","source_sha256","native_sha256","generated")}
 cfg["schema"]="heptatorch.memoryformats1313.source-cold-publication-inputs.v1"
 cfg["files"]=[];snapshots=[];paths=set()
 for row in seed["files"]:
  p=Path(row["path"]);need(not p.is_absolute()and".."not in p.parts and str(p)==row["path"]and row["path"]not in paths,"unique canonical Git path")
  paths.add(row["path"]);raw,mode=read(row["source"]);digest=sha(raw)
  if"sha256"in row:need(digest==row["sha256"],"supplied hash: "+row["source"])
  if"bytes"in row:need(len(raw)==row["bytes"],"supplied size: "+row["source"])
  need(raw.decode("utf-8").encode()==raw,"complete UTF8")
  cfg["files"].append(dict(row,bytes=len(raw),sha256=digest))
  snapshots.append((row["source"],raw,mode))
 for row in cfg["generated"]:
  p=Path(row["path"]);need(not p.is_absolute()and".."not in p.parts and str(p)==row["path"]and row["path"]not in paths,"unique generated path")
  paths.add(row["path"]);row["content"].encode("utf-8")
 for suffix in("/package.py","/package-inputs.json"):
  need(cfg["evidence_prefix"]+suffix not in paths,"automatic package path")
 for path,raw,mode in snapshots:
  after,after_mode=read(path);need(after==raw and after_mode==mode,"full source unchanged: "+path)
 need(read(a.seed)[0]==sr and read(PACKAGER)[0]==pr,"seed and reader unchanged")
 out=a.output;need(out.is_absolute()and out.parent.resolve(strict=True)==out.parent and not out.exists(),"new canonical config")
 cr=js(cfg)
 with out.open("xb")as f:f.write(cr)
 need(read(out)[0]==cr,"whole config readback")
 print(json.dumps(dict(status="PASS_COMPLETE_PUBLICATION_INPUTS_FROZEN",files=len(cfg["files"]),generated=len(cfg["generated"]),expected_total_leaves=len(cfg["files"])+len(cfg["generated"])+2,config_path=str(out),config_bytes=len(cr),config_sha256=sha(cr),complete_original_bytes=sum(len(x[1])for x in snapshots),source_sha256=cfg["source_sha256"],native_sha256=cfg["native_sha256"],source_and_native_reexecuted=False,git_mutated=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
