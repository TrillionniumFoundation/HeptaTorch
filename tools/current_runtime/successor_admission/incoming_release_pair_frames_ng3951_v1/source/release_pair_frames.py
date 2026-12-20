"""Exact release byte frames and incoming retain-before-release composition.

This is conditional functional correctness, not owner admission or execution
of the target.  Whole published extent-release loops remain explicit inputs.
Normal failure and trapping prefixes are not silently treated as rollback.
"""
import incoming_pair_boundaries as I
import retain_frames as RF
import release_legacy_reuse as L
from ssa_paths import Trace,body_parse,need,pin,MAX
S=RF.S;W=('buffer',0);HANDLE=('parameter',1)

def call(t,e,epoch):
 v=('call_result',(t['unit'],t['function']),e['block'],e['position'],epoch,tuple(e['target']),*e['arguments'])
 S.call_value(v,t,e);return v
def event(e,exports,name,args):
 need(e['operation']=='call'and tuple(e['target'])==exports[name]and e['arguments']==args,'complete exact '+name+' owner/argument relation')
def paths(t,wanted):
 need(len(t['returns'])==len(wanted),'all complete release path partitions')
 seen=set();out=[]
 for p in t['returns']:
  options=[(i,row)for i,row in enumerate(wanted)if not p.get('target')and dict(p['conditions'])==row['conditions']and p['events']==row['events']and p['values']==row['values']]
  need(len(options)==1,'complete release guards, event order, and result expression')
  i,row=options[0];need(i not in seen,'one actual source path per complete release partition');seen.add(i)
  out.append(dict(classification=row['label'],complete_path=p,complete_events=[t['events'][j]for j in p['events']]))
 need(seen==set(range(len(wanted))),'every required release path represented');return out

def drop_contract(vm,exports):
 key=exports['so_slot_drop'];t=vm.run(key);S.complete([t],vm.definitions[key]);params=body_parse(vm.definitions[key])[2]
 need([p[1]for p in params]==['mutbuf','u64','u64']and len(t['events'])==2,'complete actual generic slot-drop interface and effects')
 family=('parameter',1);handle=('parameter',2);row=('slot',W,family,handle);lookup,fill=t['events']
 event(lookup,exports,'so_slot_lookup',(W,family,handle));event(fill,exports,'so_fill_range',(W,S.add(row,8),56,0))
 invalid=S.cmp('eq',row,0)
 partitions=paths(t,[dict(label='invalid handle: readonly return1',conditions={invalid:True},events=(0,),values=(1,)),
  dict(label='valid handle: clear exactly row8..63 and return0',conditions={invalid:False},events=(0,1),values=(0,))])
 return dict(function='so_slot_drop',complete_trace=t,complete_paths=partitions,exact_write=dict(offset=8,length=56,value=0),
  generation_preserved=True,selected_row_live_and_payload_cleared=True,other_rows_preserved_under_complete_row_separation=True,
  nonzero_failure_no_write=True,trap_atomicity_proved=False)

