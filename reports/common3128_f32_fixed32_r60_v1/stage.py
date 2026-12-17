import pathlib,json,hashlib,os,ast
R=pathlib.Path('/dev/shm/heptatorch-common3128-f32-fixed32-r60-v1');S=R/'source';S.mkdir()
cold=pathlib.Path('/tmp/heptatorch-root-unified3128-r117-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=json.loads((R/'source-packet.json').read_bytes())['files'];written=[]
for row in rows:
 p=S/row['path'];p.parent.mkdir(parents=True,exist_ok=True);b=row['raw'].encode();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b;written.append(dict(path=row['path'],**pin(b)))
copies=[
 (cold/'paired/report.json','cold/report.json',121474,'a543e05b6c02e725080e602a9a9d5aa2ca6d71cec523df48d124bf893c499bd3'),
 (cold/'paired/native-first/build.json','cold/native-first-build.json',92756,'7d40e89cb86d07fc7406f3ca03efacb42056e8a597e718b688da0cb2ff985796'),
 (cold/'paired/native-second/build.json','cold/native-second-build.json',92767,'83b4e169248f5cbc3428ff91d24dc619029aeebbe8a956d6be3bd573a61d7a30'),
 (pathlib.Path('/tmp/heptatorch-fixed32-r60-source/native-reference.json'),'reference/fixed32.json',613362,'97b3b89c3149ae302967596be17cd80462c303f9d0d56c06d4a943e982865033')]
for src,rel,n,sha in copies:
 b=src.read_bytes();assert pin(b)==dict(bytes=n,sha256=sha);p=S/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);assert p.read_bytes()==b==src.read_bytes() and p.stat().st_ino!=src.stat().st_ino
 written.append(dict(path=rel,**pin(b)))
for name,effective,basis in [('f32-controller-inverse.json','basis-r59-sgd3118-run-f32.py','basis-current3070-controller.py'),('sgd32-controller-inverse.json','basis-r59-sgd3118-run32.py','basis-r59-sgd3118-run-f32.py')]:
 inv=json.loads((S/name).read_text());data=(S/effective).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==1;data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/basis).read_bytes()
for name,inv in json.loads((S/'common3124-inverse.json').read_bytes())['controllers'].items():
 data=(S/('basis-r59-common3124-'+name)).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==e['count'];data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/inv['basis_path']).read_bytes()
proof=json.loads((S/'common3124-inverse.json').read_bytes())['direct_build_admission']
text=(S/'basis-r59-common3124-run-f32.py').read_text();body=text[text.index('def build_admit('):text.index('def main():')]
assert pin(body.encode())=={k:proof['new_function'][k] for k in ('bytes','sha256')}
for e in reversed(proof['edits']):
 assert body.count(e['new'])==e['count'];body=body.replace(e['new'],e['old'])
basis=(S/'basis-current3070-controller.py').read_text()
assert body==basis[basis.index('def build_admit('):basis.index('def main():')]
for name,inv in json.loads((S/'common3128-inverse.json').read_bytes())['controllers'].items():
 data=(S/name).read_text();assert pin(data.encode())=={k:inv['effective'][k] for k in ('bytes','sha256')}
 for e in reversed(inv['edits']):
  assert data.count(e['new'])==e['count'];data=data.replace(e['new'],e['old'])
 assert data.encode()==(S/inv['basis_path']).read_bytes()
for p in S.rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
index={'schema':'heptatorch.sgd3118-applications-complete-source.v1','files':{x['path']:{k:x[k] for k in ('bytes','sha256')} for x in written}}
raw=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode();(S/'source-index.json').write_bytes(raw);os.chmod(S/'source-index.json',0o644)
assert set(index['files'])|{'source-index.json'}=={p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file()}
result=dict(status='PASS_EXACT_ORIGINAL_APPLICATION_SOURCES',source_files=len(written)+1,source_index=pin(raw),all_original_driver_support_bytes_unchanged=True,whole_controller_inverses=True,whole_new_actual_reference_copied=True,cold_build_not_repeated=True,actual_numeric_started=False)
(R/'materialization-report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
