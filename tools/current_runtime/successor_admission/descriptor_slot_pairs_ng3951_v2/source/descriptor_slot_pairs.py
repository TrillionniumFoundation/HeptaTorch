"""Whole-source pairing equations for selected completed descriptor paths."""
import descriptor_copy_ng as C
import history_effects_ng as H
import slot_birth as S
import capacity_slot_composition as CAP
from ssa_paths import Trace,expr,need,body_parse
W=('buffer',0);FIELDS=(192,216,224,240);PAIRS=((216,16),(224,24))
PURE={'dptr','getw','getr','so_uget','so_slot_lookup','dtype_width','object_address','native_softmin_protocol_public_count'}
PRIMITIVES={'putw','so_uput','memory_fill','terror'}
VALIDATORS={'valid','strided60015_public_valid','typed_autograd217_public_valid','ranknmmad3128_any','tb220_gradient_valid','scanad3845_input','tosgd_valid'}
CONTRACTS={
 'descriptor_page':'Admitted page allocation preserves existing descriptors and every slot row, and separates new descriptor storage from owner metadata.',
 'storage_capacity':'Complete capacity success is readonly. Stable admitted owner and capacity-to-availability premises remain required.',
 'alloc':'Success returns fresh separated allocation and preserves the target descriptor, family1/family3 rows and their availability. Full frame remains an obligation.',
 'so_slot_new':'Complete slot theorem applies to the actual family; new row zeroed, all other rows and descriptors preserved.',
 'so_slot_drop':'Only actual selected row may be retired. Descriptor payload and unrelated families preserved. Later failure may leave a stale descriptor handle.',
 'valid':'Normal successful validation preserves descriptor payload and slot fields; error header separated. Explicit imported frame.',
 'so_storage_live':'Readonly storage lookup under admitted owner geometry.',
 'so_storage_retain':'Reference updates preserve target descriptors, tensor pairing fields and captured handles. Retain failure is not success.',
 'so_version_retain':'Reference updates preserve descriptors and tensor pairing fields. Retain failure is not success.',
 'so_version_release':'Reference/release effects preserve descriptors and family1 pair fields. Lifetime after failure remains separate.',
 'detach':'Nonzero result has a valid existing storage pair and live tensor row; subsequent unrelated frames preserve it.',
}
RETAINED=('retained_publish_original','strided60015_retained_publish','typed_autograd217_retained_publish','ranknmmad3128_retained_publish','tb220_retained_publish','scanad3845_retained_publish','tosgd_retained_publish')
def walk(v):
 if isinstance(v,tuple):
  yield v
  for x in v:yield from walk(x)
def exact_result(t,p,e):
 candidates=set()
 for value in list(p['values'])+[v for j in p['events']for v in t['events'][j]['arguments']]:
  for v in walk(value):
   if len(v)>=6 and v[0]=='call_result'and v[1]==(t['unit'],t['function'])and v[2:4]==(e['block'],e['position'])and v[5]==tuple(e['target'])and v[6:]==e['arguments']:candidates.add(v)
 for value,truth in p['conditions']:
  for v in walk(value):
   if len(v)>=6 and v[0]=='call_result'and v[1]==(t['unit'],t['function'])and v[2:4]==(e['block'],e['position'])and v[5]==tuple(e['target'])and v[6:]==e['arguments']:candidates.add(v)
 need(len(candidates)==1,'one actual captured call result per source path')
 result=next(iter(candidates));S.call_value(result,t,e);return result
def path_events(t,p):return[t['events'][i]for i in p['events']]
def callee_contracts(t):
 rows=[]
 for i,e in enumerate(t['events']):
  need(e['operation']=='call','no unclassified direct memory primitive')
  n=e['target'][1];need(n in PURE|VALIDATORS|PRIMITIVES|set(CONTRACTS),'no unregistered callee '+n)
  if n in CONTRACTS:rows.append(dict(event=i,complete_event=e,required_contract=CONTRACTS[n]))
  elif n in VALIDATORS:rows.append(dict(event=i,complete_event=e,required_contract='Complete validator closure permits only the exact separated error-header writer.'))
 return rows
def owner(t):return t['actual_owner_argument']
def selected(vm,key,overrides=None):
 t=vm.run(key,overrides);pp=body_parse(vm.definitions[key])[2];indices=[i for i,(n,typ)in enumerate(pp)if typ=='mutbuf'];need(len(indices)==1,'one actual writable-buffer argument');t['actual_owner_argument']=('buffer',indices[0]);t['complete_signature']=pp;return t
