#!/usr/bin/env python3
"""All original36 axis forwards with complete native words, metadata and graph identities."""
import math
def need(value,message):
 if not value:raise AssertionError(message)
def graph(s,y,x,operation):
 yn=s.node(y);req=bool(s.w(yn,32));op=s.w(yn,40)
 if not req:
  need(op==0,"non-differentiable output graph absent");return dict(is_leaf=True,root=None)
 need(op==20,"actual SoftmaxBackward root")
 leaf=dict(id=1 if operation=="softmax"else 2,name="AccumulateGrad",next_functions=[])
 if operation=="softmax":
  need(s.w(yn,48)==s.node(x),"actual softmax input parent")
  child=leaf
 else:
  parent=s.w(yn,48);need(parent>0 and s.w(parent,40)==6 and s.w(parent,48)==s.node(x),"actual SoftmaxBackward -> NegBackward -> input")
  child=dict(id=1,name="NegBackward0",next_functions=[dict(node=leaf,output_nr=0)])
 return dict(is_leaf=False,root=dict(id=0,name="SoftmaxBackward0",next_functions=[dict(node=child,output_nr=0)]))

def physical_fingerprint(session,handle):
 value,physical=session.physical().capture(handle)
 return dict(metadata=value["metadata"],storage_id=physical["storage_id"],version_id=physical["version_id"],
  physical_bytes=physical["physical_bytes"],physical_sha256=physical["physical_sha256"])

def validate(row,index):
 spec=row["specification"]
 need(set(row)=={"effective_rank","graph","inner_size","input","input_after","last_axis","normalized_axis","output","specification"},"all original axis observation fields")
 need(set(spec)=={"dim","index","input_words","name","op","requires_grad","shape"} and
  type(spec["index"])is int and spec["index"]==index and spec["op"]in("softmax","softmin") and
  type(spec["requires_grad"])is bool and type(spec["dim"])is int,"complete ordered fixed axis record")
 shape=spec["shape"];rank=max(1,len(shape));axis=spec["dim"]%rank
 inner=1
 for extent in shape[axis+1:]:inner*=extent
 need(row["effective_rank"]==rank and row["normalized_axis"]==axis and row["inner_size"]==inner and
  type(row["last_axis"])is bool and row["last_axis"]==(axis+1==rank),"actual rank and axis semantics")
 need(row["input_after"]==row["input"],"complete original unchanged input observation")
 for key in("input","input_after","output"):
  value=row[key];meta=value["metadata"]
  need(set(value)=={"metadata","words"} and set(meta)=={"dtype","offset","requires_grad","shape","strides","version"} and
   meta["dtype"]=="torch.float32" and meta["shape"]==shape and
   meta["requires_grad"]is spec["requires_grad"] and len(value["words"])==math.prod(shape),
   "all original physical fields and logical words "+key)
  need(all(type(word)is int and 0<=word<1<<32 for word in value["words"]),"exact original raw F32 words")
 return spec

def execute_axis(state,native,spec,row,counters):
 need(row["specification"]==spec,"complete fixed axis specification")
 validate(row,spec["index"])
 s=state["native_session"].Session(state,native,row,counters,
  "axis-%02d-%s-%s"%(spec["index"],spec["name"],spec["op"]))
 meta=row["input"]["metadata"]
 x=s.shaped("input",spec["shape"],meta["strides"],meta["offset"],spec["input_words"],spec["requires_grad"])
 s.equal(x,row["input"],"input")
 before=physical_fingerprint(s,x)
 request=(21,20,x,spec["dim"]&((1<<64)-1))if spec["op"]=="softmax"else(3,65563,x,spec["dim"]&((1<<64)-1))
 y=s.tensor("axis-forward",request)
 s.equal(y,row["output"],"output");s.equal(x,row["input_after"],"input-after")
 observed_graph=graph(s,y,x,spec["op"])
 need(observed_graph==row["graph"],"complete reference public graph topology")
 after=physical_fingerprint(s,x)
 need(before==after,"complete input metadata, Storage/Version identity and raw Storage fingerprint unchanged")
 result=s.end()
 result.update(index=spec["index"],status=0,actual_graph=observed_graph,
  effective_rank=row["effective_rank"],normalized_axis=row["normalized_axis"],
  inner_size=row["inner_size"],last_axis=row["last_axis"],backward_executed=False)
 return result
