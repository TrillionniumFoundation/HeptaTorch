#!/usr/bin/env python3
"""Independent source-only review of the shared3675 donor and unchanged-body partition."""
import hashlib,importlib.util,json,re,stat
from pathlib import Path
ROOT=Path('/run/heptatorch-combined-core3675-v4')
PACKAGE=ROOT/'package'
OUT=Path('/workspace/HeptaTorch-integration-review-v2-review3675-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
manifest=json.loads(read(OUT/'fixed-publication-manifest.json'))
assert pin(read(OUT/'fixed-publication-manifest.json'))==dict(bytes=34936,sha256='0d43a5e324d1aea76cf426ac2be784bc94f367ce7ea030cfea3e42862c60e0a2')
index={x['path']:x for x in manifest['files']}
native_manifest=json.loads(read(PACKAGE/'native-source-manifest.json'))
source_names=set(native_manifest['files'])|{'native-source-manifest.json'}
assert len(source_names)==87
source_rows=[]
for name in sorted(source_names):
 raw=read(PACKAGE/name);published=index['tools/current_runtime/combined_core3675_v4/'+name]
 assert pin(raw)=={k:published[k] for k in ('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==published['git_blob_sha']
 if name in native_manifest['files']:assert pin(raw)==native_manifest['files'][name]
 source_rows.append(dict(name=name,**pin(raw),mode=stat.S_IMODE((PACKAGE/name).stat().st_mode)))
B=module(PACKAGE/'basis-core3670/basis-dense-builder.py','review3675_original_dense')
C=module(PACKAGE/'basis-core3670/basis-call-checker.py','review3675_original_functions')
candidate=read(ROOT/'actual-source-v1/source/aggregate.hepta')
donor=read(Path('/tmp/heptatorch-nd3613-logmath-v2/actual-source-v1/source/aggregate.hepta'))
base=read(Path('/workspace/HeptaTorch-root-completed-artifacts-v1/parent3595/aggregate.hepta'))
assert pin(candidate)==dict(bytes=11825347,sha256='35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06')
assert pin(donor)==dict(bytes=11678901,sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
assert pin(base)==dict(bytes=11610531,sha256='44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15')
f=C.functions(candidate.decode());d=C.functions(donor.decode());b=C.functions(base.decode())
assert (len(f),len(d),len(b))==(3675,3618,3595)
helpers=['classndlog3613_eligible','classndlog3613_lane','classndlog3613_forward','classndlog3613_backward_exp','classndlog3613_backward_value']
wrapped=['softmax_group','softmax_forward_group','back_softmax_group']
assert all(f[n]==d[n] for n in helpers+wrapped)
previous=candidate.decode()
for name in reversed(helpers):
 assert previous.count(f[name])==1;previous=previous.replace(f[name],'',1)
for name in wrapped:
 assert previous.count(f[name])==1;previous=previous.replace(f[name],b[name],1)
previous=previous.encode()
assert pin(previous)==dict(bytes=11813908,sha256='a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5')
prior=C.functions(previous.decode());assert len(prior)==3670
assert all(f[n]==v for n,v in prior.items() if n not in wrapped)
inverses=[dict(name='complete_previous3670',source=pin(previous),removed=helpers,restored=wrapped,byte_exact=True)]
for name,raw,functions in [('complete_saved3595',base,b),('complete_corrected3618',donor,d)]:
 text=candidate.decode();removed=[n for n in f if n not in functions];changed=[n for n in functions if f[n]!=functions[n]]
 for n in reversed(removed):assert text.count(f[n])==1;text=text.replace(f[n],'',1)
 for n in reversed(changed):assert text.count(f[n])==1;text=text.replace(f[n],functions[n],1)
 assert text.encode()==raw
 inverses.append(dict(name=name,source=pin(raw),removed=removed,restored=changed,byte_exact=True))
source_report=json.loads(read(ROOT/'actual-source-v1/source/source-admission.json'))
original=source_report['complete_original_core_source_proof'];alias_rows=[]
for name,want in original['complete_ND_predecessor_aliases'].items():
 candidates=[(n,v) for n,v in f.items() if pin(v.encode())==want['alias']]
 assert len(candidates)==1
 alias,body=candidates[0]
 assert body.count('fn '+alias+'(')==1
 assert alias in d and d[alias]==body and pin(body.replace('fn '+alias+'(', 'fn '+name+'(',1).encode())==want['original']
 alias_rows.append(dict(original=name,alias=alias,body=pin(body.encode()),original_declaration_inverse=True))
assert len(alias_rows)==6
for name,want in original['both_NaN_corrections_preserved'].items():assert pin(f[name].encode())==want and f[name]==d[name]
part=ROOT/'actual-source-checks-v1/partition-output'
pm=json.loads(read(part/'manifest.json'));pr=json.loads(read(part/'partition.json'));capacity=pr['partition_capacity']
assert len(pm['units'])==32 and pr['units_planned']==32
parsed=B.parse_source(candidate);support=B.parse_source(read(PACKAGE/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta'),unit=True)
ordered=[];seen=set();active=set();external=set(support['exports'])
def visit(name):
 if name in external:return
 assert name in parsed['definitions'] and name not in active
 if name in seen:return
 active.add(name)
 for target in sorted(parsed['calls'][name]):visit(target)
 active.remove(name);seen.add(name);ordered.append(name)
for name in parsed['definitions']:visit(name)
covered=[];rows=[];cost=0
for i,u in enumerate(pm['units']):
 raw=read(part/u['path']);assert hashlib.sha256(raw).hexdigest()==u['sha256']
 v=B.parse_source(raw,unit=True)
 calls=sum(t.decode() in v['imports'] for t in B.CALL.findall(raw));cost+=calls
 if i not in (0,len(pm['units'])-1):
  for name,body in v['definitions'].items():assert body==parsed['definitions'][name];covered.append(name)
 else:
  filename='rng03.hepta' if i==0 else 'owners.hepta'
  assert raw==read(PACKAGE/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'/filename)
 rows.append(dict(name=u['name'],source=pin(raw),functions=v['functions'],blocks=v['blocks'],instructions=v['instructions'],external_calls=calls))
assert covered==ordered and len(covered)==len(set(covered))==3675
assert cost==capacity['external_call_sites']==32086 and capacity['global_patch_capacity']==32768 and cost<=32768
partition_original=read(PACKAGE/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py')
part_inverse=json.loads(read(PACKAGE/'basis-core3670/partition-inverse.json'));derived=partition_original.decode()
for e in part_inverse['edits']:assert derived.count(e['before'])==e['occurrences'];derived=derived.replace(e['before'],e['after'],e['occurrences'])
assert pin(derived.encode())==part_inverse['derived']
for e in reversed(part_inverse['edits']):assert derived.count(e['after'])==e['occurrences'];derived=derived.replace(e['after'],e['before'],e['occurrences'])
assert derived.encode()==partition_original
build_inverse=json.loads(read(PACKAGE/'build-controller-derivations.json'));build_rows=[]
for r in build_inverse['records']:
 old=read(PACKAGE/r['basis']).decode();new=read(PACKAGE/r['target']).decode();x=old
 assert pin(old.encode())==r['original'] and pin(new.encode())==r['derived']
 for e in r['changes']:assert x.count(e['before'])==e['count'];x=x.replace(e['before'],e['after'],e['count'])
 assert x==new
 for e in reversed(r['changes']):assert x.count(e['after'])==e['count'];x=x.replace(e['after'],e['before'],e['count'])
 assert x==old;build_rows.append(dict(target=r['target'],whole_inverse=True))
assert len(build_rows)==2
assert pin(read(PACKAGE/'native-basis-process.py'))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
assert pin(read(PACKAGE/'native-basis-resource.py'))==dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3')
report=dict(schema='heptatorch.combined3675.independent-source-and-partition-review.v1',status='PASS_READ_ONLY_COMPLETE_SOURCE_REVIEW',fixed_ref='4ccf19e05123ba07b6efa4d4b6f75362185a331a',source=pin(candidate),source_files=source_rows,corrected_donor=pin(donor),all_eight_math_bodies_byte_exact={n:pin(f[n].encode()) for n in helpers+wrapped},all_other3667_previous_bodies_byte_exact=True,whole_independent_source_inverses=inverses,six_retained_ND_aliases=alias_rows,both_NaN_functions_byte_exact=original['both_NaN_corrections_preserved'],partition_units=rows,partition_count=32,external_call_sites=cost,unchanged_patch_capacity=32768,all3675_partitioned_bodies_byte_exact=True,original_topological_order_exact=True,original_support_units_byte_exact=True,whole_original_partition_inverse=True,complete_build_and_resource_inverses=build_rows,original_process_and_resource_sources_byte_exact=True,native_compilation_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
(OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],source=report['source'],frozen_source_files=len(source_rows),whole_inverses=len(inverses),math_bodies=8,aliases=6,units=32,external_calls=cost,native_executed=False)))
