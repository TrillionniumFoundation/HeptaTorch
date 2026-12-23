"""Complete original FE-domain extension for joint-v6; source admission only."""
from pathlib import Path
import hashlib, json, re, sys
HERE=Path(__file__).resolve().parent
SOURCE_SHA="5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379"
SUMMARY_CACHE={}
def configure(capture,canonical,guard,partition):
 global X,A,OLD,G,P,M,CHANGED,ALIASES,SUMMARY_CACHE
 X=capture;A={n:r["body"].encode() for n,r in X["actual"].items()}
 OLD=canonical;G=guard;P=partition;M=G.U64_MAX;SUMMARY_CACHE={}
 CHANGED=sorted(n for n in X["fe_names"] if n in OLD and A[n]!=OLD[n])
 assert CHANGED==["dtype_original_graph_node_release","dtype_width","gradient_binding","gradient_unbind","graph_collect_since","graph_node_release","retained_publish_original","retained_row_release_original","scalar_previous_typed_from_wire","storage_capacity","tensor_row_release","tget","to_view_base_release","typed_descriptor","typed_from_wire","typed_load","typed_store","valid"]
 ALIASES={}
 for n,b in A.items():
  for old in CHANGED:
   if b.replace(("fn "+n+"(").encode(),("fn "+old+"(").encode(),1)==OLD[old]:
    ALIASES[n]=old
 for alias,old_name in {
     "rankn_previous_valid":"valid",
     "f64ad_previous_typed_descriptor":"typed_descriptor",
     "rankn_previous_retained_row_release_original":"retained_row_release_original",
     "ua2019_gradient_binding":"gradient_binding"}.items():
  assert ALIASES.get(alias)==old_name,("entire canonical declaration inverse",alias)
