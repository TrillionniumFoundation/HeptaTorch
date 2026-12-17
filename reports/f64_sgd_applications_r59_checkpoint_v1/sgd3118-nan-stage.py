import pathlib,json,hashlib,os,ast
R=pathlib.Path('/tmp/heptatorch-f64sgd3118-nan-v2-applications-r59-v1');S=R/'source';S.mkdir()
cold=pathlib.Path('/tmp/heptatorch-f64sgd3118-r59-nan-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=json.loads((R/'source-packet.json').read_bytes())['files'];written=[]
for row in rows:
 p=S/row['path'];p.parent.mkdir(parents=True,exist_ok=True);b=row['raw'].encode();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b;written.append(dict(path=row['path'],**pin(b)))
copies=[
 (cold/'paired/report.json','cold/report.json',86854,'13c4db59d65071aae9900cdf9ed720e347daf98351587df1675f5e1900692b3d'),
 (cold/'paired/native-first/build.json','cold/native-first-build.json',91477,'529281a4db71a44ac5b9a3ba396bf648ce9a943dda63ae9b8f481570b64c1363'),
 (cold/'paired/native-second/build.json','cold/native-second-build.json',91490,'f6a5701896c4da56b4168cafa25da9689a12ef1c3b06ff688365915e0c119c76'),
 (pathlib.Path('/tmp/HeptaTorch_F64SGD3118_NaN_Successor_CompleteCold_r59_v2.members.json'),'cold/complete-members.json',97043,'cd222f6bde824e74fda97ab7f1e43f32550e2f879b73eeca139ec9714a47fbf7'),
 (pathlib.Path('/workspace/library-files/HeptaTorch_work_6bd16b57/f64_sgd_work/reference32-v1/report.json'),'reference/historical32.json',610241,'b5f93bdf2df4e4aaa0b81daca0f6d90eb54cc0229a518d4be4e2cdb3e4efe0a0')]
for src,rel,n,sha in copies:
 b=src.read_bytes();assert pin(b)==dict(bytes=n,sha256=sha);p=S/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b==src.read_bytes() and p.stat().st_ino!=src.stat().st_ino
 written.append(dict(path=rel,**pin(b)))
for name,effective,basis in [('f32-controller-inverse.json','basis-r59-v1-run-f32.py','basis-current3070-controller.py'),('sgd32-controller-inverse.json','basis-r59-v1-run32.py','basis-r59-v1-run-f32.py')]:
 inv=json.loads((S/name).read_text());data=(S/effective).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==1;data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/basis).read_bytes()
for name,inv in json.loads((S/'successor-identity-inverse.json').read_bytes())['controllers'].items():
 data=(S/name).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==e['count'];data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/inv['basis_path']).read_bytes()
for p in S.rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
index={'schema':'heptatorch.sgd3118-applications-complete-source.v1','files':{x['path']:{k:x[k] for k in ('bytes','sha256')} for x in written}}
raw=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode();(S/'source-index.json').write_bytes(raw);os.chmod(S/'source-index.json',0o644)
assert set(index['files'])|{'source-index.json'}=={p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file()}
result=dict(status='PASS_EXACT_ORIGINAL_APPLICATION_SOURCES',source_files=len(written)+1,source_index=pin(raw),all_original_driver_support_bytes_unchanged=True,whole_controller_inverses=True,whole_historical_reference_copied=True,cold_build_not_repeated=True,actual_numeric_started=False)
(R/'materialization-report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
