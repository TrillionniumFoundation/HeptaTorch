"""Whole typed release callers with explicit fresh-owner and legal-state premises.

Unknown effectful callees are rejected. Release/drop results initially use
whole-owner havoc; a distinct symbolic buffer name never proves nonalias.
"""
import copy,hashlib,json
import address_word_derivation as E
import allocator_loop_derivation as L
import allocator_conditions as A
import object_address_conditions as O
C,add,sub,mul=E.constant,E.add,E.subtract,E.multiply
need=E.need
BASE_MEMORY=L.Memory

def history(memory):
 return tuple((p['owner'].term,L.normal(p['address'].term),p['length'].term,p['payload'],p['source'])for p in memory.writes)
def opaque(name,args,memory):
 return E.V('u64',(name,tuple(a.term for a in args),history(memory)),0,E.MAX)

class Memory(BASE_MEMORY):
 def __init__(self,initial=(),fresh=()):
  super().__init__(initial);self.fresh=tuple(frozenset((a.term,b.term))for a,b in fresh)
 def read(self,owner,address):
  original=self.writes;kept=[]
  for p in original:
   if owner.term!=p['owner'].term and frozenset((owner.term,p['owner'].term))in self.fresh:
    self.alias_checks.append(dict(read_owner=owner.term,write_owner=p['owner'].term,basis='explicit fresh live owner separation premise'))
   else:kept.append(p)
  self.writes=kept
  try:return super().read(owner,address)
  finally:self.writes=original

class Summaries(A.Summaries):
 def __call__(self,name,args,memory):
  if name=='so_rget':return memory.read(args[0],A.physical(args[1]))
  if name=='so_data_base':return A.data_base(args[0])
  if name=='getw':
   if args[1].hi<E.T:return memory.read(args[0],args[1])
   return opaque('readonly-translated-word',args,memory)
  if name in('dptr','so_slot_lookup','so_storage_live'):
   return opaque('readonly-'+name,args,memory)
  if name=='so_copy_range':
   dst,src,offset,source_offset,length=args
   memory.write(dst,A.physical(offset),length,('copy',src.term,L.normal(A.physical(source_offset).term)),'so_copy_range')
   return C(0)
  if name in('so_extent_release','so_slot_drop'):
   result=opaque('effect-result-'+name,args,memory)
   memory.write(args[0],C(0),E.V('u64',('whole-owner-length',args[0].term),0,E.MAX),('unknown-callee-byte-effects',name,tuple(a.term for a in args)),name+':whole-owner-havoc')
   return result
  return super().__call__(name,args,memory)
SUMMARY=Summaries()

class Spec:
 def __init__(self,initial=(),fresh=()):self.memory=Memory(initial,fresh);self.events=[];self.guards=[]
 def call(self,name,*args):
  result=SUMMARY(name,tuple(args),self.memory);self.events.append(dict(callee=name,arguments=tuple(args),result=result));return result
 def branch(self,condition,truth):
  if E.is_constant(condition):need(condition.term[1]is truth,'consistent concrete specification branch');return
  need(not any(L.normal(g)==L.normal(condition.term)and t!=truth for g,t in self.guards),'consistent complete branch')
  if not any(L.normal(g)==L.normal(condition.term)and t==truth for g,t in self.guards):self.guards.append((condition.term,truth))
 def end(self,value=None,target=None,arguments=()):
  row=dict(kind='return'if target is None else'cut',guards=list(self.guards),events=list(self.events),writes=list(self.memory.writes))
  if target is None:row['value']=value
  else:row.update(target=target,arguments=tuple(arguments))
  return row

def segment(raw,args,sigs,*,start=None,cuts=(),initial=(),fresh=()):
 previous=L.Memory;L.Memory=lambda bindings=():Memory(bindings,fresh)
 try:return L.segment(raw,args,sigs,SUMMARY,start=start,cuts=cuts,initial=initial)
 finally:L.Memory=previous

