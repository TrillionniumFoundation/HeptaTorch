import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=Path('/dev/shm/heptatorch-view-countdiv2937-c10d-v1/prepare-inherited876.py')
raw=OLD.read_bytes();basis=raw;edits=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(basis)==dict(bytes=6490,sha256='e4a740bd9244a85e1c0e506617b908f5ceb01c911aa9e630916c279389165dbe')
payload=(R/'launch-source-payload.json').read_bytes();assert len(json.loads(payload))==34
def edit(a,b):
 global raw
 a=a.encode();b=b.encode();n=raw.count(a);assert n>0 and a!=b,(a,n)
 at=len(raw.split(a)[0]);positions=[]
 for part in raw.split(a)[1:]:positions.append(at);at+=len(b)+len(part)
 row=dict(before=a.decode(),after=b.decode(),count=n)
 if b in raw:row['after_offsets']=positions
 raw=raw.replace(a,b);edits.append(row)
for a,b in [
 ("ROOT=pathlib.Path('/tmp/heptatorch-view-countdiv2937-original876-c10d-v1')","ROOT=pathlib.Path('/tmp/heptatorch-public2939-original876-c10d-v1')"),
 ("OLD=pathlib.Path('/tmp/heptatorch-readonly2929-original876-c10d-v2')","OLD=pathlib.Path('/tmp/heptatorch-view-countdiv2937-original876-c10d-v1')\nORIGINAL=pathlib.Path('/tmp/heptatorch-readonly2929-original876-c10d-v2')"),
 ("COLD=pathlib.Path('/tmp/heptatorch-view-countdiv2937-cold-c10d-v1')","COLD=pathlib.Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v3')"),
 ('tests/typed_view_countdiv2937_v1','tests/typed_view_public_state2939_v1'),
 ('tools/current_runtime/typed_view_countdiv2934_v1/build.py','tools/current_runtime/typed_view_public_state2937_v1/build.py'),
 ('b5794dc5fb3af8a24143432ae704e61d64561baf93933b3983f1a8857ea9d46e',pin(payload)['sha256']),
 ('fixed30 source payload','fixed34 source payload'),('len(payload)==30','len(payload)==34'),('exact30 new files','exact34 new files'),
 ('bytes=25805','bytes=31678'),('737051a6c89ee96d1170d7ee0b26ce6a22ed6cc84bc243adac591bf43e51943d','27fe9016a85d82db6b3c7f576e20508a10d84982dd7f8fd93f363eecc98d35af'),
 ('len(oldpins)==140','len(oldpins)==170'),('original140','original170'),('old140','old170'),('old_files=140','old_files=170'),
 ("basis=OLD/'original2848-basis';manifest=OLD/'original-manifest.jsonl.gz'","basis=ORIGINAL/'original2848-basis';manifest=ORIGINAL/'original-manifest.jsonl.gz'"),
 ('actual2937','actual2939'),('current2937','current2939'),('COMPLETE2937','COMPLETE2939'),
 ('99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756','74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44'),
 ('6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed','736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b')]:edit(a,b)
reverse=raw
for e in reversed(edits):
 a=e['before'].encode();b=e['after'].encode()
 if 'after_offsets'in e:
  for at in reversed(e['after_offsets']):assert reverse[at:at+len(b)]==b;reverse=reverse[:at]+a+reverse[at+len(b):]
 else:assert reverse.count(b)==e['count'];reverse=reverse.replace(b,a)
assert reverse==basis
forward=basis
for e in edits:assert forward.count(e['before'].encode())==e['count'];forward=forward.replace(e['before'].encode(),e['after'].encode())
assert forward==raw;ast.parse(raw)
with (R/'prepare-inherited876.py').open('xb')as f:f.write(raw)
with (R/'preparer-source-inverse.json').open('x')as f:json.dump(dict(status='PASS_COMPLETE_PREPARER_SOURCE_INVERSE_ONLY',basis=pin(basis),source=pin(raw),edits=edits,complete_inverse=True,complete_forward=True,old_source_population=170,new_source_population=34,total204=True,source_only_plan_no_native_or_Torch=True),f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps(dict(source=pin(raw),payload=pin(payload),entire_source_inverse=True)))
