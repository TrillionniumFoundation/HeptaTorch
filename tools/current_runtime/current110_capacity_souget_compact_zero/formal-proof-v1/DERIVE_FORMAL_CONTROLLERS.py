"""Derive isolated compact-zero formal controls from complete frozen zero controls."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1')
PARENT=Path('/workspace/heptatorch-capacity-souget-zero-formal-v1')
OLD='current110_capacity_souget_zero'
NEW='current110_capacity_souget_compact_zero'
OLD_ORIGIN='profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}'
NEW_ORIGIN='profile["source_origin_index"] == {"bytes": 23305, "sha256": "75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(name,dest,expected,transform):
 before=(PARENT/name).read_bytes();need(pin(before)==expected,'entire fixed predecessor '+name);s=before.decode();steps=[]
 def edit(a,b,count=1):
  nonlocal s
  need(s.count(a)==count,'exact derivation site '+name+': '+a[:100])
  for _ in range(count):
   prior=s;at=s.index(a);s=s[:at]+b+s[at+len(a):];need(s[:at]+a+s[at+len(b):]==prior,'entire immediate inverse');steps.append(dict(offset=len(prior[:at].encode()),before=pin(prior.encode()),after=pin(s.encode()),before_utf8=a,after_utf8=b))
 def all_exact(a,b):edit(a,b,s.count(a))
 transform(edit,all_exact,lambda:s)
 after=s.encode();ast.parse(after);compile(after,dest,'exec');value=after
 for row in reversed(steps):
  a,b=row['before_utf8'].encode(),row['after_utf8'].encode();at=row['offset'];need(pin(value)==row['after']and value[at:at+len(b)]==b,'whole derivation reverse input');value=value[:at]+a+value[at+len(b):];need(pin(value)==row['before'],'whole derivation reverse output')
 need(value==before,'complete predecessor recovered');path=ROOT/dest
 with path.open('xb')as stream:stream.write(after)
 report=dict(schema='heptatorch.compact-zero.formal-controller-full-derivation.v1',before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=s),steps=steps)
 with (ROOT/('COMPLETE_'+dest.replace('.','_')+'_DERIVATION.json')).open('xb')as stream:stream.write(enc(report))
 return dict(name=dest,**pin(after))
def shared(edit,all_exact,get):
 all_exact(OLD,NEW);all_exact('current110-capacity-souget-zero','current110-capacity-souget-compact-zero');all_exact('heptatorch-capacity-souget-zero-formal-v1','heptatorch-capacity-souget-compact-zero-formal-v1');all_exact('capacity-souget-zero','capacity-souget-compact-zero');all_exact('210408','210380')
def prep(edit,all_exact,get):
 shared(edit,all_exact,get)
 edit("WORK=Path('/dev/shm/heptatorch-capacity-souget-compact-zero-formal-v1')","WORK=Path('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1')")
 edit("root_package=Path('/dev/shm/heptatorch-root-capacity-souget-compact-zero-v1/source/package')","root_package=Path('/dev/shm/heptatorch-root-capacity-souget-compact-zero-v2/source/package')")
 edit("root_control=Path('/workspace/heptatorch-root-capacity-souget-compact-zero-v1')","root_control=Path('/workspace/heptatorch-root-capacity-souget-compact-zero-v2')")
 edit("dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95')","dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')")
 edit("view_relation=(root_control/'VIEW_COMPLETE_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)","view_relation=(root_control/'MODEL_CANONICAL_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)")
 edit("dict(bytes=12135,sha256='4dc5740b0e0dd8f02eba50be0941312ac510953ae7709d22c96fe2bd40079fb5')","dict(bytes=19235,sha256='988d80a4647d50fc2c62bf940c2b19a9c119d1ccc5fe2abb29220ca4f5be6004')")
 edit("dict(bytes=8064,sha256='94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0')","dict(bytes=6510,sha256='1361659cbf3b600921ced4abc9f31cbf2ebe5aab54b84c911cfce49a5cad37d9')")
 edit(" need(root_profile['source_derivation']['current_external_calls']==aggregate_calls,'preserved original root metadata observation')\n np=copy.deepcopy(root_profile);np['source_derivation']['current_external_calls']=external;np['source_derivation']['aggregate_call_instructions']=aggregate_calls", " need(root_profile['source_derivation']['current_external_calls']==external and root_profile['source_derivation']['aggregate_call_instructions']==aggregate_calls and root_profile['source_derivation']['owners_external_calls']==66,'complete already-correct root call metadata')\n np=copy.deepcopy(root_profile);need(enc(np)==root_profile_raw,'complete root profile exact serialization, no metadata change')")
 edit("changed_fields={'source_derivation.current_external_calls':{'before':51403,'after':26596},'source_derivation.aggregate_call_instructions':{'before':None,'after':51403}}","changed_fields={}")
 needle=" need(defs(current['machine'].replace(b'44442',b'44441').replace(b'210380',b'210404'))==defs(old['machine']),'all machine algorithms retained except exact derived source counts');publish(MACHINE,'machine')"
 replace=" edit('machine',"+repr(OLD_ORIGIN)+","+repr(NEW_ORIGIN)+")\n need(defs(current['machine'].replace(b'44442',b'44441').replace(b'210380',b'210404').replace("+repr(NEW_ORIGIN.encode())+","+repr(OLD_ORIGIN.encode())+"))==defs(old['machine']),'all machine algorithms retained except exact derived source counts and proved origin identity');publish(MACHINE,'machine')"
 edit(needle,replace)
 edit("wf['name']='Isolated Owner-v9 capacity so_uget ordered-zero full65 machine64 original3043'","wf['name']='Isolated Owner-v9 capacity so_uget compact ordered-zero full65 machine64 original3043'")
def check(edit,all_exact,get):
 shared(edit,all_exact,get)
 edit("dict(bytes=8064,sha256='94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0')","dict(bytes=6510,sha256='1361659cbf3b600921ced4abc9f31cbf2ebe5aab54b84c911cfce49a5cad37d9')")
 text=get();start=text.index(' # Preserve the root');end=text.index(' owner_relation=',start);old=text[start:end]
 new=""" # Preserve the complete already-correct root profile without altering its metadata.
 meta=parse(raw['tools/current_runtime/current110_capacity_souget_compact_zero/ROOT_PROFILE_METADATA_RELATION.json'])
 root_raw=meta['before']['whole_utf8'].encode();formal_raw=meta['after']['whole_utf8'].encode()
 need(pin(root_raw)==dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')and root_raw==formal_raw==pairs['profile'][1]and meta['changed_fields']=={},'whole root and formal profile byte identity')
 root_profile=parse(root_raw)
 need(root_profile['source_derivation']['current_external_calls']==26596 and root_profile['source_derivation']['aggregate_call_instructions']==51403 and root_profile['source_derivation']['owners_external_calls']==66,'all original correct root call metadata')
"""
 edit(old,new)
 target="  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals '+n)"
 replace="  if n=='machine':\n   old_origin="+repr(OLD_ORIGIN.encode())+"\n   new_origin="+repr(NEW_ORIGIN.encode())+"\n   need(candidate.count(new_origin)==1 and pairs[n][0].count(old_origin)==1,'one proved entire source-origin identity')\n   candidate=candidate.replace(new_origin,old_origin)\n  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals and proven source-origin identity '+n)"
 edit(target,replace);edit('root_profile_metadata_corrected=True','root_profile_metadata_corrected=False,root_profile_byte_identical=True')
def main():
 rows=[]
 rows.append(derive('PREPARE_FORMAL_CAPACITY_ZERO.py','PREPARE_FORMAL_COMPACT_ZERO.py',dict(bytes=25194,sha256='53017ab4516b89aceb7c60d08f9c871138adb390546620960e31a74cbbaa126e'),prep))
 rows.append(derive('CHECK_FORMAL_CAPACITY_ZERO.template.py','CHECK_FORMAL_COMPACT_ZERO.template.py',dict(bytes=16552,sha256='b3efae7373f497d5a2c487906b2686ac62fdeee896493140318059fe10e88730'),check))
 rows.append(derive('FINALIZE_FORMAL_CAPACITY_ZERO.py','FINALIZE_FORMAL_COMPACT_ZERO.py',dict(bytes=3397,sha256='0898844234c03c73c69025f57c6df2e813a93b50c4d21d03f3a357933ca87c62'),shared))
 print(json.dumps(dict(status='DERIVED_EXACT_COMPACT_CONTROLLERS',files=rows),sort_keys=True))
if __name__=='__main__':main()
