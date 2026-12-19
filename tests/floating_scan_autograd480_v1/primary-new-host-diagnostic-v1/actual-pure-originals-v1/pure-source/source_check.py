#!/usr/bin/env python3
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def validate(root=HERE):
 lock=json.loads((root/'source-lock.json').read_bytes())
 need(not any(p.is_symlink()for p in root.rglob('*')),'no source symlinks')
 need({p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'whole closed pure source')
 raw={}
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'regular0644 source')
  b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable source')
  need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'complete source pin');raw[row['path']]=b
  if p.suffix=='.py':ast.parse(b,filename=str(p));compile(b,str(p),'exec')
 old=raw['basis-diagnose.py'].decode();new=raw['compare.py'].decode()
 fields=old[old.index('FIELDS='):old.index('ROOT=')]
 helpers=old[old.index('def need('):old.index('def read(')]
 tensors=old[old.index('def tensors('):old.index('def main(')]
 loop=old[old.index("refs=reference['rows'];rows=native['observations']"):old.index(' result=dict(schema=')]
 for name,text in [('all14 fields',fields),('pin and encode',helpers),('all tensor traversal',tensors),('all complete480 strict comparisons',loop)]:need(new.count(text)==1,'whole retained '+name)
 tree=ast.parse(raw['replay.py']);classes=[x for x in ast.walk(tree)if isinstance(x,ast.ClassDef)]
 need(len(classes)==1 and classes[0].name=='Session' and {x.name for x in classes[0].body if isinstance(x,ast.FunctionDef)}=={'__init__','issue','finish'},'only pure transport replacement')
 source=raw['run.py'].decode();need('sys.addaudithook(audit)'in source and 'R.replay_case('in source and 'C.compare(reference,native)'in source,'pure audit and all raw/full14 execution')
 need(source.index('sys.addaudithook(audit)')<source.index('def main('),'audit installed before loading observer')
 need("set(request)=="in source and "native['cases']==len(native['observations'])==len(cases)==480"in source,'complete explicit input and case population')
 need('range(0,max(len(a),len(b)),w)'in new and 'type(want[f])is type(got[f])and want[f]==got[f]'in new,'exact original typed word comparison')
 return dict(schema='scan480.pure-source-check.v1',status='PASS_SOURCE_ONLY',files=len(raw)+1,whole_original_comparison_retained=True,raw_replay_transport_only=True,actual_replay_executed=False,native_executed=False,Torch_executed=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python')
 report=validate();a.output.mkdir(parents=True,exist_ok=False);b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(a.output/'report.json').write_bytes(b);print(json.dumps(dict(status=report['status'],report=pin(b)),sort_keys=True))
if __name__=='__main__':main()
