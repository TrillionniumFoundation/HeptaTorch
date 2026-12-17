"""Retain failed Generator v1 and correct the external executed-source census."""
import ast,hashlib,json
from pathlib import Path
OLD=Path('/home/agent/heptatorch-generator131-common2662-v1')
OUT=Path('/home/agent/heptatorch-generator131-common2662-v2');OUT.mkdir()
def pin(b,mode=420):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=mode)
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
files={};derivations={};oldproof=json.loads((OLD/'source-inverse.json').read_bytes())
for p in sorted(OLD.rglob('*')):
 if p.is_file():
  name=p.relative_to(OLD).as_posix();files['predecessor-v1/'+name]=(p.read_bytes(),p.stat().st_mode&511)
  if name!='source-inverse.json':files[name]=(p.read_bytes(),p.stat().st_mode&511)
for name,row in oldproof['derivations'].items():
 row=dict(row);row['original_path']='predecessor-v1/'+row['original_path'];derivations['predecessor-v1/'+name]=row
def change(name,extra=()):
 raw=files[name][0];text=raw.decode();edits=[]
 replacements=[('original9_generator131_unified2662_v1','original9_generator131_unified2662_v2')]
 if name in ('coordinator.py','saved_domain.py'):replacements.append(('qualifier2662-v1','qualifier2662-v2'))
 for a,b in list(replacements)+list(extra):
  n=text.count(a)
  if not n:continue
  assert b not in text;text=text.replace(a,b);edits.append(dict(before=a,after=b,count=n,reason='explicit successor source locations or whole fixed dependency identity'))
 inverse=text
 for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse.encode()==raw
 if name.endswith('.py'):compile(text,name,'exec')
 files[name]=(text.encode(),files[name][1])
 derivations[name]=dict(original_path='predecessor-v1/'+name,edits=edits,whole_original_inverse_exact=True)
change('binding.py')
change('source.py',[(oldproof['files']['binding.py']['sha256'],pin(files['binding.py'][0])['sha256'])])
change('coordinator.py')
change('saved_domain.py',[(oldproof['files']['coordinator.py']['sha256'],pin(files['coordinator.py'][0])['sha256'])])
for name in list(files):
 if name.startswith('predecessor-v1/') or name in ('binding.py','source.py','coordinator.py','saved_domain.py'):continue
 if name=='context.json':
  change(name,[('current2662-profile.json','current2662-profile-v2.json'),('qualifier2662-v1','qualifier2662-v2')])
 else:change(name)
# publish.py is a local publication utility, never executed or deployed by the exact five-file custodian.
external=dict(oldproof['external_inputs'])
removed='/data/heptatorch-26f138-private-v2-wheel-alias4-v1/publish.py'
assert removed in external
unexecuted=external.pop(removed)
assert len([p for p in external if '/heptatorch-26f138-private-v2-wheel-alias4-v1/' in p])==5
proof=dict(oldproof,files={k:pin(v[0],v[1]) for k,v in files.items()},derivations=derivations,external_inputs=external,
 predecessor_failed_external_census_preserved=True,corrected_unexecuted_local_publication_path=dict(path=removed,**unexecuted),
 every_executed_custodian_file_still_bound=True)
files['source-inverse.json']=(enc(proof),420)
for name,(raw,mode) in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(mode)
old=Path('/home/agent/heptatorch-generator131-common2662-preflight-r3.py').read_bytes();text=old.decode();edits=[]
for a,b in [
 ("ROOT/'preflight-v1'","ROOT/'preflight-v2'"),
 ('tests/original9_generator131_unified2662_v1','tests/original9_generator131_unified2662_v2'),
 ("ROOT/'source-stage-v1.json'","ROOT/'source-stage-v2.json'"),
 ("STAGE/'qualifier2662-v1'","STAGE/'qualifier2662-v2'"),
 ("STAGE/'current2662-complete-build-before.json'","STAGE/'current2662-complete-build-before-v2.json'"),
 ("STAGE/'current2662-profile-derivations'","STAGE/'current2662-profile-derivations-v2'"),
 ("STAGE/'current2662-profile.json'","STAGE/'current2662-profile-v2.json'"),
 ("  copy=json.loads(inputs.bind(ROOT/'original842-copy-proof.json'",
  "  failed=json.loads(inputs.bind(ROOT/'preflight-v1/report.json','fcefcbdc0fa3953010cb91ebb351ab468d3b177c230de74fbcae5e90868fc2e1'))\n  assert failed['status']=='FAIL_SOURCE_PREFLIGHT' and not failed['native_executed'] and not failed['Torch_executed']\n  original_stage=json.loads(inputs.bind(ROOT/'source-stage-v1.json'))\n  for row in original_stage['files']:\n   raw=inputs.bind(ROOT/row['path'],row['sha256']);assert len(raw)==row['bytes']\n  copy=json.loads(inputs.bind(ROOT/'original842-copy-proof.json'")]:
 n=text.count(a);assert n==1 and b not in text,(a,n);text=text.replace(a,b);edits.append(dict(before=a,after=b,count=n))
derived=text.encode();compile(derived,'preflight-v2.py','exec');inv=text
for e in reversed(edits):assert inv.count(e['after'])==e['count'];inv=inv.replace(e['after'],e['before'])
assert inv.encode()==old
control=Path('/home/agent/heptatorch-generator131-preflight-v2');control.mkdir()
(control/'preflight.py').write_bytes(derived);(control/'original-preflight-v1.py').write_bytes(old)
(control/'source-inverse.json').write_bytes(enc(dict(original=pin(old),derived=pin(derived),edits=edits,whole_original_inverse_exact=True)))
print(json.dumps(dict(files=len(files),bytes=sum(len(v[0]) for v in files.values()),source_inverse=pin(enc(proof)),preflight=pin(derived)),sort_keys=True))

