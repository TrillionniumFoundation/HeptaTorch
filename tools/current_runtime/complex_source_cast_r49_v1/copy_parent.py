#!/usr/bin/env python3
"""Copy all pinned source/client files; record and exclude only Python bytecode caches."""
import argparse,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
GROUPS=(('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 p=argparse.ArgumentParser();p.add_argument('--assembly',type=Path,required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.assembly=a.assembly.absolute();a.output=a.output.absolute();a.index=a.index.absolute();assert a.assembly.is_dir()and not a.output.exists()and a.output not in a.assembly.parents and a.assembly not in a.output.parents
 raw=a.index.read_bytes();assert raw==(P/'PARENT_SOURCE_INDEX.json').read_bytes();I=json.loads(raw);rows={};excluded={}
 for group,directory,count in GROUPS:
  root=a.assembly/directory;files={p.relative_to(root).as_posix():p for p in root.rglob('*')if p.is_file()};assert len(I[group])==count and set(I[group])<=set(files)
  for n in set(files)-set(I[group]):
   assert '__pycache__'in Path(n).parts and n.endswith('.pyc'),'unexpected nonindexed member';excluded[directory+'/'+n]=pin(files[n].read_bytes())
  rows[group]={}
  for n,e in I[group].items():
   path=files[n];assert not path.is_symlink()and not any(p.is_symlink()for p in path.parents);b=path.read_bytes();assert pin(b)=={k:e[k]for k in('bytes','sha256')};dest=a.output/'candidate'/directory/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);assert dest.read_bytes()==b;rows[group][n]=pin(b)
 for group,directory,count in GROUPS:
  for n,e in rows[group].items():assert pin((a.assembly/directory/n).read_bytes())==e
 assert a.index.read_bytes()==raw
 report=dict(schema='r49.complex-source-cast.complete-parent-copy.v1',status='PASS_ALL110_EXACT_PARENT_COPY',source=str(a.assembly),candidate=str(a.output/'candidate'),parent_index=dict(path=str(a.index),**pin(raw)),all110_exact_bytes=True,all_inputs_unchanged=True,excluded_python_cache_files=excluded,files=rows)
 (a.output/'PARENT_PROJECTION.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(status=report['status'],candidate=report['candidate'],excluded_cache_files=len(excluded)),sort_keys=True))
if __name__=='__main__':main()
