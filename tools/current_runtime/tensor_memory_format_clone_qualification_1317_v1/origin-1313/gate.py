#!/usr/bin/env python3
"""The fixed1190 clone observations, repeated gradients, and whole-Owner rejection predicates."""
import itertools,json,struct
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
FILL_TWO={0:0x40000000,1:1,2:2,4:0x4000000000000000,5:0x4000,6:0x4000}
def need(v,m):
 if not v:raise AssertionError(m)
def counters():return dict(cases=0,success=0,rejected=0,backward_calls=0,snapshots=0,physical_bytes=0,logical_bytes=0,Owner_audits=0,output_mutations=0,protocol_refusals=0,release_checks=0)
def contiguous(shape,strides):
 if 0 in shape:return True
 z=1
 for n,s in zip(shape[::-1],strides[::-1]):
  if n!=1:
   if s!=z:return False
   z*=n
 return True
def channels_last(shape,strides):
 if len(shape)!=4:return False
 z=1
 for a in (1,3,2,0):
  if shape[a]!=1:
   if strides[a]!=z:return False
   z*=shape[a]
 return True
def exact(actual,expected,label):
 need(set(actual)==set(expected),(label,"entire snapshot field set",sorted(actual),sorted(expected)))
 for key in expected:need(actual[key]==expected[key],(label,key,actual[key],expected[key]))
def audit(state,native,counters,label):
 need(native.run([(53,)])[0]["value"]==1,("whole physical Owner audit",label));counters["Owner_audits"]+=1
def observe(state,native,handle,expected,dtype,label,count):
 ctx=state["ctx"];w,prod=ctx["wire"],ctx["prod"]
 meta=prod.meta(w,native,handle);raw,node=prod.physical(native,ctx["Memory"],handle,meta)
 rank=meta["rank"];shape=meta["shape"][:rank];strides=meta["strides"][:rank];width=WIDTH[dtype]
 need(node[72]==dtype,(label,"actual dtype",node[72],dtype))
 r=native.run([(98,handle,0,meta["numel"])])[0]
 need(r["value"]==meta["numel"] and len(r["payload"])==meta["numel"]*width,(label,"full typed logical wire extent"))
 logical=b"".join(raw[meta["storage_offset"]+sum(a*b for a,b in zip(ix,strides))*width:meta["storage_offset"]+sum(a*b for a,b in zip(ix,strides))*width+width]for ix in itertools.product(*(range(n)for n in shape)))
 need(logical==r["payload"],(label,"actual full wire versus physical Storage geometry"))
 actual=dict(shape=shape,strides=strides,numel=meta["numel"],storage_offset=meta["storage_offset"],
  storage_bytes=meta["storage_bytes"],version=meta["version"],requires_grad=meta["requires_grad"],
  is_leaf=node[5]==0,grad_fn=None if node[5]==0 else "CloneBackward0"if node[5]==17 else "UNEXPECTED:"+str(node[5]),
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=contiguous(shape,strides),channels_last=channels_last(shape,strides),
  is_view=bool(node[51]),base_is_none=node[83]==0)
 exact(actual,expected,label)
 count["snapshots"]+=1;count["physical_bytes"]+=len(raw);count["logical_bytes"]+=len(logical)
 return dict(snapshot=actual,metadata=meta,graph=node[5],parents=list(node[6:8]))
