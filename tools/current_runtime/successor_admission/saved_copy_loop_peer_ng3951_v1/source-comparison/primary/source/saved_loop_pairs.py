"""Complete saved-result prefix/loop equations, with explicit post-record boundary."""
import descriptor_copy_ng as C
import history_effects_ng as H
import slot_birth as S
from ssa_paths import Trace,body_parse,expr,need,pin
W=('buffer',0);HI=('interval',5,(1<<64)-1)
READS={'dptr','getw','so_uget','so_slot_lookup','so_storage_live','so_saved_live'}
VALIDATORS={'graph_saved_check','private_hold','public_saved','public_f32'}
WRITERS={'putw','so_uput','terror'}
IMPORTED={
 'typed_descriptor':'Normal nonzero result supplies a valid descriptor and family1 row, preserves saved metadata, and satisfies the separately checked rank bound. All allocation/separation frames remain required.',
 'descriptor':'Normal nonzero result supplies a valid descriptor and family1 row, preserves saved metadata, and satisfies the checked rank bound. All allocation/separation frames remain required.',
 'so_storage_retain':'Actual reference update preserves the result descriptor, its tensor pairing fields, and the saved rank/stride metadata.',
 'so_version_retain':'Actual reference update preserves the result descriptor, its tensor pairing fields, and the saved rank/stride metadata.',
}
SPECS=(('unpack_saved','b11','b13',64,'typed_descriptor'),('native_softmin_saved_result_unpack','b11','b13',128,'typed_descriptor'),('dist_saved_mask','b19','b21',128,'descriptor'))
def events(t,p):return[t['events'][i]for i in p['events']]
def selected(vm,key,overrides=None,**kw):
 t=vm.run(key,overrides,**kw);pp=body_parse(vm.definitions[key])[2]
 need(pp[0][1]=='mutbuf'and sum(typ=='mutbuf'for n,typ in pp)==1,'one actual first writable owner')
 return t
def rank_bounds(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions);seeds=[(exports[n],1)for n in('typed_descriptor','descriptor','mse3608_capacity_descriptor')]
 todo=list(seeds);nodes={}
 while todo:
  identity=todo.pop(0)
  if identity in nodes:continue
  key,rank_index=identity;t=vm.run(key,{rank_index:HI});signature=body_parse(definitions[key])[2]
  need(signature[rank_index][1]=='u64','actual unsigned full-width rank')
  dependencies=set();paths=[]
  for p in t['returns']:
   need(len(p['values'])==1 and not p.get('target'),'complete one-value normal return');value=p['values'][0]
   if type(value)is int and value==0:paths.append(dict(classification='zero',complete_path=p));continue
   need(isinstance(value,tuple)and len(value)>=6 and value[0]=='call_result','every other return is actual delegated result')
   target=value[5];args=value[6:];indices=[i for i,arg in enumerate(args)if arg==HI];need(len(indices)==1,'exact same high-rank value forwarded')
   matches=[e for e in events(t,p)if tuple(e['target'])==target and(e['block'],e['position'])==value[2:4]and e['arguments']==args]
   need(len(matches)==1,'complete actual returned call on its source path');S.call_value(value,t,matches[0]);dependency=(target,indices[0]);dependencies.add(dependency);todo.append(dependency)
   paths.append(dict(classification='rank-preserving delegated result',target=target,rank_index=indices[0],actual_call=matches[0],complete_path=p))
  nodes[identity]=dict(unit=key[0],function=key[1],rank_index=rank_index,body=pin(definitions[key]),complete_trace=t,complete_return_classes=paths,dependencies=sorted(dependencies),whole_type_map=vm.type_proofs[key])
 good=set();layers=[]
 while True:
  layer=[key for key,row in nodes.items()if key not in good and set(row['dependencies'])<=good]
  if not layer:break
  good.update(layer);layers.append(sorted(layer))
 need(set(seeds)<=good and len(good)==len(nodes),'all high-rank return dependencies close without a cycle or unknown return')
 return dict(status='PASS_ALL_NORMAL_HIGH_RANK_RETURNS_ZERO',rank_domain=[5,(1<<64)-1],roots=[dict(key=list(k),rank_index=i)for k,i in seeds],complete_functions=list(nodes.values()),induction_layers=layers,
  contrapositive='A normal nonzero typed_descriptor or descriptor result implies its actual unsigned rank argument is in0..4.',
  trapping_prefixes_not_claimed_to_return=True,public_f64_empty_descriptor_upper_bound_not_claimed=True)
def direct_word(e):
 need(e['target'][1]in('putw','so_uput')and e['arguments'][0]==W,'actual direct owner word')
 kind,base,offset=C.address(e['arguments'][1])
 if e['target'][1]=='putw':need(kind=='descriptor'and base[1]==W and offset in(16,216,224,232),'exact descriptor-prefix fields only')
 else:need(kind=='slot'and base[:3]==('slot',W,1)and offset in(16,24,32,40),'exact selected tensor-row prefix fields only')
 return kind,base,offset
