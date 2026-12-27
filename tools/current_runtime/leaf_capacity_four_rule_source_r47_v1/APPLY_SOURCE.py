#!/usr/bin/env python3
"""Apply four exactly checked local HIA compression rules after the fixed leaf source.
This source-only entry never starts a compiler, linker, native runtime, or Torch.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path,PurePosixPath
import re
import stat
import sys
import types
import zlib

PARENT_BYTES=38317
PARENT_SHA='a7b010ebc3507af3bf490c4d87c81f94ec44d28c7c1805897082e159a92f8b00'
BUILDER_BYTES=18797
BUILDER_SHA='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INPUTS={"TRANSFORM.py":{"bytes":10099,"sha256":"b80fe2e48a3d4fcc7113f8e316d50a4f7e9e7061a7099f63611b8c519a6b3c76"},"INDEPENDENT_VERIFIER.py":{"bytes":14127,"sha256":"71385e0db3b6409753a13fec7890b48a335551d6f09da55d62e99d2c51dcaf76"},"NEGATIVE_CONTROLS.py":{"bytes":3015,"sha256":"5e31ca0f3886cd59b95ee190555c1aeec13fd6775dd94e035febf96889474350"}}
RULE_ORDER=('integer_pure_cse','unused_scalar_constants','integer_constant_return_sharing','unused_nonentry_scalar_parameters')
PREFIX='tools/current_runtime/source/'
RUNTIME=PREFIX+'runtime.hepta'
MANIFEST=PREFIX+'manifest.json'
BUILDER='tools/current_runtime/build.py'
DEF=re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n',re.M|re.S)
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,
 'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,
 'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,
 'stack_bytes':8388608,'stack_reserve_bytes':4096}

def need(ok,why):
 if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def unique(pairs):
 out={}
 for k,v in pairs:
  need(k not in out,'duplicate JSON key '+k);out[k]=v
 return out
def parsed(raw):return json.loads(raw,object_pairs_hook=unique)
def raw_pin(raw):return {'bytes':len(raw),'sha256':sha(raw)}
def path_pin(path):
 raw=Path(path).read_bytes();return dict(path=str(path),**raw_pin(raw))
def safe(root,key):
 p=PurePosixPath(key)
 need(type(key) is str and str(p)==key and not p.is_absolute() and '..' not in p.parts and '\\' not in key,'relative member')
 current=root
 for part in p.parts:
  current=current/part;need(not current.is_symlink(),'symlinked source member')
 return current
def load_module(name,raw,path):
 module=types.ModuleType(name);module.__file__=str(path)
 exec(compile(raw,str(path),'exec'),module.__dict__);return module
def manifest_member(relative):
 p=PurePosixPath(relative)
 need(type(relative) is str and str(p)==relative and not p.is_absolute() and '..' not in p.parts and '\\' not in relative,'normalized manifest member')
 return PREFIX+relative
def definitions(raw):
 pairs=[(m[1].decode(),m[0]) for m in DEF.finditer(raw)]
 need(len(dict(pairs))==len(pairs),'duplicate full function body')
 return dict(pairs)
def replace_bodies(raw,changes):
 return DEF.sub(lambda m:changes.get(m[1].decode(),m[0]),raw)
def frozen_abi(unit):
 return {'signatures':unit['signatures'],'imports':unit['imports'],'exports':unit['exports'],'calls':unit['calls']}
def serialized_abi(table):
 out={}
 for name,signature in table.items():
  need(type(name) is str and type(signature) is tuple and len(signature)==3,'original ABI table schema')
  need(all(type(part) is tuple and all(type(atom) is bytes for atom in part) for part in signature),'original ABI byte components')
  parts=tuple(tuple(atom.decode('ascii') for atom in part) for part in signature)
  row={'type':'tuple[tuple[bytes],tuple[bytes],tuple[bytes]]','encoding':'ascii',
       'parameters':list(parts[0]),'results':list(parts[1]),'effects':list(parts[2])}
  restored=tuple(tuple(atom.encode('ascii') for atom in row[key]) for key in ('parameters','results','effects'))
  need(restored==signature,'complete typed ABI ASCII round trip')
  out[name]=row
 return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'require -I -S -B and assertions')
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--base-assembly',type=Path,required=True)
 ap.add_argument('--base-index',type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True)
 q=ap.parse_args()
 root=q.base_assembly.resolve(strict=True);out=q.output.absolute()
 need(not out.exists(),'fresh output required');out.mkdir(parents=True)
 seen={};relocations=[]
 def read(path,expected=None):
  path=Path(path);need(not path.is_symlink(),'symlink input')
  with path.open('rb') as stream:
   first=os.fstat(stream.fileno());need(stat.S_ISREG(first.st_mode),'regular input')
   raw=stream.read();last=os.fstat(stream.fileno())
  need((first.st_dev,first.st_ino,first.st_size,first.st_mtime_ns,first.st_ctime_ns)==
       (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns,last.st_ctime_ns),'changed input read')
  if expected is not None:need(raw_pin(raw)=={'bytes':expected['bytes'],'sha256':expected['sha256']},'input pin '+str(path))
  need(str(path) not in seen or seen[str(path)]==raw,'input rebound')
  seen[str(path)]=raw;return raw
 def put(name,raw):
  p=safe(out,name);p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),'output overwrite')
  p.write_bytes(raw);return dict(path=str(p),**raw_pin(raw))
 def packed(name,value):
  raw=encode(value);comp=zlib.compress(raw,9);p=put(name+'.json.zlib',comp)
  return {'file':p,'decoded':raw_pin(raw),'codec':'zlib'}
 try:
  control=read(Path(__file__).resolve())
  modules={}
  for filename,pin in INPUTS.items():
   raw=read(Path(__file__).resolve().parent/filename,pin)
   modules[filename]=load_module('capacity_'+filename.split('.')[0].lower(),raw,Path(__file__).resolve().parent/filename)
  T=modules['TRANSFORM.py'];V=modules['INDEPENDENT_VERIFIER.py'];N=modules['NEGATIVE_CONTROLS.py']
  frozen_path=Path(__file__).resolve().parent/'PARENT_SOURCE_INDEX.json'
  frozen_raw=read(frozen_path,{'bytes':PARENT_BYTES,'sha256':PARENT_SHA})
  frozen=parsed(frozen_raw)
  index_raw=read(q.base_index.resolve(strict=True))
  index=parsed(index_raw)
  actual_parent_index=dict(path=str(q.base_index.resolve()),**raw_pin(index_raw))
  need(set(index)==set(frozen),'complete portable parent index schema')
  projected=parsed(index_raw)
  for role in ('source82','client14','canonical_client14'):
   need(set(index[role])==set(frozen[role]),'portable complete member identities')
   for member,pin in index[role].items():
    fixed=frozen[role][member]
    need(set(pin)==set(fixed)=={'path','bytes','sha256'} and type(pin['path']) is str and Path(pin['path']).is_absolute(),'portable member pin schema')
    need({k:pin[k] for k in ('bytes','sha256')}=={k:fixed[k] for k in ('bytes','sha256')},'portable member identity '+member)
    projected[role][member]['path']=fixed['path']
  parent_locator=index['parent_index']
  need(set(parent_locator)==set(frozen['parent_index'])=={'path','bytes','sha256'} and type(parent_locator['path']) is str and Path(parent_locator['path']).is_absolute() and type(parent_locator['bytes']) is int and parent_locator['bytes']>0 and re.fullmatch('[0-9a-f]{64}',parent_locator['sha256']) is not None,'explicit portable parent locator')
  projected['parent_index']=frozen['parent_index']
  need(projected==frozen,'only explicit paths and parent locator may vary in portable index')
  frozen_parent_index=dict(path=str(frozen_path),bytes=PARENT_BYTES,sha256=PARENT_SHA)
  need(index['limits']==LIMITS and index['functions']==4453 and index['blocks']==45606 and
       index['instructions']==214969 and index['external_calls']==25222 and index['unit_count']==64,'fixed leaf counts and limits')
  before={}
  for role,folder,number in (('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)):
   members=index[role];need(len(members)==number,'complete '+role)
   actual={p.relative_to(root/folder).as_posix() for p in (root/folder).rglob('*') if p.is_file()}
   need(actual==set(members),'exact '+role+' membership')
   before[role]={}
   for member,pin in members.items():
    path=safe(root/folder,member);raw=read(path,pin);before[role][member]=raw
    relocations.append({'role':role,'member':member,'declared':pin,'actual':dict(path=str(path),**raw_pin(raw))})
  source=before['source82']
  need(raw_pin(source[BUILDER])=={'bytes':BUILDER_BYTES,'sha256':BUILDER_SHA},'original builder')
  M=load_module('original_pinned_builder',source[BUILDER],root/'source82'/BUILDER)
  need(M.LIMITS==LIMITS,'all fourteen original limits')
  parent_manifest=parsed(source[MANIFEST])
  def parent_bind(path,digest=None):
   raw=read(path)
   if digest is not None:need(sha(raw)==digest,'parent manifest content hash')
   return raw
  need(manifest_member(parent_manifest['runtime']['path'])==RUNTIME,'exact manifest runtime mapping')
  runtime,old_units,old_summary=M.check_sources(parent_manifest,root/'source82'/PREFIX,parent_bind)
  need(len(old_units)==64 and runtime==source[RUNTIME],'original complete 64 parent gate')
  old_parsed=M.parse_source(runtime)
  bodies=definitions(runtime)
  need(bodies==old_parsed['definitions'] and len(bodies)==4453,'complete aggregate AST')
  owners={}
  for entry,unitraw,unit in old_units:
   if entry['name'] in M.SUPPORT:continue
   for name,body in unit['definitions'].items():
    need(name not in owners and bodies[name]==body,'unique exact owner')
    owners[name]=manifest_member(entry['path'])
  need(set(owners)==set(bodies),'all original function owners')
  def external_calls(units):
   return sum(1 for entry,raw,unit in units for target in M.CALL.findall(raw) if target.decode('ascii') in unit['imports'])
  parent_external=external_calls(old_units)
  need(parent_external==index['external_calls'],'original per-unit imported-call count')
  negative=N.run(V)
  rule_rows={name:[] for name in RULE_ORDER};changes={};function_inverse=[]
  totals={name:{'functions':0,'removed_instructions':0,'removed_blocks':0,'removed_parameters':0,
                    'removed_incoming_arguments':0} for name in RULE_ORDER}
  complete_ast=[]
  for name,body in bodies.items():
   text=body.decode('ascii');after,stages=T.forward(text)
   facts=V.verify(text,after,stages)
   need(tuple(row['rule'] for row in stages)==RULE_ORDER,'fixed source rule sequence')
   after_raw=after.encode('ascii')
   complete_ast.append({'function':name,'owner':owners[name],'before':raw_pin(body),'after':raw_pin(after_raw),
                        'four_independent_checks':True})
   for row in stages:
    if row['whole_before']==row['whole_after']:continue
    rule=row['rule'];fact=facts[rule]
    rule_rows[rule].append({'function':name,'owner':owners[name],**row,'independent_proof':fact})
    total=totals[rule];total['functions']+=1
    for key in ('removed_instructions','removed_blocks','removed_parameters','removed_incoming_arguments'):
     total[key]+=fact.get(key,0)
   if body!=after_raw:
    changes[name]=after_raw
    function_inverse.append({'function':name,'owner':owners[name],'whole_before':text,'whole_after':after,
                             'before':raw_pin(body),'after':raw_pin(after_raw)})
  modified=dict(source)
  modified[RUNTIME]=replace_bodies(runtime,changes)
  for entry,unitraw,unit in old_units:
   if entry['name'] in M.SUPPORT:
    need(source[manifest_member(entry['path'])]==unitraw,'support bytes retained');continue
   modified[manifest_member(entry['path'])]=replace_bodies(unitraw,changes)
  for member,original in source.items():
   if member==RUNTIME or '/units/' in member:
    need(DEF.sub(b'',original)==DEF.sub(b'',modified[member]),'unchanged module/import/export envelope')
  parent_parsed=M.parse_source(modified[RUNTIME])
  need(parent_parsed['instructions']==old_parsed['instructions']-sum(x['removed_instructions'] for x in totals.values()),'exact instruction projection count')
  need(parent_parsed['blocks']==old_parsed['blocks']-sum(x['removed_blocks'] for x in totals.values()),'exact block projection count')
  need(parent_parsed['functions']==4453,'unchanged function population')
  need(M.CALL.findall(modified[RUNTIME])==M.CALL.findall(runtime),'unchanged complete ordered aggregate call targets')
  need(parent_parsed['signatures']==old_parsed['signatures'] and parent_parsed['calls']==old_parsed['calls'],'all function ABI and call-target sets')
  manifest=parsed(source[MANIFEST])
  manifest['name']='r47-leaf-exact-four-rule-capacity-v1'
  manifest.pop('expected_native_sha256',None)
  for key in ('functions','blocks','instructions'):manifest['runtime'][key]=parent_parsed[key]
  manifest['runtime']['sha256']=sha(modified[RUNTIME])
  changed_owners=[]
  for entry in manifest['units']:
   member=manifest_member(entry['path']);old=source[member];new=modified[member]
   if old!=new:
    changed_owners.append(member);entry['sha256']=sha(new);entry.pop('expected_object_sha256',None)
  modified[MANIFEST]=encode(manifest)
  final={'source82':modified,'client14':before['client14'],'canonical_client14':before['canonical_client14']}
  mapping={};inverse={'schema':'r47.leaf.capacity.complete82.client28.inverse.v1',
                      'parent_index':actual_parent_index,'frozen_parent_index':frozen_parent_index,'roles':{}}
  for role,folder in (('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')):
   mapping[role]={};inverse['roles'][role]={}
   for member,raw in final[role].items():
    p=put('candidate/'+folder+'/'+member,raw);mapping[role][member]=p
    original=before[role][member]
    inverse['roles'][role][member]={'before':index[role][member],'after':p,
      'whole_before_utf8':original.decode('utf-8'),'whole_after_utf8':raw.decode('utf-8')}
  def output_read(path,expected=None):
   p=Path(path);raw=p.read_bytes()
   need(not p.is_symlink() and p.is_file(),'output regular file')
   if expected is not None:need(sha(raw)==expected,'gate output hash')
   return raw
  actual_runtime,new_units,new_summary=M.check_sources(manifest,out/'candidate/source82'/PREFIX,output_read)
  need(actual_runtime==modified[RUNTIME] and len(new_units)==64,'new original complete 64 gate')
  need(new_summary['module_dependencies']==old_summary['module_dependencies'] and
       new_summary['global_exports']==old_summary['global_exports'],'unchanged original imports DAG and exports')
  need([e['name'] for e,r,u in old_units]==[e['name'] for e,r,u in new_units],'unit identity/order')
  final_external=external_calls(new_units)
  need(final_external==parent_external,'exact original imported-call count unchanged')
  module_comparisons=[]
  for (e0,r0,u0),(e1,r1,u1) in zip(old_units,new_units):
   need(frozen_abi(u0)==frozen_abi(u1),'whole unit ABI/export/import/call sets '+e0['name'])
   call_before=[x.decode('ascii') for x in M.CALL.findall(r0)]
   call_after=[x.decode('ascii') for x in M.CALL.findall(r1)]
   need(call_before==call_after,'whole ordered unit call targets '+e0['name'])
   module_comparisons.append({'unit':e0['name'],'source_member':manifest_member(e0['path']),
     'source_before':raw_pin(r0),'source_after':raw_pin(r1),
     'signatures_before':serialized_abi(u0['signatures']),'signatures_after':serialized_abi(u1['signatures']),
     'imports_before':serialized_abi(u0['imports']),'imports_after':serialized_abi(u1['imports']),
     'exports_before':u0['exports'],'exports_after':u1['exports'],
     'ordered_call_targets_before':call_before,'ordered_call_targets_after':call_after,
     'external_calls_before':sum(n in u0['imports'] for n in call_before),
     'external_calls_after':sum(n in u1['imports'] for n in call_after)})
   if e0['name'] in M.SUPPORT:need(r0==r1,'support whole bytes')
  for role,records in inverse['roles'].items():
   need(set(records)==set(before[role]),'inverse complete role')
   for member,row in records.items():
    need(row['whole_before_utf8'].encode()==before[role][member] and row['whole_after_utf8'].encode()==final[role][member],'complete whole inverse')
    if role!='source82':need(row['whole_before_utf8']==row['whole_after_utf8'],'clients untouched')
  proof_pins={}
  for number,rule in enumerate(RULE_ORDER,1):
   proof_pins[rule]=packed('proofs/RULE_'+str(number)+'_'+rule,{'schema':'r47.capacity.independent.rule-proof.v1',
       'rule':rule,'rule_order':list(RULE_ORDER),'rows':rule_rows[rule],'totals':totals[rule]})
  whole_inverse=packed('COMPLETE_SOURCE82_CLIENT28_INVERSE',inverse)
  complete_functions=packed('COMPLETE_FUNCTION_INVERSE',{'schema':'r47.capacity.full-function-inverse.v1','functions':function_inverse})
  proof=put('COMPLETE_AST_ABI_PROOF.json',encode({'schema':'r47.capacity.complete-ast-abi-proof.v1',
      'functions':complete_ast,'totals':totals,'negative_controls':negative,'module_comparisons':module_comparisons,
      'before':old_summary,'after':new_summary,'function_ownership_unchanged':True,
      'all_import_export_ABIs_unchanged':True,'all_call_targets_and_ordered_effects_preserved':True,
      'branch_conditions_and_argument_values_preserved':True,'four_rules':proof_pins}))
  source_index={'schema':'r47.leaf.capacity.static-source-index.v1','status':'PASS_EXACT_FOUR_RULE_SOURCE_ONLY',
     'parent_index':actual_parent_index,'frozen_parent_index':frozen_parent_index,
     **mapping,'functions':parent_parsed['functions'],'blocks':parent_parsed['blocks'],
     'instructions':parent_parsed['instructions'],'external_calls':final_external,
     'unit_count':64,'limits':LIMITS,'actual_source':'ORIGINAL_BUILDER_COMPLETE_64_SOURCE_GATE_PASSED',
     'actual_cold':None,'actual_native':None}
  index_pin=put('STATIC_SOURCE_INDEX.json',encode(source_index))
  for path,raw in seen.items():need(read(path)==raw,'input changed during apply')
  report={'schema':'r47.leaf.capacity.source-only-report.v1','status':'PASS_EXACT_FOUR_RULE_SOURCE_ONLY',
     'source_index':index_pin,'parent_index':source_index['parent_index'],'frozen_parent_index':frozen_parent_index,
     'changed_functions':len(changes),'changed_owners':changed_owners,'totals':totals,
     'counts':{k:source_index[k] for k in ('functions','blocks','instructions','external_calls','unit_count')},
     'limits':LIMITS,'original_builder':dict(path=str(root/'source82'/BUILDER),bytes=BUILDER_BYTES,sha256=BUILDER_SHA),
     'full_source_inverse':whole_inverse,'complete_functions':complete_functions,'four_rule_proofs':proof_pins,
     'complete_ast_abi_proof':proof,'negative_controls':negative,'input_relocations':relocations,
     'all_inputs_unchanged':True,'portable_index_projection':'exact original index except member paths and explicit parent locator',
     'total_aggregate_call_instructions':len(M.CALL.findall(modified[RUNTIME])),
     'original_external_call_instructions':parent_external,'final_external_call_instructions':final_external,
     'compiler_executed':False,'linker_executed':False,'native_executed':False,
     'runtime_qualified':False,'actual_native_image_bytes':None,'image_limit_bytes':16777216,
     'control':dict(path=str(Path(__file__).resolve()),**raw_pin(control)),
     'control_dependencies':INPUTS}
  report_pin=put('REPORT.json',encode(report))
  handoff={'schema':'r47.leaf.capacity.source-handoff.v1','status':report['status'],
    'source_index':index_pin,'report':report_pin,'assembly':str(out/'candidate'),
    'full_source_inverse':whole_inverse,'complete_functions':complete_functions,
    'complete_ast_abi_proof':proof,'four_rule_proofs':proof_pins,'parent_index':source_index['parent_index'],'frozen_parent_index':frozen_parent_index,
    'counts':report['counts'],'limits':LIMITS,'actual_cold':None,'actual_native':None}
  h=put('HANDOFF.json',encode(handoff))
  print(json.dumps({'status':report['status'],'handoff':h,'source_index':index_pin,'counts':report['counts'],'totals':totals},sort_keys=True))
 except Exception as error:
  failure={'status':'FAIL_SOURCE_ONLY','error_type':type(error).__name__,'error':str(error),
      'compiler_executed':False,'linker_executed':False,'native_executed':False,
      'inputs_read':{p:raw_pin(b) for p,b in seen.items()}}
  p=out/'FAILURE.json'
  if not p.exists():p.write_bytes(encode(failure))
  raise
if __name__=='__main__':main()
