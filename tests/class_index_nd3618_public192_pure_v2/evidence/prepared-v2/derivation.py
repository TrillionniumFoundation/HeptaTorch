#!/usr/bin/env python3
"""Keep the entire public192 pure comparison and bind the new current producer."""
import ast,gzip,hashlib,json
from pathlib import Path
ROOT=Path('/tmp/heptatorch-nd3618-public192-v2')
OLD=Path('/tmp/heptatorch-class-index-nd3613-public192-v1/pure-package-v1/source')
OLDWRAPPER=OLD.parent/'wrapper'
OUT=ROOT/'pure-package-v2'
meta=json.loads((ROOT/'pure-preparation-inputs.json').read_bytes())
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2)+'\n'
om=json.loads((OLD/'source-manifest.json').read_bytes())
old={n:(OLD/n).read_text() for n in [*om['files'],'source-manifest.json']}
for n,v in old.items():
 if n!='source-manifest.json':assert pin(v)==om['files'][n],n
files={n:v for n,v in old.items() if not n.startswith('execution-source/') and n!='source-manifest.json'}
current=ROOT/'package';cm=json.loads((current/'source-manifest.json').read_bytes())
for n in [*cm['files'],'source-manifest.json']:
 v=(current/n).read_text()
 if n!='source-manifest.json':assert pin(v)==cm['files'][n],n
 files['execution-source/'+n]=v
name='native_admission.py';oldbody=files[name];edits=[]
def replace(a,b,count=None):
 global edits
 s=files[name];count=s.count(a) if count is None else count
 assert count>0 and s.count(a)==count,(a,s.count(a),count)
 files[name]=s.replace(a,b);edits.append(dict(before=a,after=b,count=count))
d=meta['native_config_derivation']
for a,b in [
 ("len(expected)==247","len(expected)==268"),
 ("/tmp/HeptaTorch-class-index-nd3613-public192-frozen-bootstrap-v1.py","/tmp/HeptaTorch-class-index-nd3618-public192-frozen-bootstrap-v2.py"),
 ("6c1f7e545da380f91c6f0ecb41e12bbbb7d0efddfaf1deb463f0a9509cb29276","ed4b11f1b2afdc228760bb27889cec79c9cbe7e3fd19ac984affda28bb79252b"),
 ("/tmp/HeptaTorch-class-index-nd3613-public192-admission-config-v1.json",d['seed_path']),
 ("823171",str(d['seed']['bytes'])),
 ("d95a0cefb73e64c29d3569d5190b8b66b93a227f2cac3cf6ae050e7db65092fa",d['seed']['sha256']),
 ("823169",str(d['derived']['bytes'])),
 ("afe47536116d4ad11a3ea0112dc90a378cd5ba6340a6fedbe4f139c616994ba5",d['derived']['sha256']),
 ("/tmp/HeptaTorch-class-index-nd3613-public192-admission-H-v1",d['edits'][1]['before']),
 ("/tmp/HeptaTorch-class-index-nd3613-public192-native-H-v1",d['edits'][1]['after']),
]:replace(a,b)
back=files[name]
for e in reversed(edits):
 assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
assert back==oldbody
records=json.loads(files['pure-successor-inverses.json'])
assert records[name]['derived']==pin(oldbody)
records[name]['intermediate_complete_spatial192_predecessor']=pin(oldbody)
records[name]['original_edits_retained']=len(records[name]['edits'])
records[name]['edits'].extend(edits);records[name]['derived']=pin(files[name])
files['pure-successor-inverses.json']=js(records)
for filename,inverse_filename,content,new_edits in [
 ('producer-bootstrap.py','producer-bootstrap-inverse.json',meta['bootstrap'],meta['bootstrap_successor_inverse']['edits']),
 ('producer-file-dispatch.py','producer-file-dispatch-inverse.json',meta['dispatcher'],meta['dispatcher_edits']),
]:
 before=files[filename];inverse=json.loads(files[inverse_filename]);assert inverse['derived']==pin(before)
 actual=before
 for e in new_edits:
  assert actual.count(e['before'])==e['count'],(filename,e)
  actual=actual.replace(e['before'],e['after'])
 assert actual==content
 for e in reversed(new_edits):
  assert actual.count(e['after'])==e['count'];actual=actual.replace(e['after'],e['before'])
 assert actual==before
 inverse['intermediate_complete_spatial192_predecessor']=pin(before)
 inverse['original_edits_retained']=len(inverse['edits'])
 inverse['edits'].extend(new_edits);inverse['derived']=pin(content)
 files[filename]=content;files[inverse_filename]=js(inverse)
files['producer-config-derivation.json']=js(d)
for n in ('pure.py','traffic_replay.py','audit_guard.py','traffic-replay-derivation.json','source_check.py'):
 assert files[n]==old[n],n
files['README.md']="""# Unchanged public192 pure comparison on corrected N-D3618\n\nThe complete original pure comparison, frame decoder/replay, audit guard, source gate and resource wrapper are byte exact. The entire original public96 pure156 source gate remains reconstructed and executed, followed by the full current public192 source gate. The only producer-admission edits bind the exact new 268-source producer, staged bootstrap, complete admission seed and its two declared native intent fields. Full previous inverse records are retained before the new explicit edits. No case, expected value, tolerance, NaN payload or signed-zero rule changes.\n\nThe current exact candidate is source a5a01d…902b / native dd3b5130…84002 / pair 7f9051…93d4. All 192 cases, 384 successful backward cycles, 2,850 snapshots, 34,200 fields, complete raw I64 values and all actual frames must pass against the one original fixed reference. Both actual and replayed comparison reports must agree. This prepared source grants no numerical qualification. The original188-difference failure is retained and the private14/Owner qualification remains open.\n"""
manifest=dict(om);manifest['files']={n:pin(v) for n,v in sorted(files.items())};files['source-manifest.json']=js(manifest)
wrapper={p.relative_to(OLDWRAPPER).as_posix():p.read_text() for p in OLDWRAPPER.rglob('*') if p.is_file()}
wm=json.loads(wrapper['wrapper-manifest.json']);assert set(wrapper)==set(wm['files'])|{'wrapper-manifest.json'} and len(wrapper)==9
for n,w in wm['files'].items():assert pin(wrapper[n])==w,n
OUT.mkdir(parents=True,exist_ok=False)
cap={}
for prefix,collection in [('source',files),('wrapper',wrapper)]:
 for n,v in collection.items():
  p=OUT/prefix/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v);p.chmod(0o644)
  if n.endswith('.py'):ast.parse(v,filename=n)
  cap[prefix+'/'+n]=v
raw=(json.dumps(cap,sort_keys=True,separators=(',',':'))+'\n').encode()
assert len(raw)<4194304,('unchanged4MiB whole capsule',len(raw))
z=gzip.compress(raw,mtime=0);(ROOT/'pure-capsule-v2.json.gz').write_bytes(z)
summary=dict(source_files=len(files),wrapper_files=len(wrapper),total=len(cap),plain=pin(raw),gzip=pin(z),comparison=meta['comparison'],
 source_manifest=pin(files['source-manifest.json']),wrapper_manifest=pin(wrapper['wrapper-manifest.json']))
(ROOT/'pure-package-summary-v2.json').write_text(js(summary))
print(js(summary))