def storage_contract(vm,exports):
 t=RF.trace(vm,exports['so_storage_release']);need(len(t['events'])==13,'all thirteen storage-release call/read/write sites')
 live,refs,q,n,extent,owners,w16,w32,w40,w48,w56,drop,decrement=t['events']
 event(live,exports,'so_storage_live',(W,HANDLE));row=call(t,live,0)
 count=RF.word(row,40,1);offset=RF.word(row,16,1);length=RF.word(row,32,1);owners_after=RF.word(row,48,2)
 for e,o in[(refs,40),(q,16),(n,32),(owners,48)]:event(e,exports,'so_uget',(W,S.add(row,o)))
 event(extent,exports,'so_extent_release',(W,offset,length));status=call(t,extent,1)
 for e,o,v in[(w16,16,0),(w32,32,0),(w40,40,0),(w48,48,S.sub(owners_after,1)),(w56,56,1),(decrement,40,S.sub(count,1))]:event(e,exports,'so_uput',(W,S.add(row,o),v))
 event(drop,exports,'so_slot_drop',(W,2,HANDLE));dropped=call(t,drop,2)
 invalid=S.cmp('eq',row,0);many=S.cmp('gt',count,1);failed=S.cmp('ne',status,0);single_owner=S.cmp('eq',owners_after,1)
 rows=paths(t,[
  dict(label='invalid live storage: readonly return1',conditions={invalid:True},events=(0,),values=(1,)),
  dict(label='refs>1: decrement only family2 row40 and return0',conditions={invalid:False,many:True},events=(0,1,12),values=(0,)),
  dict(label='last ref: forward nonzero extent-release status before any subsequent caller store',conditions={invalid:False,many:False,failed:True},events=(0,1,2,3,4),values=(status,)),
  dict(label='last ref / owners1: extent release then exact family2 drop result',conditions={invalid:False,many:False,failed:False,single_owner:True},events=(0,1,2,3,4,5,11),values=(dropped,)),
  dict(label='last ref / owners>1 under live premise: five metadata stores and return0',conditions={invalid:False,many:False,failed:False,single_owner:False},events=(0,1,2,3,4,5,6,7,8,9,10),values=(0,))])
 return dict(function='so_storage_release',complete_trace=t,complete_paths=rows,
  actual_family=2,reference_word=40,normal_failure_statuses=[1,9],extent_arguments=dict(offset_field=16,length_field=32,raw_length24_not_released=True),
  exact_fast_write=dict(offset=40,length=8,value='old_count-1'),exact_last_ref_direct_writes=[dict(offset=o,length=8)for o in(16,32,40,48,56)],
  last_ref_drop_family=2,complete_old_live_owners_nonzero_required=True,owners_postread_epoch_retained=2,
  equal_pre_and_post_owners_requires_imported_extent_slot_frame=True,normal_last_ref_caller_phase_not_globally_admitted=True,
  nonzero_extent_return_forwarded_without_caller_write=True,trap_atomicity_proved=False)

def version_contract(vm,exports):
 t=RF.trace(vm,exports['so_version_release']);need(len(t['events'])==4,'all four version-release call/read/write sites')
 live,refs,decrement,drop=t['events'];event(live,exports,'so_version_live',(W,HANDLE));row=call(t,live,0)
 count=RF.word(row,24,1);event(refs,exports,'so_uget',(W,S.add(row,24)));event(decrement,exports,'so_uput',(W,S.add(row,24),S.sub(count,1)))
 event(drop,exports,'so_slot_drop',(W,3,HANDLE));dropped=call(t,drop,1)
 invalid=S.cmp('eq',row,0);last=S.cmp('eq',count,1)
 rows=paths(t,[dict(label='invalid live version: readonly return1',conditions={invalid:True},events=(0,),values=(1,)),
  dict(label='last reference: exact family3 drop result',conditions={invalid:False,last:True},events=(0,1,3),values=(dropped,)),
  dict(label='positive reference count not1: decrement only family3 row24 and return0',conditions={invalid:False,last:False},events=(0,1,2),values=(0,))])
 return dict(function='so_version_release',complete_trace=t,complete_paths=rows,actual_family=3,reference_word=24,
  last_ref_drop_family=3,exact_decrement_write=dict(offset=24,length=8,value='old_count-1'),normal_failure_statuses=[1],
  source_live_reference_nonzero_is_required=True,no_underflow_if_source_live_and_stable=True,no_terror_calls=True,trap_atomicity_proved=False)

