"""Replay the complete original bounded getter semantics inside a source gate."""
import hashlib,itertools,json,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(spec_raw,vm_raw):
 c={"spec_raw":spec_raw,"vm_raw":vm_raw}
 p=json.loads(c["spec_raw"]);v=types.ModuleType("vm");exec(compile(c["vm_raw"],"FROZEN_VM.py","exec"),v.__dict__)
 old=p["before"]["whole_utf8"];new=p["after"]["whole_utf8"];e=p["exact_edits"][0]
 assert old.replace(e["before"],e["after"],1)==new and new.replace(e["after"],e["before"],1)==old
 oe,ob=v.parse(old);ne,nb=v.parse(new);assert oe==ne and ob.keys()==nb.keys() and [k for k in ob if ob[k]!=nb[k]]==["select"]
 def run(body,state):
  d,r,g,q,b,e,n,m=state;mem={10576:d,10000:r,10024:g,10032:q,10360:b,10040:0,0:e};saved=dict(mem)
  def ext(name,a):
   if name=="rankn_previous_public_node":assert a==["s",101];return n
   if name=="dptr":assert a==["s",11];return 10000
   if name=="getw":assert a[0]=="s" and a[1] in mem;return mem[a[1]]
   if name=="complex_ad_query_r46_v1":assert a[:2]==["s",11] and a[2] in (0,1);return int(m==4) if a[2]==0 else 405
   if name=="scanad3845_previous_gradient_get_public":assert a==["s",101];return 401
   assert a==["s",11]
   return {"complex_same_dtype_view_state_v1":0,"gradient_query_state_r53_v1":int(m==1),"scanad3845_grad_get":402,"r41_selfmul_valid":int(m==2),"r41_selfmul_grad_get":403,"stridedretain60025_view_valid":int(m==3),"stridedretain60025_grad_get":404}[name]
  z=v.VM(body,ext).run(["s",101]);assert mem==saved;return z
 MAX=(1<<64)-1
 states={(d,r,0,0,0,0,n,m) for d,r,n,m in itertools.product((*range(21),MAX),(0,1,4,5,6,64,65,MAX),(0,11),range(5))}
 states.update((d,r,g,q,b,e,11,0) for d,r,(g,q,b,e) in itertools.product((1,2,4,5,7,9,10,11,12,13,14,MAX),(4,5,64),itertools.product((0,1,MAX),repeat=4)))
 records=[];added=stable=invalid=0
 for st in sorted(states):
  a=run(old,st);b=run(new,st);d,r,g,q,bd,e,n,m=st;positive=n==11 and d in (9,10,11,12) and 4<r<=64 and not(g|q|bd|e)
  if d not in (9,10,11,12) or n==0:assert a==b;stable+=1
  elif positive:assert b["value"]==0 and a["value"] in (401,402,403,404) and all(x[0] in ("rankn_previous_public_node","dptr","getw") for x in b["calls"]);added+=1
  else:assert a["value"]==b["value"] and [x for x in a["calls"] if x[0] not in ("dptr","getw")]==[x for x in b["calls"] if x[0] not in ("dptr","getw")];invalid+=1
  records.append([list(st),a,b,positive])
 assert added==60
 mut=[]
 for name,find,repl,st in (
  ("lower","narrow_lower:bool = compare.ge(integral_type,narrow_first)",'narrow_lower:bool = const() {"value":true}',(3,5,0,0,0,0,11,0)),
  ("upper","narrow_upper:bool = compare.le(integral_type,narrow_last)",'narrow_upper:bool = const() {"value":true}',(13,5,0,0,0,0,11,0)),
  ("old_bool","integral:bool = bool.or(original_integral,narrow_integral)","integral:bool = bool.or(narrow_integral,narrow_integral)",(1,5,0,0,0,0,11,0))):
  assert new.count(find)==1;bad=run(new.replace(find,repl,1),st);good=run(new,st);assert bad!=good;mut.append(dict(name=name,state=st,rejected=True,mutant=bad,required=good))
 return dict(states=records,mutations=mut,external_callees_are_bounded_contracts=True,Owner_execution_claimed=False)
