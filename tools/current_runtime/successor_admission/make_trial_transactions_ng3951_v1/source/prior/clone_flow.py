"""Exact whole clone-state paths with a reversible copy-intrinsic extension.

The scalar engine is extended by two complete source replacements only.
The migration callee retains whole-destination havoc until its separately
checked complete migration and release-frame contracts are composed.
"""
import copy,hashlib,types
from pathlib import Path
import address_word_derivation as E
import allocator_loop_derivation as L
import allocator_conditions as A
import release_callers as C

OLD_VALIDATE='''            elif op == "buffer.fill_range":
                need(av == ("mutbuf", "usize", "usize", "u8") and out == "_" and not extra,
                     "actual complete fill primitive")
'''
NEW_VALIDATE='''            elif op == "buffer.copy_range":
                need(av == ("mutbuf", "readbuf", "usize", "usize", "usize")
                     and out == "_" and not extra, "actual complete copy primitive")
'''+OLD_VALIDATE
OLD_EXECUTE='''            elif op == "buffer.fill_range":
                memory.write(av[0], E.cast(av[1], "u64"), E.cast(av[2], "u64"),
                             ("fill", av[3].term), op)
                events.append({"intrinsic": op, "arguments": av})
                result = None
'''
NEW_EXECUTE='''            elif op == "buffer.copy_range":
                memory.write(av[0], E.cast(av[2], "u64"), E.cast(av[4], "u64"),
                             ("copy", av[1].term, normal(E.cast(av[3], "u64").term)), op)
                events.append({"intrinsic": op, "arguments": av})
                result = None
'''+OLD_EXECUTE

def derive():
 raw=Path(L.__file__).read_bytes();E.need(len(raw)==17390 and hashlib.sha256(raw).hexdigest()=='bb4c38e9c71f367fc9064f692c28013beeb3c7017578fbd81d561d0409aef8ce','complete frozen scalar engine')
 old=raw.decode();new=old
 for before,after in[(OLD_VALIDATE,NEW_VALIDATE),(OLD_EXECUTE,NEW_EXECUTE)]:E.need(new.count(before)==1,'one whole extension site');new=new.replace(before,after,1)
 inverse=new
 for before,after in reversed([(OLD_VALIDATE,NEW_VALIDATE),(OLD_EXECUTE,NEW_EXECUTE)]):E.need(inverse.count(after)==1,'one complete inverse site');inverse=inverse.replace(after,before,1)
 E.need(inverse==old,'complete byte inverse to frozen engine');module=types.ModuleType('owner_loop_derivation');exec(compile(new,'<complete-derived-owner-loop>','exec'),module.__dict__)
 return module,dict(old_bytes=len(raw),old_sha256=hashlib.sha256(raw).hexdigest(),new_bytes=len(new.encode()),new_sha256=hashlib.sha256(new.encode()).hexdigest(),complete_new_source=new,replacements=[dict(old=a,new=b)for a,b in[(OLD_VALIDATE,NEW_VALIDATE),(OLD_EXECUTE,NEW_EXECUTE)]],inverse_recovers_all_original_bytes=True,source_step_budget=4096,guard_depth_budget=128)
M,INVERSE=derive()

def summary(name,args,memory):
 if name=='so_rget':return memory.read(args[0],A.physical(args[1]))
 if name=='so_state_migrate':
  result=C.opaque('effect-result-so_state_migrate',args,memory)
  memory.write(args[1],E.constant(0),E.V('u64',('whole-owner-length',args[1].term),0,E.MAX),('unknown-callee-byte-effects',name,tuple(a.term for a in args)),name+':whole-destination-havoc')
  return result
 raise ValueError('unknown clone callee/effect '+name)

class Spec(C.Spec):
 def call(self,name,*args):
  result=summary(name,tuple(args),self.memory);self.events.append(dict(callee=name,arguments=tuple(args),result=result));return result
 def copy(self,dst,src,destination_offset,source_offset,length):
  av=(dst,src,E.cast(destination_offset,'usize'),E.cast(source_offset,'usize'),E.cast(length,'usize'))
  self.memory.write(dst,destination_offset,length,('copy',src.term,L.normal(source_offset.term)),'buffer.copy_range');self.events.append(dict(intrinsic='buffer.copy_range',arguments=av))
 def length(self,owner):
  result=E.V('usize',('length',owner.term),0,E.MAX);self.events.append(dict(intrinsic='buffer.len',arguments=(owner,),result=result));return result

def prove(b):
 src=E.variable('source','readbuf');dst=E.variable('destination','mutbuf');S0=A.bounded('old_slots',4,65536);S1=A.bounded('new_slots',4,65536);P0=A.bounded('old_pool',16,1<<30);P1=A.bounded('new_pool',16,1<<30)
 initial=[(src,A.physical(E.constant(16)),S0),(src,A.physical(E.constant(24)),P0)];fresh=[(src,dst)];sp=Spec(initial,fresh);s=sp.call('so_rget',src,E.constant(16));eqs=E.compare('eq',s,S1);expected=[]
 different=copy.deepcopy(sp);different.branch(eqs,False);different.copy(dst,src,E.constant(0),E.constant(0),E.constant(E.H));status=different.call('so_state_migrate',src,dst,S1,P1);expected.append(different.end(status))
 sp.branch(eqs,True);p=sp.call('so_rget',src,E.constant(24));eqp=E.compare('eq',p,P1)
 different=copy.deepcopy(sp);different.branch(eqp,False);different.copy(dst,src,E.constant(0),E.constant(0),E.constant(E.H));status=different.call('so_state_migrate',src,dst,S1,P1);expected.append(different.end(status))
 sp.branch(eqp,True);length=sp.length(src);sp.copy(dst,src,E.constant(0),E.constant(0),E.cast(length,'u64'));expected.append(sp.end(E.constant(0)))
 before=M.Memory;M.Memory=lambda bindings=():C.Memory(bindings,fresh)
 try:actual=M.segment(b['clone_state'],[src,dst,S1,P1],L.callsignatures(C.scalars(b)),summary,initial=initial)
 finally:M.Memory=before
 L.match(actual,expected,'all complete clone_state branches, copies and migration statuses')
 _,_,_,blocks=E.parse(b['clone_state']);E.need(set(map(tuple,actual['visited']))=={(label,i)for label,(_,lines)in blocks.items()for i in range(len(lines))},'all clone source instructions covered')
 return dict(schema='heptatorch.clone-state-source.v1',status='PASS_COMPLETE_TYPED_CLONE_EQUATIONS',engine_inverse=INVERSE,source=actual,migration_effect_is_whole_destination_havoc=True,same_capacity_whole_source_copy=True,different_capacity_prefix_bytes=E.H,migration_status_is_forwarded=True,explicit_premises=['source is a legal immutable old owner of its complete size','successful destination allocation has exact new size','fresh nonalias live destination owner','usize is 64 bits'],all_global_owner_invariants_proved=False)
