"""Complete incoming-gradient control flow and conditional descriptor pair equations.

The extent loop is read-only. Its wrapping arithmetic is not silently promoted
to an extent-admission theorem. All release failure effects remain explicit.
"""
import descriptor_copy_ng as C
import history_effects_ng as H
import slot_birth as S
import saved_loop_pairs as M
import retain_frames as RF
from ssa_paths import Trace,body_parse,need,pin
W=('buffer',0);X=('descriptor',W,('parameter',1));D=('descriptor',W,('parameter',2))
ST=('captured_storage',);VE=('captured_version',);OFF=('captured_offset',);SR=('captured_storage_row',);LEN=('captured_length',);A=('extent_accumulator',);I=('extent_index',)
BASE=(W,X,D,ST,VE,OFF,SR,LEN)
READS={'dptr','getw','so_uget','so_slot_lookup','so_storage_live','so_version_live'}
IMPORTED={
 'so_storage_retain':'The complete checked retain lemma below supplies the exact family2+40 increment and full descriptor/family1 frame under its explicit stable-owner geometry premises. Normal failure1/8 is readonly; caller transaction rollback is not inferred.',
 'so_version_retain':'The complete checked retain lemma below supplies the exact family3+24 increment and full descriptor/family1 frame under its explicit stable-owner geometry premises. Normal failure1/8 is readonly; caller transaction rollback is not inferred.',
 'so_storage_release':'On normal success0, preserve both descriptor objects, the selected target tensor-row pairing fields and incoming strides; respect the prior retain when old and incoming storage coincide. No all-error rollback is claimed.',
 'so_version_release':'On normal success0, preserve both descriptors, selected tensor-row pairing fields and incoming strides; respect the prior retain for an aliased version. No failure frame is inferred.',
}
def evs(t,p):return[t['events'][i]for i in p['events']]
def calls_only(t,exports,allowed):
 for e in t['events']:
  need(e['operation']=='call'and e['target'][1]in allowed,'no unregistered direct memory effect')
  need(tuple(e['target'])==exports[e['target'][1]],'exact resolved exported primitive or separately stated callee')
def read_at(v,name,at):
 need(isinstance(v,tuple)and len(v)==5 and v[:4]==('read',name,W,at),'exact same-owner source word')
def guard_call(p,t,e,comparison,truth):
 matches=[]
 for c,b in p['conditions']:
  if not(isinstance(c,tuple)and len(c)==4 and c[:2]==('compare',comparison)and c[3]==0 and b is truth):continue
  v=c[2]
  if isinstance(v,tuple)and len(v)>=6 and v[0]=='call_result'and v[1]==(t['unit'],t['function'])and v[2:4]==(e['block'],e['position'])and v[5]==tuple(e['target'])and v[6:]==e['arguments']:matches.append(v)
 need(len(matches)==1,'actual required source-call guard');S.call_value(matches[0],t,e)
 return matches[0]
def entry(vm,key,exports):
 t=M.selected(vm,key,cuts=('b9','b14'));calls_only(t,exports,READS|{'terror'});rows=[]
 for i,p in enumerate(t['returns']):
  es=evs(t,p)
  if not p.get('target'):
   need(p['values']==(0,),'all initial failures normally return0')
   need(all(e['target'][1]in READS|{'terror'}for e in es),'entry has only readonly calls and explicit sticky-error write')
   rows.append(dict(path=i,kind='failure before pair mutation',complete_path=p));continue
  need(p['target']in('b9','b14'),'complete first source cutpoints');v=p['values'];need(len(v)==(10 if p['target']=='b9'else 8)and v[:3]==(W,X,D),'actual same source and target descriptor bindings')
  for value,offset in zip(v[3:6],(448,456,464)):read_at(value,'getw',S.add(X,offset));need(value[4]==0,'incoming storage/version/offset captured before any potentially mutable call')
  storage=[e for e in es if e['target'][1]=='so_storage_live'];version=[e for e in es if e['target'][1]=='so_version_live']
  need(len(storage)==len(version)==1 and storage[0]['arguments']==(W,v[3])and version[0]['arguments']==(W,v[4]),'both actual incoming liveness checks')
  S.call_value(v[6],t,storage[0]);guard_call(p,t,storage[0],'eq',False);guard_call(p,t,version[0],'eq',False)
  read_at(v[7],'so_uget',S.add(v[6],24))
  if p['target']=='b9':need(v[8:]==(S.add(v[5],4),0),'extent accumulator and index source initialization')
  rows.append(dict(path=i,kind='readonly initialized extent loop'if p['target']=='b9'else'direct pair-update entry',complete_path=p,complete_values=v))
 return dict(complete_trace=t,complete_paths=rows,source_and_target_may_be_identical=True,all_error_header_effects_retained=True)
