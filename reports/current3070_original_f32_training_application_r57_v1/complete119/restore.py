#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,sys,tarfile
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--manifest-sha256',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'true isolated restoration')
 raw=(a.package/'manifest.json').read_bytes();need(pin(raw)['sha256']==a.manifest_sha256,'external complete manifest pin');m=json.loads(raw)
 original=Path(m['source_root']);audit=dict(original_path_reads=0,processes=0,Torch_imports=0)
 def guard(event,args):
  if event in ('subprocess.Popen','os.fork','os.forkpty','os.exec','os.posix_spawn','os.system'):audit['processes']+=1;raise ValueError('no process restoration')
  if event=='import' and (args[0]=='torch' or str(args[0]).startswith('torch.')):audit['Torch_imports']+=1;raise ValueError('no Torch restoration')
  if event in ('open','os.listdir','os.scandir') and args and isinstance(args[0],(str,bytes,os.PathLike)):
   q=Path(os.fsdecode(args[0])).absolute()
   if q==original or original in q.parents:audit['original_path_reads']+=1;raise ValueError('original path access denied')
 sys.addaudithook(guard)
 data=(a.package/'payload.tar.xz').read_bytes();need(pin(data)==m['archive'],'entire compressed archive pin')
 rows=m['files'];need(len(rows)==m['total_files']==119 and len({r['member'] for r in rows})==119,'all119 unique original member census')
 expected={r['member']:r for r in rows};a.output.mkdir(parents=True,exist_ok=False)
 for name,mode in sorted(m['directories'].items(),key=lambda item:len(Path(item[0]).parts)):
  q=Path(name);need(not q.is_absolute() and '..' not in q.parts,'contained directory');(a.output/q).mkdir(exist_ok=False)
 seen=set()
 with tarfile.open(a.package/'payload.tar.xz','r:xz') as tf:
  for member in tf:
   name=member.name;q=Path(name);need(member.isfile() and not member.issym() and not member.islnk() and not q.is_absolute() and '..' not in q.parts,'only contained regular originals')
   need(name in expected and name not in seen,'all and only archive members');r=expected[name];need(member.mode==r['mode'] and member.size==r['bytes'],'original member mode and bytes')
   f=tf.extractfile(member);need(f is not None,'original bytes');b=f.read();need(pin(b)=={k:r[k] for k in ('bytes','sha256')},'every complete original byte')
   target=a.output/q
   with target.open('xb') as out:out.write(b)
   target.chmod(r['mode']);seen.add(name)
 need(seen==set(expected),'complete member census')
 for name,mode in m['directories'].items():(a.output/name).chmod(mode)
 need({p.relative_to(a.output).as_posix() for p in a.output.rglob('*') if p.is_file()}==set(expected),'all and only physical originals')
 for name,r in expected.items():
  f=a.output/name;need(not f.is_symlink() and stat.S_ISREG(f.lstat().st_mode) and stat.S_IMODE(f.stat().st_mode)==r['mode'] and pin(f.read_bytes())=={k:r[k] for k in ('bytes','sha256')},'physical whole original restoration and mode')
 need(pin((a.package/'payload.tar.xz').read_bytes())==m['archive'] and (a.package/'manifest.json').read_bytes()==raw,'package unchanged')
 report=dict(status='PASS_COMPLETE119_PHYSICAL_RESTORE_WITHOUT_ORIGINAL_PATHS',files=119,bytes=m['total_bytes'],directories=len(m['directories']),manifest=pin(raw),archive=m['archive'],audit=audit,qualification_replayed=False,external_cold_build_products_included=False)
 with a.report.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
