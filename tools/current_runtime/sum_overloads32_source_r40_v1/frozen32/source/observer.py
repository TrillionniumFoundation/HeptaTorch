"""Observe exact public Tensor.sum overloads, Node identity, errors and two backwards."""
import warnings
_MISSING=object()
def _call(base,name):
 if name=="omitted":return base.sum()
 if name=="dim_none_keyword":return base.sum(dim=None)
 if name=="dim_none_positional":return base.sum(None)
 if name=="dim_empty_tuple_keyword":return base.sum(dim=())
 if name=="dim_empty_tuple_positional":return base.sum(())
 if name=="dim_empty_list_keyword":return base.sum(dim=[])
 if name=="dim_all_tuple_keyword":return base.sum(dim=(0,1))
 if name=="dim_all_tuple_keepdim_true":return base.sum(dim=(0,1),keepdim=True)
 if name=="dim_none_keepdim_false":return base.sum(dim=None,keepdim=False)
 if name=="dim_none_keepdim_true":return base.sum(dim=None,keepdim=True)
 if name=="dim_empty_tuple_keepdim_false":return base.sum(dim=(),keepdim=False)
 if name=="dim_empty_tuple_keepdim_true":return base.sum(dim=(),keepdim=True)
 if name=="keepdim_false_only":return base.sum(keepdim=False)
 if name=="keepdim_true_only":return base.sum(keepdim=True)
 if name=="dim_zero_keyword":return base.sum(dim=0)
 if name=="dim_zero_keepdim_true":return base.sum(dim=0,keepdim=True)
 raise AssertionError("unplanned sum overload")
def observe(api,factory,case):
 row={"case_id":case["id"],"dtype":case["dtype"],"scenario":case["scenario"],"events":[]};held=[]
 def error(e):return{"type":type(e).__name__,"message":str(e)}
 def emit(action,fn):
  try:
   value=fn();row["events"].append({"action":action,"status":"RETURNED","value":value});return value
  except Exception as e:
   row["events"].append({"action":action,"status":"RAISED","error":error(e)});return _MISSING
 def describe(node):return None if node is None else{"type":type(node).__name__,"name":node.name()}
 def getter(target):
  node=target.grad_fn;held.append(node);return describe(node)
 def pair(label,target):
  start=len(held);a=emit(label+".grad_fn_1",lambda:getter(target));b=emit(label+".grad_fn_2",lambda:getter(target))
  if a is _MISSING or b is _MISSING:
   row["events"].append({"action":label+".same_object","status":"UNAVAILABLE","reason":"one or both actual getters raised"})
  else:
   emit(label+".same_object",lambda:held[start] is held[start+1])
   emit(label+".same_as_first_held",lambda:held[start] is held[0])
 def gradient(tensor):
  value=tensor.grad
  return None if value is None else{"values":value.tolist(),"shape":list(value.shape),"dtype":str(value.dtype)}
 with warnings.catch_warnings(record=True)as captured:
  warnings.simplefilter("always")
  try:
   dtype=getattr(api,case["dtype"]);base=factory.tensor(case["values"],dtype=dtype,requires_grad=True)
   emit("input.values",base.tolist);emit("input.shape",lambda:list(base.shape));emit("input.dtype",lambda:str(base.dtype))
   emit("input.requires_grad",lambda:base.requires_grad);emit("input.is_leaf",lambda:base.is_leaf)
   emit("input.version",lambda:base._version);target_box=[]
   def do_call():
    target_box.append(_call(base,case["scenario"]["name"]));return None
   returned=emit("sum.call",do_call)
   emit("after_call.base.values",base.tolist);emit("after_call.base.version",lambda:base._version)
   emit("after_call.base.grad",lambda:gradient(base))
   if returned is not _MISSING:
    target=target_box[0]
    emit("forward.values",target.tolist);emit("forward.shape",lambda:list(target.shape));emit("forward.dtype",lambda:str(target.dtype))
    emit("forward.requires_grad",lambda:target.requires_grad);emit("forward.is_leaf",lambda:target.is_leaf)
    pair("before_backward",target);emit("retain_target",target.retain_grad)
    seed=factory.ones(tuple(target.shape),dtype=dtype)
    for number in(1,2):
     emit("backward_"+str(number),lambda:target.backward(seed,retain_graph=True))
     pair("after_backward_"+str(number),target)
     emit("after_backward_"+str(number)+".base.grad",lambda:gradient(base))
     emit("after_backward_"+str(number)+".target.grad",lambda:gradient(target))
    emit("held_nodes_after_backwards",lambda:[describe(node)for node in held])
   row["status"]="CAPTURED"
  except Exception as e:row["status"]="SETUP_OR_OBSERVER_RAISED";row["error"]=error(e)
  row["warnings"]=[{"type":type(item.message).__name__,"message":str(item.message)}for item in captured]
 return row