def extent_loop(vm,key,exports):
 initial=BASE+(A,I);t=M.selected(vm,key,start='b9',initial_values=initial,cuts=('b9','b11'));calls_only(t,exports,{'getw'})
 cond=S.cmp('lt',I,('read','getw',W,X,0));need(len(t['returns'])==2,'entire read-only extent loop partition')
 rows=[]
 for p in t['returns']:
  back=p.get('target')=='b9';need(p.get('target')in('b9','b11')and dict(p['conditions'])=={cond:back},'exact stable-rank extent comparison')
  es=evs(t,p)
  if back:
   shape=S.add(S.add(X,96),S.mul(I,8));stride=S.add(S.add(X,496),S.mul(I,8))
   need([e['arguments']for e in es]==[(W,X),(W,shape),(W,stride)],'all three actual rank/shape/incoming-stride reads')
   contribution=S.mul(S.mul(S.sub(('read','getw',W,shape,0),1),('read','getw',W,stride,0)),4)
   need(p['values']==BASE+(S.add(A,contribution),S.add(I,1)),'complete unchanged context and exact wrapping accumulator / unit index step')
  else:
   need([e['arguments']for e in es]==[(W,X)]and p['values']==BASE+(A,),'read-only loop exit forwards exact whole context and accumulator')
  rows.append(dict(backedge=back,complete_path=p,complete_events=es))
 check=M.selected(vm,key,start='b11',initial_values=BASE+(A,),cuts=('b14',));calls_only(check,exports,{'terror'});need(len(check['returns'])==2,'entire actual accumulated-extent comparison')
 for p in check['returns']:
  rejected=not p.get('target');need(dict(p['conditions'])=={S.cmp('gt',A,LEN):rejected},'exact actual unsigned accumulated-extent guard')
  es=evs(check,p)
  if rejected:need(p['values']==(0,)and len(es)==1 and es[0]['arguments']==(W,9),'error path only invokes actual terror9')
  else:need(p.get('target')=='b14'and p['values']==BASE and not es,'admitted normal edge preserves every context value')
 return dict(complete_loop=t,complete_partition=rows,complete_exit_check=check,
  index_induction=['Entry index is0.','For an unchanged unsigned rank R, a true edge has I<R<=2^64-1.','I+1<=R never wraps; the false edge is reached at I=R if all preceding reads return normally.','All loop operations are actual readonly getw calls or unsigned arithmetic.'],
  maximum_iterations='the unchanged unsigned source rank, at most2^64-1',all_arithmetic_overflow_in_extent_accumulator_excluded=False,valid_gradient_extent_proved=False,normal_and_trapping_readonly_prefixes_preserve_pair=True)
