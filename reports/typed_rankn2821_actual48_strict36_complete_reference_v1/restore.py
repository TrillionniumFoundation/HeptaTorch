#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,stat,sys,tarfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input');b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'entire stable input');return b
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);audit=dict(original_open_attempts=0)
 def audit_hook(event,args):
  if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
   x=os.path.abspath(os.fsdecode(args[0]))
   if x=='/data' or x.startswith('/data/'):
    audit['original_open_attempts']+=1;raise RuntimeError('no original desktop read permitted')
 sys.addaudithook(audit_hook)
 mraw=read(a.packet/'manifest.json');need(pin(mraw)==dict(bytes=26711,sha256='34aa5f1602ac61f31811238c01ac0f5044a185fbc8015f2312d10f06093a4131'),'whole actual original36 manifest');m=json.loads(mraw)
 praw=read(a.packet/'parts.json');need(pin(praw)==dict(bytes=1906,sha256='aa1d6149a4d289825b5c579ccbd53c8fd4c04e7e064991fedde8ade8cb40df4e'),'whole actual original fragment manifest');parts=json.loads(praw)
 fragments=[];offset=0
 for row in parts['parts']:
  need(row['offset']==offset,'complete ordered original fragment')
  text=read(a.packet/row['name']);need(pin(text)==row['text'],'every whole original Git fragment')
  raw=base64.b64decode(text.strip(),validate=True);need(pin(raw)==row['decoded'],'whole decoded original fragment');fragments.append(raw);offset+=len(raw)
 archive=b''.join(fragments);need(pin(archive)==m['archive']==parts['whole'],'entire version-pinned original compressed archive')
 for row in parts['parts']:
  b=archive[row['offset']:row['offset']+row['decoded']['bytes']];need(pin(b)==row['decoded'],'whole decoded original fragment');text=base64.b64encode(b)+b'\n';need(pin(text)==row['text'],'whole original publication fragment');(out/row['name']).write_bytes(text)
 path=out/'payload.tar.xz';path.write_bytes(archive);del archive
 (out/'manifest.json').write_bytes(mraw);(out/'parts.json').write_bytes(praw)
 rows=m['members'];objects=m['objects'];need(len(rows)==m['files']==36 and m['logical_bytes']==25796773,'original36 census')
 byobj={}
 for row in rows:byobj.setdefault(row['object'],[]).append(row)
 restored=out/'restored';restored.mkdir();seen=set()
 with tarfile.open(path,'r:xz') as t:
  for ti in t:
   need(ti.isfile() and ti.name in objects and ti.name not in seen and ti.size==objects[ti.name]['bytes'],'exact original tar member');seen.add(ti.name)
   b=t.extractfile(ti).read();need(pin(b)==objects[ti.name],'entire original object')
   for row in byobj[ti.name]:
    rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete original path')
    dest=restored/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:f.write(b)
    dest.chmod(row['mode'])
 need(seen==set(objects) and {p.relative_to(restored).as_posix() for p in restored.rglob('*') if p.is_file()}=={r['path'] for r in rows},'exact complete restored file census')
 for row in rows:
  p=restored/row['path'];need(pin(read(p))=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(p.stat().st_mode)==row['mode'],'every original full byte and mode')
 relocation={r['original_path']:str(restored/r['path']) for r in rows}
 suite=json.loads(read(restored/'reference48/actual-v1/report.json'))
 required=set(suite['inputs'])|set(suite['fixed_sources'])|{suite['before']['path'],suite['after']['path']}
 need(required<=set(relocation),'all exact complete original reference inputs restored')
 mapping={k:relocation[k] for k in sorted(required)}
 (out/'reference-relocations.json').write_text(json.dumps(mapping,sort_keys=True,indent=2)+'\n')
 need(read(mapping[suite['before']['path']])==read(mapping[suite['after']['path']]),'complete actual custody before and after equal')
 need(audit==dict(original_open_attempts=0),'zero original desktop reads')
 report=dict(status='PASS_ALL_ORIGINAL36_REFERENCE_FILES_BYTES_MODES_AND_FULL_CUSTODY_RESTORED',files=36,bytes=m['logical_bytes'],unique_files=len(objects),archive=m['archive'],manifest=pin(mraw),original_read_audit=audit,relocation_input_count=len(mapping),original_reference_executed=False,current_private_environment_rechecked=False)
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