def scalars(b):return{k:v for k,v in b.items()if k!='make_trial'}
def readonly(b):
 sig=L.callsignatures(scalars(b));roots=('so_slot_lookup','so_slot_at','so_align16','dptr','getw','so_uget','so_rget','so_storage_live');primitive={'getw','so_uget','so_rget','dptr'}
 allowed={'const','int.add.wrap','int.sub.wrap','int.mul.wrap','int.cast','int.shl.checked','int.shr.checked','bit.and','bit.or','bool.and','bool.or','select','buffer.len'}
 seen=set();queue=list(roots);rows=[]
 while queue:
  name=queue.pop()
  if name in seen:continue
  seen.add(name);need(name in b,'complete readonly callee source')
  if name in primitive:
   rows.append(dict(name=name,sha256=hashlib.sha256(b[name]).hexdigest(),basis='complete explicit primitive derivation'));continue
  checked=L.validate(b[name],sig);_,_,_,blocks=E.parse(b[name]);calls=[];ops=[]
  for _,lines in blocks.values():
   for line in lines:
    m=E.ASSIGN.fullmatch(line)
    if m is None:continue
    if m[2]=='call':callee=json.loads(m[4])['function'];need(callee in b,'known readonly callee');queue.append(callee);calls.append(callee)
    else:need(m[2]in allowed or m[2].startswith('compare.'),'no hidden readonly effect');ops.append(m[2])
  rows.append(dict(name=name,whole_validation=checked,calls=sorted(set(calls)),intrinsics=sorted(set(ops)),whole_body=b[name].decode()))
 return dict(roots=roots,complete_closure=sorted(rows,key=lambda r:r['name']),unknown_effects_accepted=False)

def primitive_basis(b,old):
 out=O.prove({n:b[n]for n in O.FUNCTIONS},{n:old[n]for n in O.FUNCTIONS},E)
 src=E.variable('read-source','readbuf');offset=E.variable('offset');value=C(0);events=[]
 for i in range(8):
  at=E.cast(add(A.physical(offset),C(i)),'usize');byte=E.V('u8',('load8',src.term,at.term,0),0,255);events.append(dict(op='buffer.load',arguments=[src.term,at.term],result=byte.term));value=E.bit_or(value,E.shift(E.cast(byte,'u64'),C(8*i),left=True))
 result=E.execute(b['so_rget'],[src,offset]);need(len(result['paths'])==1,'one complete so_rget path');path=result['paths'][0];need(path['guards']==[] and path['value'].term==value.term and path['events']==events,'whole eight byte readonly source equation')
 w=E.variable('owner','mutbuf');N=E.variable('length');K=E.variable('family');I=E.variable('index');S=A.bounded('slots',4,65536);sig=L.callsignatures(scalars(b));extra={}
 sp=Spec();actual=segment(b['so_align16'],[N],sig);L.match(actual,[sp.end(A.align(N))],'complete alignment expression');extra['so_align16']=actual
 initial=[(w,A.physical(C(16)),S)];sp=Spec(initial);sp.call('so_uget',w,C(16));actual=segment(b['so_slot_at'],[w,K,I],sig,initial=initial);L.match(actual,[sp.end(A.slot_row(S,K,I))],'complete slot equation');extra['so_slot_at']=actual
 return dict(primitives=out,so_rget=E.serializable(result),extra=extra,readonly=readonly(b),initialization=A.run_initialization(scalars(b)))

