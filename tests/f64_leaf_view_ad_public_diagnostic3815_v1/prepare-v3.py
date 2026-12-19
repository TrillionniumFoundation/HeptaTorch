from pathlib import Path
import json,hashlib,shutil,gzip,tarfile,io,os,struct
R=Path('/run/heptatorch-leafview-ad-diagnostic3815-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();p.write_bytes(b);p.chmod(0o644);return pin(b)
old=R/'package-v2';new=R/'package-v3';new.mkdir(exist_ok=False)
for p in old.iterdir():
 if p.is_file():shutil.copyfile(p,new/p.name);(new/p.name).chmod(0o644)
s=(old/'run.py').read_text()
edits=[
 ("stage='forward_'+case['operation'];cmd=(case['opcode'],x)if case['operation']=='clone'else(case['opcode'],x,x)","stage='forward_'+case['operation'];cmd=(case['opcode'],x)if case['operation']=='clone'else(2,case['opcode'],x,x)"),
 ("('selected-source.json','dispatch-source.json','fill-source.json')","('selected-source.json','dispatch-source.json','fill-source.json','actual-binary-dispatch.json')"),
 ("'original public ABI'","'internal binary operation kind or public clone opcode'")
]
t=s
for a,b in edits:
 assert t.count(a)==1;t=t.replace(a,b,1)
v=t
for a,b in reversed(edits):
 assert v.count(b)==1;v=v.replace(b,a,1)
assert v==s
(new/'run.py').write_text(t);(new/'run.py').chmod(0o644)
d=json.loads((old/'driver-inverse.json').read_bytes())
d['edits'] += [dict(before=a,after=b)for a,b in edits];d['after']=pin(t.encode())
save(new/'driver-inverse.json',d)
shutil.copyfile(R/'actual-binary-dispatch.json',new/'actual-binary-dispatch.json');(new/'actual-binary-dispatch.json').chmod(0o644)
assert (old/'cases.json').read_bytes()==(new/'cases.json').read_bytes()
files=[dict(path=p.name,**pin(p.read_bytes()))for p in sorted(new.iterdir())if p.is_file()and p.name!='source-lock.json']
save(new/'source-lock.json',dict(schema='ordinary-public-leafview-ad-diagnostic-source-v3',files=files))
prep=dict(schema='ordinary-public-leafview-ad-caller-correction-v3',parent_driver=pin(s.encode()),driver=pin(t.encode()),edits=[dict(before=a,after=b)for a,b in edits],cases_unchanged=pin((new/'cases.json').read_bytes()),cases=84,old_binary_driver_error='Internal binary kinds 1 and 3 were incorrectly used as public command opcodes.',correct_public_binary_record='(2, operation_kind, left_public_handle, right_public_handle)',complete_current_caller='softmin_protocol_previous_command block b23 checks public opcode 2 and b24 calls binary with record arguments 1, 2, 3.',native_image_unchanged=True,expected_math_unchanged=True,old_actual_preserved='native-v1',qualification=False)
save(R/'preparation-v3.json',prep)
A=R/'initial84-complete-raw-v1';A.mkdir(exist_ok=False)
report=json.loads((R/'native-v1/report.json').read_bytes())
assert report['cases']==84 and len(report['rows'])==84
assert report['counts']=={'NATIVE_PUBLIC_REFUSAL':66,'OBSERVED_FORWARD_AND_BACKWARD':9,'OBSERVED_NO_GRAD_FORWARD':9}
classification={'schema':'ordinary-public-ad-initial84-actual-diagnosis-v1','native_report':pin((R/'native-v1/report.json').read_bytes()),'counts':report['counts'],'cases':84,'frames':report['frames'],'snapshots':report['snapshots'],'misrouted_binary_cases':[r['index']for r in report['rows']if r['case']['operation']!='clone'],'actual_f64_view_clone_refusals':[r['index']for r in report['rows']if r['case']['operation']=='clone'and r['case']['dtype']==4 and r['case']['is_view']],'no_fixed_torch_qualification':True,'all_prior_failures_preserved':True}
assert len(classification['misrouted_binary_cases'])==60 and len(classification['actual_f64_view_clone_refusals'])==6
save(A/'classification.json',classification)
chosen=[]
for root in ('native-v1','package-v2','source-actual-v2'):
 for p in sorted((R/root).rglob('*')):
  if p.is_file():chosen.append((root+'/'+p.relative_to(R/root).as_posix(),p))
chosen.append(('classification.json',A/'classification.json'))
rows=[dict(path=name,mode=p.stat().st_mode&0o777,**pin(p.read_bytes()))for name,p in chosen]
manifest=(json.dumps(dict(schema='complete-ordinary-public-ad-initial84-archive-v1',files=rows),sort_keys=True,indent=2)+'\n').encode()
(A/'archive-manifest.json').write_bytes(manifest)
tar=io.BytesIO()
with tarfile.open(fileobj=tar,mode='w')as tf:
 info=tarfile.TarInfo('archive-manifest.json');info.size=len(manifest);info.mode=0o644;info.mtime=0;tf.addfile(info,io.BytesIO(manifest))
 for name,p in chosen:
  b=p.read_bytes();i=tarfile.TarInfo(name);i.size=len(b);i.mode=p.stat().st_mode&0o777;i.mtime=0;tf.addfile(i,io.BytesIO(b))
raw=tar.getvalue();gz=gzip.compress(raw,compresslevel=9,mtime=0);(A/'complete.tar.gz').write_bytes(gz)
recovered=gzip.decompress(gz);assert recovered==raw
with tarfile.open(fileobj=io.BytesIO(recovered),mode='r:')as tf:
 members=tf.getmembers();assert len(members)==len(chosen)+1 and len({m.name for m in members})==len(members)
 assert tf.extractfile('archive-manifest.json').read()==manifest
 for row in rows:
  m=tf.getmember(row['path']);assert m.isfile()and not m.name.startswith('/')and'..'not in Path(m.name).parts
  assert m.mode==row['mode'] and pin(tf.extractfile(m).read())=={k:row[k]for k in('bytes','sha256')}
save(A/'index.json',dict(schema='complete-ordinary-public-ad-initial84-index-v1',archive=pin(gz),tar=pin(raw),members=len(chosen)+1,files=len(chosen),all_members_reopened_verified=True,diagnosis=classification))
print(json.dumps({'prepared':pin(t.encode()),'source_files':len(files)+1,'archive':pin(gz),'members':len(chosen)+1,'report':classification['native_report']},sort_keys=True))
