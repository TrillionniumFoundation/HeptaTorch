"""Compose exact source writes with the pinned zero and release contracts.

This is a conditional functional theorem for newly added family rows.
No old-state validity, caller growth, resource freshness, or global
descriptor lifetime invariant is inferred from a symbolic owner name.
"""
import json
import address_word_derivation as E
import allocator_loop_derivation as L
import caller_frame_composition as F
import caller_source_links as LINKS
import frame_bounds as BOUNDS
import zero_tail_integer as INT
import initializer_composition as INITIALIZER
P=F.P

def equal(actual,poly):return F.same_json(actual['expression'],F.expr(poly))
def same_document(a,b):return json.dumps(L.payload(a),sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(L.payload(b),sort_keys=True,separators=(',',':'),allow_nan=False)
def check_write(w,owner='destination'):
 E.need(w['owner']['type']=='mutbuf'and w['owner']['expression']==['var',owner],'all actual writes target the explicit destination loan')
 E.need(w['address']['type']==w['length']['type']=='u64','complete unsigned byte effect')

def local_geometry(caller,closure,integer):
 """Bind callee layout premises to actual preceding destination stores."""
 prefix=caller['so_state_migrate']['segments']['prefix']['paths'][0];rows=[]
 for offset,name in[(16,'new_slots'),(24,'new_pool')]:
  stores=[w for w in prefix['writes']if equal(w['address'],P.const(E.H+offset))]
  E.need(len(stores)==1 and stores[0]['source']=='so_uput'and equal(stores[0]['length'],P.const(8))and stores[0]['payload']==['word',['var',name]],'actual initializer establishes unique new capacity header')
  rows.append(dict(offset=offset,actual_write=stores[0],established_value=name))
 counts=[w for w in prefix['writes']if equal(w['address'],P.const(E.H+32))];E.need(len(counts)==2 and counts[0]['payload']==['word',['const',1]]and counts[1]['payload']==['word',['var','old_free_count']],'actual old free count replaces initializer count before family loop')
 for row in closure['complete_actual_write_records']:
  w=row['complete_actual_write'];kind=row['classification']
  if kind=='header':
   E.need(row['segment']=='prefix','all actual migration header writes precede family loop')
   E.need(w['address']['expression'][0]=='const'and w['address']['expression'][1]in(E.H,E.H+8,E.H+16,E.H+24,E.H+32,E.H+40,E.H+48),'every complete header word identified')
  elif kind=='conditional release frame application':pass # S/P preservation is the independently derived release frame, entered only after this prefix.
  else:E.need(kind in('free-table first row','complete new free-table clear','old family prefix','old free entries','old data pool'),'every remaining nonheader writer has an explicit slot/free/data interval')
 # Renaming is exact at the theorem interface. It changes no arithmetic or
 # domain: the source family_index is the arbitrary copy_family in INT.
 def rename(t):
  if isinstance(t,(list,tuple)):
   if list(t)==['var','family_index']:return['var','copy_family']
   return[rename(x)for x in t]
  return t
 def polynomial(record):
  result=P.const(0)
  for item in record:
   term=P.const(item['coefficient'])
   for name in item['monomial']:term*=P.var(name)
   result+=term
  return result
 start=polynomial(integer['intervals']['copy_start']);end=polynomial(integer['intervals']['copy_end']);bindings=[]
 for row in closure['complete_actual_write_records']:
  if row['classification']!='old family prefix':continue
  w=row['complete_actual_write'];E.need(F.same_json(rename(w['address']['expression']),F.expr(start))and F.same_json(rename(w['length']['expression']),F.expr(end-start)),'full actual family-copy arguments instantiate universal interval certificate')
  bindings.append(dict(actual_write=w,exact_variable_renaming={'family_index':'copy_family'},integer_start=start.record(),integer_length=(end-start).record()))
 E.need(bindings,'actual family-copy write is bound to universal theorem')
 return dict(status='PASS_LOCAL_CAPACITY_AND_COPY_INTERVAL_BINDING',actual_capacity_stores=rows,actual_initial_and_copied_free_count_stores=counts,copy_interval_bindings=bindings,header_preservation=dict(before_release='after the unique S1/P1 stores, remaining prefix header words are disjoint; all family/free/data writes are at H+128 or later',through_release='complete release frame preserves S/P under its legal-list and pending-suffix premises',capacity_header_geometry_assumed_from_old_destination=False),source_old_owner_remains_readonly_under_explicit_fresh_borrows=True,global_source_owner_legality_proved=False)

def write_closure(caller,release,composition):
 S0,S1,P0,I,FC=[P.var(n)for n in('old_slots','new_slots','old_pool','family_index','old_free_count')];H=E.H;free=H+128+512*S1;data=H+144+552*S1;rows=[]
 frame=F.release_frame(release);E.need(same_document(frame,composition['complete_release_frame']),'complete pinned release frame independently re-derived')
 bounds=BOUNDS.prove();E.need(same_document(bounds,composition['universal_frame_ranges']),'complete universal release-frame inequalities re-derived')
 links=LINKS.prove(caller);E.need(same_document(links,composition['actual_source_links']),'complete actual argument equations re-derived')
 segments=caller['so_state_migrate']['segments'];E.need(set(segments)=={'prefix','family_loop','finish'}and caller['so_state_migrate']['complete_site_coverage'],'whole migration segment population')
 for name,seg in sorted(segments.items()):
  for i,path in enumerate(seg['paths']):
   for n,w in enumerate(path['writes']):
    check_write(w);kind=None;support=None
    if w['source']=='so_uput'and equal(w['length'],P.const(8)):
     if any(equal(w['address'],P.const(H+k))for k in(0,8,16,24,32,40,48)):
      kind='header';support='all header stores end before every tail'
     elif any(equal(w['address'],free+k)for k in(0,8)):
      kind='free-table first row';support='new free table starts after every tail'
    elif w['source']=='so_fill_range'and equal(w['address'],free)and equal(w['length'],16*(S1+1)):
     kind='complete new free-table clear';support='new free table starts after every tail'
    elif w['source']=='so_copy_range':
     if name=='family_loop'and equal(w['address'],H+128+64*I*S1)and equal(w['length'],64*S0):
      E.need(F.guard(path,I,'lt',P.const(8)),'actual guarded family iteration');kind='old family prefix';support='exhaustive I<=J / I>=J+1 integer certificates'
     elif name=='finish'and equal(w['address'],free)and equal(w['length'],16*FC):
      kind='old free entries';support='new free table starts after every tail'
     elif name=='finish'and equal(w['address'],data)and equal(w['length'],P0):
      kind='old data pool';support='new data starts after every tail'
    elif w['source']=='so_extent_release:whole-owner-havoc':
     E.need(name=='finish'and equal(w['address'],P.const(0))and w['length']['expression']==['whole-owner-length',['var','destination']],'exact whole-destination release effect')
     events=[e for e in path['events']if e['callee']=='so_extent_release'];E.need(len(events)==1,'one actual suffix release call');event=events[0]
     E.need(event['arguments'][0]['expression']==['var','destination']and equal(event['arguments'][1],P0)and equal(event['arguments'][2],P.var('new_pool')-P0),'actual suffix release parameters')
     kind='conditional release frame application';support='complete release source preserves every slot row under legal free-list/pending-suffix premises'
    E.need(kind is not None,'no unclassified migration byte effect may be omitted');rows.append(dict(segment=name,path=i,write_number=n,classification=kind,interval_certificate=support,complete_actual_write=w))
 # Bind the induction edge and the only loop exit to actual typed arguments.
 prefix=segments['prefix']['paths'];E.need(len(prefix)==1 and prefix[0]['kind']=='cut'and prefix[0]['target']=='b1'and prefix[0]['arguments'][-1]['expression']==['const',0],'family loop starts at zero')
 for path in segments['family_loop']['paths']:
  E.need(path['kind']=='cut','every family iteration has an explicit cutpoint')
  if path['target']=='b1':E.need(equal(path['arguments'][-1],I+1)and F.guard(path,I,'lt',P.const(8)),'actual bounded increment')
  else:E.need(path['target']=='b3'and F.guard(path,I,'lt',P.const(8),False)and not path['writes'],'actual complete loop exit')
 return dict(complete_actual_write_records=rows,write_records=len(rows),all_migration_writes_classified=True,release_frame=frame,release_integer_bounds=bounds,actual_argument_links=links,family_induction=dict(initial=0,active_guard='0<=I<8',step='I := I+1',ranking='8-I',exit=8,source_counter_no_wrap=True),release_contract_application=dict(premises=['admitted stable destination S1/P1','copied old free list remains sorted and disjoint','old extents are within P0<=P1','[P0,P1) is pending newly added capacity, not already live storage','exclusive fresh destination mutation throughout the call','valid-index remove contract'],failure_not_admitted=True,global_pending_release_duties_proved=False))

def zero_contract(zero):
 E.need(zero['status']=='PASS_PINNED_ZERO_INITIALIZATION_CONTRACT_BINDING','pinned actual zero-initialization binding')
 E.need(zero['current_NG_source']=='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3','actual current NG source')
 E.need(zero['opcode']==dict(effects=['alloc'],resource_transition='allocate',semantic_rule='zeroed_byte_allocation_or_empty_owner_false'),'whole opcode semantic contract')
 E.need(zero['compiler']==dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),'actual compiler identity')
 E.need(zero['fresh_calloc']==dict(bytes=149,sha256='0d261348d23b4c9e27ffb4b3f5c417288ef75d3cbc6bc8b050987b40a632dfcc'),'complete actual helper identity')
 E.need(zero['mapping']==dict(address_hint=0,fd=-1,flags=34,offset=0,protection=3,syscall=9),'whole anonymous private mapping arguments')
 call=[r for r in zero['object_binding']['allocation_calls']if r['function']=='make_trial'];E.need(len(call)==1 and call[0]['offset']==185 and call[0]['hex']=='e830680000','actual make_trial allocation call binding')
 return dict(opcode=zero['opcode'],actual_allocation_call=call[0],allocation_positive_under_admitted_sizes=True,logical_dependency='1584c13ad9ff9ee6d6f2d273bb0dae74b7692f40',zeroed_payload_proof_used=True,explicit_trusted_contract=zero['trust_boundary'],whole_ISA_correctness_reproved=False,new_native_execution=False,exact_successful_allocation_length_and_fresh_live_owner_are_resource_premises=True)

