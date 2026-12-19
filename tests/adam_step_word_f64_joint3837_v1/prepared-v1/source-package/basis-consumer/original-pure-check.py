#!/usr/bin/env python3
"""Check the exact pure successor, full file inverses and unchanged native consumer."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("package","native_gate","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete source check");inputs={}
 def read(p,want=None):
  s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"ordinary complete source")
  b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source")
  if want is not None:need(pin(b)=={k:want[k] for k in ("bytes","sha256")},"whole expected source")
  inputs[str(p)]=pin(b);return b
 r=a.package;lock=json.loads(read(r/"source-lock.json"));rows=lock["files"]
 need(len(rows)==24 and len({x["path"] for x in rows})==24,"all24 locked sources")
 need({p.relative_to(r).as_posix() for p in r.rglob("*") if p.is_file()}=={x["path"] for x in rows}|{"source-lock.json"},"closed25 source population")
 for row in rows:
  b=read(r/row["path"],row)
  if row["path"].endswith(".py"):ast.parse(b)
 native=json.loads(read(a.native_gate,dict(bytes=17490,sha256="0598d1e8d340ba5df9a98e70f9cd662d06f595978200039ace51fc342bee0579")))
 need(native["status"]=="PASS_COMPLETE_STEP_WORD_PUBLIC16_CONSUMER_SOURCE_ONLY" and native["files"]==22 and native["planned_snapshots"]==3168 and native["planned_frames"]==12744,"entire original actual native consumer gate")
 for name,want in native["source_inputs"].items():read(r/("basis-native-source-lock.json" if name=="source-lock.json" else name),want)
 d=json.loads(read(r/"pure-inverse.json"));before=read(r/"basis-original/compare_component.py",d["original"]).decode();after=read(r/"compare_component.py",d["derived"]).decode()
 forward=before
 for c in d["changes"]:
  need(forward.count(c["before"])==c["count"],"every counted forward edit");forward=forward.replace(c["before"],c["after"])
 need(forward==after,"entire derived comparator")
 backward=after
 for c in reversed(d["changes"]):
  need(backward.count(c["after"])==c["count"],"every counted reverse edit");backward=backward.replace(c["after"],c["before"])
 need(backward==before,"entire original pure comparator recovered")
 need("len(controls)==5" in after and "dict(process_attempts=0,Torch_import_attempts=0)" in after,"all original strict reader controls and no-execution audit retained")
 for p,want in list(inputs.items()):read(Path(p),want)
 report=dict(schema="heptatorch.scalar67.step-word-pure-source.v1",status="PASS_COMPLETE_PURE_CONSUMER_SOURCE_ONLY",files=25,original_native_files_whole_equal=22,complete_comparator_inverse=d,cases=16,cycles=128,snapshots=3168,frames=12744,original_negative_controls=5,source_inputs=inputs,native_executed=False,Torch_executed=False,reference_executed=False,numerical_qualification_granted=False)
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","original_native_files_whole_equal","snapshots","frames")}))
if __name__=="__main__":main()