def create_view(state,native,dtype,raw,shape,strides,offset,requires,detach=True):
 ctx=state["ctx"];root=ctx["prod"].create(ctx["wire"],native,dtype,[len(raw)//WIDTH[dtype]],raw,0)
 value=native.run([ctx["old"].view_packet(ctx["wire"],root,shape,strides,offset)])[0]["value"]
 need(root!=value,"explicit physical root and strided Tensor descriptor")
 if detach:
  view=value;value=native.run([(19,view)])[0]["value"];need(value!=view,"actual distinct detach Tensor")
  node=ctx["Memory"](native.owner()["bytes"]).node(value)
  need(node[51]==0 and node[83]==0,"actual supported detached Tensor has no tracked view/base metadata")
  state["strict"].release(native,view)
 if requires:need(native.run([(90,value,1)])[0]["value"]==value,"actual no-grad view leaf requires_grad")
 return root,value
def release_unique(state,native,handles):
 unique=list(dict.fromkeys(handles));need(all(type(x)is int and x>0 for x in unique),"complete valid public handles to release")
 state["strict"].release(native,*unique)
 return unique
def execute(state,native,row,count):
 spec=row["spec"];i=spec["index"];ctx=state["ctx"];life=ctx["life"];memory=ctx["Memory"]
 baseline=life.counts(native.owner(),memory);first=native.frames+1
 native.phase="clone-%04d-input"%i
 raw=bytes.fromhex(spec["physical_hex"])
 root,value=create_view(state,native,spec["dtype"],raw,spec["shape"],spec["strides"],spec["offset"],spec["requires_grad"])
 handles=[value,root]
 before=observe(state,native,value,row["before"],spec["dtype"],"input-%d"%i,count)
 root_meta=ctx["prod"].meta(ctx["wire"],native,root)
 need(before["metadata"]["storage_id"]==root_meta["storage_id"] and before["metadata"]["version_id"]==root_meta["version_id"],"input view shares exact Storage/Version")
 audit(state,native,count,"input")
 result=dict(index=i,status=row["status"],before=before)
 native.phase="clone-%04d-copy"%i
 if row["status"]=="REJECTED":
  native.error([(143,value,spec["wire_format"])],1)
  result["input_after"]=observe(state,native,value,row["before"],spec["dtype"],"rejected input",count)
  count["rejected"]+=1
 else:
  need(row["status"]=="SUCCESS" and row["same_tensor"] is row["same_storage"] is False,"unchanged original successful reference")
  target=native.run([(143,value,spec["wire_format"])])[0]["value"];handles.insert(0,target)
  result["output"]=observe(state,native,target,row["output"],spec["dtype"],"clone-%d"%i,count)
  im,om=before["metadata"],result["output"]["metadata"]
  need(target!=value and om["storage_id"]!=im["storage_id"] and om["version_id"]!=im["version_id"],"independent actual Tensor/Storage/Version for clone")
  need(result["output"]["graph"]==(17 if spec["requires_grad"]else 0),"real CloneBackward graph registration")
  need((result["output"]["parents"][0]!=0 and result["output"]["parents"][1]==0)if spec["requires_grad"]else result["output"]["parents"]==[0,0],"complete clone graph edge domain")
  audit(state,native,count,"clone graph and allocation")
  if spec["requires_grad"]:
   expected=row["seed"];seed_root,seed=create_view(state,native,0,bytes.fromhex(expected["physical_hex"]),expected["shape"],expected["strides"],expected["storage_offset"]//4,False,False)
   handles.extend([seed,seed_root]);result["seed"]=observe(state,native,seed,expected,0,"seed",count)
   native.phase="clone-%04d-first-backward"%i
   need(native.run([(57,target,seed,1)])[0]["value"]==1,"actual ordinary first backward retain_graph=True")
   count["backward_calls"]+=1;audit(state,native,count,"first backward")
   need(native.run([(91,root)])[0]["value"]==0,"independent leaf does not accumulate on physical backing")
   gradient=native.run([(91,value)])[0]["value"];need(gradient>0,"actual first leaf gradient");handles.insert(0,gradient)
   result["gradient_first"]=observe(state,native,gradient,row["gradient_first"],0,"first gradient",count)
   r=native.run([(11,value)])[0];need(r["value"]==row["gradient_first"]["numel"] and r["payload"].hex()==row["gradient_first"]["logical_hex"],"entire original public first gradient words")
   native.phase="clone-%04d-second-backward"%i
   need(native.run([(57,target,seed,0)])[0]["value"]==1,"actual ordinary second backward retain_graph=False")
   count["backward_calls"]+=1;audit(state,native,count,"second backward")
   second=native.run([(91,value)])[0]["value"];handles.insert(0,second)
   need(row["same_gradient_tensor"] is True and second==gradient,"retained first public gradient aliases same repeated result")
   result["gradient_second"]=observe(state,native,second,row["gradient_second"],0,"second gradient",count)
   result["held_gradient_after_second"]=observe(state,native,gradient,row["gradient_second"],0,"held first gradient after repeat",count)
   need(all(result["gradient_first"]["metadata"][k]==result["gradient_second"]["metadata"][k]for k in("storage_id","version_id")),"same accumulated gradient Storage and Version object")
   r=native.run([(11,value)])[0];need(r["value"]==row["gradient_second"]["numel"] and r["payload"].hex()==row["gradient_second"]["logical_hex"],"entire original public second gradient words")
   result["seed_after"]=observe(state,native,seed,expected,0,"unchanged seed",count)
   need(native.run([(91,root)])[0]["value"]==0,"no backing-root gradient after repeat")
  result["input_after"]=observe(state,native,value,row["input_after"],spec["dtype"],"input after copy/backward",count)
  native.phase="clone-%04d-mutation"%i
  # typed_fill accepts a raw dtype word and the explicit no-grad flag.
  need(native.run([(100,target,FILL_TWO[spec["dtype"]],1)])[0]["value"]==1,"actual typed no-grad fill bumps one Version")
  count["output_mutations"]+=1
  result["output_after_mutation"]=observe(state,native,target,row["output_after_mutation"],spec["dtype"],"output after fill_(2)",count)
  result["input_after_output_mutation"]=observe(state,native,value,row["input_after_output_mutation"],spec["dtype"],"input unaffected by copied output mutation",count)
  need(result["input_after_output_mutation"]["metadata"]==before["metadata"],"original input Storage and Version identities unchanged")
  audit(state,native,count,"independent output mutation")
  count["success"]+=1
 native.phase="clone-%04d-release"%i
 released=release_unique(state,native,handles)
 terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0);audit(state,native,count,"all public results released")
 result.update(first_frame=first,last_frame=native.frames,terminal_counts=terminal,distinct_released_handles=len(released))
 count["release_checks"]+=1;count["cases"]+=1
 return result
def protocol(state,native,count):
 ctx=state["ctx"];baseline=ctx["life"].counts(native.owner(),ctx["Memory"])
 native.phase="clone-extra-protocol"
 root=ctx["prod"].create(ctx["wire"],native,0,[2],struct.pack("<2I",0x3f800000,0xc0000000),0)
 rows=[]
 def refused(label,commands,status):
  native.error(commands,status);audit(state,native,count,label);rows.append(dict(label=label,status=status));count["protocol_refusals"]+=1
 for fmt in (4,0xffffffffffffffff):refused("invalid-format-"+str(fmt),[(143,root,fmt)],1)
 for slot in range(3,8):
  cmd=[143,root,0,0,0,0,0,0];cmd[slot]=1;refused("reserved-word-"+str(slot),[tuple(cmd)],7)
 refused("zero-handle",[(143,0,0)],1)
 stale=native.run([(143,root,0)])[0]["value"];release_unique(state,native,[stale])
 refused("stale-handle",[(143,stale,0)],1)
 refused("whole-request-rollback-after-valid-clone",[(143,root,0),(143,root,4)],1)
 two=native.run([(143,root,0),(143,root,1)])
 hs=[x["value"]for x in two];metas=[ctx["prod"].meta(ctx["wire"],native,h)for h in [root,*hs]]
 need(len(set([root,*hs]))==len({m["storage_id"]for m in metas})==len({m["version_id"]for m in metas})==3,"two actual clones and original have independent identities")
 release_unique(state,native,[*hs,root])
 terminal=ctx["life"].counts(native.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,terminal,0);audit(state,native,count,"protocol release")
 return dict(cases=rows,whole_transaction_rollback=True,terminal_counts=terminal)
