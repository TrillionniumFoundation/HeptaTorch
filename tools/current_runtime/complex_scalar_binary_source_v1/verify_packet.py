"""Verify the complete published source packet; executes no native/compiler/Torch."""
import argparse,difflib,gzip,hashlib,json,os,stat,time
from pathlib import Path
R=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pin(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 q=lambda a:[a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns]
 b=p.read_bytes();assert q(s)==q(p.lstat())
 return dict(bytes=len(b),sha256=sha(b),physical=q(s))
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not a.output.exists();a.output.mkdir(parents=True)
 start=time.monotonic();manifest=json.loads((R/'publication-manifest.json').read_bytes())
 before={};raws={}
 for row in manifest['files']:
  rel=Path(row['path']);assert not rel.is_absolute()and'..'not in rel.parts
  path=R/rel;before[str(path)]=pin(path);raw=path.read_bytes()
  assert len(raw)==row['bytes']and sha(raw)==row['sha256']and oid(raw)==row['git_blob_sha'],str(rel)
  raws[str(rel)]=raw
 before[str(R/'publication-manifest.json')]=pin(R/'publication-manifest.json')
 actual={str(p.relative_to(R))for p in R.rglob('*')if p.is_file()}
 assert actual==set(raws)|{'publication-manifest.json'}
 expected=json.loads(raws['expected.json']);request_raw=gzip.decompress(raws['source-request.json.gz'])
 assert len(request_raw)==581758 and sha(request_raw)=='c579437af85d7ec912cb6ecc56568583c4b31392094e886de1825cd228c17b13'
 request=json.loads(request_raw)
 assert len(request['changes'])==20 and len(request['helpers'])==5 and len(request['complete_body_moves'])==2
 for row in request['changes']:
  for side in ['before','after']:
   raw=raws['delta/'+side+'/'+row['name']+'.hepta']
   assert raw==row[side].encode()and sha(raw)==row[side+'_sha256']
 for row in request['helpers']:
  raw=raws['delta/added/'+row['name']+'.hepta'];assert raw==row['body'].encode()and sha(raw)==row['sha256']
 for row in request['complete_body_moves']:
  assert sha(raws['moved/'+row['name']+'.hepta'])==row['sha256']
 diff=raws['producer/materializer-derivation.ndiff'].decode().splitlines(keepends=True)
 assert ''.join(difflib.restore(diff,1)).encode()==raws['producer/generate-v9.py']
 assert ''.join(difflib.restore(diff,2)).encode()==raws['materialize.py']
 cm=json.loads(raws['reference/candidate-manifest.json'])
 assert sha(raws['reference/candidate-manifest.json'])==expected['source']['manifest_sha256']
 assert cm['runtime']['sha256']==expected['source']['sha256']and cm['runtime']['functions']==3770 and len(cm['units'])==31
 for key in ['source33_qualified','original35_qualified','global_ownership_qualified','default_promoted']:assert expected[key]is False
 assert expected['native_products_fully_included']is False
 proof=json.loads(gzip.decompress(raws['evidence/source-materialization.json.gz']))
 public=json.loads(gzip.decompress(raws['evidence/public-source-materialization.json.gz']))
 for value in [proof,public]:
  assert value['complete_runtime_inverse']and value['inputs_physically_unchanged']
  assert value['source_sha256']==expected['source']['sha256']and value['manifest_sha256']==expected['source']['manifest_sha256']
  assert value['functions']==3770 and value['external_calls']==32722 and len(value['unit_envelopes'])==31
  assert value['limits']==expected['limits']and len(value['limits'])==14
  assert all(x['complete_inverse']for x in value['unit_deltas'])
  assert not value['native_executed']and not value['compiler_executed']
 build=json.loads(raws['evidence/build.json'])
 assert build['status']=='PASS_NATIVE_BUILD_ONLY'and not build['objects_reused']and not build['runtime_qualified']
 assert build['native_sha256']==expected['native']['sha256']and build['native_bytes']==expected['native']['bytes']
 assert len(build['units'])==31 and len(build['processes'])==32 and build['limits']==expected['limits']
 assert all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr_bytes']==0 for x in build['processes'])
 assert all(x['object_bytes']<=build['limits']['object_bytes']for x in build['units'])
 assert build['stack']['maximum_path_bytes']<=build['limits']['stack_path_bytes']
 assert build['native_bytes']<=build['limits']['image_bytes']
 assert build['processes'][-1]['input_bytes']<=build['limits']['link_bytes']
 for version,name,code in [(5,'scan3920v1_00',2),(6,'scan3920v1_04',2),(8,'scan3920v1_27',3)]:
  failed=json.loads(raws['evidence/failed-cold-v%d-build.json'%version]);assert failed['status']=='FAIL'
  last=failed['processes'][-1];assert last['name']==name and last['exit_code']==code and not last['stdout_bytes']and not last['stderr_bytes']
  assert not failed.get('native_sha256')
 entry=json.loads(raws['evidence/public-source-entry/report.json'])
 assert entry['status']=='PASS_PUBLIC_SOURCE_ENTRY_ALL_PRODUCTS'and entry['files']==len(entry['products'])==81
 assert entry['public_inputs_before']==entry['public_inputs_after']and entry['basis_inputs_before']==entry['basis_inputs_after']
 terminal=entry['terminal'];assert terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
 for name,count in [('regressions322',322),('nested24-report',24),('root-forward32-report',32),('root-reverse32-report',32)]:
  result=json.loads(raws['evidence/'+name+'.json']);assert result['status']=='PASS'and result['passed']==count
  assert result.get('total',result.get('cases'))==count
 after={p:pin(Path(p))for p in before};assert after==before
 result=dict(status='PASS_COMPLETE_SOURCE_PACKET',files=len(raws),bytes=sum(len(x)for x in raws.values()),before=before,after=after,elapsed_seconds=time.monotonic()-start,
  native_executed=False,compiler_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,global_ownership_qualified=False,default_promoted=False)
 with(a.output/'report.json').open('xb')as f:f.write(encoded(result));f.flush();os.fsync(f.fileno())
 print(json.dumps({k:result[k]for k in ['status','files','bytes','elapsed_seconds']},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
