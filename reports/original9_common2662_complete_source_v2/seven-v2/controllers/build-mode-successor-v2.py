#!/usr/bin/env python3
"""Preserve every v1 byte; bind the observed physical modes in explicit v2 wrappers."""
import ast,copy,hashlib,json,stat
from pathlib import Path
OLD=Path('/home/agent/heptatorch-original9-common2662-v1')
OUT=Path('/home/agent/heptatorch-original9-common2662-v2')
REMOTE=Path('/data/heptatorch-26f138-original9-unified2662-v2')
OBS=Path('/home/agent/heptatorch-original9-external-source-mode-observation-v1.json')
GROUPS=['cat4','metadata10','asstrided16','logical147','bf16280','numeric485','resource7']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def record(p):return dict(**pin(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def main():
 OUT.mkdir(exist_ok=False)
 raw=OBS.read_bytes();assert pin(raw)==dict(bytes=46139,sha256='3d135dff26fb98482e6c7491579321506d3f9e07661dccf0ec9df42e9a195992')
 observation=json.loads(raw);measured={x['path']:x['actual'] for x in observation['files']}
 assert len(measured)==23
 differences=[]
 for row in observation['files']:
  for old in row['expected']:
   assert all(old['expected'][k]==row['actual'][k] for k in ('bytes','sha256'))
  if not row['equal']:
   assert row['actual']['mode']==0o600 and all(x['expected']['mode']==0o644 for x in row['expected'])
   differences.append(row['path'])
 assert len(differences)==6 and all('/unified_sqrt_l9_original_groups_image_v1/' in p for p in differences)
 proof=OUT/'proofs/actual-external-source-modes.json';save(proof,raw)
 results=[]
 for group in GROUPS:
  before=OLD/'packages'/('original9_'+group+'_unified2662_v1')
  after=OUT/'packages'/('original9_'+group+'_unified2662_v2')
  old=json.loads((before/'source-inverse.json').read_bytes())
  for p in sorted(before.rglob('*')):
   if p.is_file():
    rel=p.relative_to(before);save(after/'predecessor-common2662-v1'/rel,p.read_bytes(),record(p)['mode'])
    if rel.as_posix()!='source-inverse.json':save(after/rel,p.read_bytes(),record(p)['mode'])
  derivations={}
  for name,row in old['derivations'].items():
   item=copy.deepcopy(row);item['original_path']='predecessor-common2662-v1/'+item['original_path']
   derivations['predecessor-common2662-v1/'+name]=item
  for name in ('entry.py','run.py','read.py'):
   original=(before/name).read_bytes();current=original;edits=[]
   if group=='metadata10' and name=='entry.py':
    a='/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_cat4_unified2662_v1/entry.py'
    b='/data/heptatorch-26f138-original9-unified2662-v2/source/tests/original9_cat4_unified2662_v2/entry.py'
    assert current.count(a.encode())==1 and b.encode() not in current
    current=current.replace(a.encode(),b.encode())
    edits.append(dict(before=a,after=b,count=1,reason='explicit v2 Cat4 package with the corrected physical-mode source manifest'))
    (after/name).write_bytes(current)
   reverse=current
   for row in reversed(edits):
    assert reverse.count(row['after'].encode())==row['count'];reverse=reverse.replace(row['after'].encode(),row['before'].encode())
   assert reverse==original;compile(current,str(after/name),'exec')
   original_defs={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   current_defs={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(current).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   assert original_defs==current_defs
   derivations[name]=dict(original_path='predecessor-common2662-v1/'+name,edits=edits,whole_original_inverse_exact=True,all_complete_function_and_class_definitions_unchanged=True)
  readme=(after/'README.md').read_text()+'''\n## Explicit v2 physical source custody\n\nThe first six-group source preflight ended with exit 1 before any numerical\ncase, because its external image6 pins incorrectly used the local copies'\n0644 modes. The complete external reread observed identical bytes and SHA256\nfor all six remote files, each with mode 0600. This version binds those actual\nphysical modes, keeps strict mode equality, and retains every complete v1\nsource byte. No shared source file is modified. Every original function and\nclass in entry/run/read is unchanged; Metadata10 selects the complete v2 Cat4\npackage. The full previous inverse is checked again together with the v2\ntransition. Resource7's unexecuted v1 draft is also preserved explicitly.\n'''
  (after/'README.md').write_text(readme)
  external={}
  for path,row in old['external_inputs'].items():
   if group=='metadata10' and '/original9_cat4_unified2662_v1/' in path:continue
   assert path in measured,(group,path)
   assert all(row[k]==measured[path][k] for k in ('bytes','sha256'))
   external[path]=measured[path]
  if group=='metadata10':
   cat=OUT/'packages/original9_cat4_unified2662_v2'
   for p in sorted(cat.rglob('*')):
    if p.is_file():external[str(REMOTE/'source/tests/original9_cat4_unified2662_v2'/p.relative_to(cat))]=record(p)
  external[str(REMOTE/'proofs/actual-external-source-modes.json')]=record(proof)
  manifest=copy.deepcopy(old)
  manifest.update(files={p.relative_to(after).as_posix():record(p) for p in sorted(after.rglob('*')) if p.is_file()},
   derivations=derivations,external_inputs=external,successor_version=2,
   external_byte_identities_changed=False,strict_external_mode_equality_retained=True,
   measured_mode_correction_only=differences,source_preflight_v1_failed=True,
   original_preflight_failure_reclassified=False,all_entry_run_read_functions_and_classes_unchanged=True,
   v1_source_preflight_executed=group!='resource7',v1_resource7_unexecuted_draft=group=='resource7')
  save(after/'source-inverse.json',encoded(manifest))
  results.append(dict(group=group,files=sum(1 for p in after.rglob('*') if p.is_file()),entry=record(after/'entry.py'),inverse=record(after/'source-inverse.json')))
 save(OUT/'build-result.json',encoded(results));print(json.dumps(results,sort_keys=True))
if __name__=='__main__':main()
