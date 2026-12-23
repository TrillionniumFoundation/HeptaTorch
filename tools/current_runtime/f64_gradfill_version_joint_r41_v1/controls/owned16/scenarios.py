"""Exact finite F64 grad=None and no-grad view-fill scenarios shared as inputs."""
import math,struct
KINDS=("reset_empty","reset_populated","reset_freed","reset_version",
       "fill_dense","fill_transpose","fill_gapped","fill_overlap")
def plan():
 return [{"id":"rank"+str(rank)+"-"+kind,"rank":rank,"kind":kind}
         for rank in (5,64) for kind in KINDS]
def pack(values):return struct.pack("<"+str(len(values))+"d",*values)
def strides(shape):
 result=[];step=1
 for value in reversed(shape):result.append(step);step*=max(value,1)
 return tuple(reversed(result))
def geometry(case):
 rank,kind=case["rank"],case["kind"];prefix=(1,)*(rank-2)
 base=prefix+(2,3);view=base;step=strides(view);offset=0
 if kind=="fill_transpose":view=prefix+(3,2);step=(6,)*(rank-2)+(1,3)
 if kind=="fill_gapped":base=prefix+(2,4);view=prefix+(2,2);step=(8,)*(rank-2)+(4,2);offset=1
 if kind=="fill_overlap":base=prefix+(1,3);view=prefix+(2,3);step=(3,)*(rank-2)+(0,1)
 return base,view,step,offset
def values(count):
 source=[1.0+2.0**-40,-2.0,0.5,-0.0,2.0**-500,-1.0,3.0,-4.0]
 return source[:count]
def incoming(count,second=False):
 source=[1.0+2.0**-40,-(2.0+2.0**-39),2.0**-500,-2.0**-500,float.fromhex("0x0.0000000000001p-1022"),-0.0]
 if second:source=[2.0**-40,0.5,-0.5,1.0,-1.0,0.0]
 return source[:count]
def classify(error):
 text=str(error)
 native=getattr(error,"status",None)
 context=getattr(error,"__context__",None)
 if native is None:native=getattr(context,"status",None)
 if native==6 or "stopped with status 6 " in text or "modified by an inplace operation" in text:return "saved_version"
 if native==5 or "stopped with status 5 " in text or "backward through the graph a second time" in text:return "freed_graph"
 return "other:"+type(error).__name__
def execute(adapter,case):
 shape,view_shape,steps,offset=geometry(case);kind=case["kind"]
 base=adapter.create(pack(values(math.prod(shape))),shape,True)
 adapter.bind_root(base)
 selected=base if kind.startswith("reset_") else adapter.view(base,view_shape,steps,offset)
 if selected is not base:adapter.retain(selected)
 target=adapter.mul(base,base) if kind.startswith("reset_") else selected
 adapter.retain(target)
 seeds=[adapter.create(pack(incoming(math.prod(view_shape),second)),view_shape,False) for second in (False,True)]
 tensors={"leaf":base,"target":target,"seed1":seeds[0],"seed2":seeds[1]}
 if selected is not base:tensors["view"]=selected
 previous={};held=[];events=[]
 def observe(label,error=None,fill_return=None):
  grads={"leaf":adapter.grad(base),"target":adapter.grad(target)}
  result={"label":label,"forward":{name:adapter.record(t) for name,t in tensors.items()},
          "gradients":{},"held_gradients":[adapter.record(t) for t in held],
          "error":error,"fill_return_is_view":fill_return}
  for name,current in grads.items():
   old=previous.get(name)
   result["gradients"][name]={"value":None if current is None else adapter.record(current),
      "same_previous_object":current is old,
      "same_previous_storage":None if current is None or old is None else adapter.storage(current)==adapter.storage(old)}
   if current is not None and not any(current is t for t in held):held.append(current)
   previous[name]=current
  adapter.checkpoint(label)
  events.append(result)
 def backward(seed,retain):
  try:adapter.backward(target,seed,retain)
  except RuntimeError as error:return classify(error)
  return None
 observe("initial")
 if kind=="reset_empty":
  adapter.clear(base);adapter.clear(target);observe("clear-empty")
 initial_retain=kind!="reset_freed"
 error=backward(seeds[0],initial_retain);observe("first-backward",error)
 if error is not None:raise AssertionError("first successful backward unexpectedly failed: "+error)
 if kind!="reset_empty":
  adapter.clear(base);adapter.clear(target);observe("clear-populated")
 if kind=="reset_version":
  result=adapter.fill(base,9.0);observe("mutate-leaf",fill_return=result is base)
 elif kind.startswith("fill_"):
  result=adapter.fill(selected,9.0);observe("mutate-view",fill_return=result is selected)
 error=backward(seeds[1],kind in("reset_freed","reset_version"));observe("second-backward",error)
 if kind in("reset_freed","reset_version"):
  error=backward(seeds[0],True);observe("third-backward",error)
 return {"case":case,"geometry":{"base":list(shape),"view":list(view_shape),"strides":list(steps),"offset":offset},
         "events":events}