def handle_from_descriptor(h,d):
 need(isinstance(h,tuple)and len(h)==5 and h[:3]==('read','getw',W)and h[3]==S.add(d,192),'exact descriptor192 selects tensor row')
def prefix(t,loop,ctor):
 imports=[];inventory=[]
 for i,e in enumerate(t['events']):
  need(e['operation']=='call','all prefix memory effects are explicit calls')
  name=e['target'][1];need(name in READS|VALIDATORS|WRITERS|set(IMPORTED),'no unregistered prefix effect '+name)
  if name in('putw','so_uput'):
   kind,base,offset=direct_word(e);inventory.append(dict(event=i,kind=kind,base=base,offset=offset,bytes=8,value=e['arguments'][2]))
  if name in IMPORTED:imports.append(dict(event=i,complete_call=e,required_frame=IMPORTED[name]))
 rows=[]
 for index,p in enumerate(t['returns']):
  es=events(t,p);writes=[e for e in es if e['target'][1]in('putw','so_uput')]
  if not p.get('target'):
   need(p['values']==(0,)and not writes,'all actual terminal prefix failures precede every direct pair write')
   rows.append(dict(path=index,classification='normal zero return before direct pair stores; imported failure effects retained',complete_path=p));continue
  need(p['target']==loop and len(p['values'])in(5,6),'only actual loop cut')
  owner,metadata,node,descriptor,counter=p['values'][:5];need(owner==W and descriptor==('descriptor',W,node)and counter==0,'exact new descriptor and zero loop index')
  calls=[e for e in es if e['target'][1]==ctor];need(len(calls)==1 and calls[0]['arguments'][0]==W,'one actual constructor on continuing path')
  call=calls[0];S.call_value(node,t,call);conditions=dict(p['conditions'])
  need(conditions.get(S.cmp('eq',node,0))is False or conditions.get(S.cmp('ne',node,0))is True,'actual nonzero constructor edge dominates loop')
  rank=call['arguments'][1];need(isinstance(rank,tuple)and len(rank)==5 and rank[:4]==('read','getw',W,metadata),'constructor rank is exact saved metadata first word')
  need(len(writes)==8,'complete eight direct prefix word stores');dwords={};swords={};tensor=None
  for e in writes:
   kind,base,offset=direct_word(e)
   if kind=='descriptor':
    need(base==descriptor and offset not in dwords,'each exact descriptor-prefix word written once');dwords[offset]=e
   else:
    need(tensor is None or tensor==base,'one tensor-row identity on path');tensor=base
    need(offset not in swords,'each exact tensor-prefix word once');swords[offset]=e
  need(set(dwords)=={16,216,224,232}and set(swords)=={16,24,32,40},'whole prefix direct write sets')
  handle_from_descriptor(tensor[3],descriptor)
  pairs=[]
  for df,sf in((216,16),(224,24)):
   need(dwords[df]['arguments'][2]==swords[sf]['arguments'][2],'same captured storage/version word on both sides')
   pairs.append(dict(descriptor_field=df,tensor_field=sf,value=dwords[df]['arguments'][2],descriptor_store=dwords[df],tensor_store=swords[sf]))
  rows.append(dict(path=index,classification='pair equations and rank bound at loop entry',complete_path=p,metadata=metadata,node=node,descriptor=descriptor,tensor=tensor,rank_read=rank,constructor=call,rank_domain_from_nonzero_constructor=[0,4],pairs=pairs,
   required_metadata_stability='All listed calls and direct writes between the captured rank read and loop execution preserve that exact saved metadata first word. Full saved metadata/descriptor separation and normal reached bounds are required.'))
 need(any(r['classification']=='pair equations and rank bound at loop entry'for r in rows),'actual continuing prefix exists')
 return dict(status='PASS_CONDITIONAL_COMPLETE_PREFIX_PAIR_EQUATIONS',complete_trace=t,complete_direct_write_inventory=inventory,complete_paths=rows,complete_imported_frames=imports,all_failure_paths_retained=True)
