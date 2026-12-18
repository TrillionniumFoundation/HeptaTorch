"""Extend the entire3271 protocol proof to the actual complete3368 source."""
import copy,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def previous():
 path=ROOT/'tests/training_rankn3271_binary96_v2/protocol_bridge.py'
 spec=importlib.util.spec_from_file_location('binary3368_whole_original3271_protocol_bridge',path)
 module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
 return module
def source_spec(old):
 raw=old.read(HERE/'protocol-bridge.json');spec=json.loads(raw)
 old.need(spec['schema']=='heptatorch.training-joint3368.binary-protocol-bridge.v1','explicit whole current protocol scope')
 old.need(old.pin(old.read(ROOT/spec['previous_module']['path']))==spec['previous_module']['identity'],'entire previous protocol checker is retained')
 for name,want in spec['complete_evidence_files'].items():old.need(old.pin(old.read(HERE/name))==want,'entire new protocol evidence '+name)
 return spec
def tables_check(old,tables,contract,rows,observed,spec):
 expected=json.loads(old.read(HERE/'complete-closure-pins.json'))
 before=tables['current3271'];high=tables['joint3324'];current=tables['current3368']
 old.need(contract['complete_original_functions']==spec['original_four_contract'],'all original four protocol predicates retained')
 result={}
 for name in contract['complete_original_functions']:
  old.need(current[name]==before[name],'entire current public protocol equals the actually checked3271 body '+name)
  result[name]=dict(previous=old.pin(before[name]),current=old.pin(current[name]),whole_previous_public_body_unchanged=True)
 aliases={}
 for public,alias in spec['complete_training_aliases'].items():
  old.need(current[alias]==before[alias],'entire original training entry alias unchanged '+public)
  aliases[public]=dict(alias=alias,complete_alias=old.pin(current[alias]))
 closures={};external={};roots=set(contract['complete_original_functions'])|{'ranknmmad3128_previous_gradient_get_public'}
 for label in ('current3271','joint3324','current3368'):
  closures[label],external[label]=old.closure(tables[label],roots)
  old.need(closures[label]==expected[label],'every complete current protocol dependency '+label)
  old.need(external[label]==['rng_next64','rng_unit64'],'unchanged complete support import boundary '+label)
 oc,cc=closures['current3271'],closures['current3368'];old.need(set(oc)<=set(cc),'no previous dependency removed')
 changed=sorted(n for n in oc if oc[n]!=cc[n]);added=sorted(set(cc)-set(oc))
 old.need(changed==spec['changed_inherited_closure'] and added==spec['added_inherited_closure'],'complete exact current dependency change population')
 complete=json.loads(old.read(HERE/'complete-protocol-changes.json'))
 old.need(set(complete)==set(changed+added),'all and only full changed and added dependency bodies')
 for name in changed+added:
  old.need(current[name]==high[name]==complete[name]['current3368'].encode()==complete[name]['joint3324'].encode(),'whole actual high-parent dependency retained '+name)
  if name in before:old.need(before[name]==complete[name]['current3271'].encode(),'whole previous changed dependency retained '+name)
 return dict(current_four_protocols=result,complete_training_entry_aliases=aliases,complete_protocol_closures=closures,exact_external_support_symbols=external,changed_inherited_closure=changed,added_inherited_closure=added,domain=old.population(rows,observed),new_dependency_semantics_declared_numerically_qualified=False)
def controls(old,tables,contract,rows,observed,spec):
 rejected=[]
 def reject(name,change):
  table={k:dict(v) for k,v in tables.items()};change(table)
  try:tables_check(old,table,contract,rows,observed,spec)
  except (ValueError,KeyError,IndexError,TypeError):rejected.append(name)
  else:raise ValueError('accepted new protocol corruption '+name)
 reject('changed current public getter',lambda t:t['current3368'].update(gradient_get_public=t['current3368']['gradient_get_public']+b'\n'))
 reject('missing whole old gradient alias',lambda t:t['current3368'].pop('ranknmmad3128_previous_gradient_get_public'))
 reject('lost newly inherited dependency',lambda t:t['current3368'].pop('ranknf64double_inner'))
 reject('changed complete shared binding predicate',lambda t:t['current3368'].update(ranknmmad3128_binding=t['current3368']['ranknmmad3128_binding'].replace(b'compare.ge',b'compare.eq',1)))
 reject('changed current full parent release',lambda t:t['current3368'].update(tensor_row_release=t['current3368']['tensor_row_release']+b'\n'))
 reject('changed complete high-parent dependency',lambda t:t['joint3324'].update(ranknf64suffix_geometry=t['joint3324']['ranknf64suffix_geometry']+b'\n'))
 old.need(len(rejected)==6,'all new real whole-source corruptions rejected')
 return rejected
def verify(raw,aggregate,contract,rows,observed):
 old=previous();spec=source_spec(old);oldspec=old.source_spec()
 old.need(spec['previous_sources']==oldspec['sources'],'all original whole physical parent paths retained')
 sources=dict(oldspec['sources']);sources.update(spec['new_sources']);before={};raws={}
 for label,entry in sources.items():
  value=old.read(entry['path']);old.need(old.pin(value)==entry['identity'],'entire exact physical source '+label);raws[label]=value;before[entry['path']]=old.pin(value)
 old.need(str(Path(aggregate).resolve())==sources['current3368']['path'] and raw==raws['current3368'],'same actual current aggregate passed by original source checker')
 original_records,original_proof=old.verify(raws['current3271'],sources['current3271']['path'],contract,rows,observed)
 tables={label:old.parsed(raws[label],sources[label]['functions']) for label in ('rankn3227','current3271','joint3324','current3368')}
 path=HERE/'current-graft/graft.py';module_spec=importlib.util.spec_from_file_location('binary3368_complete_current_root_graft',path)
 graft=importlib.util.module_from_spec(module_spec);sys.modules[module_spec.name]=graft;module_spec.loader.exec_module(graft)
 rebuilt,graft_proof=graft.generate(raws['rankn3227'],raws['current3271'],raws['joint3324'])
 old.need(rebuilt==raws['current3368'],'complete actual current source and both whole parent inverses')
 proof=tables_check(old,tables,contract,rows,observed,spec);proof['new_corruption_controls']=controls(old,tables,contract,rows,observed,spec)
 after={entry['path']:old.pin(old.read(entry['path'])) for entry in sources.values()};old.need(before==after,'all six actual whole source inputs unchanged')
 proof.update(schema='heptatorch.training-joint3368.binary-protocol-bridge-proof.v1',status='PASS_COMPLETE_CURRENT_PROTOCOL_SOURCE_BRIDGE',complete_original3271_protocol_proof=original_proof,complete_original3271_records=original_records,complete_current_root_graft=graft_proof,source_inputs=before,all_inputs_unchanged=True,old_public_identity_failure_relabelled_as_pass=False,original_numeric_Owner_reference_and_resource_predicates_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
 return {name:old.pin(tables['current3368'][name]) for name in contract['complete_original_functions']},proof