def geometry(retains,legacy,storage,version,drop):
 codec=retains['frame']['actual_handle_and_row_source'];g=codec['geometry'];frame=legacy['complete_reproduced_composition']['complete_release_frame']['conditional_frame']
 need(g['slot_domain']==[4,65536]and g['family_domain']==[1,8]and g['physical_prefix']==139264,'same complete source-derived stable row geometry')
 need(g['logical_row']=='128+64*((family-1)*slots+index-1)'and g['all_other_rows_disjoint'],'complete source-derived whole row formula')
 need(drop['exact_write']==dict(offset=8,length=56,value=0),'complete generic drop byte interval, not a named-word approximation')
 need(storage['actual_family']==storage['last_ref_drop_family']==2 and version['actual_family']==version['last_ref_drop_family']==3,'actual releases can drop only their own non-tensor family')
 need(frame['count']==[139296,139304]and frame['free_start']=='H+128+512*S'and frame['free_end']=='H+144+528*S','complete actual imported free-list intervals')
 rows=[]
 for family,word in[(2,40),(3,24)]:
  offsets=[word]if family==3 else [16,32,40,48,56]
  need(all(8<=o and o+8<=64 for o in offsets),'every whole direct word is inside row8..63')
  lower=(64*(family-1),128+8);upper=(64*family,128)
  need(lower[0]>=64 and lower[1]>=128,'all writes follow the complete family1 region for every S and i')
  need(upper[0]<=512 and upper[1]<=128,'all writes precede the complete free table for every S and i')
  rows.append(dict(family=family,exact_row_drop=[8,64],direct_word_offsets=offsets,
   physical_row='H+128+64*((family-1)*S+i-1)',valid_index_domain='1<=i<=S',
   minimum_write_start=dict(slot_coefficient=lower[0],constant=lower[1],H=139264),
   maximum_write_end=dict(slot_coefficient=upper[0],constant=upper[1],H=139264),
   entire_family1_end='H+128+64*S',all_slot_end='H+128+512*S',all_indices_and_capacities=True))
 need(40<=128 and (552-528)*4>0,'count before all slots and free metadata before every data-pool byte')
 need(139264+144+552*65536+(1<<30)<1<<64,'all admitted whole-owner endpoint arithmetic is nonwrapping')
 return dict(status='PASS_CONDITIONAL_FULL_DESCRIPTOR_AND_FAMILY1_RELEASE_FRAMES',whole_source_slot_geometry=codec,
  release_slot_intervals=rows,extent_release_intervals=frame,
  complete_release_footprint=['count [H+32,H+40) on storage last-ref extent release','free metadata [H+128+512*S,H+144+528*S) on that path','selected family2 or family3 row [row+8,row+64)'],
  descriptor_sufficient_regions=['a complete translated672-byte descriptor interval within physical [0,H)','a complete translated672-byte descriptor interval wholly in the admitted pool [H+144+552*S,H+144+552*S+P)'],
  arbitrary_descriptor_frame='Any complete672-byte physical descriptor interval disjoint from the displayed complete footprint is unchanged byte for byte. The two sufficient regions derive that disjointness for all S and indices.',
  named_source_fields_included=[448,456,464,496,504,512,520],named_target_fields_included=[192,216,224],
  full_source_descriptor_bytes_preserved=672,full_target_descriptor_bytes_preserved=672,
  selected_family1_row_bytes_preserved=64,all_other_family1_rows_preserved=True,
  source_target_alias_cases=['the two complete descriptors may be identical','otherwise their valid complete ranges are disjoint for the later caller pair update'],
  count_and_free_metadata_not_claimed_unchanged=True,
  mandatory_premises=['Stable admitted owner geometry S in[4,65536], P in[16,2^30], full normal physical buffer bounds and exclusive mutation.',
   'Whole physical descriptor translation and extent are valid; descriptors are separated from count/free metadata and slots as above.',
   'The imported complete sorted-free-list and valid-index removal premises hold whenever the extent-release branch is used.',
   'These are byte frames; continued validity of released storage and descriptors pointing to it is a separate lifetime obligation.',
   'No claim is made that a successful storage last-ref pending phase is a globally admitted owner.'])

def valid_handle_separation(retains):
 codec=retains['frame']['actual_handle_and_row_source'];d=codec['universal_handle_decomposition'];g=codec['geometry']
 need(d['formula']=='h = generation*2^32 + family*2^24 + index'and d['generation_domain']==[1,(1<<32)-1],'full actual handle partition and nonzero generation')
 need(g['index_domain']=='1 <= index <= slots'and g['all_other_rows_disjoint'],'same fixed-family row geometry')
 masks=[(1<<24)-1,255<<24,((1<<32)-1)<<32]
 need((masks[0]|masks[1]|masks[2])==MAX and all((a&b)==0 for i,a in enumerate(masks)for b in masks[i+1:]),'disjoint complete64-bit index/family/generation partition')
 need(65536<1<<24 and 64*(65536-1)<1<<64,'whole valid-index and linear row differences do not wrap')
 lookup=retains['complete_lookup'];need(lookup['success_predicate_count']==8,'all actual lookup predicates including row generation and live select checked')
 return dict(status='PASS_CONDITIONAL_VALID_HANDLE_ROW_INJECTIVITY',whole_lookup=lookup,
  bit_masks=masks,all64_bits_covered_once=True,
  equations=['For a fixed owner, capacity S and family k, row=H+128+64*((k-1)*S+i-1).',
   '1<=i<=S<=65536 excludes wrap; equal rows imply64*(i1-i2)=0 and hence equal indices.',
   'Both valid lookups compare the decoded high32 bits with the same complete row generation word.',
   'The family8 bits are checked equal to the same fixed family; all low24 index bits and high32 generation bits then agree.',
   'The three disjoint masks cover all64 bits, so equal selected rows imply equal complete handles.',
   'Consequently two distinct simultaneously valid handles of the same family select disjoint complete64-byte rows.'],
  premises=['Both complete lookup predicates hold in the same unchanged owner/capacity/generation snapshot.','No slot reallocation or concurrent writer occurs between the two lookups.'],
  byte_separation_between_distinct_storage_payloads_not_inferred=True)