def update(vm,key,exports):
 t=M.selected(vm,key,start='b14',initial_values=BASE,cuts=('b25',))
 calls_only(t,exports,READS|{'terror','putw','so_uput'}|set(IMPORTED))
 effects=[]
 for i,e in enumerate(t['events']):
  name=e['target'][1]
  if name in('putw','so_uput'):
   kind,base,offset=M.direct_word(e);effects.append(dict(event=i,kind=kind,base=base,offset=offset,bytes=8,value=e['arguments'][2]))
  elif name in IMPORTED:effects.append(dict(event=i,complete_call=e,conditional_normal_success0_frame=IMPORTED[name],failure_effects_retained=True))
 rows=[]
 for i,p in enumerate(t['returns']):
  es=evs(t,p);writes=[e for e in es if e['target'][1]in('putw','so_uput')]
  if not p.get('target'):
   need(p['values']==(0,)and not writes,'all update failures occur before the complete direct pair-store block')
   rows.append(dict(path=i,kind='normal zero; arbitrary failed retain/release effects retained',complete_path=p));continue
  need(p.get('target')=='b25'and p['values']==(W,X,D,0),'exact final fixed-copy loop entry')
  imports=[e for e in es if e['target'][1]in IMPORTED]
  need([e['target'][1]for e in imports]==['so_storage_retain','so_version_retain','so_storage_release','so_version_release'],'whole retain-before-release order')
  need(imports[0]['arguments']==(W,ST)and imports[1]['arguments']==(W,VE),'retain exactly the incoming handles')
  for e in imports:guard_call(p,t,e,'ne',False)
  for e,field in zip(imports[2:],(216,224)):need(e['arguments'][0]==W,'release actual owner');read_at(e['arguments'][1],'getw',S.add(D,field))
  need(len(writes)==8,'whole eight-store pair update')
  dwords={};swords={};tensor=None
  for e in writes:
   kind,base,offset=M.direct_word(e)
   if kind=='descriptor':need(base==D and offset not in dwords,'one target descriptor store per field');dwords[offset]=e
   else:
    need(tensor is None or tensor==base,'one actual target tensor row');tensor=base;need(offset not in swords,'one target slot store per field');swords[offset]=e
  need(set(dwords)=={16,216,224,232}and set(swords)=={16,24,32,40},'complete direct effect field sets')
  M.handle_from_descriptor(tensor[3],D)
  lookup=[e for e in es if e['target'][1]=='so_slot_lookup'];need(len(lookup)==1 and lookup[0]['arguments']==(W,1,tensor[3]),'exact family1 target descriptor handle')
  need(dict(p['conditions']).get(S.cmp('eq',tensor,0))is False,'actual nonzero target tensor-row guard')
  pairs=[]
  for df,sf,value in((216,16,ST),(224,24,VE)):
   need(dwords[df]['arguments'][2]==swords[sf]['arguments'][2]==value,'both sides receive the exact captured incoming handle')
   pairs.append(dict(descriptor_field=df,tensor_field=sf,value=value,descriptor_store=dwords[df],slot_store=swords[sf]))
  rows.append(dict(path=i,kind='complete matching pair before fixed four-word copy',complete_path=p,pairs=pairs,tensor=tensor,retain_release_calls=imports))
 need(any(row['kind']=='complete matching pair before fixed four-word copy'for row in rows),'actual updating path exists')
 return dict(complete_trace=t,complete_paths=rows,complete_direct_and_imported_effects=effects,all_failed_callee_effects_retained=True)
def fixed_copy(vm,key,exports):
 index=('copy_index',);t=M.selected(vm,key,start='b25',initial_values=(W,X,D,index),cuts=('b25','b27'));calls_only(t,exports,{'getw','putw'})
 condition=S.cmp('lt',index,4);need(len(t['returns'])==2,'whole fixed copy partition');rows=[]
 for p in t['returns']:
  back=p.get('target')=='b25';need(p.get('target')in('b25','b27')and dict(p['conditions'])=={condition:back},'exact fixed four-iteration comparison')
  es=evs(t,p)
  if back:
   source=S.add(S.add(X,496),S.mul(index,8));dest=S.add(S.add(D,128),S.mul(index,8))
   need([e['target'][1]for e in es]==['getw','putw']and es[0]['arguments']==(W,source)and es[1]['arguments']==(W,dest,('read','getw',W,source,0)),'complete actual incoming stride word copy')
   need(p['values']==(W,X,D,S.add(index,1)),'whole context and unit-step backedge')
  else:need(p['values']==(W,)and not es,'copy exit has no further store')
  rows.append(dict(backedge=back,complete_path=p,complete_events=es))
 tail=M.selected(vm,key,start='b27',initial_values=(W,));need(not tail['events']and len(tail['returns'])==1 and tail['returns'][0]['values']==(1,),'exact final normal success1')
 intervals=[]
 for i in range(4):
  lo=128+8*i;hi=lo+8
  need(128<=lo<hi<=160 and i+1<=4,'complete nonwrapping fixed-loop arithmetic')
  for off in(40,192,216,224,240,448,456,464,496,504,512,520):need(hi<=off or off+8<=lo,'full8-byte target writes disjoint from protected and incoming metadata words')
  intervals.append(dict(index=i,start=lo,end=hi,source_start=496+8*i,source_end=504+8*i))
 return dict(complete_loop=t,complete_partition=rows,complete_tail=tail,all_four_write_intervals=intervals,
  induction=['Update exit index is exactly0.','The actual guard is I<4 and the only backedge step is I+1.','Exactly the four complete words at target descriptor offsets128,136,144,152 are overwritten.','They are disjoint from all protected descriptor words and from the incoming metadata even if source and target are the same complete descriptor.','Separate valid descriptors and every slot row obey the full owner geometry frame.','After index4 the function directly returns1 with no call or store.'])
