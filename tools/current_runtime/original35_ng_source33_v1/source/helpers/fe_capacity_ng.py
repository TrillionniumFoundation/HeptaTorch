"""Complete current source on the original FE no-growth allocation domain.

The old predicate derives all first-fit extents from the before owner and
refuses capacity growth. New growth policy remains outside this finite scope.
"""
import ast,hashlib
def need(ok,message):
 if not ok:raise ValueError('NG original FE capacity: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def prove(A,O,G,original_predicate):
 text=original_predicate.decode();f=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='verify_fe_promotion_tombstone');body=ast.get_source_segment(text,f)
 need(sha(original_predicate)=='6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c' and sha(body.encode())=='f4804dd296ce7ec458cf6f5b4192fd71581040c5681dda681c7694fa822ae06e','entire original predicate file and complete84/eight-table function')
 clauses=("'original FE endpoint capacity unchanged; no unproved owner growth'","require(len(available[kind]) >= 3, 'three existing reusable T/V slots')","require(len(available['2']) >= len(events), 'all required existing Storage slots')","require(fits, 'every exact allocation fits the actual before free extents')","require(hslots, 'each exact allocation has an existing reusable Hold slot')")
 need(all(body.count(s)==1 for s in clauses),'full independent first-fit/free-slot preconditions')
 old=b'  v114:u64 = call(v102) {"function":"so_align16"}\n'
 new=b'  aligned114:u64 = call(v102) {"function":"so_align16"}\n  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n'
 need(O['storage_capacity'].count(old)==1 and A['storage_capacity'].count(new)==1 and A['storage_capacity'].replace(new,old,1)==O['storage_capacity'],'complete capacity inverse')
 for n in ('so_slot_available','so_extent_room','so_align16','getw','so_uget'):need(A[n]==O[n],'whole unchanged allocation reader '+n)
 rows=[]
 for kind in range(9):
  for requested in (4,8,672*256):
   s=G.Symbol('original-capacity-state');slots=G.Symbol('before-slots',minimum=4,maximum=65536);pool=G.Symbol('before-pool',minimum=16,maximum=1<<30)
   def getw(args):need(args==(s,0),'successful original state');return 0
   def uget(args):need(args[0]==s and args[1]in(16,24),'only slots/pool');return slots if args[1]==16 else pool
   def slot(args):need(args==(s,kind)and kind!=0,'original owner kind');return G.Symbol('derived-free-slot',minimum=1,maximum=65536)
   def room(args):need(args==(s,requested),'original allocation bytes');return G.Symbol('derived-first-fit',minimum=1)
   observed=[]
   for current in (False,True):
    vm=G.GuardVM(A if current else O,readers={'getw':getw,'so_uget':uget,'so_slot_available':slot,'so_extent_room':room},max_steps=4096)
    value=vm.run('storage_capacity',(s,kind,requested));need(value==1,'entire no-growth success path')
    need(all(c['function']in('getw','so_uget','so_slot_available','so_extent_room')for c in vm.calls),'no growth helper or writes executed');observed.append(dict(value=value,evidence=vm.evidence()))
   need(observed[0]['evidence']['calls']==observed[1]['evidence']['calls']and observed[0]['evidence']['blocks']==observed[1]['evidence']['blocks'],'identical successful capacity path')
   rows.append(dict(kind=kind,requested=requested,observations=observed))
 return dict(status='PASS_CURRENT_ORIGINAL_FE_NO_GROWTH_DOMAIN_ONLY',whole_original_predicate_sha256=sha(body.encode()),preconditions=clauses,rows=rows,complete_old_capacity_inverse=dict(before=old.decode(),after=new.decode(),previous_sha256=sha(O['storage_capacity']),current_sha256=sha(A['storage_capacity'])),actual_new_growth_helper=dict(bytes=len(A['storagegrowth3845_increment']),sha256=sha(A['storagegrowth3845_increment'])),new_growth_policy_outside_original_finite_FE_predicate=True,whole_owner_and_actual_first_fit_equations_unchanged=True,native_executed=False,Torch_executed=False)
