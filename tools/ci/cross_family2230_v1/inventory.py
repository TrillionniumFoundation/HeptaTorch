#!/usr/bin/env python3
"""Export only the complete 527-file inventory of the newly cold-built parent."""
import argparse,hashlib,json,stat,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--binding",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 b=json.loads(a.binding.read_bytes());need(b["status"]=="PASS_COMPLETE_UNIFIED2191_COLD_PAIR","complete fresh parent pair")
 second=b["binding"]["second"];root=Path(second["root"]);rows=second["files"]
 need(len(rows)==527 and b["cold_builds"]==2 and b["artifacts_per_build"]==527,"whole independent parent population")
 need(set(rows)=={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()},"no missing or extra parent artifact")
 for name,wanted in rows.items():
  p=root/name;s=p.lstat();raw=p.read_bytes();t=p.lstat()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"single-link parent artifact")
  need(all(getattr(s,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable parent")
  need(dict(bytes=len(raw),mode=stat.S_IMODE(s.st_mode),sha256=hashlib.sha256(raw).hexdigest())==wanted,"entire actual parent bytes/mode")
 need(not a.output.exists(),"new CI inventory")
 a.output.write_text(json.dumps(rows,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status="PASS_COMPLETE_FRESH527_PARENT_INVENTORY",files=527,sha256=hashlib.sha256(a.output.read_bytes()).hexdigest())))
if __name__=="__main__":main()
