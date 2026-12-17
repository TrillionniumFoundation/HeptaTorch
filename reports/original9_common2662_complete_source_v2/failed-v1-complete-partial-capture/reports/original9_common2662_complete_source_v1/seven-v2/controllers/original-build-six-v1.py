#!/usr/bin/env python3
"""Produce complete counted wrappers for six original groups on common2662."""
import ast,hashlib,json,re,shutil,stat
from pathlib import Path
ROOT=Path('/home/agent/heptatorch-original9-common2662-v1')
OLD=Path('/home/agent/heptatorch-nine-frozen343f-source-v1/repository/tests')
OUT=ROOT/'packages'
REMOTE=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests')
SHARED=REMOTE/'original9_unified2662_common_v1'
IMAGE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1')
LOCAL_IMAGE=Path('/home/agent/heptatorch-build-integration-r3/half-common-image-v1')
OLD_IMAGE_SHA='6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d'
NEW_IMAGE_SHA='259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
ELF='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
ALIAS=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1')
LOCAL_ALIAS=Path('/home/agent/heptatorch-private-v2-wheel-alias4-v1')
GROUPS=['cat4','metadata10','asstrided16','logical147','bf16280','numeric485']
CASES=dict(cat4=4,metadata10=10,asstrided16=16,logical147=147,bf16280=280,numeric485=485)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def record(path):return dict(**pin(path.read_bytes()),mode=stat.S_IMODE(path.stat().st_mode))
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+chr(10)).encode()
class Edit:
 def __init__(self,raw):self.original=raw;self.text=raw.decode();self.rows=[]
 def replace(self,before,after,reason,count=None):
  if before==after:return
  actual=self.text.count(before)
  assert actual>0 and (count is None or actual==count),(reason,actual,count,before)
  assert after not in self.text,(reason,'inverse token already exists')
  self.text=self.text.replace(before,after)
  self.rows.append(dict(before=before,after=after,count=actual,reason=reason))
 def done(self):
  inverse=self.text
  for row in reversed(self.rows):
   assert inverse.count(row['after'])==row['count'],row['reason']
   inverse=inverse.replace(row['after'],row['before'])
  assert inverse.encode()==self.original
  raw=self.text.encode();compile(raw,'complete-current-wrapper.py','exec')
  return raw,self.rows
def replace_units(edit):
 for line in list(dict.fromkeys(edit.text.splitlines(keepends=True))):
  if re.search(r'\b42\b',line):
   assert any(word in line.lower() for word in ('unit','function','len(result','len(admitted')),line
   new=re.sub(r'\b42\b','51',line)
   edit.replace(line,new,'actual51 cold unit identity only')
def identities(edit):
 if '2350' in edit.text:
  hashes=re.findall(r'[0-9a-f]{64}',edit.text)
  edit.replace('2350','2662','explicit common2662 image labels and complete function count')
  assert re.findall(r'[0-9a-f]{64}',edit.text)==hashes,'no historical SHA literal altered by an image label'
 replace_units(edit)
def guard_bootstrap():
 return f"""_CURRENT_GUARD=Path({str(SHARED/'source_guard.py')!r})
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
"""
def early_audit():
 return """import sys
_EARLY_PROCESS_ATTEMPTS=[]
def _original9_earliest_pure_audit(event,arguments):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('no process during original complete pure replay: '+event)
    if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
        _EARLY_PROCESS_ATTEMPTS.append('import:'+arguments[0])
        raise RuntimeError('no Torch during original complete pure replay')
sys.addaudithook(_original9_earliest_pure_audit)
"""
def current_name(group):return 'original9_'+group+'_unified2662_v1'
def external_files(group):
 result={str(IMAGE/p.name):record(p) for p in LOCAL_IMAGE.iterdir() if p.is_file()}
 assert len(result)==6
 for p in (ROOT/'shared').iterdir():
  if p.is_file():result[str(SHARED/p.name)]=dict(**pin(p.read_bytes()),mode=0o644)
 if group in ('bf16280','numeric485'):
  for name in ('wheel_alias4.py','original_reference_environment.py','derived_reference_environment.py','source-inverse.json','build.py'):
   result[str(ALIAS/name)]=record(LOCAL_ALIAS/name)
 if group=='metadata10':
  cat=OUT/current_name('cat4')
  for p in cat.rglob('*'):
   if p.is_file():result[str(REMOTE/current_name('cat4')/p.relative_to(cat))]=record(p)
 return result