def layout(e,actual_owner=W):
 need(e['target'][1]in('putw','so_uput'),'word write')
 kind,base,offset=C.address(e['arguments'][1]);need(e['arguments'][0]==actual_owner,'same actual owner')
 if e['target'][1]=='putw':
  need(kind=='descriptor'and base[1]==actual_owner and type(offset)is int and 0<=offset<=664 or kind=='fixed'and 0<=offset<=139256,'complete descriptor word or disjoint fixed header')
 else:need(kind=='slot'and base[1]==actual_owner and type(base[2])is int and 1<=base[2]<=8 and type(offset)is int and 0<=offset<=56,'complete actual slot-family word')
 for field in ((192,216,224,240)if kind=='descriptor'else(16,24,48)if kind=='slot'else()):
  need(not(offset<field+8 and field<offset+8)or offset==field,'no untracked partial-word overlap with protected fields')
 return kind,base,offset
def frame_inventory(t):
 rows=[]
 for i,e in enumerate(t['events']):
  n=e['target'][1]
  if n in('putw','so_uput'):
   kind,base,offset=layout(e,owner(t));rows.append(dict(event=i,kind=kind,base=base,offset=offset,bytes=8,value=e['arguments'][2]))
  elif n=='memory_fill':
   kind,base,offset=C.address(e['arguments'][1]);need(e['arguments']==(owner(t),base,672,0)and kind=='descriptor'and offset==0,'only exact whole descriptor initialization')
   rows.append(dict(event=i,kind='descriptor-zero',base=base,offset=0,bytes=672,value=0))
 return rows
def capacity_links(t,p):
 es=path_events(t,p);rows=[];conditions=dict(p['conditions']);actual_owner=owner(t)
 for i,e in enumerate(es):
  if e['target'][1]!='so_slot_new':continue
  family=e['arguments'][1];need(e['arguments']==(actual_owner,family)and type(family)is int and 1<=family<=8,'actual admitted family')
  candidates=[(j,c)for j,c in enumerate(es[:i])if c['target'][1]=='storage_capacity'and c['arguments']==(actual_owner,family,0)]
  need(candidates,'each successful birth has same-family capacity predecessor');j,c=candidates[-1];value=exact_result(t,p,c)
  need(conditions.get(S.cmp('eq',value,0))is False or conditions.get(S.cmp('ne',value,0))is True,'actual capacity success dominates birth')
  rows.append(dict(family=family,capacity=c,birth=e,complete_intervening_events=es[j+1:i],required_frame='All intervening events preserve geometry and eligibility bytes of this family; descriptor/payload/other-family separation is required.',normal_success_nonzero_is_conditional=True))
 return rows
def constructor(t):
 contracts=callee_contracts(t);inventory=frame_inventory(t);results=[]
 for number,p in enumerate(t['returns']):
  es=path_events(t,p)
  if p['values']==(0,):
   results.append(dict(path=number,classification='complete failure without live-pair postcondition',complete_path=p));continue
  need(all(e['arguments'][0]==owner(t)and e['arguments'][1]==6 for e in es if e['target'][1]=='so_slot_drop'),'constructor success only retires separated family6 hold rows')
  fills=[e for e in es if e['target'][1]=='memory_fill'];need(len(fills)==1,'one complete initialization on every potentially successful constructor path')
  d=fills[0]['arguments'][1];need(p['values']==(d[2],),'result is initialized descriptor');dwords={k:0 for k in FIELDS};rows={};births=[];cleared=False
  for e in es:
   n=e['target'][1]
   if n=='memory_fill':need(e['arguments']==(owner(t),d,672,0),'same descriptor fill');cleared=True;dwords={k:0 for k in FIELDS}
   elif n=='so_slot_new':
    h=exact_result(t,p,e);rows[(e['arguments'][1],h)]={16:0,24:0,48:0};births.append(dict(event=e,handle=h))
   elif n in('putw','so_uput'):
    kind,base,offset=layout(e,owner(t));value=e['arguments'][2]
    if kind=='descriptor':
     need(base==d and cleared,'only initialized descriptor written')
     if offset in dwords:dwords[offset]=value
    elif kind=='slot':
     key=(base[2],base[3]);need(key in rows,'constructor row is an actual fresh birth')
     if offset in rows[key]:rows[key][offset]=value
  need(dwords[240]==1,'completed descriptor active')
  handle=dwords[192];need((1,handle)in rows,'descriptor selects fresh family1 row');tensor=rows[(1,handle)]
  need(tensor[48]==d[2],'tensor row exact back-reference')
  for df,sf in PAIRS:need(dwords[df]==tensor[sf],'same captured pair value on both sides')
  results.append(dict(path=number,classification='completed constructor pair values match',descriptor=d,descriptor_fields=dwords,tensor_handle=handle,tensor_fields=tensor,complete_births=births,capacity_links=capacity_links(t,p),complete_path=p))
 return dict(function=t['function'],status='PASS_CONDITIONAL_CONSTRUCTOR_PAIR_EQUATIONS',complete_trace=t,complete_write_inventory=inventory,complete_paths=results,callee_frame_obligations=contracts)
