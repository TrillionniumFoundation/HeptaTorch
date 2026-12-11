#!/usr/bin/env python3
"""Restore whole parent sources and support from the published source packet."""
import argparse,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def read(p,pin=None):
 a=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size,"stable published file");need(pin is None or sha(b)==pin,"whole published SHA");return b
def restore(output):
 mapping=json.loads(read(HERE/"source-file-map.json"))
 def original(row):
  item=mapping[row["path"]];p=Path(item["relative_path"]);need(not p.is_absolute()and".."not in p.parts,"safe member")
  b=read(HERE/p,row["sha256"]);need(len(b)==row["bytes"],"full extent");return b
 def layer(current,name):
  d=json.loads(read(HERE/name/"whole-source-derivation.json"));need(sha(current)==d["source_sha256"]and len(current)==d["source_bytes"],"whole candidate")
  suffix=b"".join(original(r)for r in d["added_functions"]);need(current.endswith(suffix),"whole helper suffix");inverse=current[:-len(suffix)]
  for r in d["changed_functions"]:
   before=original(r["before"]);after=original(r["after"]);need(inverse.count(after)==1,"unique body inverse");inverse=inverse.replace(after,before,1)
  need(sha(inverse)==d["parent_sha256"],"whole parent")
  forward=inverse
  for r in d["changed_functions"]:
   before=original(r["before"]);after=original(r["after"]);need(forward.count(before)==1,"unique forward body");forward=forward.replace(before,after,1)
  need(forward+suffix==current,"entire forward reconstruction");return inverse
 caff=read(HERE/"caff1270/aggregate.hepta","caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b")
 intermediate=layer(caff,"caff1270");parent=layer(intermediate,"intermediate1265")
 need(sha(parent)=="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b","entire single-owner ancestor")
 support=json.loads(read(HERE/"caff1270/complete-support-and-build-derivation.json"));restored={};modes={}
 identities=json.loads(read(HERE/"source-ancestor-identities.json"))
 for r in support["files"]:
  before=original(r["before"]);text=original(r["after"]).decode()
  for e in reversed(r["edits"]):
   need(text.count(e["after"])==e["count"],"entire support inverse");text=text.replace(e["after"],e["before"],e["count"])
  need(text.encode()==before,"whole support restored");name="original-"+r["role"]+(".py"if r["role"]=="build"else".hepta");restored[name]=before;modes[name]=mapping[r["before"]["path"]]["mode"]
 restored["original-step_impl.hepta"]=original(support["original_step"]);modes["original-step_impl.hepta"]=mapping[support["original_step"]["path"]]["mode"];restored["intermediate1265.hepta"]=intermediate;restored["single-owner1251.hepta"]=parent
 for key in ("intermediate1265.hepta","single-owner1251.hepta"):
  need(sha(restored[key])==identities[key]["sha256"]and len(restored[key])==identities[key]["bytes"],"whole ancestor identity");modes[key]=identities[key]["mode"]
 output=Path(output).absolute();output.mkdir(parents=True,exist_ok=False);rows=[]
 for name,b in sorted(restored.items()):
  p=output/name
  with p.open("xb")as f:f.write(b)
  p.chmod(modes[name]);need(read(p,sha(b))==b and stat.S_IMODE(p.stat().st_mode)==modes[name],"actual restored bytes and original mode");rows.append(dict(path=name,bytes=len(b),sha256=sha(b),mode=modes[name]))
 result=dict(status="PASS_COMPLETE_CAFF_7DE_5BC_SOURCE_AND_SUPPORT_RESTORATION",source_sha256=sha(caff),files=rows,product_code_executed=False)
 (output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",required=True);print(json.dumps(restore(p.parse_args().output),sort_keys=True))