def helpers(b):
 w=E.variable('owner','mutbuf');h=E.variable('handle');k=E.variable('family');sig=L.callsignatures(scalars(b));expected=[]
 sp=Spec();row=sp.call('so_slot_lookup',w,k,h)
 no=copy.deepcopy(sp);no.branch(E.compare('eq',row,C(0)),True);expected.append(no.end(C(1)))
 yes=copy.deepcopy(sp);yes.branch(E.compare('eq',row,C(0)),False);yes.call('so_fill_range',w,add(row,C(8)),C(56),C(0));expected.append(yes.end(C(0)))
 drop=segment(b['so_slot_drop'],[w,k,h],sig);L.match(drop,expected,'slot drop complete generation-preserving clear')
 expected=[];sp=Spec();row=sp.call('so_slot_lookup',w,C(2),h)
 no=copy.deepcopy(sp);no.branch(E.compare('eq',row,C(0)),True);expected.append(no.end(C(0)));sp.branch(E.compare('eq',row,C(0)),False)
 refs=sp.call('so_uget',w,add(row,C(40)));no=copy.deepcopy(sp);no.branch(E.compare('eq',refs,C(0)),True);expected.append(no.end(E.select(E.compare('eq',refs,C(0)),C(0),row)));sp.branch(E.compare('eq',refs,C(0)),False)
 owners=sp.call('so_uget',w,add(row,C(48)));no=copy.deepcopy(sp);no.branch(E.compare('eq',owners,C(0)),True);expected.append(no.end(E.select(E.compare('eq',owners,C(0)),C(0),row)));sp.branch(E.compare('eq',owners,C(0)),False)
 dead=sp.call('so_uget',w,add(row,C(56)));expected.append(sp.end(E.select(E.compare('ne',dead,C(0)),C(0),row)))
 live=segment(b['so_storage_live'],[w,h],sig);L.match(live,expected,'storage live complete guards and no writes')
 need(all(not p['writes']for p in live['paths']),'storage-live readonly complete paths')
 return dict(so_slot_drop=drop,so_storage_live=live,requires_valid_nonzero_row_for_physical_range=True)

def storage_release(b):
 w=E.variable('owner','mutbuf');h=E.variable('handle');sig=L.callsignatures(scalars(b));expected=[]
 sp=Spec();row=sp.call('so_storage_live',w,h);no=copy.deepcopy(sp);no.branch(E.compare('eq',row,C(0)),True);expected.append(no.end(C(1)));sp.branch(E.compare('eq',row,C(0)),False)
 refs=sp.call('so_uget',w,add(row,C(40)));many=copy.deepcopy(sp);many.branch(E.compare('gt',refs,C(1)),True);many.call('so_uput',w,add(row,C(40)),sub(refs,C(1)));expected.append(many.end(C(0)));sp.branch(E.compare('gt',refs,C(1)),False)
 q=sp.call('so_uget',w,add(row,C(16)));length=sp.call('so_uget',w,add(row,C(32)));status=sp.call('so_extent_release',w,q,length)
 fail=copy.deepcopy(sp);fail.branch(E.compare('ne',status,C(0)),True);expected.append(fail.end(status));sp.branch(E.compare('ne',status,C(0)),False)
 owners_after=sp.call('so_uget',w,add(row,C(48)))
 drop=copy.deepcopy(sp);drop.branch(E.compare('eq',owners_after,C(1)),True);result=drop.call('so_slot_drop',w,C(2),h);expected.append(drop.end(result));sp.branch(E.compare('eq',owners_after,C(1)),False)
 for offset,value in[(16,C(0)),(32,C(0)),(40,C(0)),(48,sub(owners_after,C(1))),(56,C(1))]:sp.call('so_uput',w,add(row,C(offset)),value)
 expected.append(sp.end(C(0)));actual=segment(b['so_storage_release'],[w,h],sig);L.match(actual,expected,'complete storage-release guards, exact extent, error and metadata')
 need('whole-owner-havoc'in repr(owners_after.term),'post-release owners remains dependent on unknown release effect')
 return dict(source=actual,allocated_length_field=32,raw_length_field_not_released=24,post_release_owners_read=owners_after,requires_release_slot_preservation_for_old_owners_equality=True,caller_failure_propagates=True,global_release_legality_proved=False)