def read_descriptor_handle(h,d):
 need(isinstance(h,tuple)and len(h)==5 and h[:3]==('read','getw',W)and h[3]==S.add(d,192),'row selected by exact descriptor handle read')
def update_write_domain(t,inventory,version_only=False,publication=False):
 """Enumerate every direct byte effect; no fill or unknown word is discarded."""
 need(owner(t)==W,'selected update owner is argument zero')
 need(not any(e['target'][1]=='memory_fill'for e in t['events']),'selected update/publication paths forbid unmodeled descriptor fill')
 if not publication:
  need(not any(e['target'][1]=='so_slot_drop'for e in t['events']),'alias update forbids unmodeled slot retirement')
 descriptor_fields={192,200}if publication else{224}if version_only else{216,224,232,576}
 slot_fields={1:{16,24,32,40,48}}if publication else{1:{24},3:{24}}if version_only else{1:{16,24,32,40}}
 for w in inventory:
  if w['kind']=='descriptor':need(w['offset']in descriptor_fields,'direct descriptor write is in the complete selected update field domain')
  elif w['kind']=='slot':need(w['base'][2]in slot_fields and w['offset']in slot_fields[w['base'][2]],'direct slot write is in the complete selected family/field domain')
  else:raise ValueError('selected update/publication has an unmodeled direct byte write')
 return dict(descriptor_fields=sorted(descriptor_fields),slot_fields=[dict(family=f,fields=sorted(v))for f,v in sorted(slot_fields.items())],all_direct_writes_enumerated=True,fill_forbidden=True,direct_slot_retirement_forbidden=not publication)
def alias_target(t,p):
 if t['function']in('bind_alias','shape_fresh_alias_version'):return('descriptor',W,('parameter',1))
 need(t['function']=='scalar_previous_data_alias','selected alias implementation')
 ds=[e for e in path_events(t,p)if e['target'][1]=='detach'];need(len(ds)==1 and ds[0]['arguments']==(W,('parameter',1)),'data alias uses its one actual detach result')
 return('descriptor',W,exact_result(t,p,ds[0]))