def runtime_sources(edit,group):
 lines=edit.text.splitlines(keepends=True)
 target=next(line for line in lines if 'for name in (' in line and '"entry.py"' in line and '"read.py"' in line and '"run.py"' in line)
 indent=target[:len(target)-len(target.lstrip())]
 end=lines.index(target)+1
 assert 'producer(HERE' in lines[end]
 old=target+lines[end]
 prefix='common2662-'+group+'-'
 new=indent+'for name in entry.SOURCE_GUARD.verify(HERE)["files"]:'+chr(10)
 new+=indent+' producer(HERE/name,'+repr(prefix)+'+name.replace("/","__"))'+chr(10)
 new+=indent+'for dependency in entry.SOURCE_GUARD.dependencies(HERE):'+chr(10)
 new+=indent+' producer(Path(dependency),"complete-dependency-"+base.sha(str(dependency).encode()))'+chr(10)
 edit.replace(old,new,'all complete predecessors current wrappers and shared dependencies are fixed producers',1)
def build_checker(edit):
 for line in edit.text.splitlines(keepends=True):
  if 'checker' in line and 'triangle_write_with_views_v1/recheck.py' in line:
   indent=line[:len(line)-len(line.lstrip())]
   edit.replace(line,indent+'checker=Path('+repr(str(SHARED/'check_build.py'))+')'+chr(10),'actual full20 no-process build reader path',1)
 if 'cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905' in edit.text:
  edit.replace('cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905',pin((ROOT/'shared/check_build.py').read_bytes())['sha256'],'full current checker identity',1)
 for line in list(dict.fromkeys(edit.text.splitlines(keepends=True))):
  if re.search(r'\],\s*(300|600|1800|3600)\)',line):
   new=re.sub(r'(\],\s*)(300|600|1800|3600)(\))',lambda m:m[1]+('2400' if int(m[2])<=600 else '10800')+m[3],line)
   edit.replace(line,new,'outer complete-build or original native/pure process budget only')
def alias_custody(edit):
 before='[python,"-I","-B",custodian,"--prefix",prefix,'
 after='[python,"-I","-B",Path('+repr(str(ALIAS/'wheel_alias4.py'))+'),"--original-source",custodian,"--prefix",prefix,'
 edit.replace(before,after,'same complete private installation with the exact already-proven four wheel aliases',1)