def loop_equations(vm,key,loop,tail,source_offset):
 name=key[1];node=('result_node',name);metadata=('saved_metadata',name);descriptor=('descriptor',W,node);index=('loop_index',name);origin=('source_origin',name)
 extra=(origin,)if name=='native_softmin_saved_result_unpack'else()
 initial=(W,metadata,node,descriptor,index)+extra
 t=selected(vm,key,start=loop,initial_values=initial,cuts=(loop,tail));condition=S.cmp('lt',index,('read','getw',W,metadata,0))
 need(len(t['returns'])==2,'complete two-way copy loop')
 classifications=[]
 for p in t['returns']:
  truth=p.get('target')==loop;need(p.get('target')in(loop,tail)and dict(p['conditions'])=={condition:truth},'exact unchanged rank comparison on both edges')
  es=events(t,p);need(all(e['operation']=='call'for e in es),'no hidden direct memory effects')
  names=[e['target'][1]for e in es]
  if truth:
   need(names==['getw','getw','putw'],'one rank read, one complete stride read, one complete stride store')
   target=S.add(S.add(descriptor,128),S.mul(index,8));source=S.add(S.add(metadata,source_offset),S.mul(index,8))
   need(es[0]['arguments']==(W,metadata)and es[1]['arguments']==(W,source),'actual rank and stride inputs')
   value=('read','getw',W,source,0);need(es[2]['arguments']==(W,target,value),'complete same captured stride copied')
   need(p['values']==(W,metadata,node,descriptor,S.add(index,1))+extra,'backedge preserves all identities and increments exactly one')
  else:
   need(names==['getw']and es[0]['arguments']==(W,metadata),'exit performs no write')
   need(p['values']==(W,node)+extra,'exit forwards exact result identity and optional origin')
  classifications.append(dict(backedge=truth,complete_path=p,complete_events=es))
 cases=[]
 for rank in range(5):
  writes=[]
  for i in range(rank):
   begin=128+8*i;end=begin+8
   need(0<=i<rank<=4 and i+1<=rank and 128<=begin<end<=160 and i+1<1<<64,'complete bounded counter/address arithmetic')
   for field in(40,192,216,224,240):need(end<=field or field+8<=begin,'entire loop store disjoint from every protected descriptor word')
   writes.append(dict(index=i,start=begin,end=end))
  cases.append(dict(rank=rank,all_write_intervals=writes,iterations=rank))
 tail_trace=selected(vm,key,start=tail,initial_values=(W,node)+extra)
 if extra:
  need(len(tail_trace['events'])==1 and len(tail_trace['returns'])==1,'exact one post-loop record call')
  call=tail_trace['events'][0];need(call['operation']=='call'and call['target'][1]=='record'and call['arguments']==(W,node,84,origin,0),'exact softmin record binding')
  S.call_value(tail_trace['returns'][0]['values'][0],tail_trace,call)
  boundary=dict(kind='immediately before record',record_frame_proved=False,complete_post_loop_call=call,required_after_loop_contract='Full record(state,node,84,origin,0) descriptor/slot frame and its failure/trapping behavior remain separate.')
 else:
  need(not tail_trace['events']and len(tail_trace['returns'])==1 and tail_trace['returns'][0]['values']==(node,),'ordinary exit directly returns the same node')
  boundary=dict(kind='normal function return',post_loop_calls=0)
 return dict(status='PASS_CONDITIONAL_COMPLETE_COPY_LOOP_PAIR_PRESERVATION',complete_loop=t,complete_partition=classifications,complete_tail=tail_trace,all_five_rank_cases=cases,
  induction=['Entry index is exactly0.','Assume0<=index<=rank<=4 and the saved rank word is unchanged.','The true edge copies exactly8 bytes and increments index by1<=rank.','Every written byte lies in descriptor[128,160), disjoint from fields40,192,216,224,240.','Valid owner geometry separates the complete descriptor from all tensor rows and other live objects.','Rank-index decreases on every backedge, so at most4 writes occur.','The false edge and the ordinary terminal return have no direct store.'],
  mandatory_premises=['saved rank word stable during the loop','valid normal reached bounds and nonwrapping physical translation','result descriptor separated from all slot metadata and other live objects','loop stores do not overlap the saved rank first word'],result_boundary=boundary)
def prove(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions);rank=rank_bounds(definitions,resolutions,exports)
 primitive_traces={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
 primitives=C.check_primitives(primitive_traces);functions=[]
 for name,loop,tail,source_offset,ctor in SPECS:
  key=exports[name];entry=selected(vm,key,cuts=(loop,));pre=prefix(entry,loop,ctor);copy=loop_equations(vm,key,loop,tail,source_offset)
  S.complete([entry,copy['complete_loop'],copy['complete_tail']],definitions[key])
  functions.append(dict(function=name,body=pin(definitions[key]),all_whole_source_blocks_covered=True,prefix=pre,loop=copy,constructor_rank_theorem='complete high-rank return closure for actual constructor rank argument'))
 readers=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(READS)]
 need(all(not row['terror_boundary_present']for row in readers),'whole actual readers have no mutable effect')
 validations=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(VALIDATORS)]
 return dict(schema='heptatorch.saved-copy-pair-boundaries.v1',status='PASS_CONDITIONAL_COMPLETE_SAVED_COPY_PAIR_BOUNDARIES',
  complete_constructor_rank_bound=rank,functions=functions,exact_primitives=dict(proof=primitives,complete_traces=primitive_traces),
  complete_readonly_closures=readers,complete_validator_error_header_closures=validations,
  whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  theorem='Under the explicit constructor, retain, bounds and separation frames, unpack_saved and dist_saved_mask preserve the matching descriptor/tensor-row pair through normal return; softmin saved-result unpack has the matching pair immediately before its exact record(state,node,84,origin,0) call.',
  whole_softmin_record_return_frame_proved=False,global_owner_induction_proved=False,source33_admitted=False,native_executed=False,
  original_projection_and_guard_budgets_unchanged=True,
  remaining=['all imported constructor and retain frames','all actual saved metadata lifetimes and stable rank words','valid owner/descriptor/slot geometry and physical translations','post-loop softmin record success/failure frame','rankn_make_descriptor and incoming_adopt_gradient loops','error-transaction and trapping-prefix behavior'])

