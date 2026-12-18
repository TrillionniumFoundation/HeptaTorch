"""Work-in-progress complete FE source-domain proof.  No native qualification."""
from pathlib import Path
import hashlib, json, re, sys
HERE=Path(__file__).resolve().parent
SOURCE_SHA="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
SUMMARY_CACHE={}
def configure(capture,canonical,guard,partition):
 global X,A,OLD,G,P,M,CHANGED,ALIASES,SUMMARY_CACHE
 X=capture;A={n:r["body"].encode() for n,r in X["actual"].items()}
 OLD=canonical;G=guard;P=partition;M=G.U64_MAX;SUMMARY_CACHE={}
 CHANGED=sorted(n for n in X["fe_names"] if n in OLD and A[n]!=OLD[n])
 assert CHANGED==["dtype_original_graph_node_release","gradient_binding","retained_publish_original","retained_row_release_original","scalar_previous_typed_from_wire","tensor_row_release","to_view_base_release","typed_descriptor","valid"]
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
 def __init__(self,family=0,dtype=0,public=0,owned=1,live=1):
  self.s=G.Symbol('runtime-state')
  self.anchor=G.Symbol('before-next-descriptor-minus-one',minimum=0,maximum=M-5)
  self.base=G.add(self.anchor,1)
  self.node=G.add(self.base,1);self.next=G.add(self.base,3)
  self.p=G.Symbol('descriptor-address',minimum=1,maximum=M-672)
  self.extent=G.Symbol('allocated-extent-offset',maximum=(1<<63)-17)
  self.inc=G.Symbol('before-incarnation',minimum=0,maximum=M-3)
  self.handles={k:G.Symbol('allocated-'+str(k)+'-handle',minimum=1) for k in (1,2,3)}
  self.rows={k:G.Symbol('allocated-'+str(k)+'-row',minimum=1,maximum=M-64) for k in (1,2,3)}
  self.family=family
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

def root_probe(name,family=0):
 d=Domain(family)
 stops={n:o for n,o in ALIASES.items() if o==name}
 out=G.Symbol('original-'+name+'-return')
 seen=[]
 def delegate(n):
  def f(args):
   assert tuple(args)==(d.s,d.node),('delegate argument preservation',n,args)
   seen.append(n);return out
  return f
 summary_evidence=[];summaries={}
 for helper in ('ranknmmad3128_gc_selected','f64binaryad_node_valid','unifiedhalf2876_selected','stridedchain2409_root_view_valid'):
  if helper not in SUMMARY_CACHE:
   subdomain=Domain();sub=subdomain.vm();result=sub.run(helper,(subdomain.s,subdomain.node))
   assert type(result) is int and result in (0,1)
   assert subdomain.header_family_reads==0,"shared subproof must not read the varying family header"
   SUMMARY_CACHE[helper]={'helper':helper,'result':result,'evidence':sub.evidence(),'family_header_reads':0}
  row=SUMMARY_CACHE[helper];result=row["result"]
  summary_evidence.append(helper)
  def summary(args,result=result):
   assert tuple(args)==(d.s,d.node),('summary scope',args)
   return result
  summaries[helper]=summary
 vm=d.vm({n:delegate(n) for n in stops},summaries)
 try:
  value=vm.run(name,(d.s,d.node))
 except Exception as e:
  raise RuntimeError(json.dumps({'root':name,'family':family,'error':str(e),'last_blocks':vm.path[-8:],'steps':vm.steps})) from e
 assert value==out and len(seen)==1,('one whole canonical delegate',value,seen)
 return {'root':name,'family':family,'stop':seen[0],'steps':vm.steps,'executed':sorted(vm.parsed),'calls':len(vm.calls),'complete':True,'summary_evidence':summary_evidence,'proof':vm.evidence()}

def small_proofs():
 results=[]
 # Old valid may return any u64, including error zero. The wrapper returns it.
 d=Domain();out=G.Symbol('old-valid-return')
 def make_valid():
  calls=[]
  def old(args):assert tuple(args)==(d.s,d.node);calls.append(args);return out
  vm=d.vm({'rankn_previous_valid':old});vm.boundary_calls=calls;return vm
 def check_valid(value,vm):
  assert value==out and len(vm.boundary_calls)==1
  return {'same_return':True,'one_old_call':True}
 results.append({'kind':'valid','proof':P.complete(G,make_valid,'valid',(d.s,d.node),check_valid)})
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
  vm=d.vm();v=vm.run('to_view_base_release',(d.s,d.node));assert v==1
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
   super().__init__(public=2)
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
      assert p.offset in (200,304),"published other descriptors are only read for root/live"
      return 1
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
   vm=d.vm({"putw":d.write,"tensor_row_release":tensor_projection})
   vm.bodies=dict(A,dtype_original_graph_node_release=OLD["dtype_original_graph_node_release"])
   value=vm.run("dtype_original_graph_node_release",args)
   assert value==1 and d.fields[240]==d.fields[304]==0
   proofs["whole_original_dtype_release"]=vm.evidence()
   d.events.append("only_after_tensor_release_final_live304_is_zero")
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
              old_boundary_is_connected_by_all256_current_prefix_proofs=True,
              original_native_full_owner_predicates_still_required=True)
 template=LifeDomain()
 proof=P.complete(G,make_vm,"finish_command",(template.s,template.base),check)
 return dict(complete_original_lifecycle_partition=proof,
             entire_original_finish_and_collector_executed=True,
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
             gradient_family_partitions=grouped(gradient,"family"),
             remaining_changed_functions=[r for r in small if r["kind"]!="gradient_binding"],
             scalar_predicate=scalar_predicate_proof(),
             family_domain=list(range(256)),family_mask_body_sha256=hashlib.sha256(A["ua_family"]).hexdigest(),
             each_subproof_maximum_steps=4096,maximum_call_depth=128,
             no_native_execution=True,no_reference_change=True)