def main():
 OUT.mkdir(exist_ok=True)
 results=[]
 for group in GROUPS:
  old=OLD/('triangle_write_views_original_'+group+'_v1')
  destination=OUT/current_name(group)
  assert not destination.exists(),str(destination)
  destination.mkdir()
  for p in sorted(old.rglob('*')):
   if p.is_file():
    q=destination/'predecessor2350'/p.relative_to(old);q.parent.mkdir(parents=True,exist_ok=True)
    q.write_bytes(p.read_bytes());q.chmod(stat.S_IMODE(p.stat().st_mode))
  contract=None
  if group=='numeric485':
   successor=OLD/'triangle_write_views_numeric485_successor_v1'
   contract=json.loads((successor/'contract-edits.json').read_bytes())
   for p in successor.iterdir():
    if p.is_file():
     q=destination/'predecessor-current-dispatch'/p.name;q.parent.mkdir(exist_ok=True)
     q.write_bytes(p.read_bytes());q.chmod(stat.S_IMODE(p.stat().st_mode))
  derivations={}
  for name in ('entry.py','run.py','read.py'):
   original=(old/name).read_bytes();edit=Edit(original)
   if contract:
    kind=name[:-3];row=contract[kind]
    assert pin(original)=={k:row['original'][k] for k in ('bytes','sha256')}
    for item in row['edits']:
     edit.replace(item['before'],item['after'],'unchanged published current-dispatch successor',item['count'])
    assert pin(edit.text.encode())=={k:row['derived'][k] for k in ('bytes','sha256')}
   identities(edit)
   if name=='entry.py':
    if group!='metadata10':
     line=next(s for s in edit.text.splitlines(keepends=True) if s.startswith('IMAGE_PATH'))
     edit.replace(line,'IMAGE_PATH=Path('+repr(str(IMAGE/'image.py'))+')'+chr(10),'fixed unchanged common2662 image6 path',1)
     edit.replace(OLD_IMAGE_SHA,NEW_IMAGE_SHA,'unchanged complete common2662 image adapter identity',1)
    else:
     line=next(s for s in edit.text.splitlines(keepends=True) if s.startswith('CAT4_PATH'))
     path=REMOTE/current_name('cat4')/'entry.py'
     edit.replace(line,'CAT4_PATH=Path('+repr(str(path))+')'+chr(10),'same complete current Cat4 admission used by Metadata10',1)
     edit.replace('cfe69a6b68904b6fb3e114c7cbd456ded8e3fe90aac555f23155904e77ec623b',pin((OUT/current_name('cat4')/'entry.py').read_bytes())['sha256'],'whole current Cat4 source identity',1)
    line=next(s for s in edit.text.splitlines(keepends=True) if s.startswith('HERE'))
    bootstrap=guard_bootstrap()
    if contract:
     bootstrap+='''_successor_spec=importlib.util.spec_from_file_location('numeric485_preserved_current_dispatch_deriver',HERE/'predecessor-current-dispatch/derive.py')
SUCCESSOR_DERIVER=importlib.util.module_from_spec(_successor_spec);_successor_spec.loader.exec_module(SUCCESSOR_DERIVER)
'''
    edit.replace(line,line+bootstrap,'complete whole wrapper inverses checked before admission imports',1)
   elif name=='run.py':
    if contract:
     before='base,image=entry.base,entry.image'+chr(10)
     edit.replace(before,before+'SUCCESSOR_DERIVER=entry.SUCCESSOR_DERIVER'+chr(10),'use the unchanged fixed current-dispatch inverse in the coordinator',1)
    runtime_sources(edit,group);build_checker(edit)
    if group in ('bf16280','numeric485'):alias_custody(edit)
   else:
    before='import argparse'+chr(10)
    edit.replace(before,early_audit()+before,'install a strict process/Torch audit before importing any admission producer',1)
   body,rows=edit.done()
   target=destination/name;target.write_bytes(body);target.chmod(0o644)
   before_ast={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   after_ast={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(body).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   if name=='read.py':
    assert set(after_ast)-set(before_ast)=={'_original9_earliest_pure_audit'}
    assert all(before_ast[n]==after_ast[n] for n in before_ast if n!='main')
   derivations[name]=dict(original_path='predecessor2350/'+name,edits=rows,
       changed_complete_definitions=sorted(n for n in before_ast if before_ast[n]!=after_ast[n]),
       additional_definitions=sorted(set(after_ast)-set(before_ast)),whole_original_inverse_exact=True)
  text=f'''# {group}: original complete group on common2662

This package fixes the actual 2662-function / 51-unit source and ELF. All original
{CASES[group]} cases, numeric observations, Owner comparisons, resource checks and
process/EOF requirements are retained. The complete predecessor package is
included. `source-inverse.json` declares every complete byte inverse. The common
six-file image adapter is unchanged; every build admission reruns its complete
twenty-layer reader in the actual isolated interpreter.

The outer process budgets allow the larger complete source admission. Original
case-level budgets and resource thresholds are unchanged. Independent replay
installs a process/Torch audit before admission imports. Full numerical gate
qualification still requires the actual native and pure jobs to finish; source
preparation alone supplies no PASS for this group or the full35 aggregate.
'''
  if group=='numeric485':text+='''
The previously published current-dispatch successor remains explicit: all485
numeric cases are unchanged, with57 packet controls (unknown u64 refusal plus
implemented125 missing-weight refusal). The old56-control failure remains OPEN
and its full original report/raw control evidence must be supplied.
'''
  (destination/'README.md').write_text(text)
  files={str(p.relative_to(destination)):record(p) for p in sorted(destination.rglob('*')) if p.is_file()}
  proof=dict(schema='heptatorch.original9.common2662.full-wrapper-inverse.v1',group=group,cases=CASES[group],
      source_sha256=SOURCE,native_sha256=ELF,actual_functions=2662,actual_units=51,
      files=files,derivations=derivations,external_inputs=external_files(group),
      original_numeric_and_Owner_predicates_modified=False,
      inherited_current_dispatch_exception=group=='numeric485',old_failure_reclassified=False,
      historical_image_PASS_transferred=False,native_executed=False,Torch_executed=False)
  (destination/'source-inverse.json').write_bytes(encoded(proof))
  results.append(dict(group=group,path=str(destination),files=len(files)+1,bytes=sum(p.stat().st_size for p in destination.rglob('*') if p.is_file()),
      entry=record(destination/'entry.py'),inverse=record(destination/'source-inverse.json')))
 (ROOT/'six-wrapper-source-result.json').write_bytes(encoded(results))
 print(json.dumps(results,sort_keys=True))
if __name__=='__main__':main()
