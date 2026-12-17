"""Publish a frozen scheduling snapshot and retrieve every byte; never change refs."""
import base64,hashlib,json,lzma,shutil,stat,subprocess,sys,types
from pathlib import Path,PurePosixPath
ROOT=Path('/data/heptatorch-26f138-original35-common2662-matrix-publication-r3-v3')
PREFIX='reports/original35_common2662_actual_join_matrix_r3_v3'
REPO='TrillionniumFoundation/HeptaTorch'
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def publish(p):
 name=p.relative_to(ROOT/"files").as_posix() if p.is_relative_to(ROOT/"files") else p.name
 b=p.read_bytes();mode=stat.S_IMODE(p.stat().st_mode);sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();gh=shutil.which('gh');assert gh
 r=subprocess.run([gh,'api','--method','POST','repos/'+REPO+'/git/blobs','--input','-'],input=encoded(dict(encoding='base64',content=base64.b64encode(b).decode())),capture_output=True,timeout=120);assert r.returncode==0 and json.loads(r.stdout)['sha']==sha
 r=subprocess.run([gh,'api','repos/'+REPO+'/git/blobs/'+sha],capture_output=True,timeout=120);assert r.returncode==0;doc=json.loads(r.stdout);got=base64.b64decode(doc['content']);assert doc['encoding']=='base64' and doc['size']==len(b) and got==b
 restored=ROOT/'git-readback'/name;save(restored,got,mode);assert restored.read_bytes()==b and stat.S_IMODE(restored.stat().st_mode)==mode
 row=dict(path=PREFIX+'/'+name,blob_sha=sha,git_sha=sha,mode=mode,**identity(b),desktop_path=str(p),encoding=('base64' if p.suffix=='.xz' else 'utf-8'),complete_git_readback_equal=True)
 print(json.dumps(dict(path=row['path'],bytes=len(b),blob_sha=sha)),flush=True);return row
def main():
 supplied=json.loads(lzma.decompress(base64.b64decode(sys.stdin.buffer.read())));ROOT.mkdir();files=ROOT/'files';files.mkdir()
 for name,row in supplied['files'].items():
  rel=PurePosixPath(name);assert not rel.is_absolute() and '..' not in rel.parts and str(rel)==name;b=base64.b64decode(row['data']);assert identity(b)=={k:row[k] for k in ('bytes','sha256')};save(files/name,b,row['mode'])
 x=json.loads((files/'matrix.json').read_bytes());assert x['cases_total']==16365 and x['groups_total']==35 and not x['all35_qualified'] and x['full_project_status']=='HOLD'
 identities=json.loads((files/'lossless-observation-identities.json').read_bytes())
 packed=Path(identities['compressed_observation_path']).read_bytes();assert identity(packed)==identities['packed']
 raw=lzma.decompress(packed);assert identity(raw)==identities['full'] and raw==Path(identities['complete_observation_path']).read_bytes()
 save(files/'complete-observer-result.json.xz',packed)
 verifier=types.ModuleType('complete_matrix_observation_verifier');verifier.__file__=str(files/'verify_complete_observation.py')
 exec(compile((files/'verify_complete_observation.py').read_bytes(),verifier.__file__,'exec'),verifier.__dict__)
 before_verification=verifier.verify(files)
 rows=[publish(p) for p in sorted(files.rglob("*")) if p.is_file()]
 after_verification=verifier.verify(ROOT/'git-readback');assert before_verification==after_verification
 proof=dict(status='PASS_ALL_FROZEN_MATRIX_FILES_FULL_GIT_GET_AND_RESTORE',files=len(rows),actual_case_denominator=16365,current_image_groups=35,numerical_qualification_executed_by_publisher=False,all35_qualified=False,full_project_status='HOLD',whole_file_inventory=rows,complete_observation_verification=after_verification)
 save(files/'git-complete-proof.json',encoded(proof));rows.append(publish(files/'git-complete-proof.json'))
 result=dict(schema='heptatorch.original35.common2662.matrix-publication-map.r3.v3',status=proof['status'],files=rows,git_ref_modified=False,all35_qualified=False,full_project_status='HOLD')
 p=ROOT/'publication-map.json';save(p,encoded(result));row=publish(p);print(json.dumps(dict(status=result['status'],map_git_blob=row['blob_sha'],map_sha256=row['sha256'],map_bytes=row['bytes'],files=len(rows))),flush=True)
if __name__=='__main__':main()
