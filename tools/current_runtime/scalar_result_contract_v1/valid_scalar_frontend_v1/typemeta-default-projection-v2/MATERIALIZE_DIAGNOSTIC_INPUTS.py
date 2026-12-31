#!/usr/bin/env python3
"""Materialize complete frozen diagnostic inputs. Does not execute a model/native."""
import argparse,hashlib,json,stat
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
EXPECTED={"bytes":4456,"sha256":"3cbec70c392f2f2c4bf41ddc06748e1eb20c5a44c963932a3ba3a32bafc3ea58"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def read(root,name,want):
 p=PurePosixPath(name);need(not p.is_absolute() and ".."not in p.parts and str(p)==name,'normalized repository path')
 path=root.joinpath(*p.parts);need(not any(x.is_symlink()for x in [path,*path.parents]if x!=root.parent),'no symlink input')
 with path.open('rb')as f:
  a=f.fileno();import os
  before=os.fstat(a);need(stat.S_ISREG(before.st_mode),'regular input');raw=f.read();after=os.fstat(a)
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'same whole input')
 need(pin(raw)=={k:want[k]for k in ('bytes','sha256')},'complete input pin')
 if 'git_blob_sha'in want:need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==want['git_blob_sha'],'complete Git identity')
 return raw
def main():
 p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 repository=a.repository.resolve(strict=True);out=a.output.absolute();need(not out.exists(),'fresh output only')
 raw=(HERE/'MATERIALIZATION_INPUTS.json').read_bytes();need(pin(raw)==EXPECTED,'whole input specification');spec=json.loads(raw)
 payload=[]
 for row in spec['files']:payload.append((row['destination'],read(repository,row['source'],row)))
 m=spec['Cpp_proof_manifest'];manifest=json.loads(read(repository,m['target'],m));pieces=[];cursor=0
 for index,row in enumerate(manifest['parts']):
  need(row['index']==index and row['char_start']==cursor,'complete ordered C++ proof')
  part=read(repository,row['target'],row);text=part.decode();need(len(text)==row['char_end']-row['char_start'],'whole text extent')
  cursor=row['char_end'];pieces.append(part)
 proof=b''.join(pieces);need(pin(proof)==spec['complete_Cpp_proof'],'whole original source proof')
 payload.append(('cpp-source-replay/PROOF.json',proof));out.mkdir(parents=True)
 for name,raw in payload:
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(raw)
  need(target.read_bytes()==raw,'complete materialized output')
 report=dict(status='PASS_COMPLETE_DIAGNOSTIC_INPUT_MATERIALIZATION',files=[dict(path=n,**pin(raw))for n,raw in payload],model_executed=False,native_executed=False)
 (out/'MATERIALIZATION_REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'status':report['status'],'files':len(payload)}))
if __name__=='__main__':main()