def trim(b):
 w=E.variable('owner','mutbuf');node=E.variable('node');N=E.variable('new_raw_length');sig=L.callsignatures(scalars(b));sp=Spec();expected=[]
 descriptor=sp.call('dptr',w,node);vh=sp.call('getw',w,add(descriptor,C(552)));version=sp.call('so_slot_lookup',w,C(6),vh);sh=sp.call('getw',w,add(descriptor,C(560)));storage=sp.call('so_slot_lookup',w,C(2),sh);lh=sp.call('getw',w,add(descriptor,C(568)));layout=sp.call('so_slot_lookup',w,C(3),lh)
 def guard(condition):
  bad=copy.deepcopy(sp);bad.branch(condition,True);error=bad.call('terror',w,C(9));expected.append(bad.end(error));sp.branch(condition,False)
 invalid=E.bool_or(E.bool_or(E.compare('eq',version,C(0)),E.compare('eq',storage,C(0))),E.compare('eq',layout,C(0)));guard(invalid)
 linked=sp.call('so_uget',w,add(version,C(16)));again=sp.call('getw',w,add(descriptor,C(560)));guard(E.compare('ne',linked,again))
 guard(E.compare('ne',sp.call('so_uget',w,add(version,C(24))),C(1)))
 guard(E.compare('ne',sp.call('so_uget',w,add(version,C(32))),C(0)))
 guard(E.compare('ne',sp.call('so_uget',w,add(storage,C(40))),C(1)))
 guard(E.compare('ne',sp.call('so_uget',w,add(storage,C(48))),C(1)))
 guard(E.compare('ne',sp.call('so_uget',w,add(layout,C(16))),C(0)))
 guard(E.compare('ne',sp.call('so_uget',w,add(layout,C(24))),C(1)))
 old_raw=sp.call('so_uget',w,add(storage,C(24)));allocated=sp.call('so_uget',w,add(storage,C(32)));aligned=sp.call('so_align16',N)
 guard(E.compare('gt',N,old_raw));old_aligned=sp.call('so_align16',old_raw);guard(E.compare('ne',allocated,old_aligned));guard(E.compare('gt',aligned,allocated))
 for tail in(False,True):
  branch=copy.deepcopy(sp);branch.branch(E.compare('lt',aligned,allocated),tail)
  if tail:
   q=branch.call('so_uget',w,add(storage,C(16)));status=branch.call('so_extent_release',w,add(q,aligned),sub(allocated,aligned));fail=copy.deepcopy(branch);fail.branch(E.compare('ne',status,C(0)),True);error=fail.call('terror',w,C(9));expected.append(fail.end(error));branch.branch(E.compare('ne',status,C(0)),False)
  branch.call('so_uput',w,add(storage,C(24)),N);branch.call('so_uput',w,add(storage,C(32)),aligned);expected.append(branch.end(C(1)))
 actual=segment(b['dview_trim_preserve'],[w,node,N],sig);L.match(actual,expected,'complete trim request provenance, short-circuit guards and metadata')
 return dict(source=actual,raw_size_guard=True,aligned_old_size_guard=True,exclusive_storage_guards=True,release_failure_error_code=9,release_failure_return=0,preserves_storage_offset_word=True,alignment_evaluated_before_raw_bound_guard=True,legal_prior_size_bounds_still_required=True,global_release_legality_proved=False)

