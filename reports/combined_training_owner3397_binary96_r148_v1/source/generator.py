#!/usr/bin/env python3
"""Generate one complete binary96 consumer; no native/reference execution."""
import ast,copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
RAW=(HERE/'input.json').read_bytes()
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(pin(RAW)==dict(bytes=1303506,sha256='166279ea6d45885abeb1fbd36ac03ce98d267a47d97b984269480252047ba1cd'),'complete frozen generation input')
C=json.loads(RAW);OLD={n:r['text'] for n,r in C['old_files'].items()}
for n,r in C['old_files'].items():need(pin(r['text'].encode())==r['pin'],'whole original consumer '+n)
OUT=HERE/'consumer';OUT.mkdir(exist_ok=False);FILES={}
def add(name,text):
 need(name not in FILES,'one output '+name)
 raw=text.encode();p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 FILES[name]=dict(text=text,pin=pin(raw));return pin(raw)
def j(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def apply(raw,edits,label):
 text=raw
 for a,b,n in edits:
  need(text.count(a)==n and b not in text,label+' forward cardinality '+a[:80]);text=text.replace(a,b)
 inverse=text
 for a,b,n in reversed(edits):
  need(inverse.count(b)==n,label+' reverse cardinality');inverse=inverse.replace(b,a)
 need(inverse==raw,label+' entire source inverse')
 return text,dict(original=pin(raw.encode()),effective=pin(text.encode()),whole_original_source_inverse=True,label=label,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def fn(text,name):
 tree=ast.parse(text);found=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(found)==1,'one whole function '+name);return ast.get_source_segment(text,found[0])+'\n'
spec0=json.loads(C['original_spec']);oldlock=json.loads(OLD['source-lock.json']);oldproto=json.loads(OLD['protocol-bridge.json'])
need(oldlock['frozen_sources']==spec0['gate_inputs'] and len(spec0['gate_inputs'])==277 and len(spec0['binding_inputs'])==39,'complete original physical gate and binding inventories')
frozen=dict(spec0['gate_inputs'])
for n,w in spec0['binding_inputs'].items():need(n not in frozen,'disjoint previous binding inventory');frozen[n]=w
for n,w in C['shared_files'].items():
 relative=C['shared_namespace']+'/'+n;need(relative not in frozen,'one complete shared file');frozen[relative]=w
need(len(frozen)==388 and len(C['shared_files'])==72,'entire388 previous plus shared consumer sources')
inverse_helper='''def _complete_consumer_inverses():
 records={}
 for name in ("binding.py","adapter.py","protocol_bridge.py","check.py","run.py","gate_stage.py"):
  proof=json.loads(read(_CONSUMER_HERE/"consumer-inverses.json"))[name]
  before=read(ROOT/proof["basis_path"]);after=read(_CONSUMER_HERE/name)
  need(derive.pin(before)==proof["original"] and derive.pin(after)==proof["effective"],"whole original and current consumer identities "+name)
  effective,inverse=derive.apply(before,[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"entire original3368 consumer "+name)
  need(effective.encode()==after,"whole original3368 consumer inverse "+name);records[name]=inverse
 return records
'''
binding_edits=[
 ('Delegate the whole actual3368 dense admission','Delegate the whole actual3397 dense admission',1),
 ('ROOT/"tests/training_joint3368_shared_v1"','ROOT/"'+C['shared_namespace']+'"',1),
 ('"binary96_unchanged_complete3368_binding"','"binary96_unchanged_complete3397_binding"',1),
 ('heptatorch.training-joint3368.binary96.consumer-source-lock.v1','heptatorch.combined3397.binary96.consumer-source-lock.r148.v1',1),
 ('dict(bytes=11037028,sha256=SOURCE)','dict(bytes=11126583,sha256=SOURCE)',1),
 ('same exact3368 complete combined source','same exact3397 complete combined source',1),
 ('def _consumer_spec():\n',inverse_helper+'def _consumer_spec():\n',1),
 (' value=json.loads(read(_CONSUMER_HERE/"source-lock.json"))\n',' _complete_consumer_inverses()\n value=json.loads(read(_CONSUMER_HERE/"source-lock.json"))\n',1),
]
binding,binding_inverse=apply(OLD['binding.py'],binding_edits,'complete binary3368 to combined3397 binding')
adapter,adapter_inverse=apply(OLD['adapter.py'],[('"binary96_complete_current3368_protocol_bridge"','"binary96_complete_current3397_protocol_bridge"',1)],'entire original96 consumer adapter')
add('binding.py',binding);add('adapter.py',adapter)
entry_inverses={}
for name in ('check.py','run.py','gate_stage.py'):
 text,proof=apply(OLD[name],[('explicit training/joint3368 dense admission','explicit combined3397 dense admission',1)],'entire original96 '+name)
 add(name,text);entry_inverses[name]=proof
new_source_spec='''def source_spec(old):
 raw=old.read(HERE/'protocol-bridge.json');spec=json.loads(raw)
 old.need(spec['schema']=='heptatorch.combined3397.binary-protocol-bridge.r148.v1','explicit whole current protocol scope')
 basis=old.read(ROOT/spec['previous_module']['path'])
 old.need(old.pin(basis)==spec['previous_module']['identity'],'entire previous protocol checker is retained')
 proof=json.loads(old.read(HERE/'consumer-inverses.json'))['protocol_bridge.py']
 current=old.read(Path(__file__).resolve());old.need(old.pin(basis)==proof['original'] and old.pin(current)==proof['effective'],'entire current protocol adapter and original basis')
 inverse=current.decode()
 for edit in reversed(proof['edits']):
  old.need(inverse.count(edit['after'])==edit['count'],'whole protocol adapter reverse cardinality');inverse=inverse.replace(edit['after'],edit['before'])
 old.need(inverse.encode()==basis,'whole original3368 protocol adapter restored without fragments')
 for name,want in spec['complete_evidence_files'].items():old.need(old.pin(old.read(HERE/name))==want,'entire new protocol evidence '+name)
 return spec
'''
new_tables='''def tables_check(old,tables,contract,rows,observed,spec):
 expected=json.loads(old.read(HERE/'complete-closure-pins.json'))
 before=tables['current3368'];current=tables['current3397']
 old.need(contract['complete_original_functions']==spec['original_four_contract'],'all original four protocol predicates retained')
 result={}
 for name in contract['complete_original_functions']:
  old.need(current[name]==before[name],'entire current public protocol equals the actually checked3368 body '+name)
  result[name]=dict(previous=old.pin(before[name]),current=old.pin(current[name]),whole_previous_public_body_unchanged=True)
 aliases={}
 for public,alias in spec['complete_training_aliases'].items():
  old.need(current[alias]==before[alias],'entire original training entry alias unchanged '+public)
  aliases[public]=dict(alias=alias,complete_alias=old.pin(current[alias]))
 closures={};external={};roots=set(contract['complete_original_functions'])|{'ranknmmad3128_previous_gradient_get_public'}
 labels=('current3368','current3397','qualified3353','training3395','training_fma3395')
 old.need(set(expected)==set(labels),'all five complete dependency populations')
 for label in labels:
  closures[label],external[label]=old.closure(tables[label],roots)
  old.need(closures[label]==expected[label] and len(closures[label])==spec['expected_closure_counts'][label],'every complete current protocol dependency '+label)
  old.need(external[label]==['rng_next64','rng_unit64'],'unchanged complete support import boundary '+label)
 oc,cc=closures['current3368'],closures['current3397'];old.need(set(oc)<=set(cc),'no previous dependency removed')
 changed=sorted(n for n in oc if oc[n]!=cc[n]);added=sorted(set(cc)-set(oc))
 old.need(changed==spec['changed_inherited_closure'] and added==spec['added_inherited_closure'],'complete exact current dependency change population')
 complete=json.loads(old.read(HERE/'complete-protocol-changes.json'))
 old.need(set(complete)==set(changed) and not added,'all and only full seven changed inherited dependency bodies')
 parent_matches={}
 for name in changed:
  entry=complete[name]
  old.need(current[name]==entry['current3397'].encode() and before[name]==entry['current3368'].encode(),'whole current and previous changed dependency retained '+name)
  old.need(set(entry['parents'])=={'qualified3353','training3395','training_fma3395'},'all complete parent alternatives '+name)
  for label in sorted(entry['parents']):old.need(tables[label][name]==entry['parents'][label].encode(),'whole actual parent dependency retained '+label+'/'+name)
  equal=sorted(label for label in entry['parents'] if current[name]==tables[label][name])
  old.need(equal and equal==entry['complete_equal_parents'],'exact complete parent-origin equality population '+name);parent_matches[name]=equal
 return dict(current_four_protocols=result,complete_training_entry_aliases=aliases,complete_protocol_closures=closures,exact_external_support_symbols=external,changed_inherited_closure=changed,added_inherited_closure=added,whole_changed_function_parent_matches=parent_matches,domain=old.population(rows,observed),new_dependency_semantics_declared_numerically_qualified=False)
'''
new_controls='''def controls(old,tables,contract,rows,observed,spec):
 rejected=[]
 def reject(name,change):
  table={k:dict(v) for k,v in tables.items()};change(table)
  try:tables_check(old,table,contract,rows,observed,spec)
  except (ValueError,KeyError,IndexError,TypeError):rejected.append(name)
  else:raise ValueError('accepted new protocol corruption '+name)
 reject('changed current public getter',lambda t:t['current3397'].update(gradient_get_public=t['current3397']['gradient_get_public']+b'\\n'))
 reject('missing whole old gradient alias',lambda t:t['current3397'].pop('ranknmmad3128_previous_gradient_get_public'))
 reject('lost admitted inherited dependency',lambda t:t['current3397'].pop('ranknf64double_inner'))
 reject('changed complete shared binding predicate',lambda t:t['current3397'].update(ranknmmad3128_binding=t['current3397']['ranknmmad3128_binding'].replace(b'compare.ge',b'compare.eq',1)))
 reject('changed complete current inherited node',lambda t:t['current3397'].update(ranknf64double_inner_node=t['current3397']['ranknf64double_inner_node']+b'\\n'))
 reject('changed one complete qualified parent dependency',lambda t:t['qualified3353'].update(ranknf64prefix_leaf=t['qualified3353']['ranknf64prefix_leaf']+b'\\n'))
 old.need(len(rejected)==6,'all new real whole-source corruptions rejected')
 return rejected
'''
new_verify='''def verify(raw,aggregate,contract,rows,observed):
 original=previous();old=original.previous();spec=source_spec(old);oldspec=original.source_spec(old)
 previous_sources=dict(oldspec['previous_sources']);previous_sources.update(oldspec['new_sources'])
 old.need(spec['previous_sources']==previous_sources,'all six original whole physical parent paths retained')
 sources=dict(previous_sources);sources.update(spec['new_sources']);before={};raws={}
 old.need(len(sources)==10,'all six original and four current full physical sources')
 for label,entry in sources.items():
  value=old.read(entry['path']);old.need(old.pin(value)==entry['identity'],'entire exact physical source '+label);raws[label]=value;before[entry['path']]=old.pin(value)
 old.need(str(Path(aggregate).resolve())==sources['current3397']['path'] and raw==raws['current3397'],'same actual current aggregate passed by original source checker')
 original_records,original_proof=original.verify(raws['current3368'],sources['current3368']['path'],contract,rows,observed)
 shared_path=ROOT/spec['shared_namespace']/'admission.py';module_spec=importlib.util.spec_from_file_location('binary3397_complete_current_cold_source_admission',shared_path)
 admission=importlib.util.module_from_spec(module_spec);sys.modules[module_spec.name]=admission;module_spec.loader.exec_module(admission)
 inverse=admission.validate_inverse()
 admitted=admission.admit(Path(spec['paired_root']),Path(spec['execution_profile']['path']),spec['execution_profile']['identity']['sha256'])
 old.need(admitted['source']==sources['current3397']['identity'] and admitted['native']==spec['native'] and admitted['report']==spec['paired_report'] and admitted['units_per_build']==29 and admitted['products_per_build']==94,'fresh full actual3397 source and both cold trees are prerequisites')
 labels=('current3368','current3397','qualified3353','training3395','training_fma3395')
 tables={label:old.parsed(raws[label],sources[label]['functions']) for label in labels}
 proof=tables_check(old,tables,contract,rows,observed,spec);proof['new_corruption_controls']=controls(old,tables,contract,rows,observed,spec)
 after={entry['path']:old.pin(old.read(entry['path'])) for entry in sources.values()};old.need(before==after,'all ten actual whole source inputs unchanged')
 old.need(old.pin(old.read(shared_path))==spec['shared_admission'],'complete selected actual shared reader unchanged')
 proof.update(schema='heptatorch.combined3397.binary-protocol-bridge-proof.r148.v1',status='PASS_COMPLETE_CURRENT_PROTOCOL_SOURCE_BRIDGE',complete_original3368_protocol_proof=original_proof,complete_original3368_records=original_records,complete_current_cold_source_admission=admitted,whole_current_reader_inverses=inverse,source_inputs=before,all_inputs_unchanged=True,old_public_identity_failure_relabelled_as_pass=False,original_numeric_Owner_reference_and_resource_predicates_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
 return {name:old.pin(tables['current3397'][name]) for name in contract['complete_original_functions']},proof
'''
protocol_edits=[
 ('Extend the entire3271 protocol proof to the actual complete3368 source.','Execute the entire3368 protocol chain and prove the complete actual3397 source.',1),
 ("ROOT/'tests/training_rankn3271_binary96_v2/protocol_bridge.py'","ROOT/'tests/training_joint3368_binary96_v1/protocol_bridge.py'",1),
 ("'binary3368_whole_original3271_protocol_bridge'","'binary3397_whole_original3368_protocol_bridge'",1),
]
for name,text in [('source_spec',new_source_spec),('tables_check',new_tables),('controls',new_controls),('verify',new_verify)]:protocol_edits.append((fn(OLD['protocol_bridge.py'],name),text,1))
protocol,protocol_inverse=apply(OLD['protocol_bridge.py'],protocol_edits,'whole original3368 protocol bridge retained and invoked')
add('protocol_bridge.py',protocol)
inverses={'binding.py':binding_inverse,'adapter.py':adapter_inverse,'protocol_bridge.py':protocol_inverse,**entry_inverses}
for name,p in inverses.items():p['basis_path']=C['old_namespace']+'/'+name
add('consumer-inverses.json',j(inverses))
derivations=json.loads(OLD['derivations.json']);derivations['complete_original3368_derivations']=pin(OLD['derivations.json'].encode())
derivations['combined3397_consumer_inverses']=inverses
source_check=copy.deepcopy(derivations['source_check'])
need(source_check['edits'][0]['after']=='heptatorch.training-joint3368.binary96.complete-source-check.v1','one original complete source-check schema edit')
source_check['edits'][0]['after']='heptatorch.combined3397.binary96.complete-source-check.r148.v1'
effective,proof=apply(C['original_checker'],[(e['before'],e['after'],e['count']) for e in source_check['edits']],'whole original96 source/reference checker with explicit3397 protocol admission')
need(pin(C['original_checker'].encode())==source_check['original'],'unchanged whole original source/reference checker')
source_check['effective']=pin(effective.encode());derivations['source_check']=source_check
derivations['current_shared_admission_scope']='Full actual3397 dense pair; original3368 and3271 protocol chains actually invoked; no numerical qualification transferred; original parent producers not rerun.'
derivations['all_original_numeric_Owner_lifetime_resource_and_reference_predicates_unchanged']=True
add('derivations.json',j(derivations))
add('complete-closure-pins.json',C['inspection']['closure']);add('complete-protocol-changes.json',C['inspection']['changes']);add('source-inspection.json',C['inspection']['report'])
inspection=json.loads(C['inspection']['report'])
previous_sources=dict(oldproto['previous_sources']);previous_sources.update(oldproto['new_sources'])
new_sources={}
for label,entry in inspection['physical_sources_for_future_gate'].items():
 if label=='current3368':need(entry==previous_sources[label],'whole actual3368 physical source retained');continue
 new_sources[label]=dict(path=entry['path'],identity=entry['pin'],functions=entry['functions'])
newproto=dict(schema='heptatorch.combined3397.binary-protocol-bridge.r148.v1',previous_module=dict(path=C['old_namespace']+'/protocol_bridge.py',identity=pin(OLD['protocol_bridge.py'].encode())),
 previous_sources=previous_sources,new_sources=new_sources,original_four_contract=oldproto['original_four_contract'],complete_training_aliases=oldproto['complete_training_aliases'],
 complete_evidence_files={n:FILES[n]['pin'] for n in ('complete-closure-pins.json','complete-protocol-changes.json','source-inspection.json','consumer-inverses.json')},
 changed_inherited_closure=inspection['changed_inherited_closure'],added_inherited_closure=inspection['added_inherited_closure'],expected_closure_counts=inspection['closure_counts'],
 shared_namespace=C['shared_namespace'],shared_admission=C['shared_files']['admission.py'],paired_root=C['paired_root'],native=C['profile']['native'],paired_report=C['profile']['paired_report'],execution_profile=dict(path=C['profile_path'],identity=C['profile_pin']),
 complete_old_protocol_checks_and_corruptions_retained=True,original_physical_reference_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
add('protocol-bridge.json',j(newproto))
readme='''# Original binary96 on combined3397

This independent consumer binds the exact completed3397 source dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a and actual12533760-byte native e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98. It does not transfer numerical qualification from any parent.

The original96 population remains84 same-shape both-gradient cases, eight legacy single-gradient route controls, and four deferred broadcast observations:85 numerical cases and11 refusal controls. The original physical reference repository and reference output directory remain required. All original engine, literal model, source/reference custody,84-word descriptor, eight-table Owner, lifetime, Saved-version, pressure, resource and process/replay predicates remain unchanged.

Every bind uses the complete72-file shared3397 admission. All277 original sources and39 prior binding sources are retained in full. The current four public protocol bodies and three training aliases equal the complete previously checked3368 bodies. The complete472-function dependency set changes exactly seven inherited bodies, introduces no new dependency, and proves each entire changed body against every complete declared parent. The whole original3368 protocol checker is actually invoked, including its entire3271 predecessor, original root grafts, previous source corruptions and literal population checks. Six additional real whole-source corruptions must be rejected. The source checker also retains all12 actual-reference corruption controls.

Complete-source inverses reconstruct each original3368 consumer file and the complete original96 source checker. Every original source and both completed29-unit94-product cold trees are reread through the actual shared reader. No native execution or numerical result is claimed by these source artifacts. Actual native96 plus complete raw replay, the original237 backwards and12 genuine Saved errors remain separate required gates. Global accepted counters, default runtime and full PyTorch-rewrite completion are unchanged.
'''
add('README.md',readme)
newlock=dict(schema='heptatorch.combined3397.binary96.consumer-source-lock.r148.v1',candidate=C['profile']['source'],frozen_sources=frozen,own_pins={n:v['pin'] for n,v in FILES.items()},
 actual_source_protocol_bridge_required=True,all_numeric_Owner_resource_and_replay_predicates_unchanged=True,complete_original_source_failure_retained=True,complete_reference_unchanged=True,
 previous_source_lock=dict(path=C['old_namespace']+'/source-lock.json',identity=pin(OLD['source-lock.json'].encode())),complete_original316_sources_retained=True,complete_shared72_sources_retained=True)
add('source-lock.json',j(newlock))
for name,row in FILES.items():
 need((OUT/name).read_bytes()==row['text'].encode(),'every entire materialized output')
 if name.endswith('.py'):compile(row['text'],str(OUT/name),'exec',dont_inherit=True,optimize=0)
for name,p in inverses.items():
 original=OLD[name];effective,proof=apply(original,[(e['before'],e['after'],e['count']) for e in p['edits']],'final whole inverse '+name)
 need(effective==FILES[name]['text'] and proof['original']==p['original'] and proof['effective']==p['effective'],'complete frozen final inverse '+name)
original_adapter=ast.parse(OLD['adapter.py']);current_adapter=ast.parse(adapter)
for name in ('load','install','original','resource_module','entry'):need(fn(adapter,name)==fn(OLD['adapter.py'],name),'whole unchanged numeric/resource consumer '+name)
need(source_check['edits'][1:]==json.loads(OLD['derivations.json'])['source_check']['edits'][1:],'all original non-schema source/check transformations retained exactly')
need(not inspection['added_inherited_closure'] and len(inspection['changed_inherited_closure'])==7,'actual complete dependency change scope')
package=dict(schema='heptatorch.combined3397.original-binary96-consumer-package.r148.v1',namespace=C['namespace'],shared_namespace=C['shared_namespace'],files=FILES,
 source=C['profile']['source'],native=C['profile']['native'],frozen_sources=len(frozen),consumer_files=len(FILES),shared_files=72,original_gate_files=277,original_binding_files=39,
 expected_population=dict(cases=96,numeric_cases=85,refusal_controls=11,backward_calls=237,genuine_Saved_errors=12),
 status='PASS_COMPLETE_CONSUMER_SOURCE_GENERATION_AND_WHOLE_INVERSES_ONLY',native_executed=False,Torch_executed=False,numerical_qualification=False)
(HERE/'consumer-package.json').write_text(j(package))
print(j({k:package[k] for k in ('status','consumer_files','frozen_sources','source','native','expected_population')}),end='')
