#!/usr/bin/env python3
"""Restore only complete Git packet bytes; reject every access to original execution paths."""
import sys,os,stat,json,hashlib,base64,gzip,tarfile,argparse
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'regular single link input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable entire input');return b
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 packet=a.packet.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 denied=('/tmp/heptatorch-root-f64ad-v8-runtime-v1','/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/successor-v7','/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/successor-v8','/tmp/heptatorch-root-f64ad-v7-runtime-v2','/tmp/heptatorch-root-f64ad-v7-runtime-v1','/tmp/heptatorch-r3-f64ad2836-pure48-source-v1','/tmp/heptatorch-r3-f64ad2836-pure48-v1','/tmp/heptatorch-r3-f64ad2836-strict48-source-v1','/tmp/heptatorch-r3-f64ad2836-strict48-v1','/tmp/heptatorch-r3-f64ad2836-strict48-actual-v1','/tmp/heptatorch-r3-f64ad2836-reference48-relocated-v1','/tmp/heptatorch-r3-f64ad2836-qualification-authority-v1');audit={'original_open_attempts':0}
 def audit_hook(event,args):
  if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
   path=os.path.abspath(os.fsdecode(args[0]))
   if any(path==root or path.startswith(root+'/') for root in denied):
    audit['original_open_attempts']+=1;raise RuntimeError('original execution unavailable to independent reader')
 sys.addaudithook(audit_hook)
 pr=read(packet/'parts.json');need(pin(pr)==dict(bytes=9236,sha256="509387e8d791028c15e33979a9f52107bd9d09462f5b4206352d9f8d9d63ae63"),'whole fixed part manifest');parts=json.loads(pr)
 mr=gzip.decompress(base64.b64decode(read(packet/'manifest.json.gz.b64'),validate=False));need(pin(mr)==parts['manifest'],'whole original physical manifest')
 manifest=json.loads(mr);need(manifest['files']==3256 and manifest['logical_bytes']==290302908 and len(manifest['directories'])==343,'exact frozen3256 file and343 directory census')
 (out/'manifest.json').write_bytes(mr);archive=out/'payload.tar.xz'
 with archive.open('xb') as w:
  offset=0
  for row in parts['parts']:
   need(row['offset']==offset and row['name']=='payload.%03d.b64'%len([v for v in parts['parts'] if v['offset']<offset]),'exact ordered fragments')
   text=read(packet/row['name']);need(pin(text)==row['text'],'whole Git text fragment')
   b=base64.b64decode(text.strip(),validate=True);need(pin(b)==row['decoded'],'every complete decoded fragment')
   w.write(b);offset+=len(b)
 need(pin(read(archive))==parts['whole']==manifest['archive'],'whole compressed archive')
 denied=denied+tuple(x['original_path'] for x in manifest['members'])
 rows=manifest['members'];objects=manifest['objects'];byobj={}
 need(len(rows)==len({r['path'] for r in rows})==3256,'unique exact original paths')
 for row in rows:
  rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'ordinary relative member')
  need(row['object']=='objects/'+row['sha256'] and objects[row['object']]=={k:row[k] for k in ('bytes','sha256')},'full object join')
  byobj.setdefault(row['object'],[]).append(row)
 restored=out/'restored';restored.mkdir();seen=set()
 for row in sorted(manifest['directories'],key=lambda x:len(Path(x['path']).parts)):
  rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'safe original directory')
  q=restored/rel;q.mkdir(parents=True,exist_ok=True);q.chmod(row['mode'])
 with tarfile.open(archive,'r:xz') as tar:
  for ti in tar:
   need(ti.isfile() and ti.name in objects and ti.name not in seen and ti.size==objects[ti.name]['bytes'],'exact tar member')
   seen.add(ti.name);b=tar.extractfile(ti).read();need(pin(b)==objects[ti.name],'whole complete object')
   for row in byobj[ti.name]:
    q=restored/row['path'];q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb') as f:f.write(b)
    q.chmod(row['mode'])
 need(seen==set(objects),'exact unique objects')
 actual={q.relative_to(restored).as_posix() for q in restored.rglob('*') if q.is_file()};need(actual=={r['path'] for r in rows},'entire restored census')
 need({q.relative_to(restored).as_posix() for q in restored.rglob('*') if q.is_dir()}=={x['path'] for x in manifest['directories']},'every original directory including empty preflight')
 for row in manifest['directories']:need(stat.S_IMODE((restored/row['path']).stat().st_mode)==row['mode'],'every original directory mode')
 for row in rows:
  q=restored/row['path'];need(pin(read(q))=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(q.stat().st_mode)==row['mode'],'each original byte and original filesystem mode')
 lookup={r['original_path']:restored/r['path'] for r in rows};owners={};endpoints=logical=framefiles=0
 for row in rows:
  if row['path'].endswith('/frames.json'):
   frames=json.loads(read(restored/row['path']));framefiles+=1
   for frame in frames:
    for side in ('before','after'):
     owner=frame[side];z=owner['archive'];b=read(lookup[z['path']]);need(pin(b)=={k:z[k] for k in ('bytes','sha256')},'whole physical Owner gzip')
     key=(z['sha256'],owner['raw']['sha256'])
     if key not in owners:
      raw=gzip.decompress(b);need(pin(raw)==owner['raw'] and len(raw)==owner['length'],'whole logical Owner');owners[key]=len(raw)
     need(owners[key]==owner['length'],'every full Owner endpoint');endpoints+=1;logical+=owner['length']
 original=json.loads(read(packet/'restore-report.json'))
 expected=dict(files=len(rows),directories=len(manifest['directories']),explicit_original_empty_preflight_preserved=(restored/'failed-v7-empty-preflight-v1').is_dir(),complete_build_and_strict_dependencies=len(manifest['complete_build_and_strict_dependency_pins']),logical_file_bytes=manifest['logical_bytes'],unique_files=len(objects),unique_bytes=manifest['unique_bytes'],archive=manifest['archive'],manifest=pin(mr),frame_files=framefiles,Owner_endpoints=endpoints,unique_physical_Owner_archives=len(owners),logical_Owner_bytes=logical)
 for k,v in expected.items():need(original[k]==v,'independent entire original restore predicate '+k)
 need(audit==dict(original_open_attempts=0),'zero original reads')
 result=dict(status='PASS_ALL3256_GIT_PACKET_ORIGINAL_BYTES_MODES_DIRECTORIES_AND_COMPLETE_OWNERS',**expected,original_read_audit=audit,original_execution_scope_restored=True,old_first_execution_raw_restored=False,new_native_or_Torch_executed=False,numerical_qualification_transferred=False)
 (out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