def migration(b):
 src=E.variable('source','readbuf');dst=E.variable('destination','mutbuf');S0=A.bounded('old_slots',4,65536);S1=A.bounded('new_slots',4,65536);P0=A.bounded('old_pool',16,1<<30);P1=A.bounded('new_pool',16,1<<30);F=A.bounded('old_free_count',0,65537);epoch=E.variable('old_epoch');J=A.bounded('family_index',0,8)
 initial=[(src,A.physical(C(16)),S0),(src,A.physical(C(24)),P0),(src,A.physical(C(32)),F),(src,A.physical(C(40)),epoch)];fresh=[(src,dst)];sig=L.callsignatures(scalars(b));rows={}
 sp=Spec(initial,fresh);sp.call('so_rget',src,C(16));sp.call('so_rget',src,C(24));sp.call('so_state_init',dst,S1,P1);sp.call('so_fill_range',dst,A.free_base(S1),mul(add(S1,C(1)),C(16)),C(0));f=sp.call('so_rget',src,C(32));sp.call('so_uput',dst,C(32),f);e=sp.call('so_rget',src,C(40));sp.call('so_uput',dst,C(40),add(e,C(1)))
 actual=segment(b['so_state_migrate'],[src,dst,S1,P1],sig,cuts=('b1',),initial=initial,fresh=fresh);L.match(actual,[sp.end(target='b1',arguments=[src,dst,S1,P1,S0,P0,C(0)])],'migration full initialization prefix');rows['prefix']=actual
 expected=[]
 for active in(True,False):
  sp=Spec(initial,fresh);sp.branch(E.compare('lt',J,C(8)),active)
  if active:
   sp.call('so_copy_range',dst,src,add(C(128),mul(mul(J,S1),C(64))),add(C(128),mul(mul(J,S0),C(64))),mul(S0,C(64)));expected.append(sp.end(target='b1',arguments=[src,dst,S1,P1,S0,P0,add(J,C(1))]))
  else:expected.append(sp.end(target='b3',arguments=[src,dst,S1,P1,S0,P0]))
 actual=segment(b['so_state_migrate'],[src,dst,S1,P1,S0,P0,J],sig,start='b1',cuts=('b1','b3'),initial=initial,fresh=fresh);L.match(actual,expected,'all eight migration family cutpoint transitions');rows['family_loop']=actual
 sp=Spec(initial,fresh);f=sp.call('so_rget',src,C(32));sp.call('so_copy_range',dst,src,A.free_base(S1),A.free_base(S0),mul(f,C(16)));newdata=sp.call('so_data_base',S1);olddata=sp.call('so_data_base',S0);sp.call('so_copy_range',dst,src,newdata,olddata,P0);expected=[]
 for grow in(True,False):
  branch=copy.deepcopy(sp);branch.branch(E.compare('gt',P1,P0),grow);value=branch.call('so_extent_release',dst,P0,sub(P1,P0))if grow else C(0);expected.append(branch.end(value))
 actual=segment(b['so_state_migrate'],[src,dst,S1,P1,S0,P0],sig,start='b3',initial=initial,fresh=fresh);L.match(actual,expected,'migration exact free/data copies and pool suffix release');rows['finish']=actual
 _,_,_,blocks=E.parse(b['so_state_migrate']);visited={tuple(v)for r in rows.values()for v in r['visited']};all_sites={(label,i)for label,(_,lines)in blocks.items()for i in range(len(lines))};need(visited==all_sites,'all complete migration source sites covered')
 need(L.same(add(C(E.MAX),C(1)),C(0)),'epoch remains modular at maximum')
 return dict(segments=rows,complete_site_coverage=True,family_cutpoint_range=[0,8],body_requires_j_less_than_8=True,epoch_increment_is_modular=True,explicit_premises=['legal admitted old state','new_slots >= old_slots and new_pool >= old_pool','fresh nonalias live destination owner of the complete new size','source remains immutable while destination is updated','pinned successful zeroed allocation for extra family tails','old free list legal and released suffix pending capacity'],callee_has_no_growth_guards=True,failure_destination_already_modified=True,rollback_proved=False,global_owner_induction_proved=False)

def prove(b,old):
 need(set(b)==set(old),'same complete captured function population');need(all(b[n]==old[n]for n in b),'whole current/previous caller and helper inverse')
 result=dict(schema='heptatorch.release-callers-source-functional.v2',status='PASS_COMPLETE_TYPED_CALLER_EQUATIONS_WITH_EXPLICIT_PREMISES',source_inverse={n:dict(bytes=len(b[n]),sha256=hashlib.sha256(b[n]).hexdigest(),equal=True)for n in sorted(b)})
 result['primitive_basis']=primitive_basis(b,old);result['helpers']=helpers(b);result['so_storage_release']=storage_release(b);result['dview_trim_preserve']=trim(b);result['so_state_migrate']=migration(b)
 result.update(unknown_callee_effects_omitted=False,global_release_legality_proved=False,whole_owner_induction_proved=False,source33_admitted=False)
 return L.payload(result)
