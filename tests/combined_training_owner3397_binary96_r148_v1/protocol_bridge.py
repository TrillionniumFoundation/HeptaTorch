"""Execute the entire3368 protocol chain and prove the complete actual3397 source."""
import copy,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def previous():
 path=ROOT/'tests/training_joint3368_binary96_v1/protocol_bridge.py'
 spec=importlib.util.spec_from_file_location('binary3397_whole_original3368_protocol_bridge',path)
 module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
 return module
def source_spec(old):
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
def tables_check(old,tables,contract,rows,observed,spec):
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
def controls(old,tables,contract,rows,observed,spec):
 rejected=[]
 def reject(name,change):
  table={k:dict(v) for k,v in tables.items()};change(table)
  try:tables_check(old,table,contract,rows,observed,spec)
  except (ValueError,KeyError,IndexError,TypeError):rejected.append(name)
  else:raise ValueError('accepted new protocol corruption '+name)
 reject('changed current public getter',lambda t:t['current3397'].update(gradient_get_public=t['current3397']['gradient_get_public']+b'\n'))
 reject('missing whole old gradient alias',lambda t:t['current3397'].pop('ranknmmad3128_previous_gradient_get_public'))
 reject('lost admitted inherited dependency',lambda t:t['current3397'].pop('ranknf64double_inner'))
 reject('changed complete shared binding predicate',lambda t:t['current3397'].update(ranknmmad3128_binding=t['current3397']['ranknmmad3128_binding'].replace(b'compare.ge',b'compare.eq',1)))
 reject('changed complete current inherited node',lambda t:t['current3397'].update(ranknf64double_inner_node=t['current3397']['ranknf64double_inner_node']+b'\n'))
 reject('changed one complete qualified parent dependency',lambda t:t['qualified3353'].update(ranknf64prefix_leaf=t['qualified3353']['ranknf64prefix_leaf']+b'\n'))
 old.need(len(rejected)==6,'all new real whole-source corruptions rejected')
 return rejected
def verify(raw,aggregate,contract,rows,observed):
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