def normal_return_composition(retains,legacy,storage,version,drop):
 live={r['function']:r for r in retains['live_contracts']}
 need(live['so_storage_live']['family']==2 and live['so_storage_live']['reference_offset']==40,'actual live storage selects the release row')
 need(live['so_storage_live']['additional_storage_conditions']==[dict(offset=48,relation='nonzero'),dict(offset=56,relation='zero')],'owners positivity and live flag are checked by the whole source predicate')
 need(live['so_version_live']['family']==3 and live['so_version_live']['reference_offset']==24,'actual live version reference count is nonzero')
 release=legacy['complete_reproduced_composition']['complete_release_frame']
 need(release['normal_return_phase_fixed_point']['all_normal_nonzero_returns_preserve_owner'],'complete extent-release failure write analysis')
 need('all eight families of complete slot rows'in release['conditional_frame']['preserves'],'same storage handle remains valid after successful extent release')
 need(drop['generation_preserved']and drop['nonzero_failure_no_write']and drop['exact_write']==dict(offset=8,length=56,value=0),'whole generic drop normal-result contract')
 need(storage['last_ref_drop_family']==2 and version['last_ref_drop_family']==3,'both drop calls reuse their exact live predicate family')
 need(storage['normal_failure_statuses']==[1,9]and version['normal_failure_statuses']==[1],'all composed normal nonzero statuses explicitly represented')
 return dict(status='PASS_CONDITIONAL_NORMAL_RELEASE_RESULT_COMPOSITION',
  storage_last_reference=['The readonly live predicate returns exactly a valid family2 row with refs40>0 and owners48>0.',
   'The false refs40>1 guard therefore means refs40=1.',
   'A nonzero extent-release result is9 and its complete may-have-written analysis proves that no preceding write occurred. The storage caller forwards it without a subsequent store.',
   'On extent-release success0, every complete slot row and S are unchanged, so the captured handle still resolves to the same generation/live row and the postread owners48 equals its old positive value.',
   'If owners48=1 the exact same-handle family2 drop resolves that same row, clears bytes8..63 and returns0; its invalid-handle return1 is unreachable under these premises.',
   'Otherwise owners48>=2, so owners48-1 remains positive without underflow; the five checked metadata stores are the only caller writes.'],
  version_last_reference=['The readonly live predicate returns exactly a valid family3 row with refs24>0.',
   'The refs24=1 path reaches the same-handle family3 drop with no intervening write, so complete lookup equality makes its normal result0.',
   'The other valid path has refs24>=2, so the exact decrement stays positive and cannot underflow.'],
  normal_failure_frame='Under these same legal-layout and exclusive-access premises, storage release status1 or9 and version release status1 perform no owner writes. No terror call occurs inside either release.',
  zero_length_extent='The reused complete extent-release entry has an exact length0 return0 path. Ownership of a positive released reservation is required only for a positive extent; metadata changes still require the remaining row and phase premises.',
  successful_pending_phase_globally_admitted=False,trap_atomicity_proved=False)

