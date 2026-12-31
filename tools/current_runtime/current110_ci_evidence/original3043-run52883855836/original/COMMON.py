"""Shared observation sequence; both backends execute their actual tensor/autograd methods."""
import contextlib,warnings
def captured(f):
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter("always")
  try:out={"kind":"value","value":f()}
  except Exception as exc:out={"kind":"error","error":error(exc)}
 return {**out,"warnings":warnrows(ws)}
def saved_value(v,api):
 if v is None or type(v)in(bool,int,str):return v
 if type(v)is float:return atom(v)
 if type(v)is complex:return atom(v)
 if type(v)in(tuple,list):return [saved_value(x,api)for x in v]
 if api.is_tensor(v):return {"tensor":api.snapshot(v)}
 return {"type":type(v).__name__,"text":api.option_text(v)}
def node_observation(fn,root,api,depth=0):
 if fn is None:return None
 row={"type":type(fn).__name__,"name":captured(fn.name),"saved_names":[n for n in dir(fn)if n.startswith("_saved_")]}
 row["saved"]={n:captured(lambda n=n:saved_value(getattr(fn,n),api))for n in row["saved_names"]}
 if type(fn).__name__=="AccumulateGrad":
  row["variable"]=captured(lambda:{"is_root":fn.variable is root,"metadata":api.snapshot(fn.variable)})
 if depth<2:
  row["next_functions"]=captured(lambda:[{"index":index,"node":node_observation(parent,root,api,depth+1)}for parent,index in fn.next_functions])
 return row
def state(root,x,y,api):
 return {"root":captured(lambda:api.snapshot(root)),"input":captured(lambda:api.snapshot(x)),"output":captured(lambda:api.snapshot(y))if y is not None else None,"root_grad":captured(lambda:None if root.grad is None else api.snapshot(root.grad))}
def backward_value(y,seed,retain_graph,api):
 result=y.backward(seed,retain_graph=retain_graph)
 return None if result is None else saved_value(result,api)
def observe_case(c,api):
 row={"case_id":c["id"]}
 made=captured(lambda:api.source(c))
 if made["kind"]=="error":return {**row,"kind":"error","stage":"source","error":made["error"],"warnings":made["warnings"]}
 root,x=made["value"];row["source_warnings"]=made["warnings"];row["before"]=state(root,x,None,api)
 api.checkpoint(c["id"],"before-to")
 def convert():
  kwargs={"copy":c["copy"]}
  if c["memory_format"]is not None:kwargs["memory_format"]=api.memory_format(c["memory_format"])
  with api.no_grad()if c["no_grad"]else contextlib.nullcontext():return x.to(api.dtype(c["target"]),**kwargs)
 converted=captured(convert)
 if converted["kind"]=="error":
  row.update(kind="error",stage="to",error=converted["error"],warnings=converted["warnings"],after=state(root,x,None,api));api.checkpoint(c["id"],"rejected-to");return row
 y=converted["value"];row.update(kind="value",forward={"same_object":y is x,"same_storage":api.shared_storage(x,y),"warnings":converted["warnings"],"state":state(root,x,y,api)})
 row["graph_before"]=captured(lambda:node_observation(y.grad_fn,root,api))
 if c["mutation"]is not None:
  def mutate():
   with api.no_grad():(x if c["mutation"]["where"]=="input"else y).fill_(c["mutation"]["value"])
   return None
  row["mutation"]=captured(mutate);row["after_mutation"]=state(root,x,y,api)
 row["backward"]=[]
 for j,a in enumerate(c["backward"]):
  step={"index":j,"retain_graph":a["retain_graph"],"seed_kind":a["seed_kind"],"before":state(root,x,y,api)}
  seeded=captured(lambda:api.seed(a))
  if seeded["kind"]=="error":step["seed"]=seeded
  else:
   seed=seeded["value"];step["seed"]={"kind":"value","value":api.snapshot(seed),"warnings":seeded["warnings"]}
   api.checkpoint(c["id"],"backward-"+str(j)+"-before")
   step["result"]=captured(lambda:backward_value(y,seed,a["retain_graph"],api))
   step["after"]=state(root,x,y,api);step["seed_after"]=captured(lambda:api.snapshot(seed))
   step["graph_after"]=captured(lambda:node_observation(y.grad_fn,root,api))
   api.checkpoint(c["id"],"backward-"+str(j)+"-after")
  row["backward"].append(step)
 row["after"]=state(root,x,y,api)
 return row
