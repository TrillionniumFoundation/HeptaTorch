import hashlib,json,pathlib,re
root=pathlib.Path('/tmp/heptatorch-root-copy-review-v1')
inputs=json.loads((root/'INPUTS.json').read_bytes())['files']
source_root=pathlib.Path('/workspace/scratch/d5c0a953b5f8/precision-logical-not-v1/inputs/current110')
check=json.loads(inputs['build-v1/COMPLETE_SOURCE_CHECK.json'])
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before={};after={};inverse_rows=[]
for m in check['members']:
 n=m['member'];b=(source_root/n).read_bytes();assert pin(b)==m['before'];before[n]=b;after[n]=b
assert len(before)==110
for n,iv in check['source_file_inverses'].items():
 b=before[n];assert pin(b)==iv['before']
 if 'before_utf8' in iv:
  assert b==iv['before_utf8'].encode()
  changed=iv['after_utf8'].encode()
  assert pin(changed)==iv['after']
 else:
  changed=b
  for e in iv['steps']:
   a,z,at=e['before_utf8'].encode(),e['after_utf8'].encode(),e['offset']
   assert pin(changed)==e['whole_before'] and changed[at:at+len(a)]==a
   changed=changed[:at]+z+changed[at+len(a):]
   assert pin(changed)==e['whole_after']
  assert pin(changed)==iv['after']
  restored=changed
  for e in reversed(iv['steps']):
   a,z,at=e['before_utf8'].encode(),e['after_utf8'].encode(),e['offset']
   assert pin(restored)==e['whole_after'] and restored[at:at+len(z)]==z
   restored=restored[:at]+a+restored[at+len(z):]
   assert pin(restored)==e['whole_before']
  assert restored==b
 after[n]=changed;inverse_rows.append(dict(member=n,before=pin(b),after=pin(changed)))
for m in check['members']:
 n=m['member'];assert pin(after[n])==m['after'] and (before[n]!=after[n])==m['changed']
assert sum(before[n]!=after[n] for n in before)==4
rn='source82/tools/current_runtime/source/runtime.hepta'
pat=rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n'
old={m[1].decode():m[0] for m in re.finditer(pat,before[rn],re.M|re.S)}
new={m[1].decode():m[0] for m in re.finditer(pat,after[rn],re.M|re.S)}
assert len(old)==len(new)==4470 and old.keys()==new.keys()
assert sorted(n for n in old if old[n]!=new[n])==['r45_leaf_view_route','retained_enable']
bodies=json.loads((root/'COMPLETE_EXECUTED_ORIGINAL_BODIES.json').read_bytes())
assert len(bodies['functions'])==199
for n,r in bodies['functions'].items():
 assert old[n]==r['whole_utf8'].encode() and pin(old[n])=={k:r[k] for k in ('bytes','sha256')}
traces=[]
for name in ('ACTUAL_SOURCE_DIAGNOSIS.json','ACTUAL_SOURCE_MAKE_DIAGNOSIS.json','CAPTURED_RETAIN_AND_MAKE_RESULT.json','LOW_PARENT_HEADER_RESULT.json'):
 d=json.loads((root/name).read_bytes());assert d['external_cuts']==[] and d['native_executed'] is False
 for r in d['rows']:
  assert set(r.get('calls',{}))<=set(bodies['functions'])
 traces.append(dict(name=name,rows=len(d['rows']),whole_pin=pin((root/name).read_bytes())))
ret=json.loads((root/'CAPTURED_RETAIN_AND_MAKE_RESULT.json').read_bytes())
rows={r['label']:r for r in ret['rows']}
a,b=rows['018:original-retain'],rows['018:candidate-retain']
assert a['result']==0 and a['error_word']==7 and a['changed_bytes']==[[0,0,7]]
assert b['result']==1 and b['error_word']==0 and len(b['changed_bytes'])==1
raw_before=(root/'OWNER_018.raw').read_bytes();raw_after=(root/'DERIVED_018_AFTER_CANDIDATE_RETAIN.raw').read_bytes()
delta=[[i,x,y]for i,(x,y)in enumerate(zip(raw_before,raw_after))if x!=y]
assert delta==b['changed_bytes'] and pin(raw_before)==b['before'] and pin(raw_after)==b['after']
assert rows['018:candidate-repeat']['result']==1 and rows['018:candidate-repeat']['changed_bytes']==[]
low=json.loads((root/'LOW_PARENT_HEADER_RESULT.json').read_bytes())
assert len(low['rows'])==22 and low['f32_legacy_root_still_rejected'] is True
for r in low['rows']:
 if ':malformed-' in r['label']:assert r['result']==0 and r['changed_bytes']==[]
 if r['label'].startswith('050:'):assert r['result']==0 and r['error_word']==7
 if r['label'].startswith('058:make'):assert r['result']==2 and r['error_word']==0
for m in check['members']:assert pin((source_root/m['member']).read_bytes())==m['before']
out=dict(schema='heptatorch.root.copy-repair-complete-local-review.v1',status='PASS_COMPLETE110_FORWARD_INVERSES_199_BODIES_AND_TRACE_CUSTODY',original_files=110,changed_files=4,unchanged_files=106,original_function_bodies=4470,trace_original_bodies=199,inverses=inverse_rows,traces=traces,retained_exact_changed_bytes=delta,native_executed=False,full_copy112_executed=False,F32_fixed=False,source_gate_result=check['status'])
(root/'ROOT_LOCAL_REVIEW.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items()if k not in ('inverses','traces')},sort_keys=True))
