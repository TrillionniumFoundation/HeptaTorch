#!/usr/bin/env python3
"""Read the complete frozen source population before/after this independent CI run."""
from pathlib import Path
import argparse,ast,hashlib,json,os,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
 with path.open('rb')as stream:
  need(sig(os.fstat(stream.fileno()))==sig(a),'same source fd')
  raw=stream.read();need(sig(os.fstat(stream.fileno()))==sig(a),'full source fd through EOF')
 need(sig(path.lstat())==sig(a)and len(raw)==a.st_size,'stable whole source')
 return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(a.st_mode),physical=sig(a))
def capture(repository,expected_sha):
 repository=Path(repository).resolve(strict=True)
 lock_raw,lock_meta=read(HERE/'source-lock.json')
 need(pin(lock_raw)['sha256']==expected_sha,'entire externally frozen source lock')
 lock=json.loads(lock_raw);need(lock['schema']=='heptatorch.saved_adleaf60001_main2352.native20.source-lock.v1','source lock schema')
 expected=lock['files'];need(len(expected)==lock['files_count']and all(not Path(k).is_absolute()and'..'not in Path(k).parts for k in expected),'complete finite input paths')
 rows={};modules=0
 for rel,wanted in expected.items():
  p=repository/rel;need(p.resolve(strict=True)==p,'no source parent symlink')
  raw,meta=read(p);need(pin(raw)==wanted,('whole source bytes/SHA/Git',rel));rows[rel]=meta
  if rel.endswith('.py'):compile(raw,rel,'exec',dont_inherit=True,optimize=0);modules+=1
  elif rel.endswith('.json'):json.loads(raw)
 interpreter=Path(sys.executable).resolve(strict=True);_,python=read(interpreter)
 for rel,meta in rows.items():need(read(repository/rel)[1]==meta,'all source metadata stable after complete read')
 need(read(HERE/'source-lock.json')==(lock_raw,lock_meta),'source lock itself stable')
 return dict(schema='heptatorch.saved_adleaf60001_main2352.native20.current-source-census.v1',
  repository=str(repository),source_lock=lock_meta,files=rows,Python_AST_modules=modules,
  actual_interpreter=python,python=sys.version,flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.dont_write_bytecode),
  candidate_executed=False,Torch_executed=False)
def main():
 p=argparse.ArgumentParser()
 for key in ('repository','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--lock-sha256',required=True);p.add_argument('--before',type=Path)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated source census')
 value=capture(a.repository,a.lock_sha256)
 if a.before is not None:need(json.loads(read(a.before)[0])==value,'whole source and interpreter census unchanged after execution')
 need(not a.output.exists(),'fresh source census');a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('x')as f:f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status='PASS_COMPLETE_FROZEN_SOURCE_CENSUS',files=len(value['files']),Python_AST_modules=value['Python_AST_modules'],after=a.before is not None),sort_keys=True))
if __name__=='__main__':main()
