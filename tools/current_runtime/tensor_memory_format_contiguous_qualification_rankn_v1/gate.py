"""Complete fixed contiguous145 cases; shared unchanged by actual HIA and native producers."""
import itertools,json,struct
WIDTHS={0:4,1:1,2:8,4:8,5:2,6:2}
FILL_TWO={0:0x40000000,1:1,2:2,4:0x4000000000000000,5:0x4000,6:0x4000}
def need(v,m):
 if not v:raise AssertionError(m)
def layout_flags(shape,strides,numel):
 c=True;expected=1
 if numel:
  for n,s in zip(reversed(shape),reversed(strides)):
   if n!=1 and s!=expected:c=False
   expected*=n
 cl=len(shape)==4;expected=1
 if cl:
  for i in (1,3,2,0):
   if shape[i]!=1 and strides[i]!=expected:cl=False
   expected*=shape[i]
 return c,cl
def observe(ctx,s,token):
 w,prod=ctx["wire"],ctx["prod"];meta=prod.meta(w,s,token);raw,node=prod.physical(s,ctx["Memory"],token,meta)
 dtype,width,incarnation,leaf=struct.unpack("<4Q",s.run([(96,token,0)])[0]["payload"])
 need(dtype==node[72] and width==WIDTHS[dtype] and incarnation==node[40] and leaf==int(node[5]==0),"all public dtype/width/incarnation/leaf fields match complete owned descriptor")
 rank=meta["rank"];shape=meta["shape"][:rank];steps=meta["strides"][:rank];width=WIDTHS[node[72]]
 logical=b"".join(raw[meta["storage_offset"]+sum(a*b for a,b in zip(ix,steps))*width:meta["storage_offset"]+sum(a*b for a,b in zip(ix,steps))*width+width]for ix in itertools.product(*(range(n)for n in shape)))
 data=s.run([(98,token,0,meta["numel"])])[0]
 need(data["value"]==meta["numel"] and data["payload"]==logical,"all actual public logical words match complete owned Storage")
 need(node[51] in (0,1),"view flag is an actual boolean descriptor field")
 c,cl=layout_flags(shape,steps,meta["numel"])
 cap=dict(shape=shape,strides=steps,numel=meta["numel"],storage_offset=meta["storage_offset"],storage_bytes=meta["storage_bytes"],version=meta["version"],requires_grad=meta["requires_grad"],physical_hex=raw.hex(),logical_hex=logical.hex(),is_leaf=node[5]==0,is_view=bool(node[51]),base_is_none=node[83]==0,grad_fn=None if node[5]==0 else "CloneBackward0"if node[5]==17 else "UNEXPECTED:"+str(node[5]),contiguous=c,channels_last=cl)
 return cap,meta,node
def compare(actual,expected,label):
 need(set(actual)==set(expected),(label,"entire captured field census",sorted(actual),sorted(expected)))
 difference={k:dict(actual=actual[k],expected=expected[k])for k in actual if actual[k]!=expected[k]}
 need(not difference,(label,difference))
