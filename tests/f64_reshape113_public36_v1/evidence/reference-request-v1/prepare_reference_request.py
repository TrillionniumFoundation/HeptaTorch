#!/usr/bin/env python3
"""Freeze one bounded stdin stage for the new24 fixed-reference collection."""
from pathlib import Path
import ast,base64,hashlib,json,os
HERE=Path(__file__).resolve().parent
OUT=HERE/'reference-request-v1'
PREFIX='tests/f64_reshape113_public36_v1/evidence/reference-request-v1'
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def oid(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);OUT.mkdir(exist_ok=False);source=HERE/'reference-v2';index=(source/'source-index.json').read_bytes();need(pin(index)==dict(bytes=4609,sha256='ef2fc9238001464e193a4cb2d2ded9ad5c2343fc0ac28b82fa65418cff9397c9'),'frozen complete32 source');locked=json.loads(index)['files'];need(len(locked)==31,'whole fixed source count');records=[]
 for name,want in sorted({**locked,'source-index.json':pin(index)}.items()):
  raw=(source/name).read_bytes();need(pin(raw)==want,'complete frozen source '+name);records.append(dict(path=name,content=raw.decode('utf-8'),**want))
 payload=enc(dict(schema='heptatorch.f64-reshape113.public24.stage-input.v1',files=records));need(len(payload)<1048576,'original bounded stdin transport')
 root='/tmp/HeptaTorch-f64-reshape113-public24-fixed-reference-H-v1'
 environment='/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json'
 code='''import ast,hashlib,json,os,stat,sys
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated stage")
os.umask(0o022)
expected=PAYLOAD_PIN
raw=sys.stdin.buffer.read(expected["bytes"]+1)
need(pin(raw)==expected,"whole bounded frozen stage stdin")
payload=json.loads(raw);need(payload["schema"]=="heptatorch.f64-reshape113.public24.stage-input.v1" and len(payload["files"])==32,"complete new reference source population")
root=Path(ROOT_PATH);root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
seen=set()
for row in payload["files"]:
 name=Path(row["path"]);need(not name.is_absolute() and ".."not in name.parts and row["path"]not in seen,"unique bounded source path");seen.add(row["path"])
 body=row["content"].encode("utf-8");need(pin(body)=={k:row[k]for k in("bytes","sha256")},"whole immutable source body")
 if name.suffix==".py":ast.parse(body,filename=row["path"])
 target=package/name;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as stream:stream.write(body)
 target.chmod(0o644);s=target.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and target.read_bytes()==body,"complete physical source readback")
manifest=(package/"source-index.json").read_bytes();need(pin(manifest)==SOURCE_PIN,"entire frozen source manifest")
need({p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==seen==set(json.loads(manifest)["files"])|{"source-index.json"},"closed source directory without execution artifacts")
argv=["/usr/bin/python3","-I","-S","-B",str(package/"run.py"),"--environment",ENV_PATH,"--environment-sha256","b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","--source-manifest-sha256",SOURCE_PIN["sha256"],"--output",str(root/"reference")]
record=dict(status="STAGED_COMPLETE32_BEFORE_REFERENCE",payload=expected,source_manifest=pin(manifest),files=32,argv=argv,source_commit="5aba6d1abb25c6fc5253ca162f51a0eacc29dd3b",original84_reference_not_resampled=True)
(root/"stage.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\\n")
print(json.dumps(record,sort_keys=True),flush=True)
os.execv(argv[0],argv)
'''
 code=code.replace('PAYLOAD_PIN',repr(pin(payload))).replace('ROOT_PATH',repr(root)).replace('SOURCE_PIN',repr(pin(index))).replace('ENV_PATH',repr(environment));ast.parse(code)
 request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',code],cwd='/tmp',timeout_seconds=3600,idempotency_key='heptatorch-f64-reshape113-public24-fixed-reference-v1-5aba6d1a',stdin=payload.decode('utf-8'))
 files={'stage.py':code.encode(),'stage-input.json':payload,'request.json':enc(request),'request-summary.json':enc(dict(host='desktop',executable='/usr/bin/python3',flags=['-I','-S','-B'],cwd='/tmp',timeout_seconds=3600,inner_timeout_seconds=1200,original_resource_limits_unchanged=True,source_commit='5aba6d1abb25c6fc5253ca162f51a0eacc29dd3b',source_manifest=pin(index),stage=pin(code.encode()),stdin=pin(payload),request=pin(enc(request)),output_root=root,reference_root=root+'/reference',oracle_lock=str(Path(environment).parent/'private/strict-oracle.lock'),new_cases=24,new_snapshots=160,fields=14,original84_reference_resampled=False,actual_execution_pending=True)),'prepare_reference_request.py':Path(__file__).read_bytes()}
 rows=[]
 for rel,raw in sorted(files.items()):
  q=OUT/rel;q.write_bytes(raw);q.chmod(0o644);need(q.read_bytes()==raw,'entire local request readback');rows.append(dict(path=PREFIX+'/'+rel,**pin(raw),git_blob=oid(raw),base64=base64.b64encode(raw).decode()))
 manifest=enc(dict(schema='heptatorch.immutable-publication.v1',description='Single new24 fixed-reference request, frozen before launch. Original32 source package, generation3 lock, all11 predicates/custody and1200/3600 budgets retained; original84 not recollected.',files=[{k:v for k,v in row.items()if k!='base64'}for row in rows]));(OUT/'publication-manifest.json').write_bytes(manifest);rows.append(dict(path=PREFIX+'/publication-manifest.json',**pin(manifest),git_blob=oid(manifest),base64=base64.b64encode(manifest).decode()));(OUT/'publication-rows.json').write_bytes(enc(rows));print(json.dumps(dict(files=len(rows),manifest={k:v for k,v in rows[-1].items()if k!='base64'},request=pin(enc(request)),stdin=pin(payload)),sort_keys=True))
if __name__=='__main__':main()
