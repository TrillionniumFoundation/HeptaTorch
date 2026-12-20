"""Whole-call-closure effect lemmas for three history modular contracts.

No command sampling or native execution is used. Memory validity, geometry and
address separation stay explicit global premises. The original GuardVM is not
changed or granted additional steps.
"""
import json
import descriptor_copy_ng as C
from ssa_paths import ASSIGN,Trace,body_parse,linked,need,pin,type_proof,unit_parse
ROOTS=('private_tensor','history_accumulator_target','history_retained_target','history_retained_enabled','retained_enabled')
PURE={'const','select','buffer.load','buffer.len','borrow.read','loan.end','int.cast','int.add.wrap','int.sub.wrap','int.mul.wrap','int.div.checked','int.rem.checked','int.shl.checked','int.shr.checked','bit.and','bit.or','bit.xor','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge','bool.and','bool.or','bool.not'}
DISCHARGED=('history_accumulator_retain','history_accumulator_target','history_retained_enabled')

def effect_closure(root,definitions,resolutions,exports):
 todo=[exports[root]];seen=set();rows=[];types=[];error=False
 while todo:
  key=todo.pop()
  if key in seen:continue
  seen.add(key)
  if key==exports['terror']:error=True;continue
  types.append(dict(key=list(key),proof=type_proof(key,definitions[key],definitions,resolutions)))
  _,_,_,blocks=body_parse(definitions[key]);callees=[];instructions=[]
  for label,(_,lines)in blocks.items():
   for position,line in enumerate(lines):
    m=ASSIGN.fullmatch(line)
    if not m:continue
    if m[2]=='call':
     target=resolutions[(key,json.loads(m[4])['function'])];todo.append(target);callees.append(dict(block=label,position=position,target=list(target)))
    else:need(m[2]in PURE,'history read closure contains effectful or unknown operation '+repr((key,label,position,m[2])))
    instructions.append(dict(block=label,position=position,instruction=line,operation=m[2]))
  rows.append(dict(key=list(key),body=pin(definitions[key]),callees=callees,instructions=instructions))
 if root=='private_tensor':need(not error,'private_tensor has an entirely read-only closure without an error writer')
 return dict(root=root,status='PASS_WHOLE_CALL_CLOSURE_READ_ONLY_EXCEPT_EXACT_ERROR_HEADER',all_blocks_including_unreachable_checked=True,functions=len(seen),terror_boundary_present=error,complete_members=sorted(rows,key=lambda r:r['key']),whole_ssa_type_maps=sorted(types,key=lambda r:r['key']),normal_and_trapping_prefixes_have_no_other_write_primitive=True)

def effect_trace(name,vm,exports):
 tr=vm.run(exports[name]);allowed={'dptr','getw','putw','terror'}|({'node_retain'}if name=='history_accumulator_retain'else set());fields=[]
 for e in tr['events']:
  need(e['operation']=='call'and e['target'][1]in allowed,'complete history metadata effect closure')
  need(e['arguments'][0]==('buffer',0),'all effects use the same complete owner buffer')
  if e['target'][1]=='putw':fields.append(C.check_field_write(e))
  if e['target'][1]=='node_retain':need(e['arguments']==(('buffer',0),('parameter',2)),'retain exact supplied leaf identity')
 expected={208}if name=='node_retain'else{600,608,624}
 need({f['offset']for f in fields}==expected and len(fields)==len(expected),'exact descriptor metadata write fields')
 need(all(f['classification']=='DESCRIPTOR_WORD_DISJOINT_FROM_KIND'for f in fields),'all direct words disjoint from [40,48)')
 return dict(function=name,status='PASS_CONDITIONAL_HISTORY_METADATA_KIND_PRESERVATION',complete_trace=tr,whole_ssa_type_map=vm.type_proofs[exports[name]],direct_fields=fields,word_bytes=8,remaining_premises='Supplied descriptor identities, nonwrapping addresses and disjoint error header follow the explicit global geometry contract.')

def effects(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions)
 primitives={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
 exact=C.check_primitives(primitives)
 readers=C.readonly_closure(definitions,resolutions,exports)
 reader_types=[dict(key=[r['unit'],r['function']],proof=type_proof((r['unit'],r['function']),definitions[(r['unit'],r['function'])],definitions,resolutions))for r in readers['members']]
 closures=[effect_closure(n,definitions,resolutions,exports)for n in ROOTS]
 traces=[effect_trace(n,vm,exports)for n in('node_retain','history_accumulator_retain')]
 return dict(status='PASS_CONDITIONAL_HISTORY_EFFECT_SUBLEMMAS',closures=closures,metadata_traces=traces,exact_memory_primitives=dict(results=exact,traces=primitives,types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())]),address_reader_closure=readers,address_reader_types=reader_types,discharged_effect_contracts=list(DISCHARGED),remaining_modular_contracts=[dict(function=n,contract=v)for n,v in sorted(C.CALLEE_CONTRACTS.items())if n not in DISCHARGED],global_premises=C.GLOBAL_PREMISES,global_kind_invariant_proved=False,general_address_isolation_proved=False,source33_admitted=False,whole_original35_qualified=False,native_executed=False,original_guard_modified=False,original_guard_4096_steps_and_128_depth_unchanged=True)

def prove(unit_raw,projected,aggregate,manifest):
 need(pin(projected)['sha256']==C.ACTUAL and pin(aggregate)['sha256']==C.FULL,'exact NG full source identities')
 defs,res,exports,units,calls=linked(unit_raw,manifest);a=unit_parse(projected)[0];need(len(a)==3747,'all projected definitions')
 for n,b in a.items():need(n in exports and defs[exports[n]]==b,'actual projected definition equals compiled unit')
 result=effects(defs,res,exports);result.update(schema='heptatorch.ng3951.history-effect-contracts.v1',projected=pin(projected),aggregate=pin(aggregate),manifest=pin(manifest),compiled_units=units,unit_local_definitions=len(defs),distinct_names=len({n for u,n in defs}),all_projected_bodies_match_compiled_units=True)
 return result
