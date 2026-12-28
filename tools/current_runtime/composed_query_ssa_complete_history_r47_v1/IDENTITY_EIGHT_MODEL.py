"""Execute exact HIA routing over the eight recorded Owner buffers.
This model stops at the existing numerical continuation or original error call.
It does not execute the native image or claim gradient execution qualification.
"""
import hashlib,json,lzma,re
MASK=(1<<64)-1
NAME="half_view_direct_backward_selected_r47_v1"
CONTINUATIONS={"normalization_cast_direct_r46_v1","normalization_cast_command_execute_r46_v1","normalization_cast_seed_r46_v1"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
class Reached(Exception):
 def __init__(self,name,args):self.name=name;self.values=list(args)
def verify(M,runtime,spec,records,read):
 fn={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S)}
 need(len(fn)==4453,"complete original function population")
 original=dict(fn);candidate=dict(fn)
 for name,item in spec["functions"].items():
  need(original[name]==item["before"]["whole_utf8"] and pin(original[name].encode())=={k:item["before"][k]for k in("bytes","sha256")},"full original body "+name)
  s=original[name]
  for e in item["edits"]:
   need(s.count(e["before"])==1,"unique function edit");s=s.replace(e["before"],e["after"],1)
  need(s==item["after"]["whole_utf8"] and pin(s.encode())=={k:item["after"][k]for k in("bytes","sha256")},"whole candidate body")
  candidate[name]=s
  for e in reversed(item["edits"]):
   need(s.count(e["after"])==1,"unique reverse edit");s=s.replace(e["after"],e["before"],1)
  need(s==original[name],"whole function reverse")
 need(NAME not in candidate and spec["new_function"]["name"]==NAME,"one fresh helper")
 helper=spec["new_function"]["whole_utf8"]
 need(pin(helper.encode())=={k:spec["new_function"][k]for k in("bytes","sha256")},"whole helper identity")
 candidate[NAME]=helper
 calls=set(re.findall(r'\{"function":"(\w+)"\}',helper))
 need(calls=={"dptr","getw"},"read-only primitive helper closure")
 need(not any(x in helper for x in("buffer.store","atomic.","alloc(","free(")),"no helper writes or allocation")
 controls=[];executed=set();actual_rows=[]
 class RouteVM(M.VM):
  def __init__(self,functions,raw,oracle=None):
   super().__init__(functions,raw);self.oracle=oracle
  def call(self,name,args):
   if name in CONTINUATIONS or name=="terror":raise Reached(name,args)
   if self.oracle is not None and name=="normalization_cast_graph_r46_v1":
    self.calls[name]=self.calls.get(name,0)+1;return self.oracle
   return super().call(name,args)
 def trial(label,functions,raw,target,args,expected,mutate=None,oracle=None):
  v=RouteVM(functions,raw,oracle)
  if mutate is not None:mutate(v)
  snap=bytes(v.memory)
  try:outcome=dict(return_value=v.call(target,args))
  except Reached as e:outcome=dict(continuation=e.name,arguments=e.values)
  need(outcome==expected,label+" got "+str(outcome)+" expected "+str(expected))
  need(bytes(v.memory)==snap,"routing model never changes state: "+label)
  executed.update(v.calls)
  controls.append(dict(name=label,target=target,expected=expected,actual=outcome,steps=v.steps,reads=v.reads,calls=v.calls,oracle_graph=oracle))
  return outcome
 need(len(records)==8 and [r["case_id"]for r in records]==[2215,2218,2221,2224,2233,2236,2239,2242],"fixed original eight identities")
 for record in records:
  cid=record["case_id"];raw=lzma.decompress(read(record["owner_xz"]));cb=read(record["census"]);census=json.loads(cb)
  need(pin(raw)==record["owner_decoded"],"complete actual raw owner identity")
  base=M.VM(original,raw)
  need(base.end==census["next_node"] and base.slots==census["slots"],"actual raw header")
  tables={}
  for kind in range(1,9):
   live={}
   for slot in range(1,base.slots+1):
    at=128+((kind-1)*base.slots+slot-1)*64
    words=[base.get(at+8*i,True)for i in range(8)]
    if words[1]==1:live[str((words[0]<<32)|(kind<<24)|slot)]=words
   tables[str(kind)]=live
  nodes={}
  for node in range(1,base.end):
   pointer=base.node_pointer(node);words=[base.get(pointer+8*i)for i in range(84)]
   if words[38]==1:nodes[str(node)]=words
  need(tables==census["all_eight_live_tables"] and nodes==census["all_live_descriptors84"],"all eight tables and every live84 descriptor")
  views=[int(n)for n,w in nodes.items()if w[5]==44 and w[72]in(5,6)]
  need(len(views)==1,"unique actual half view")
  node=views[0];p=base.node_pointer(node);words=nodes[str(node)];parent=words[6]
  seed=[int(n)for n,w in nodes.items()if w[5]==0 and w[4]==0 and w[72]==words[72] and w[0]==words[0] and w[1]==words[1]]
  need(len(seed)==1,"actual explicit seed")
  seed=seed[0];handle=words[24];seed_handle=nodes[str(seed)][24]
  actual_rows.append(dict(case_id=cid,node=node,parent=parent,seed=seed,handle=handle,seed_handle=seed_handle,rank=words[0],dtype=words[72],origin=words[22],raw_owner=pin(raw),census=pin(cb),all_tables_and_descriptors_exact=True))
  args=[1,node]
  trial(str(cid)+": original selector excludes cast-free view",original,raw,"normalization_cast_selected_r46_v1",args,dict(return_value=0))
  trial(str(cid)+": original complete graph accepts cast-free view",original,raw,"normalization_cast_graph_r46_v1",args,dict(return_value=1))
  trial(str(cid)+": candidate view domain",candidate,raw,NAME,args,dict(return_value=1))
  for retain in(0,1):
   direct=[1,node,seed_handle,retain]
   trial(str(cid)+": old direct fallback "+str(retain),original,raw,"normalization_cast_maybe_direct_r46_v1",direct,dict(return_value=2))
   trial(str(cid)+": new direct existing continuation "+str(retain),candidate,raw,"normalization_cast_maybe_direct_r46_v1",direct,dict(continuation="normalization_cast_direct_r46_v1",arguments=direct))
   partial=[1,2,0,handle,seed_handle,retain,1]
   trial(str(cid)+": old partial fallback "+str(retain),original,raw,"normalization_cast_maybe_partial_r46_v1",partial,dict(return_value=MASK))
   trial(str(cid)+": new partial existing continuation "+str(retain),candidate,raw,"normalization_cast_maybe_partial_r46_v1",partial,dict(continuation="normalization_cast_command_execute_r46_v1",arguments=[1,2,0,node,seed,retain]))
   backward=[1,node,seed,retain,0]
   trial(str(cid)+": old backward rejects cast-free graph "+str(retain),original,raw,"normalization_cast_backward_r46_v1",backward,dict(continuation="terror",arguments=[1,5]))
   trial(str(cid)+": new backward existing seed continuation "+str(retain),candidate,raw,"normalization_cast_backward_r46_v1",backward,dict(continuation="normalization_cast_seed_r46_v1",arguments=[1,node,seed]))
  for retain in(2,MASK):
   args=[1,node,seed,retain,0]
   for label,functions in(("old",original),("new",candidate)):
    trial(str(cid)+": unchanged invalid retain "+label+str(retain),functions,raw,"normalization_cast_backward_r46_v1",args,dict(continuation="terror",arguments=[1,4]))
  for bad in(0,base.end,base.end+1,MASK):
   trial(str(cid)+": outside descriptor range "+str(bad),candidate,raw,NAME,[1,bad],dict(return_value=0))
  mutations=[(0,x)for x in(5,6,64,MASK)]
  mutations += [(576,x)for x in range(18)if x not in(5,6)]
  mutations += [(40,x)for x in(0,6,10,16,17,20,21,43,48,63325,64162)]
  mutations += [(off,x)for off in(32,304,240)for x in(0,2,MASK)]
  for off,value in mutations:
   trial(str(cid)+": domain rejects "+str(off)+"="+str(value),candidate,raw,NAME,[1,node],dict(return_value=0),lambda v,off=off,value=value,p=p:v.word(p+off,value))
  for graph in(0,1,2,3,MASK):
   for selected in(0,1):
    mutate=None if selected else lambda v,p=p:v.word(p+576,4)
    expected=dict(continuation="normalization_cast_seed_r46_v1",arguments=[1,node,seed])if graph==2 or(graph==1 and selected)else dict(continuation="terror",arguments=[1,5])
    trial(str(cid)+": exhaustive graph return partition "+str(graph)+"/"+str(selected),candidate,raw,"normalization_cast_backward_r46_v1",[1,node,seed,0,0],expected,mutate,graph)
 # The old seed/copy/scatter/capture/accumulate/free routines remain whole bytes.
 preserved=["normalization_cast_seed_r46_v1","normalization_cast_step_r46_v1","normalization_cast_capture_r46_v1","normalization_cast_copy_r46_v1","normalization_cast_allocate_r46_v1","normalization_cast_view_backward_r46_v1","rankn_cast_ad_view_backward_r46_v1","rankn_cast_ad_low_scatter_r46_v1","rankn_cast_ad_low_scatter_valid_r46_v1","normalization_cast_permutation_r46_v1","normalization_cast_add_into_r46_v1","normalization_cast_add_word_r46_v1","normalization_cast_graph_r46_v1","normalization_cast_selected_r46_v1","normalization_cast_local_r46_v1","rankn_cast_ad_retire_gradient_r46_v1","normalization_cast_direct_r46_v1","normalization_cast_command_execute_r46_v1"]
 for name in preserved:need(original[name]==candidate[name],"whole original continuation unchanged "+name)
 return dict(schema="r47.half-view-identity-routing-source-model.v1",status="PASS_ORIGINAL_EIGHT_OWNER_ROUTING_SOURCE_MODEL",control_count=len(controls),actual_rows=actual_rows,controls=controls,
  all8_tables_and_every_live_descriptor_exact=True,existing_complete_graph_body_executed=True,
  numerical_continuations={n:dict(pin(original[n].encode()),whole_utf8=original[n])for n in preserved},
  executed_original_helpers={n:dict(pin(original[n].encode()),whole_utf8=original[n])for n in sorted(executed)if n in original and n not in spec["functions"]},
  primitives={n:dict(M.PRIMITIVES[n],whole_utf8=original[n])for n in M.PRIMITIVES},
  original_error_calls_are_control_boundaries=True,oracle_controls_are_explicit_graph_value_partitions=True,
  native_executed=False,Torch_executed=False,gradient_execution_qualification=None,source_gate_qualification=None)