def clone_writes(clone):
 rows=[]
 for i,path in enumerate(clone['source']['paths']):
  migrate=[e for e in path['events']if e.get('callee')=='so_state_migrate']
  for n,w in enumerate(path['writes']):
   check_write(w)
   if w['source']=='buffer.copy_range':
    E.need(equal(w['address'],P.const(0)),'clone writes from the owner prefix')
    if migrate:E.need(equal(w['length'],P.const(E.H)),'different-capacity clone copies only complete physical prefix');kind='prefix ends before every nonempty new tail'
    else:E.need(w['length']['expression']==['length',['var','source']],'same-capacity clone copies complete old owner');kind='same capacities: newly added tail intervals are empty'
   else:
    E.need(migrate and w['source']=='so_state_migrate:whole-destination-havoc'and equal(w['address'],P.const(0))and w['length']['expression']==['whole-owner-length',['var','destination']],'only migration effect can be refined by the complete source closure');kind='refined by complete typed migration plus conditional release frame'
   rows.append(dict(path=i,write_number=n,classification=kind,complete_actual_write=w))
 return rows

def prove(caller,owner,clone,release,composition,zero):
 # Every dependency is a complete JSON proof document. Canonicalize only
 # tuple/list representation at this boundary; no field is dropped.
 caller,owner,clone,release,composition,zero=(json.loads(json.dumps(L.payload(x),allow_nan=False))for x in(caller,owner,clone,release,composition,zero))
 E.need(owner['failure_has_no_borrows']and owner['allocation_failure_status']==3 and owner['initializer_status_is_ignored']and owner['clone_status_is_forwarded'],'complete actual owner-flow status equations')
 integer=INT.prove();closure=write_closure(caller,release,composition);copies=clone_writes(clone);binding=zero_contract(zero);initializer_binding=INITIALIZER.prove(caller,owner);geometry=local_geometry(caller,closure,integer)
 closure['actual_local_geometry']=geometry
 sizes=caller['primitive_basis']['primitives']['complete_source_derivations'];E.need(all(n in sizes for n in('so_state_size','object_size','so_data_base')),'whole actual source size equations')
 initialization=caller['primitive_basis']['initialization'];E.need(initialization['base_case']['init_return_one_alone_does_not_admit_capacity'],'retain explicit capacity premise')
 return dict(schema='heptatorch.migration-zero-tail-composition.v3',status='PASS_CONDITIONAL_MAKE_TRIAL_CLONE_ZERO_TAIL',integer_certificates=integer,complete_migration_write_closure=closure,complete_clone_write_classification=copies,pinned_zero_binding=binding,complete_initializer_length_composition=initializer_binding,allocation_and_initializer=dict(complete_size_equations={n:sizes[n]for n in('so_state_size','object_size','so_data_base')},complete_initializer_equations=initialization,admitted_capacity_definition=['4<=S<=65536','S&(S-1)==0','16<=P<=2^30','P&15==0'],exact_equations=['so_state_size(S,P)=144+552*S+P','object_size(S,P)=139264+so_state_size(S,P)','successful trial length=object_size(S,P) under allocation resource contract','usize64 casts preserve this bounded size','init_state exact-size mismatch guard is false','init_state zeroes the whole owner, initializes headers/free extent, and returns1'],ignored_initializer_result_discharged_only_under_these_premises=True),zero_tail_induction=dict(arbitrary_family='0<=J<8',complete_interval='[H+128+64*J*S1+64*S0, H+128+64*(J+1)*S1)',base='positive successful pinned allocation gives zero bytes in the complete new payload',prefix='clone prefix [0,H) is disjoint from each tail',step='every complete direct/helper write is disjoint by the universal integer certificates; complete release is refined only under its declared frame premises',conclusion='all newly added rows in all eight families remain zero on every normally completed admissible migration; failure destinations are not admitted',same_capacity='S1=S0 gives empty added tails; whole-copy branch preserves old bytes',all_reads_do_not_create_writes=True),case_premises=dict(empty_old_owner=['old buffer length is zero','new capacity is admitted','successful allocation has exact requested length'],nonempty_old_owner=['old owner has admitted capacities, exact size, legal slots and sorted disjoint free extents','new capacities are admitted and S1>=S0,P1>=P0']),remaining_premises=['the corresponding empty/nonempty old-owner case premises','successful allocation supplies exact length and fresh nonalias live resource','source read loan and destination mutable loan obey pinned HIA resource semantics','new pool suffix is legitimate pending capacity throughout release','normal intrinsic bounds/copy semantics and pinned compiler/ISA/Linux contracts','global descriptor/reference lifetime and caller commit-or-discard rules'],new_family_zero_tail_proved_conditionally=True,caller_growth_premises_proved=False,global_owner_induction_proved=False,all_descriptor_lifetimes_proved=False,failed_destination_qualification=False,source33_admitted=False)