def prove(definitions,resolutions,exports):
 checked_retains=RF.prove(definitions,resolutions,exports)
 need(checked_retains['discharged_local_imports']==['so_storage_retain','so_version_retain'],'both exact exported retain contracts checked on the same complete compilation population')
 checked_intervals=checked_retains['frame']['complete_reference_write_intervals']
 need(len(checked_intervals)==2,'both complete reference-word intervals')
 for row,(family,offset)in zip(checked_intervals,((2,40),(3,24))):
  need((row['family'],row['reference_offset'],row['write_bytes'])==(family,offset,8),'actual non-tensor reference word')
  need(row['minimum_start_affine']==dict(coefficient=64*(family-1),constant=128+offset,prefix=139264),'whole lower reference-write endpoint')
  need(row['maximum_end_affine']==dict(coefficient=64*family,constant=64+offset+8,prefix=139264),'whole upper reference-write endpoint')
  need(64*(family-1)>=64 and 128+offset>=128 and 64*family<=512 and 64+offset+8<=128,'both writes after every family1 byte and inside the complete slot table')
 need(139264+128+512*65536<(1<<64)and 40*4+16>0,'whole admitted slot arithmetic and strict slot/data-arena gap')
 key=exports['incoming_adopt_gradient'];vm=Trace(definitions,resolutions)
 first=entry(vm,key,exports);extent=extent_loop(vm,key,exports);pair=update(vm,key,exports);copy=fixed_copy(vm,key,exports)
 retain_applications=[]
 for row in pair['complete_paths']:
  if row['kind']!='complete matching pair before fixed four-word copy':continue
  for event,(name,handle,family,offset)in zip(row['retain_release_calls'][:2],(('so_storage_retain',ST,2,40),('so_version_retain',VE,3,24))):
   need(tuple(event['target'])==exports[name]and event['arguments']==(W,handle),'actual checked retain invocation on the same caller owner and captured handle')
   retain_applications.append(dict(complete_actual_call=event,checked_contract=name,substitution=dict(owner=W,handle=handle),normal_success_status=0,only_written_family=family,only_written_word=offset,bytes=8,preserved_full_descriptor_bytes=672,preserved_all_family1_bytes=True,release_effects_not_discharged=True))
 need(len(retain_applications)==2,'exactly both retain applications at the completed incoming pair update')
 S.complete([first['complete_trace'],extent['complete_loop'],extent['complete_exit_check'],pair['complete_trace'],copy['complete_loop'],copy['complete_tail']],definitions[key])
 primitives={n:vm.run(exports[n],{3:0}if n in('memory_fill','so_fill_range')else None)for n in sorted(C.PRIMITIVES)}
 exact=C.check_primitives(primitives);readers=[H.effect_closure(n,definitions,resolutions,exports)for n in sorted(READS)]
 need(all(not row['terror_boundary_present']for row in readers),'complete incoming readers contain no mutable effect')
 return dict(schema='heptatorch.incoming-gradient-pair-boundaries.v2',status='PASS_CONDITIONAL_INCOMING_PAIR_WITH_CHECKED_RETAINS',
  checked_retain_frames=checked_retains,complete_actual_retain_applications=retain_applications,checked_local_retain_imports=['so_storage_retain','so_version_retain'],remaining_opaque_effects=['so_storage_release','so_version_release'],
  actual_function=key,whole_body=pin(definitions[key]),whole_source=definitions[key].decode(),entry=first,extent_loop=extent,pair_update=pair,fixed_stride_copy=copy,all_whole_source_blocks_covered=True,
  exact_primitives=dict(proof=exact,complete_traces=primitives),complete_readonly_closures=readers,whole_ssa_types=[dict(key=list(k),proof=v)for k,v in sorted(vm.type_proofs.items())],
  theorem='Under the complete checked retain lemmas, explicit release frames and valid-owner conditions, every normal success1 exit has matching incoming storage/version words in the target descriptor and its selected family1 row. The read-only extent loop and final four-word stride copy preserve that matching pair.',
  mandatory_premises=['Source and target are valid full672-byte descriptors, either identical or completely disjoint.','The target descriptor192 selects its valid active family1 row, separated from descriptor payloads.','The checked retain geometry/stability premises hold; explicit normal success0 release frames and old/new handle alias lifetimes remain required.','All normally reached physical reads/writes are valid; logical address resolution and protected regions satisfy the admitted owner geometry.','The actual incoming stride metadata remains unchanged by the release calls; its retain frame follows from the checked full-descriptor lemma.'],
  failure_rollback_proved=False,all_failed_callee_poststates_retained=True,valid_gradient_extent_proved=False,extent_accumulator_overflow_excluded=False,global_owner_induction_proved=False,source33_admitted=False,native_executed=False,original_projection_and_guard_budgets_unchanged=True)
