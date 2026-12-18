#!/usr/bin/env python3
"""Freeze a source-only checked population and its bounded complete-file deployer."""
import argparse,ast,base64,gzip,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('source','source-check','checked-fixture','output'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('remote-root','fixture-name','check-status','git-prefix'):p.add_argument('--'+name,required=True)
 p.add_argument('--count',type=int,required=True);a=p.parse_args();assert a.count in(84,108,216)
 assert a.remote_root.startswith('/tmp/heptatorch-') and Path(a.remote_root).as_posix()==a.remote_root
 source=a.source.resolve(strict=True);checked_raw=(a.source_check/'report.json').read_bytes();checked=json.loads(checked_raw)
 assert checked['status']==a.check_status and checked['planned_cases']==a.count and checked['backward_calls']==3*a.count
 assert checked['native_executed'] is False and checked['Torch_executed'] is False
 actual_fixture=(source/'fixture'/a.fixture_name).read_bytes();assert a.checked_fixture.read_bytes()==actual_fixture
 for name,row in checked['inputs'].items():
  actual=(source/'fixture'/name).read_bytes();assert {k:pin(actual)[k]for k in ('bytes','sha256')}=={k:row[k]for k in ('bytes','sha256')}
 files={path.relative_to(source).as_posix():path.read_bytes()for path in sorted(source.rglob('*'))if path.is_file()}
 expected={name:pin(raw)for name,raw in files.items()};old=(R/'deploy216.py').read_text();text=old;edits=[]
 def change(before,after):
  nonlocal text
  assert text.count(before)==1,(before,text.count(before));at=text.index(before)
  text=text[:at]+after+text[at+len(before):];edits.append(dict(offset=at,before=before,after=after))
 change("ROOT=Path('/tmp/heptatorch-typed-overlap-viewbounds216-native2954-c10d-v1')",'ROOT=Path('+repr(a.remote_root)+')')
 start=text.index('EXPECTED=');end=text.index('\ndef pin',start);change(text[start:end],'EXPECTED='+json.dumps(expected,sort_keys=True,separators=(',',':')))
 change("ROOT/'source/fixture/viewbounds216.py'","ROOT/'source/fixture/"+a.fixture_name+"'")
 if a.count!=216:
  for before,after in [('complete216 plan','complete%d plan'%a.count),('FAIL_FROZEN216_SOURCE_DEPLOYMENT','FAIL_FROZEN%d_SOURCE_DEPLOYMENT'%a.count),('heptatorch.frozen216-source-transfer.v1','heptatorch.frozen%d-source-transfer.v1'%a.count),("'full216'",repr('full%d'%a.count)),('PASS_OVERLAP_VIEWBOUNDS216_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY',a.check_status),("checked['planned_cases']==216 and checked['backward_calls']==648","checked['planned_cases']==%d and checked['backward_calls']==%d"%(a.count,3*a.count)),('PASS_COMPLETE_FROZEN216_SOURCES_AND_ORIGINAL_OWNER_PREDICATES_ONLY','PASS_COMPLETE_FROZEN%d_SOURCES_AND_ORIGINAL_OWNER_PREDICATES_ONLY'%a.count),('planned_cases=216,planned_backward_calls=648','planned_cases=%d,planned_backward_calls=%d'%(a.count,3*a.count))]:change(before,after)
 ast.parse(text);inverse=text
 for e in reversed(edits):
  at=e['offset'];assert inverse[at:at+len(e['after'])]==e['after'];inverse=inverse[:at]+e['before']+inverse[at+len(e['after']):]
 assert inverse==old
 a.output.mkdir(exist_ok=False);(a.output/'deploy-source.py').write_text(text)
 proof=dict(status='PASS_COMPLETE_SOURCE_DEPLOYER_WHOLE_INVERSE_ONLY',original=pin(old.encode()),derived=pin(text.encode()),edits=edits,whole_original_inverse=True,native_executed=False,Torch_executed=False)
 (a.output/'deployer-inverse.json').write_bytes(enc(proof))
 request=dict(schema='heptatorch.frozen%d-source-transfer.v1'%a.count,files={name:base64.b64encode(raw).decode()for name,raw in files.items()})
 payload=json.dumps(request,sort_keys=True,separators=(',',':')).encode();assert len(payload)<=1<<20;(a.output/'stdin.json').write_bytes(payload)
 files['deploy-source.py']=text.encode();files['deployer-inverse.json']=enc(proof)
 files['source-check-complete.json.gz']=gzip.compress(checked_raw,compresslevel=6,mtime=0)
 assert gzip.decompress(files['source-check-complete.json.gz'])==checked_raw
 files['generation/prepare-bound-publication2960.py']=Path(__file__).read_bytes()
 for name in ('derive-bound-pair2960.py','derive-prefix84.py'):
  if (a.count==84)==(name=='derive-prefix84.py'):files['generation/'+name]=(R/name).read_bytes()
 metadata=dict(status=checked['status'],cases=a.count,backwards=3*a.count,native_executed=False,Torch_executed=False,complete_source_check=pin(checked_raw),gzip=pin(files['source-check-complete.json.gz']),runtime_files=len(expected),request=pin(payload),deployer=pin(text.encode()),actual_checked_fixture=dict(path=str(a.checked_fixture.resolve()),**pin(actual_fixture)),all_published_fixture_bytes_equal_checked_fixture=True)
 files['source-check-summary.json']=enc(metadata)
 rows=[dict(path=a.git_prefix.rstrip('/')+'/'+name,content=base64.b64encode(raw).decode(),**pin(raw))for name,raw in files.items()]
 (a.output/'publication-rows.json').write_bytes(enc(rows));(a.output/'summary.json').write_bytes(enc(metadata));print(json.dumps(dict(metadata,publication_files=len(rows),publication_bytes=sum(x['bytes']for x in rows))))
if __name__=='__main__':main()
