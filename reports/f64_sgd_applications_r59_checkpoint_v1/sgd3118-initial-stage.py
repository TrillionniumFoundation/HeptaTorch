import pathlib,json,hashlib,os,ast
R=pathlib.Path('/tmp/heptatorch-f64sgd3118-applications-r59-v1');S=R/'source';S.mkdir()
cold=pathlib.Path('/tmp/heptatorch-sgd3118-r59-cold-restored-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=json.loads((R/'source-packet.json').read_bytes())['files'];written=[]
for row in rows:
 p=S/row['path'];p.parent.mkdir(parents=True,exist_ok=True);b=row['raw'].encode();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b;written.append(dict(path=row['path'],**pin(b)))
copies=[
 (cold/'paired/report.json','cold/report.json',86356,'62b28c90af6d1346d334d9dcb65a9753e1a3c8f099a1c10d057cb94599db3590'),
 (cold/'paired/native-first/build.json','cold/native-first-build.json',91619,'641d3aa6ddb7f50c1ebf13232c7dd2160786fdd7daf4ac15af04f69eb8d858a5'),
 (cold/'paired/native-second/build.json','cold/native-second-build.json',91622,'5d366915096cad1e80b62477229b15579f99789d04e16869a1d15f8b0a390165'),
 (pathlib.Path('/tmp/heptatorch-sgd3118-r59-library-v1/HeptaTorch_F64SGD3118_CompleteCold_r58_v1.members.json'),'cold/complete-members.json',94189,'50936010535d51f4b54e1f70be7858e8f93cfda30c8bb1edb1f0e34c4874d9d4'),
 (pathlib.Path('/workspace/library-files/HeptaTorch_work_6bd16b57/f64_sgd_work/reference32-v1/report.json'),'reference/historical32.json',610241,'b5f93bdf2df4e4aaa0b81daca0f6d90eb54cc0229a518d4be4e2cdb3e4efe0a0')]
for src,rel,n,sha in copies:
 b=src.read_bytes();assert pin(b)==dict(bytes=n,sha256=sha);p=S/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b==src.read_bytes() and p.stat().st_ino!=src.stat().st_ino
 written.append(dict(path=rel,**pin(b)))
for name,effective,basis in [('f32-controller-inverse.json','run-f32.py','basis-current3070-controller.py'),('sgd32-controller-inverse.json','run32.py','run-f32.py')]:
 inv=json.loads((S/name).read_text());data=(S/effective).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==1;data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/basis).read_bytes()
for p in S.rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
index={'schema':'heptatorch.sgd3118-applications-complete-source.v1','files':{x['path']:{k:x[k] for k in ('bytes','sha256')} for x in written}}
raw=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode();(S/'source-index.json').write_bytes(raw);os.chmod(S/'source-index.json',0o644)
assert set(index['files'])|{'source-index.json'}=={p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file()}
result=dict(status='PASS_EXACT_ORIGINAL_APPLICATION_SOURCES',source_files=len(written)+1,source_index=pin(raw),all_original_driver_support_bytes_unchanged=True,whole_controller_inverses=True,whole_historical_reference_copied=True,cold_build_not_repeated=True,actual_numeric_started=False)
(R/'materialization-report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