def alias_update(t,version_only):
 contracts=callee_contracts(t);inventory=frame_inventory(t);domain=update_write_domain(t,inventory,version_only);results=[]
 for number,p in enumerate(t['returns']):
  es=path_events(t,p);writes=[e for e in es if e['target'][1]in('putw','so_uput')]
  descriptor_writes=[e for e in writes if layout(e)[0]=='descriptor'];tensor_writes=[e for e in writes if layout(e)[0]=='slot'and layout(e)[1][2]==1]
  if descriptor_writes or tensor_writes:
   target=alias_target(t,p)
   need(all(layout(e)[1]==target for e in descriptor_writes),'all alias descriptor writes target the actual updated descriptor')
   for e in tensor_writes:read_descriptor_handle(layout(e)[1][3],target)
   need(len({layout(e)[1]for e in tensor_writes})<=1,'all alias tensor writes use the same captured row')
  births=[e for e in es if e['target'][1]=='so_slot_new']
  need(len(births)<=int(version_only)and all(e['arguments']==(W,3)for e in births),'alias has only its modeled version-family birth')
  version_writes=[e for e in writes if layout(e)[0]=='slot'and layout(e)[1][2]==3]
  if version_writes:
   need(len(births)==1,'version write follows an actual version birth');new_version=exact_result(t,p,births[0])
   need(len(version_writes)==1 and layout(version_writes[0])[1]==('slot',W,3,new_version)and version_writes[0]['arguments'][2]==1,'only the fresh version reference word is written')
  dp=[(e,layout(e))for e in writes if layout(e)[0]=='descriptor'and layout(e)[2]in(192,216,224)]
  tp=[(e,layout(e))for e in writes if layout(e)[0]=='slot'and layout(e)[1][2]==1 and layout(e)[2]in(16,24)]
  need(all(x[1][2]!=192 for x in dp),'alias preserves handle word')
  if p['values']==(0,):
   need(not dp and not tp,'all normal failures precede pair stores')
   results.append(dict(path=number,classification='failure before direct pair stores; callee and lifetime effects retained',complete_path=p));continue
  want=((224,24),)if version_only else PAIRS;need(len(dp)==len(tp)==len(want),'exact paired store count')
  pairs=[];descriptor=None
  for df,sf in want:
   ds=[x for x in dp if x[1][2]==df];ss=[x for x in tp if x[1][2]==sf];need(len(ds)==len(ss)==1,'one store per pair field')
   de,(_,d,_)=ds[0];se,(_,s,_)=ss[0];need(de['arguments'][2]==se['arguments'][2],'same captured word on both sides');read_descriptor_handle(s[3],d)
   need(descriptor is None or descriptor==d,'same descriptor across pairs');descriptor=d;pairs.append(dict(descriptor_field=df,slot_field=sf,descriptor_store=de,tensor_store=se,value=de['arguments'][2]))
  if version_only:
   v=pairs[0]['value'];birth=[e for e in es if e['target'][1]=='so_slot_new'];need(len(birth)==1 and birth[0]['arguments']==(W,3),'one new version birth');S.call_value(v,t,birth[0])
   refs=[e for e in writes if layout(e)[0]=='slot'and layout(e)[1]==('slot',W,3,v)and layout(e)[2]==24]
   need(len(refs)==1 and refs[0]['arguments'][2]==1,'version reference count initialized to one')
  results.append(dict(path=number,classification='completed paired writes',descriptor=descriptor,paired_stores=pairs,unchanged_storage_pair_import=version_only,capacity_links=capacity_links(t,p),complete_path=p))
 return dict(function=t['function'],status='PASS_CONDITIONAL_COMPLETED_ALIAS_PAIR_EQUATIONS',complete_trace=t,complete_write_inventory=inventory,complete_direct_write_domain=domain,complete_paths=results,callee_frame_obligations=contracts,transient_pair_gap_between_stores_is_not_an_invariant=True)
def retained(t):
 contracts=callee_contracts(t);inventory=frame_inventory(t);domain=update_write_domain(t,inventory,publication=True);results=[];d=('descriptor',W,('parameter',1))
 for number,p in enumerate(t['returns']):
  es=path_events(t,p);writes=[e for e in es if e['target'][1]in('putw','so_uput')]
  need(all(layout(e)[1]==d for e in writes if layout(e)[0]=='descriptor'),'all publication descriptor writes target the supplied descriptor')
  drops=[e for e in es if e['target'][1]=='so_slot_drop'];births=[e for e in es if e['target'][1]=='so_slot_new']
  need(len(drops)<=1 and len(births)<=1,'at most one modeled old-row retirement and one birth')
  for e in drops:
   need(e['arguments'][:2]==(W,1),'publication retires only its actual family1 row');read_descriptor_handle(e['arguments'][2],d)
  for e in births:
   need(e['arguments']==(W,1)and len(drops)==1 and es.index(drops[0])<es.index(e),'publication birth follows its one modeled old-row retirement')
  dp=[e for e in writes if layout(e)[0]=='descriptor'and layout(e)[2]in(192,216,224)]
  need(all(layout(e)[1]==d and layout(e)[2]==192 for e in dp),'retained publish preserves descriptor storage/version')
  if p['values']==(0,):
   results.append(dict(path=number,classification='failure may follow retirement; trial rejection or rollback still required',retired_slot_before_return=any(e['target'][1]=='so_slot_drop'for e in es),complete_path=p));continue
  if not dp:
   need(not any(e['target'][1]in('so_slot_new','so_slot_drop','so_uput')for e in es),'existing-handle success has no slot writes')
   results.append(dict(path=number,classification='existing pair preserved under listed frames',complete_path=p));continue
  need(len(dp)==1,'one new handle publication');h=dp[0]['arguments'][2];births=[e for e in es if e['target'][1]=='so_slot_new'];need(len(births)==1 and births[0]['arguments']==(W,1),'one actual family1 birth');S.call_value(h,t,births[0])
  new=('slot',W,1,h);pairs=[]
  slot_writes=[e for e in writes if e['target'][1]=='so_uput']
  need(len(slot_writes)==5 and all(layout(e)[1]==new for e in slot_writes)and{layout(e)[2]for e in slot_writes}=={16,24,32,40,48},'every direct publication row write targets exactly the fresh row fields')
  for sf in(16,24):
   ss=[e for e in writes if e['target'][1]=='so_uput'and layout(e)[1:]==(new,sf)];need(len(ss)==1,'one new tensor pair-field store');v=ss[0]['arguments'][2]
   need(isinstance(v,tuple)and len(v)==5 and v[:3]==('read','so_uget',W),'captured old row field')
   kind,old,off=C.address(v[3]);need(kind=='slot'and old[:3]==('slot',W,1)and off==sf,'same old tensor field copied');read_descriptor_handle(old[3],d)
   reads=[e for e in es if e['target'][1]=='so_uget'and e['arguments']==(W,v[3])];drops=[e for e in es if e['target'][1]=='so_slot_drop']
   need(len(reads)==len(drops)==1 and es.index(reads[0])<es.index(drops[0])and drops[0]['arguments']==(W,1,old[3]),'old pair captured before matched retirement')
   pairs.append(dict(old_row=old,field=sf,captured=v,publication=ss[0],precondition='Old descriptor pair equals its old live tensor row; descriptor words are preserved through intervening frames.'))
  refs=[e for e in writes if e['target'][1]=='so_uput'and layout(e)[1:]==(new,48)];need(len(refs)==1 and refs[0]['arguments'][2]==('parameter',1),'new row identifies same descriptor')
  publication_position=es.index(dp[0]);pair_positions=[es.index(x['publication'])for x in pairs];back_reference_position=es.index(refs[0])
  need(all(i<publication_position for i in pair_positions+[back_reference_position]),'new pair fields and back-reference precede descriptor handle publication')
  results.append(dict(path=number,classification='new row receives original pair before handle publication',new_handle=h,pair_transfers=pairs,publication_order=dict(pair_fields=pair_positions,back_reference=back_reference_position,descriptor_handle=publication_position),capacity_links=capacity_links(t,p),complete_path=p))
 return dict(function=t['function'],status='PASS_CONDITIONAL_RETAINED_PUBLICATION_PAIR_EQUATIONS',complete_trace=t,complete_write_inventory=inventory,complete_direct_write_domain=domain,complete_paths=results,callee_frame_obligations=contracts,failure_live_lookup_not_claimed=True)