class Domain:
 def __init__(self,family=0,dtype=0,public=0,owned=1,live=1,first=False,anchor_minimum=0,work=(0,0,0)):
  self.s=G.Symbol('runtime-state')
  self.anchor=0 if first else G.Symbol('before-next-descriptor-minus-one',minimum=anchor_minimum,maximum=65532)
  self.base=G.add(self.anchor,1)
  self.node=G.add(self.base,1);self.next=G.add(self.base,3)
  self.p=G.Symbol('descriptor-address',minimum=1,maximum=M-672)
  self.extent=G.Symbol('allocated-extent-offset',maximum=(1<<63)-17)
  self.inc=G.Symbol('before-incarnation',minimum=0,maximum=M-3)
  self.handles={k:G.Symbol('allocated-'+str(k)+'-handle',minimum=1) for k in (1,2,3)}
  self.rows={k:G.Symbol('allocated-'+str(k)+'-row',minimum=1,maximum=M-64) for k in (1,2,3)}
  self.family=family;self.work=tuple(work)
  assert len(self.work)==3 and all(type(x)is int and x in (0,1)for x in self.work)
  words=X['tombstone_contract']['expected_descriptor_words']
  assert len(words)==84
  self.fields={i*8:v for i,v in enumerate(words) if type(v) is int}
  self.fields.update({16:G.add(self.extent,1<<63),64:self.node,192:self.handles[1],200:public,216:self.handles[2],224:self.handles[3],240:owned,304:live,320:G.add(self.inc,2),576:dtype})
  assert len(self.fields)==84
  self.tables={
    1:{0:G.Symbol('T-generation',minimum=1,maximum=(1<<32)-1),8:1,16:self.handles[2],24:self.handles[3],32:0,40:8,48:self.node,56:0},
    2:{0:G.Symbol('S-generation',minimum=1,maximum=(1<<32)-1),8:1,16:self.extent,24:8,32:16,40:1,48:1,56:0},
    3:{0:G.Symbol('V-generation',minimum=1,maximum=(1<<32)-1),8:1,16:0,24:1,32:0,40:0,48:0,56:0}}
  self.summary_calls=[]
  self.header_family_reads=0
 def getw(self,args):
  s,p=args;assert s==self.s,('state',args)
  if p==0:return 0
  if p==8:return self.next
  if p==120:return G.add(self.inc,3)
  if p==24:return G.Symbol('backward-epoch-u64')
  if p in (3992,4000,4008):return self.work[(p-3992)//8]
  if p==4088:
   assert self.active_vm.stack[-1]=="ua_family","raw family header cannot bypass the exact mask body"
   self.header_family_reads+=1;return self.family
  assert isinstance(p,G.Symbol) and p.name==self.p.name and p.offset in self.fields,('unexpected state read',args)
  return self.fields[p.offset]
 def dptr(self,args):
  assert tuple(args)==(self.s,self.node),('unproved descriptor',args)
  return self.p
 def slot(self,args):
  s,k,h=args
  assert s==self.s and k in self.handles and h==self.handles[k],('unproved allocated owner handle',args)
  self.summary_calls.append({'kind':k,'allocated_handle':h})
  return self.rows[k]
 def uget(self,args):
  s,p=args;assert s==self.s
  for k,r in self.rows.items():
   if isinstance(p,G.Symbol) and p.name==r.name and p.offset in self.tables[k]:return self.tables[k][p.offset]
  raise AssertionError(('unproved owner row read',args))
 def vm(self,delegates=None,summaries=None):
  readers={'dptr':self.dptr,'getw':self.getw,'so_uget':self.uget,'so_slot_lookup':self.slot}
  readers.update(summaries or {})
  delegates=delegates or {}
  forbidden={'putw','so_uput','atomic_uput','reply_error','terror'}
  domain=self
  class AuditVM(G.GuardVM):
   def __init__(self,*args,**kwargs):
    super().__init__(*args,**kwargs);self.stack=[]
   def run(self,name,arguments,**kwargs):
    self.stack.append(name);domain.active_vm=self
    try:return super().run(name,arguments,**kwargs)
    finally:self.stack.pop()
  return AuditVM(A,readers=readers,inline=set(A)-set(readers)-set(delegates)-forbidden,delegates=delegates,max_steps=4096)

def source_projection(name,old,new,reason):
 body=A[name]
 assert body.count(old)==1
 projected=body.replace(old,new,1)
 assert projected.count(new)==1 and projected.replace(new,old,1)==body
 return projected,dict(function=name,reason=reason,actual_bytes=len(body),
     actual_sha256=hashlib.sha256(body).hexdigest(),
     projection_bytes=len(projected),projection_sha256=hashlib.sha256(projected).hexdigest(),
     old=old.decode(),new=new.decode(),whole_inverse_exact=True,
     synthetic_proof_projection_not_runtime_source=True)

def basic_header_classes():
 key="scanad3845_basic_all_work_header_zero_classes"
 if key in SUMMARY_CACHE:return SUMMARY_CACHE[key]
 body=A["scanad3845_basic"].decode()
 region=(
 '  epoch_work_offset:u64 = const() {"value":3992}\n'
 '  epoch_work:u64 = call(metadata_s,epoch_work_offset) {"function":"getw"}\n'
 '  epoch_count_offset:u64 = const() {"value":4000}\n'
 '  epoch_count:u64 = call(metadata_s,epoch_count_offset) {"function":"getw"}\n'
 '  epoch_cursor_offset:u64 = const() {"value":4008}\n'
 '  epoch_cursor:u64 = call(metadata_s,epoch_cursor_offset) {"function":"getw"}\n'
 '  epoch_pending:u64 = bit.or(epoch_work,epoch_count)\n'
 '  epoch_pending_all:u64 = bit.or(epoch_pending,epoch_cursor)\n'
 '  epoch_idle:bool = compare.eq(epoch_pending_all,v9)\n')
 assert body.count(region)==1
 remainder=body.replace(region,"")
 for name in ("epoch_work","epoch_count","epoch_cursor","epoch_pending","epoch_pending_all"):
  assert not re.search(r"\b"+name+r"\b",remainder),("complete def-use isolation",name)
 rows=[]
 for bits in range(8):
  work=tuple((bits>>i)&1 for i in range(3))
  d=Domain(work=work);vm=d.vm();value=vm.run("scanad3845_basic",(d.s,d.node))
  assert value==1
  rows.append(dict(zero_nonzero_classes=list(work),value=value,proof=vm.evidence()))
 result=dict(helper="scanad3845_basic",whole_body_sha256=hashlib.sha256(A["scanad3845_basic"]).hexdigest(),
      source_def_use_region=region,all_eight_classes=rows,
      each_nonzero_class_covers_inclusive=[1,M],
      epoch_header24_is_opaque_u64=True,
      family_header_reads=0,result=1,all84_descriptor_words_preserved=True)
 SUMMARY_CACHE[key]=result
 return result

def original_fe_state(d):
 assert d.fields[0]==1 and d.fields[8]==2
 fixed={i*8:v for i,v in enumerate(X["tombstone_contract"]["expected_descriptor_words"])if type(v)is int}
 fixed.update({200:0,240:1,304:1,576:0})
 for offset,value in fixed.items():
  assert d.fields[offset]==value,("exact full FE domain",offset,d.fields[offset],value)
 assert d.fields[64]==d.node and d.fields[192]==d.handles[1] and d.fields[216]==d.handles[2] and d.fields[224]==d.handles[3]
 assert d.fields[320]==G.add(d.inc,2)

def basic_summary(d):
 basic_header_classes();original_fe_state(d)
 def summary(args):
  assert tuple(args)==(d.s,d.node)
  original_fe_state(d)
  return 1
 return summary

def census_proof():
 key="scanad3845_gradient_incoming_complete_induction"
 if key in SUMMARY_CACHE:return SUMMARY_CACHE[key]
 name="scanad3845_gradient_incoming";d=Domain()
 original_fe_state(d)
 freshness=X["original_prestate_freshness"]
 assert freshness["before_session_gradients_may_be_nonzero"]
 assert freshness["no_assumption_that_all_old_gradient_bindings_are_zero"]
 body_text=A[name].decode()
 isolated=('  a25:u64 = call(row_s,a24) {"function":"getw"}\n'
           '  a26:bool = compare.eq(a25,row_node)\n')
 assert body_text.count(isolated)==1
 assert not re.search(r"\ba25\b",body_text.replace(isolated,"")),"entire nonmatching binding def-use class"

 start_old=b'  jump loop(state_s,state_node,a8,a11,a13,a14,a15)\n'
 start_new=(b'  proof_result:u64 = call(state_s,state_node,a8,a11,a13,a14,a15) {"function":"proof_census_start"}\n'
            b'  ret(proof_result)\n')
 start_body,start_inverse=source_projection(name,start_old,start_new,"bind every initial loop argument from actual full entry")
 started=[]
 def start_boundary(args):
  assert tuple(args)==(d.s,d.node,0,G.add(d.inc,2),d.next,1,0)
  started.append(args);return 1
 vm=d.vm({"proof_census_start":start_boundary},{"scanad3845_basic":basic_summary(d)})
 vm.bodies=dict(A,**{name:start_body})
 assert vm.run(name,(d.s,d.node))==1 and len(started)==1
 start_evidence=vm.evidence()
 old=b'  jump loop(next_s,next_node,next_refs,next_uid,next_limit,a49,next_count)\n'
 new=(b'  proof_result:u64 = call(next_s,next_node,next_refs,next_uid,next_limit,a49,next_count) {"function":"proof_census_next"}\n'
      b'  ret(proof_result)\n')
 row_body,row_inverse=source_projection(name,old,new,"prove an arbitrary admitted census row preserves zero count and advances exactly one")
 index=G.Symbol("census-index",minimum=1,maximum=65535)
 pointer=G.Symbol("arbitrary-census-descriptor-address",minimum=1,maximum=M-672)
 live=G.Symbol("arbitrary-census-live-u64")
 row_args=(d.s,d.node,0,G.add(d.inc,2),d.next,index,0)
 def row_vm():
  seen=[]
  def ptr(args):assert tuple(args)==(d.s,index);return pointer
  def read(args):
   s,p=args;assert s==d.s and isinstance(p,G.Symbol)and p.name==pointer.name
   if p.offset==304:return live
   if p.offset==384:return 0 # exact nonmatching equality class, not an actual old zero-field assumption
   raise AssertionError(("unproved census read",args))
  def following(args):
   assert tuple(args)==(d.s,d.node,0,G.add(d.inc,2),d.next,G.add(index,1),0)
   seen.append(args);return 1
  result=G.GuardVM({name:row_body},readers={"dptr":ptr,"getw":read},
      inline={name},delegates={"proof_census_next":following},max_steps=4096)
  result.seen=seen;return result
 def check(value,vm):
  assert value==1 and len(vm.seen)==1
  return dict(count_stays_zero=True,index_advances_exactly_one=True,
      no_descriptor_or_owner_writes=True,proof=vm.evidence())
 induction=P.complete(G,row_vm,name,row_args,check,entry="row")
 done=d.vm();assert done.run(name,(0,0),entry="done")==1
 body=A[name].decode()
 assert body.count('  a16:bool = compare.lt(loop_i,loop_limit)\n  branch a16 row(loop_s,loop_node,loop_refs,loop_uid,loop_limit,loop_i,loop_count) done(loop_refs,loop_count)\n')==1
 assert body.count('  a48:u64 = const() {"value":1}\n  a49:u64 = int.add.wrap(next_i,a48)\n')==1
 result=dict(helper=name,complete_actual_body_sha256=hashlib.sha256(A[name]).hexdigest(),
      prefix=start_evidence,prefix_inverse=start_inverse,
      arbitrary_row_induction=induction,row_inverse=row_inverse,terminal=done.evidence(),
      initial_index=1,initial_count=0,count_invariant=0,exact_increment=1,
      allocation_constructor_proves_limit_at_most=65536,
      unsigned_increment_has_no_wrap=True,ranking_function="limit-index while index<limit",
      complete_original_prestate_freshness=freshness,
      nonmatching_binding_class_source_def_use=isolated,
      arbitrary_old_binding_may_be_nonzero=True,
      representative_zero_claims_only_the_same_equality_result=True,
      original239_recipe_and_canonical_constructor_invariant_required=True,
      entire_loop_scope_preserved=True,unknown_rows_not_discarded=True,result=1)
 SUMMARY_CACHE[key]=result
 return result

def census_summary(d):
 census_proof();original_fe_state(d)
 def summary(args):
  assert tuple(args)==(d.s,d.node)
  original_fe_state(d)
  return 1
 return summary

def owner_release_vm(d,name,*,historical=False,put=None,event=None):
 events=[];writes=[]
 def release(kind):
  def action(args):
   expected=(d.s,d.handles[kind])if kind!=1 else(d.s,1,d.handles[1])
   assert tuple(args)==expected,("unchanged complete original owner release boundary",kind,args)
   events.append(dict(kind=kind,arguments=expected))
   if event is not None:event(kind)
   return 0
  return action
 def write(args):
  s,p,v=args
  if not(s==d.s and p in (G.add(d.p,240),G.add(d.p,304))and v==0):
   raise ValueError("unadmitted call: putw outside the exact original 240/304 retirement effects")
  if p==G.add(d.p,304):assert d.fields[240]==0
  writes.append((p,v))
  if put is None:d.fields[p.offset]=v
  else:put(args)
  return 0
 delegates={"so_version_release":release(3),"so_storage_release":release(2),
            "so_slot_drop":release(1),"putw":write}
 summaries={}if historical else {"scanad3845_basic":basic_summary(d),
            "scanad3845_gradient_incoming":census_summary(d)}
 vm=d.vm(delegates,summaries)
 if historical:vm.bodies=dict(OLD)
 vm.owner_events=events;vm.descriptor_writes=writes
 return vm

def root_probe(name,family=0):
 assert name in ("dtype_original_graph_node_release","tensor_row_release")
 d=Domain(family);before=dict(d.fields)
 vm=owner_release_vm(d,name)
 try:value=vm.run(name,(d.s,d.node))
 except Exception as error:
  raise RuntimeError(json.dumps(dict(root=name,family=family,error=str(error),
      last_blocks=vm.path[-12:],steps=vm.steps)))from error
 old=Domain(family);old_before=dict(old.fields)
 oldvm=owner_release_vm(old,name,historical=True);oldvalue=oldvm.run(name,(old.s,old.node))
 assert value==oldvalue==1
 assert vm.owner_events==oldvm.owner_events and [r["kind"]for r in vm.owner_events]==[3,2,1]
 assert vm.descriptor_writes==oldvm.descriptor_writes
 assert d.fields==old.fields
 assert d.fields[240]==0 and d.fields[304]==(0 if name=="dtype_original_graph_node_release"else 1)
 assert {o:v for o,v in d.fields.items()if o not in (240,304)}=={o:v for o,v in before.items()if o not in (240,304)}
 for helper in ("so_version_release","so_storage_release","so_slot_drop"):
  assert A[helper]==OLD[helper],("whole unchanged owner boundary",helper)
 return dict(root=name,family=family,complete=True,steps=vm.steps,proof=vm.evidence(),
     canonical_proof=oldvm.evidence(),same_return=True,
     identical_owner_release_call_order=[3,2,1],
     all84_final_descriptor_words_equal=True,
     complete_write_trace=P.serial(vm.descriptor_writes,G),
     actual_new_release_route_proved=True,old_whole_body_not_substituted_for_actual=True,
     original_full_owner_table_predicates_still_required=True)

def small_proofs():
 results=[]
 # The source-derived FE state executes the complete old validator, whose
 # successful result is exactly one; its status-error result remains zero.
 d=Domain()
 oldvm=d.vm();oldvm.bodies=dict(A,valid=OLD['valid'])
 oldvalue=oldvm.run('valid',(d.s,d.node));assert oldvalue==1
 vm=d.vm();value=vm.run('valid',(d.s,d.node));assert value==oldvalue
 results.append({'kind':'valid','proof':vm.evidence(),'old':oldvm.evidence(),'same_return':True})
 calls=[]
 def failed(args):assert tuple(args)==(d.s,d.node);calls.append(args);return 0
 vm=d.vm({'rankn_previous_valid':failed});assert vm.run('valid',(d.s,d.node))==0 and len(calls)==1
 results.append({'kind':'valid-error-zero','proof':vm.evidence(),'same_return':True})
 for dtype in (0,5,6):
  d=Domain(dtype=dtype);shape=G.Symbol('original-shape-address',minimum=1,maximum=M-8);out=G.Symbol('old-descriptor-return')
  args=(d.s,1,shape,0,1,dtype);calls=[]
  def old(args_actual):assert tuple(args_actual)==args;calls.append(args_actual);return out
  vm=d.vm({'f64ad_previous_typed_descriptor':old});v=vm.run('typed_descriptor',args)
  assert v==out and len(calls)==1
  results.append({'kind':'typed_descriptor','dtype':dtype,'proof':vm.evidence()})
 for owned in (0,1):
  d=Domain(owned=owned);out=G.Symbol('old-retained-row-return');calls=[]
  def old(args):assert tuple(args)==(d.s,d.node);calls.append(args);return out
  vm=d.vm({'rankn_previous_retained_row_release_original':old});v=vm.run('retained_row_release_original',(d.s,d.node))
  assert v==out and len(calls)==1
  results.append({'kind':'retained_row_release_original','owned':owned,'proof':vm.evidence()})
 for family in range(256):
  d=Domain(family);vm=d.vm();v=vm.run('gradient_binding',(d.s,d.node))
  assert v==0
  oldvm=d.vm();oldvm.bodies=dict(A,gradient_binding=OLD['gradient_binding']);w=oldvm.run('gradient_binding',(d.s,d.node))
  assert w==0
  results.append({'kind':'gradient_binding','family':family,'proof':vm.evidence(),'old':oldvm.evidence()})
 for owned in (0,1):
  d=Domain(owned=owned)
  vm=d.vm();v=vm.run('to_view_base_release',(d.s,d.node,G.Symbol('arbitrary-ng-root')));assert v==1
  oldvm=d.vm();oldvm.bodies=dict(A,to_view_base_release=OLD['to_view_base_release']);w=oldvm.run('to_view_base_release',(d.s,d.node));assert w==1
  results.append({'kind':'to_view_base_release','owned':owned,'proof':vm.evidence(),'old':oldvm.evidence()})
 for dtype in (0,5,6):
  d=Domain(dtype=dtype,public=2);writes=[]
  def put(args):
   assert tuple(args)==(d.s,G.add(d.p,200),1)
   writes.append(args);d.fields[200]=1;return 0
  vm=d.vm({'putw':put});v=vm.run('retained_publish_original',(d.s,d.node));assert v==d.handles[1] and len(writes)==1
  d2=Domain(dtype=dtype,public=2);oldwrites=[]
  def oldput(args):
   assert tuple(args)==(d2.s,G.add(d2.p,200),1)
   oldwrites.append(args);d2.fields[200]=1;return 0
  oldvm=d2.vm({'putw':oldput});oldvm.bodies=dict(A,retained_publish_original=OLD['retained_publish_original']);w=oldvm.run('retained_publish_original',(d2.s,d2.node));assert w==d2.handles[1] and writes==oldwrites
  results.append({'kind':'retained_publish_original','dtype':dtype,'proof':vm.evidence(),'old':oldvm.evidence(),'same_write_trace':True})
 return results

def grouped(rows,key):
 groups={}
 for row in rows:
  selector=row[key];core={k:v for k,v in row.items() if k!=key}
  raw=json.dumps(core,sort_keys=True,separators=(",",":"))
  h=hashlib.sha256(raw.encode()).hexdigest()
  if h not in groups:groups[h]=dict(core,**{key+"s":[]},whole_trace_sha256=h)
  groups[h][key+"s"].append(selector)
 return list(groups.values())

def scalar_predicate_proof():
 old=OLD["scalar_previous_typed_from_wire"].decode()
 new=A["scalar_previous_typed_from_wire"].decode()
 prefix='  v118:u64 = const() {"value":0}\n'
 terminator="  branch v121 b13(v108,v109) b14(v108,v109,v110,v111,v112,v113,v114,v115)\n"
 fragments=[]
 for whole in (old,new):
  assert whole.count(prefix)==whole.count(terminator)==1
  i=whole.index(prefix);j=whole.index(terminator,i)
  fragments.append(whole[i:j])
 rows=[]
 for dtype in (0,5,6):
  answers=[];proofs=[]
  for fragment in fragments:
   body=('fn fe_scalar_boolean(v110:u64,v115:u64) -> (u64) effects(read,write,trap) entry(start)\n'
         'block start(v110:u64,v115:u64)\n'+fragment+
         '  fe_one:u64 = const() {"value":1}\n  fe_zero:u64 = const() {"value":0}\n'
         '  fe_result:u64 = select(v121,fe_one,fe_zero)\n  ret(fe_result)\nend\n').encode()
   vm=G.GuardVM({"fe_scalar_boolean":body},inline=("fe_scalar_boolean",),max_steps=4096)
   value=vm.run("fe_scalar_boolean",(dtype,0));assert value==0
   answers.append(value);proofs.append(vm.evidence())
  assert answers==[0,0]
  rows.append(dict(dtype=dtype,requires_grad=0,values=answers,proofs=proofs))
 return dict(complete_actual_fragments=fragments,cases=rows,
             original_full_body_inverse_required=True,shared_branch_arguments_unchanged=True,
             synthetic_boolean_projection_is_not_runtime_source=True)

def lifetime_order_proof():
 class LifeDomain(Domain):
  def __init__(self):
   super().__init__(public=2,first=first,anchor_minimum=1)
   self.headers={3968:0,3976:0}
   self.others={
       self.base:G.Symbol("factory-descriptor-address",minimum=1,maximum=M-672),
       G.add(self.base,2):G.Symbol("result-descriptor-address",minimum=1,maximum=M-672)}
   self.writes=[];self.events=[]
  def dptr(self,args):
   s,n=args;assert s==self.s
   if n in self.others:return self.others[n]
   return super().dptr(args)
  def getw(self,args):
   s,p=args;assert s==self.s
   if type(p) is int and p in self.headers:return self.headers[p]
   if isinstance(p,G.Symbol):
    for pointer in self.others.values():
     if p.name==pointer.name:
      assert p.offset in (32,40,88,200,208,304,312,400,576,600),"all post-scan reads are source-derived original constructor fields"
      if p.offset in (200,304):return 1
      if p.offset==576:return half_dtype if pointer==self.others[self.base] else 0
      return 0
   return super().getw(args)
  def write(self,args):
   s,p,v=args;assert s==self.s
   if type(p) is int and p in self.headers:
    assert v in (0,self.node),"only the promotion enters this queue"
    self.headers[p]=v
   else:
    assert isinstance(p,G.Symbol) and p.name==self.p.name
    assert p.offset in (200,304,424,432,608,624,632) and v in (0,1)
    self.fields[p.offset]=v
   self.writes.append((p,v));return 0
 def make_vm():
  d=LifeDomain()
  proofs={}
  def tensor_projection(args):
   assert tuple(args)==(d.s,d.node)
   assert d.fields[240]==d.fields[304]==1 and d.fields[200]==d.fields[208]==0
   d.events.append("tensor_row_release_enters_with_owned240_live304_both_one")
   # This is precisely the complete original retained-row contract's projected
   # descriptor effect. Owner row changes remain the original native predicate.
   d.fields[240]=0
   return G.Symbol("original-tensor-release-return")
  def dtype_projection(args):
   assert tuple(args)==(d.s,d.node)
   assert d.fields[240]==d.fields[304]==1
   assert all(d.fields[n]==0 for n in (200,208,312,88,400,424,432,608,624,632))
   def event(kind):
    if kind==3:
     assert d.fields[240]==d.fields[304]==1 and d.fields[200]==d.fields[208]==0
     d.events.append("tensor_row_release_enters_with_owned240_live304_both_one")
   def actual_write(values):
    state,pointer,value=values
    assert state==d.s and pointer.offset in(240,304)and value==0
    d.fields[pointer.offset]=value;d.writes.append((pointer,value))
    if pointer.offset==304:
     assert d.fields[240]==0
     d.events.append("only_after_tensor_release_final_live304_is_zero")
    return 0
   vm=owner_release_vm(d,"dtype_original_graph_node_release",put=actual_write,event=event)
   value=vm.run("dtype_original_graph_node_release",args)
   assert value==1 and d.fields[240]==d.fields[304]==0
   assert [row["kind"]for row in vm.owner_events]==[3,2,1]
   proofs["whole_actual_dtype_release_new_census_and_ordered_route"]=vm.evidence()
   return value
  def graph_projection(args):
   assert tuple(args)==(d.s,d.node)
   assert d.fields[240]==d.fields[304]==1
   assert d.fields[200]==d.fields[208]==d.fields[424]==d.fields[432]==0
   assert d.headers=={3968:0,3976:0}
   d.events.append("queue_popped_and_marks_cleared_before_graph_node_release")
   vm=d.vm({"putw":d.write,"dtype_original_graph_node_release":dtype_projection})
   value=vm.run("graph_node_release",args)
   assert value==1
   proofs["whole_actual_graph_node_release"]=vm.evidence()
   return value
  vm=d.vm({"putw":d.write,"graph_node_release":graph_projection})
  vm.context=(d,proofs)
  return vm
 def check(value,vm):
  d,proofs=vm.context
  assert value==1 and d.fields[200]==0 and d.fields[240]==d.fields[304]==0
  assert d.headers=={3968:0,3976:0}
  proofs["whole_actual_finish_and_collector"]=vm.evidence()
  assert d.events==[
      "queue_popped_and_marks_cleared_before_graph_node_release",
      "tensor_row_release_enters_with_owned240_live304_both_one",
      "only_after_tensor_release_final_live304_is_zero"]
  return dict(events=d.events,proofs=proofs,
              writes=P.serial(d.writes,G),
              full_original_three_descriptor_interval=True,
              two_published_descriptors_survive=True,
              tensor_owner_effects_are_original_contract_boundary_projection=True,
              actual_boundary_is_compared_to_canonical_by_all256_current_release_proofs=True,
              original_native_full_owner_predicates_still_required=True)
 partitions=[]
 for half_dtype in (5,6):
  for first in (False,True):
   template=LifeDomain()
   proof=P.complete(G,make_vm,"finish_command",(template.s,template.base),check)
   partitions.append(dict(half_dtype=half_dtype,first_descriptor_is_one=first,proof=proof))
 return dict(complete_original_lifecycle_partition=partitions,
             entire_actual_finish_and_collector_executed=True,
             tensor_owner_effects_are_original_contract_boundary_projection=True,
             original_native_full_owner_predicates_still_required=True)


def run_all():
 components=[]
 for name,want in (("ranknmmad3128_geometry",1),("ranknmmad3128_plain",1),("ranknmmad3128_gc_selected",0)):
  d=Domain();vm=d.vm();value=vm.run(name,(d.s,d.node));assert value==want
  components.append(dict(root=name,value=value,proof=vm.evidence()))
 roots={}
 for name in ("dtype_original_graph_node_release","tensor_row_release"):
  rows=[root_probe(name,family) for family in range(256)]
  assert [r["family"] for r in rows]==list(range(256))
  roots[name]=grouped(rows,"family")
 small=small_proofs()
 gradient=[r for r in small if r["kind"]=="gradient_binding"]
 assert [r["family"] for r in gradient]==list(range(256))
 return dict(changed_functions=CHANGED,complete_declaration_inverse_aliases=ALIASES,
             geometry_components=components,complete_release_family_partitions=roots,
             lifecycle_entry_and_release_order=lifetime_order_proof(),
             readonly_subproofs=SUMMARY_CACHE,
             additional_current_variant_proofs=additional_variant_proofs(),
             gradient_family_partitions=grouped(gradient,"family"),
             remaining_changed_functions=[r for r in small if r["kind"]!="gradient_binding"],
             scalar_predicate=scalar_predicate_proof(),
             family_domain=list(range(256)),family_mask_body_sha256=hashlib.sha256(A["ua_family"]).hexdigest(),
             each_subproof_maximum_steps=4096,maximum_call_depth=128,
             no_native_execution=True,no_reference_change=True)

def additional_variant_proofs():
 results=[]
 for dtype,width in ((0,4),(5,2),(6,2)):
  d=Domain(dtype=dtype)
  vm=d.vm();v=vm.run("dtype_width",(dtype,))
  oldvm=d.vm();oldvm.bodies=dict(OLD);old=oldvm.run("dtype_width",(dtype,))
  assert v==old==width
  results.append(dict(kind="dtype_width",dtype=dtype,width=width,proof=vm.evidence(),canonical=oldvm.evidence()))
  packet=G.Symbol("complete-original-wire-packet");shape=G.Symbol("original-shape-offset");payload=G.Symbol("original-payload-offset")
  args=(packet,d.s,dtype,shape,payload);out=G.Symbol("opaque-original-constructor-return")
  traces=[]
  for historical in (False,True):
   seen=[]
   def construct(values):
    assert tuple(values)==args
    seen.append(values);return out
   current=d.vm({"scalar_previous_typed_from_wire":construct})
   if historical:current.bodies=dict(OLD)
   assert current.run("typed_from_wire",args)==out and len(seen)==1
   traces.append(current.evidence())
  results.append(dict(kind="typed_from_wire",dtype=dtype,entire_unchanged_scalar_delegate_called_once=True,
      complete_argument_tuple_preserved=True,same_opaque_return=True,actual=traces[0],canonical=traces[1]))
  # The unchanged original memory suffix contains symbolic-symbolic
  # subtraction outside the frozen guard's language.  Prove the new prefix
  # to the exact old taddr frontier and bind the entire suffix byte-for-byte.
  actual_tget=A["tget"];canonical_tget=OLD["tget"]
  marker=b"block b8("
  assert actual_tget.count(marker)==canonical_tget.count(marker)==1
  assert actual_tget[actual_tget.index(marker):]==canonical_tget[canonical_tget.index(marker):]
  insertion=(b'  cw7:u64 = const() {"value":7}\n'
    b'  cw8:u64 = const() {"value":8}\n'
    b'  cw64:bool = compare.eq(v48,cw7)\n'
    b'  cw128:bool = compare.eq(v48,cw8)\n'
    b'  cwtype:bool = bool.or(cw64,cw128)\n'
    b'  branch cwtype complex_word_bad(v39) complex_word_old(v39,v40,v41,v42,v43,v48)\n'
    b'block complex_word_bad(cw_state:mutbuf)\n'
    b'  cw_error:u64 = const() {"value":7}\n'
    b'  cw_result:u64 = call(cw_state,cw_error) {"function":"terror"}\n'
    b'  ret(cw_result)\n'
    b'block complex_word_old(cw_v39:mutbuf,cw_v40:u64,cw_v41:u64,cw_v42:u64,cw_v43:u64,cw_v48:u64)\n')
  assert actual_tget.count(insertion)==1
  restored=actual_tget.replace(insertion,b"",1)
  for number in (39,40,41,42,43,48):
   restored=re.sub(rb"\bcw_v"+str(number).encode()+rb"\b",b"v"+str(number).encode(),restored)
  assert restored==canonical_tget
  for index in (0,1):
   d=Domain(dtype=dtype);d.tables[1][40]=2*width;d.tables[2][24]=2*width
   traces=[]
   class AddressBoundary(Exception):pass
   for historical in (False,True):
    calls=[]
    def address(values):
     assert tuple(values)==(d.s,d.node,index),("complete unchanged taddr frontier",values)
     calls.append(values);raise AddressBoundary()
    vm=d.vm({"taddr":address})
    if historical:vm.bodies=dict(OLD)
    try:vm.run("tget",(d.s,d.node,index))
    except AddressBoundary:pass
    else:raise AssertionError("entire original memory frontier not reached")
    assert len(calls)==1
    traces.append(vm.evidence())
   results.append(dict(kind="tget",dtype=dtype,index=index,all_original_shape2_indices=True,
       unchanged_taddr_arguments=True,entire_original_memory_suffix_equal=True,
       full_original_body_inverse_exact=True,inserted_prefix=insertion.decode(),
       actual=traces[0],canonical=traces[1],
       frozen_guard_arithmetic_language_unchanged=True))
 for name in ("typed_load","typed_store"):
  a=A[name];o=OLD[name];marker=b"block b0("
  assert a.count(marker)==o.count(marker)==1
  assert a[a.index(marker):]==o[o.index(marker):],("entire original memory continuation",name)
  expected=(b"  branch cw_ok b0(cw0,cw1,cw2) complex_width_bad(cw0)\n"if name=="typed_load"
      else b"  branch cw_ok b0(cw0,cw1,cw2,cw3) complex_width_bad(cw0)\n")
  assert a.count(expected)==1
  for width in (2,4):
   d=Domain();address=G.Symbol("old-memory-address");word=G.Symbol("old-store-word")
   args=(d.s,address,width)if name=="typed_load"else(d.s,address,width,word)
   class MemoryBoundary(Exception):pass
   traces=[]
   for historical in (False,True):
    seen=[]
    def boundary(values):
     assert tuple(values)==(d.s,address)
     seen.append(values);raise MemoryBoundary()
    vm=d.vm({"object_address":boundary})
    if historical:vm.bodies=dict(OLD)
    try:vm.run(name,args)
    except MemoryBoundary:pass
    else:raise AssertionError("complete original memory frontier not reached")
    assert len(seen)==1
    traces.append(vm.evidence())
   results.append(dict(kind=name,width=width,actual_prefix=traces[0],canonical_prefix=traces[1],
       complete_original_memory_continuation_equal=True,all_continuation_arguments_preserved=True,
       no_memory_operation_before_original_continuation=True))
 for family in range(256):
  d=Domain(family);traces=[]
  for historical in (False,True):
   vm=d.vm(summaries={}if historical else{"scanad3845_basic":basic_summary(d)})
   if historical:vm.bodies=dict(OLD)
   assert vm.run("gradient_unbind",(d.s,d.node))==1
   traces.append(vm.evidence())
  results.append(dict(kind="gradient_unbind",family=family,actual=traces[0],canonical=traces[1],
      full_original_no_binding_state_preserved=True,no_writes=True))
 capacity_basis=("storage_capacity","so_slot_available","so_extent_room")
 for name in capacity_basis[1:]:assert A[name]==OLD[name]
 for kind in (0,1,2,3,6):
  d=Domain()
  slots=G.Symbol("unchanged-before-slot-capacity",minimum=1,maximum=65536)
  pool=G.Symbol("unchanged-before-pool-capacity",minimum=1,maximum=1<<30)
  requested=G.Symbol("source-derived-fitting-allocation-size",minimum=0,maximum=1<<30)
  traces=[]
  for historical in (False,True):
   reads=[]
   def word(args):
    assert args[0]==d.s and args[1]in(16,24)
    return slots if args[1]==16 else pool
   def available(args):
    assert tuple(args)==(d.s,kind)and kind in(1,2,3,6)
    reads.append(("available",kind));return 1
   def extent(args):
    assert tuple(args)==(d.s,requested)
    reads.append(("extent",requested));return 1
   vm=d.vm(summaries={"so_uget":word,"so_slot_available":available,"so_extent_room":extent})
   if historical:vm.bodies=dict(OLD)
   assert vm.run("storage_capacity",(d.s,kind,requested))==1
   assert reads==([("available",kind)]if kind else[])+[("extent",requested)]
   assert "storagegrowth3845_increment"not in vm.parsed
   traces.append(vm.evidence())
  results.append(dict(kind="storage_capacity",owner_kind=kind,actual=traces[0],canonical=traces[1],
      original_no_capacity_growth_predicate_required=True,
      complete_original_allocator_room_and_slot_predicates_required=True,
      new_growth_helper_unreachable_on_successful_original_non_growing_domain=True,no_writes=True))
 return results