def create_view(ctx,s,dtype,shape,strides,offset,raw):
 w,prod=ctx["wire"],ctx["prod"];width=WIDTHS[dtype];need(len(raw)%width==0 and len(raw)>0,"complete nonempty physical root")
 root=prod.create(w,s,dtype,[len(raw)//width],raw,0)
 view=s.run([ctx["old"].view_packet(w,root,shape,strides,offset)])[0]["value"]
 return root,view
def execute(ctx,s,row):
 spec=row["spec"];w,prod=ctx["wire"],ctx["prod"];actual=dict(index=spec["index"],family=spec["family"],dtype=spec["dtype"],memory_format=spec["memory_format"],wire_format=spec["wire_format"],model_or_native=s.kind)
 baseline=ctx["life"].counts(s.owner(),ctx["Memory"]);root,temporary_view=create_view(ctx,s,spec["dtype"],spec["shape"],spec["strides"],spec["offset"],bytes.fromhex(spec["physical_hex"]))
 temporary_node=ctx["Memory"](s.owner()["bytes"]).node(temporary_view)
 value=s.run([(19,temporary_view)])[0]["value"]
 detached_node=ctx["Memory"](s.owner()["bytes"]).node(value)
 need(value!=temporary_view and detached_node[27:30]==temporary_node[27:30],"actual detach creates a distinct Tensor with shared Storage/Version and exact offset")
 s.run([(41,temporary_view)])
 if spec["requires_grad"]:need(s.run([(90,value,1)])[0]["value"]==value,"actual detached independent leaf")
 before,im,inode=observe(ctx,s,value);compare(before,row["before"],"complete input before method")
 need(inode[72]==spec["dtype"],"actual exact dtype");actual["before"]=before
 if row["status"]=="REJECTED":
  expected=7 if spec["memory_format"]=="none"else 1
  actual["rejection"]=s.reject([(145,value,spec["wire_format"])],expected)
  actual["status"]="REJECTED"
  if s.kind=="native":
   after,_,_=observe(ctx,s,value);compare(after,row["before"],"full input after native rejection")
   for token in (value,root):s.run([(41,token)])
   need(s.run([(53,)])[0]["value"]==1,"actual audit after rejected method and release")
   need(ctx["life"].counts(s.owner(),ctx["Memory"])==baseline,"all native object kinds back to baseline after refusal")
  return actual
 before_owner=s.owner()["bytes"];before_mem=ctx["Memory"](before_owner)
 y=s.run([(145,value,spec["wire_format"])])[0]["value"];obs,om,onode=observe(ctx,s,y);compare(obs,row["output"],"complete output")
 same=y==value
 need(same is row["same_tensor"],"exact same Tensor result identity")
 need((om["storage_id"]==im["storage_id"])is row["same_storage"],"exact storage identity")
 need((om["version_id"]==im["version_id"])is same,"identity preserves Version; copy owns a separate Version")
 if same:
  after_mem=ctx["Memory"](s.owner()["bytes"])
  need(after_mem.row(2,om["storage_id"])==before_mem.row(2,im["storage_id"]),"same Tensor reference adds no Storage owner")
  need(after_mem.row(3,om["version_id"])==before_mem.row(3,im["version_id"]),"same Tensor reference adds no Version owner")
  need(inode[25]==1 and onode[25]==((1<<32)|2),"one additional reference encoded exactly while temporary raw2 remains distinct")
 else:
  need(onode[25]==1,"new public copy has one public reference")
 need(s.run([(53,)])[0]["value"]==1,"complete Owner audit after method")
 current,_,_=observe(ctx,s,value);compare(current,row["before"],"all input fields unchanged after method")
 actual.update(status="SUCCESS",output=obs,same_tensor=same,same_storage=om["storage_id"]==im["storage_id"])
 gradients=[];seed_pair=None
 if spec["requires_grad"]:
  seed=row["seed"];seed_pair=create_view(ctx,s,0,seed["shape"],seed["strides"],seed["storage_offset"]//4,bytes.fromhex(seed["physical_hex"]));seed_root,g=seed_pair
  observed_seed,_,_=observe(ctx,s,g);compare(observed_seed,seed,"complete public seed")
  need(s.run([(29,y,g)])[0]["value"]==1,"first actual retained backward")
  gh=s.run([(91,value)])[0]["value"];need(gh!=0,"first actual owned public leaf gradient")
  first,_,_=observe(ctx,s,gh);compare(first,row["gradient_first"],"complete first leaf gradient")
  gradients.append(gh);actual["gradient_first"]=first
  need(s.run([(57,y,g,0)])[0]["value"]==1,"second actual consuming backward")
  gh2=s.run([(91,value)])[0]["value"];need(gh2!=0,"second actual owned public leaf gradient")
  second,_,_=observe(ctx,s,gh2);compare(second,row["gradient_second"],"complete second leaf gradient")
  need((gh2==gh)is row["same_gradient_tensor"],"exact first/second gradient Tensor identity")
  gradients.append(gh2);actual.update(gradient_second=second,same_gradient_tensor=gh2==gh)
  need(s.run([(53,)])[0]["value"]==1,"complete Owner audit after two backwards")
 current,_,_=observe(ctx,s,value);compare(current,row["input_after"],"complete input after all backwards")
 actual["input_after"]=current
 need(s.run([(100,y,FILL_TWO[spec["dtype"]],1)])[0]["value"]==1,"actual typed fill under no-grad flag")
 mutated,_,_=observe(ctx,s,y);compare(mutated,row["output_after_mutation"],"complete output after real mutation")
 current,_,_=observe(ctx,s,value);compare(current,row["input_after_output_mutation"],"complete input after output mutation")
 actual.update(output_after_mutation=mutated,input_after_output_mutation=current)
 need(s.run([(53,)])[0]["value"]==1,"complete Owner audit after actual mutation")
 s.run([(41,y)])
 current,_,_=observe(ctx,s,value);compare(current,row["input_after_output_mutation"],"input still fully valid after returning Tensor reference released")
 if same:need(ctx["Memory"](s.owner()["bytes"]).node(value)[25]==1,"two public references restore exact original raw1 after one release")
 for token in sorted(set(gradients)):s.run([(41,token)])
 if seed_pair:
  for token in (seed_pair[1],seed_pair[0]):s.run([(41,token)])
 for token in(value,root):s.run([(41,token)])
 need(s.run([(53,)])[0]["value"]==1,"full terminal Owner audit after all references released")
 need(ctx["life"].counts(s.owner(),ctx["Memory"])==baseline,"all object kinds and descriptor count return to original baseline")
 actual["all_references_released_and_full_owner_audited"]=True
 return actual