def prove(definitions,resolutions,exports):
 vm=Trace(definitions,resolutions);base=CAP.prove(definitions,resolutions,exports);constructors=[];coverage=[]
 for name,rank_arg in(('scalar_previous_typed_descriptor',1),('mse3608_capacity_descriptor',1),('public_f64_empty_descriptor',2)):
  traces=[selected(vm,exports[name],{rank_arg:rank})for rank in range(5)]
  S.complete(traces,definitions[exports[name]]);constructors.extend(constructor(t)for t in traces);coverage.append(dict(function=name,all_source_blocks_covered=True,rank_domain=[0,4],projections=len(traces)))
 aliases=[]
 for name,version in(('bind_alias',False),('shape_fresh_alias_version',True),('scalar_previous_data_alias',True)):
  t=selected(vm,exports[name]);S.complete([t],definitions[exports[name]]);aliases.append(alias_update(t,version))
 publications=[]
 for name in RETAINED:
  t=selected(vm,exports[name]);S.complete([t],definitions[exports[name]]);publications.append(retained(t))
 validation=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(VALIDATORS)]
 pure=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(PURE)]
 need(all(not c['terror_boundary_present']for c in pure),'all selected primitive/read helpers completely readonly')
 return dict(schema='heptatorch.descriptor-slot-pair-equations.v2',status='PASS_CONDITIONAL_SELECTED_COMPLETED_DESCRIPTOR_SLOT_PAIRS',
  complete_capacity_and_slot_source=base,constructors=constructors,constructor_coverage=coverage,alias_updates=aliases,retained_publications=publications,
  full_readonly_closures=pure,full_validator_error_header_closures=validation,whole_ssa_type_maps=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  theorem='Enumerated completed normal success paths carry identical captured values in descriptor storage/version words and selected family1 tensor-row words, conditional on explicit callee frames and valid input-pair premises.',
  preserved_failures=True,original_path_budgets_unchanged=True,source33_admitted=False,global_owner_induction_proved=False,native_executed=False,
  remaining=['concrete callee frames and stable eligibility between calls','global byte separation and bounds','other writers in complete 3216-point census','unpack/rankn/gradient/mask loops','liveness in intermediate states','failed trial disposal including exceptional error commit and traps'])