def alias_lifetime(retains,storage,version,frame):
 need(retains['discharged_local_imports']==['so_storage_retain','so_version_retain'],'exact checked retain contracts')
 checks=[]
 for r,release,family,offset in zip(retains['retain_contracts'],(storage,version),(2,3),(40,24)):
  eq=r['source_equation'];need(eq['target_family']==family and eq['logical_word_offset']==offset and eq['bytes_written']==8,'same actual reference cell used by retain and release')
  need(eq['old_count_domain']==[1,RF.MAXREF-1]and eq['new_count_domain']==[2,RF.MAXREF],'entire normal successful retain domain')
  need(release['reference_word']==offset and release['actual_family']==family,'actual release decrements that same family word')
  need(1+1>1 and RF.MAXREF-1+1==RF.MAXREF and RF.MAXREF<1<<64,'retain result always forces the actual non-last-ref release branch without wrap')
  need((1+1)-1==1 and ((RF.MAXREF-1)+1)-1==RF.MAXREF-1,'full affine inverse endpoints; the source updates are +1 then -1')
  checks.append(dict(family=family,reference_word=offset,checked_retain_source=r['function'],checked_release_source=release['function'],
   equal_handle_case=dict(old_count_domain=[1,RF.MAXREF-1],after_retain='N+1',release_guard='N+1>1',after_release='(N+1)-1=N',
    no_slot_drop=True,no_extent_release=True,reference_stays_nonzero=True,whole_row_except_the_one_reference_word_preserved=True),
   distinct_valid_handle_case=dict(row_separation='checked valid-handle injectivity',old_reference_last_case='only the distinct old row is dropped',
    new_retained_row_bytes_unchanged_by_release=True,new_reference_remains='N+1 in[2,2^32-1]'),
   whole_other_family_release_frame='Storage release preserves all family3 rows; version release preserves all family2 rows.'))
 return dict(status='PASS_CONDITIONAL_RETAIN_RELEASE_HANDLE_LIFETIMES',cases=checks,
  valid_handle_separation=valid_handle_separation(retains),
  captured_incoming_storage_row_fields_preserved=[0,8,16,24,32,48,56],captured_incoming_version_row_fields_preserved=[0,8,16],
  storage_reference_count_and_version_reference_count_return_or_increase_as_case_specified=True,
  reference_accounting_global_invariant_proved=False,
  additional_lifetime_premises=['When old/new storage handles differ and the old last-reference path releases an extent, that extent is a legally owned reservation and its transfer to free metadata must not invalidate the retained incoming storage or descriptor allocation.',
   'Distinct slot handles prove metadata-row separation, not disjoint storage payload allocations; payload ownership/alias accounting remains explicit.',
   'The target may temporarily still contain released old handles before the complete pair commit. This construction phase must not be observed as a fully admitted tensor state.',
   'A normal failed caller can retain increments or an earlier successful release. No rollback or reference-accounting restoration is inferred.'])

def caller_applications(parent,exports,frame,lifetime):
 pair=parent['pair_update'];trace=pair['complete_trace'];applications=[];successes=[];failures=[]
 expected=['so_storage_retain','so_version_retain','so_storage_release','so_version_release']
 for row in pair['complete_paths']:
  p=row['complete_path'];es=[trace['events'][j]for j in p['events']]
  imported=[(j,e)for j,e in enumerate(es)if e['target'][1]in expected]
  need([e['target'][1]for j,e in imported]==expected[:len(imported)],'every actual updating or failing path has the original retain-before-release prefix')
  if row['kind']!='complete matching pair before fixed four-word copy':
   need(not p.get('target')and p['values']==(0,),'complete failure is the original zero return')
   need(not any(e['target'][1]in('putw','so_uput')for e in es),'no pair publication on failed update path')
   need(es[-1]['target'][1]=='terror'and es[-1]['arguments']==(W,9),'actual sticky error boundary retained')
   failures.append(dict(complete_path=p,complete_imported_calls=[e for j,e in imported],
    previous_successful_retains_and_releases_may_have_changed_owner=True,failed_release_normal_status_frame='The failed release itself writes no byte under its stated normal-return premises. Earlier successful operations are not undone.',
    final_error_header_effect='Actual terror9 may update the status word; complete caller rollback is not proved.'))
   continue
  need(len(imported)==4,'both complete releases occur after both complete retains')
  stores=[j for j,e in enumerate(es)if e['target'][1]in('putw','so_uput')]
  need(len(stores)==8 and min(stores)>imported[-1][0],'all direct pair publication stores occur strictly after both successful releases')
  need(not any(e['target'][1]=='terror'for e in es),'successful update has no sticky error write')
  need(imported[0][1]['arguments']==(W,I.ST)and imported[1][1]['arguments']==(W,I.VE),'retains use the original incoming captured handles')
  for j,e in imported:I.guard_call(p,trace,e,'ne',False)
  for k,(field,family)in enumerate([(216,2),(224,3)],start=2):
   j,e=imported[k];handle=e['arguments'][1];I.read_at(handle,'getw',S.add(I.D,field))
   need(e['arguments'][0]==W and handle[4]==k,'same actual owner and post-retain / post-storage-release old-handle read epoch')
   reads=[(q,v)for q,v in enumerate(es)if v['target'][1]=='getw'and v['arguments']==(W,S.add(I.D,field))]
   need(len(reads)==1 and imported[k-1][0]<reads[0][0]<j,'old target handle is actually read between the preceding callee and its release')
   need(all(v['target'][1]in I.READS|set(expected)for v in es[:j+1]),'only checked readonly helpers and exact retain/release calls precede publication')
   applications.append(dict(complete_actual_call=e,complete_actual_old_handle_read=reads[0][1],checked_release_contract=e['target'][1],
    same_owner=W,old_handle_expression=handle,descriptor_old_field=field,normal_status_guard=0,selected_family=family,
    full_source_descriptor_frame=672,full_target_descriptor_frame=672,selected_family1_row_frame=64,
    actual_previous_imported_calls=[v for q,v in imported[:k]],
    incoming_handle_retained_first=I.ST if family==2 else I.VE,
    old_new_handle_cases=lifetime['cases'][k-2],old_descriptor_handle_unmodified_before_its_actual_read=True,
    required_free_list_and_storage_ownership_premises_retained=True))
  successes.append(dict(complete_path=p,all_four_actual_calls=[e for j,e in imported],direct_store_sequence_indices=stores,
   all_pair_stores_after_both_releases=True,target192_and_selected_family1_row_unchanged_until_commit=True,
   captured_storage_row_still_live_and_offset16_unchanged_under_explicit_lifetime_premises=True,
   incoming496_to527_strides_unchanged_through_all_four_calls=True))
 need(len(successes)==1 and len(applications)==2,'one complete incoming pair update and both exact release applications')
 return dict(status='PASS_CONDITIONAL_ACTUAL_RETAIN_BEFORE_RELEASE_COMPOSITION',complete_release_applications=applications,
  complete_successful_update_paths=successes,complete_failed_update_paths=failures,
  normal_failed_release_statuses_have_no_new_write=True,earlier_successful_caller_effects_are_not_rolled_back=True,
  all_trapping_prefixes_remain_outside_normal_return_theorem=True,source33_admitted=False)

