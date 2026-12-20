#!/usr/bin/env python3
"""Account for every complete actual paired/source input without importing old physical identities."""
from pathlib import Path
import hashlib,json,stat
ROOT=Path('/run/heptatorch-scan3924-audit-tail-portable-v1')
BUILD=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2/paired-native-v2')
CURRENT=BUILD.parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary complete actual input')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable entire actual input')
 if w is not None:
  need(pin(b)=={k:w[k]for k in ('bytes','sha256')},'whole actual pin')
  if 'mode'in w:need(stat.S_IMODE(s.st_mode)==w['mode'],'entire actual mode')
  if 'identity'in w:need(ident(s)==w['identity'],'actual new Primary identity')
  if 'physical'in w:need(ident(s)==w['physical'],'actual new Primary source identity')
 return b
inventory=json.loads((ROOT/'input-inventory-v2.json').read_bytes())
fixed={r['path']:r for r in inventory['inputs']}
names=['paired.json','complete-source.json','complete-source-parent.json','native-first/build.json','native-second/build.json']
reports={};raws={};union={}
for name in names:
 b=read(BUILD/name);raws[name]=b;reports[name]=json.loads(b)
 for path,row in reports[name]['inputs'].items():
  b=read(Path(path),row);p=pin(b)
  need(path not in union or union[path]['pin']==p,'complete cross-report input equality')
  union.setdefault(path,dict(pin=p,reports=[]))['reports'].append(name)
pair,proof,parent,first,second=[reports[n]for n in names]
need(pair['complete_source_gate']==pin(raws['complete-source.json'])and proof['parent_source_gate']==pin(raws['complete-source-parent.json']),'complete actual report ancestry')
expected={}
def output(path,want,recipe):
 key=str(path);row=dict(pin={k:want[k]for k in('bytes','sha256')},recipe=recipe)
 need(key not in expected or expected[key]==row,'unique exact regenerated output')
 expected[key]=row
output(CURRENT/'generated/aggregate.hepta',proof['source'],'original current source checker --prepare: full function replacement and complete inverse')
output(CURRENT/'reachable/aggregate.hepta',proof['projected'],'original current source checker --prepare: whole projected source inverse')
output(CURRENT/'partition/runtime.hepta',proof['projected'],'original current source checker --prepare: exact projected bytes')
output(CURRENT/'partition/manifest.json',proof['candidate_manifest'],'original source checker and single unchanged function layout helper')
manifest=json.loads(read(CURRENT/'partition/manifest.json',proof['candidate_manifest']))
unitpins={r['name']:r['source']for r in proof['units']}
for u in manifest['units']:output(CURRENT/'partition'/u['path'],unitpins[u['name']],'original parser/31-unit full inverse and fixed layout helper')
for side in('native-first','native-second'):
 for product in pair['products']:output(BUILD/side/product['path'],product,'original isolated compiler/linker full paired build: '+side)
for name in names:output(BUILD/name,pin(raws[name]),'fresh full physical source/native report: '+name)
classified=[]
for path,row in sorted(union.items()):
 if path in fixed:
  need(row['pin']=={k:fixed[path][k]for k in('bytes','sha256')},'original immutable input pin')
  kind='IMMUTABLE_CAPSULE_INPUT';recipe='exact content and mode restored; new identity is recorded'
 elif path in expected:
  need(row['pin']==expected[path]['pin'],'exact declared generated-output pin')
  kind='REGENERATED_SOURCE_BUILD_OR_REPORT';recipe=expected[path]['recipe']
 else:raise ValueError('unaccounted required physical input '+path)
 classified.append(dict(path=path,**row,kind=kind,recipe=recipe))
counts={kind:sum(r['kind']==kind for r in classified)for kind in ['IMMUTABLE_CAPSULE_INPUT','REGENERATED_SOURCE_BUILD_OR_REPORT']}
need(len(union)==285 and sum(counts.values())==285,'entire actual five-report union')
report=dict(schema='scan3924.portable-input-complete-actual-union.v1',status='PASS_COMPLETE_ACTUAL_REQUIRED_INPUT_ACCOUNTING',actual_host_scope='PRIMARY_NEW_INDEPENDENT_PAIRED_BUILD',reports={n:pin(b)for n,b in raws.items()},inventory=pin((ROOT/'input-inventory-v2.json').read_bytes()),immutable_capsule_records=177,unique_actual_union=len(union),counts=counts,inputs=classified,unaccounted_inputs=[],fixed_pin_mismatches=[],all_actual_physical_records_rechecked=True,all_generated_outputs_must_be_rebuilt=True,historical_physical_identity_transferred=False,H480_binding_unchanged=True,new_portable_build_executed=False,native_reexecuted=False,reference_reexecuted=False)
raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
p=ROOT/'complete-actual-input-accounting-v1.json'
with p.open('xb')as f:f.write(raw)
print(json.dumps(dict(status=report['status'],report=pin(raw),counts=counts,union=len(union)),sort_keys=True))