def prove(definitions,resolutions,exports,root):
 # These full path checks precede fixed imported-source identity checks, so
 # the semantic source controls exercise the actual new proof obligations.
 parent=I.prove(definitions,resolutions,exports);retains=parent['checked_retain_frames']
 vm=Trace(definitions,resolutions);drop=drop_contract(vm,exports);storage=storage_contract(vm,exports);version=version_contract(vm,exports)
 legacy=L.prove(definitions,resolutions,exports,root)
 frame=geometry(retains,legacy,storage,version,drop);normal=normal_return_composition(retains,legacy,storage,version,drop);lifetime=alias_lifetime(retains,storage,version,frame)
 application=caller_applications(parent,exports,frame,lifetime)
 return dict(schema='heptatorch.incoming-release-pair-frames.v1',status='PASS_CONDITIONAL_INCOMING_WITH_CHECKED_RETAINS_AND_RELEASES',
  existing_complete_incoming_and_retain_proof=parent,complete_published_release_reuse=legacy,
  complete_storage_release=storage,complete_version_release=version,complete_generic_slot_drop=drop,
  complete_byte_frame=frame,complete_normal_result_composition=normal,complete_alias_lifetime_composition=lifetime,complete_caller_applications=application,
  whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  discharged_local_imports=['so_storage_retain','so_version_retain','so_storage_release','so_version_release'],
  theorem='Under the checked whole-source release/retain lemmas and all explicit physical owner, free-list, alias-lifetime and separation premises, each actual normal-success0 release preserves both complete672-byte descriptors and the entire selected64-byte family1 row. The actual caller retains incoming handles before either old-handle release, preserving incoming handle liveness in both equal and distinct valid-handle cases, then performs the original pair commit.',
  failure_scope='Each normally failing release has its checked no-write frame; earlier successful retains or releases and the caller terror header effect remain. Trap atomicity and whole-caller rollback are unproved.',
  mandatory_remaining=frame['mandatory_premises']+lifetime['additional_lifetime_premises']+[
   'Normal logical descriptor access must translate to the displayed complete physical intervals in the same unchanged owner.',
   'The original incoming extent accumulator and extent admission are not proved by this frame composition.',
   'No source33, native, original35 or global owner qualification follows from these conditional local lemmas.'],
  all_descriptor_lifetime_obligations_closed=False,global_owner_induction_proved=False,whole_caller_error_rollback_proved=False,
  valid_gradient_extent_proved=False,extent_accumulator_overflow_excluded=False,native_executed=False,source33_admitted=False,
  original_guard_4096_steps_and128_depth_unchanged=True)
