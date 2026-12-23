"""Actual composed-Mul graph observations, with no precomputed gradient values or versions."""
import struct
import traceback

def full_error(error):
 return {"type":type(error).__module__+"."+type(error).__qualname__,"message":str(error),"repr":repr(error),"traceback":traceback.format_exception(type(error),error,error.__traceback__)}

def need(x,m):
 if not x:raise AssertionError(m)
def values(raw):
 b=bytes.fromhex(raw);need(len(b)==48,"six complete binary64 inputs");return list(struct.unpack("<6d",b))
def observe_case(b,case):
 nodes={};sources={};tensors={};keep=[];released=[]
 for spec in case["nodes"]:
  name=spec["name"];need(name not in nodes,"unique ordered graph node")
  if spec["kind"]=="leaf":t=b.tensor(values(spec["physical_hex"]),spec["shape"],spec["requires_grad"])
  else:
   need(spec["kind"]=="mul"and spec["left"]in nodes and spec["right"]in nodes,"two existing Mul inputs")
   t=(b.multiply_nograd if spec["no_grad"]else b.multiply)(nodes[spec["left"]],nodes[spec["right"]])
  nodes[name]=t;sources[name]=t;tensors[name]=t
  if b.describe(t)["requires_grad"]:b.retain_grad(t)
 output=nodes[case["output"]]
 for i,spec in enumerate(case["seeds"]):
  tensors["seed"+str(i)]=b.tensor(values(spec["physical_hex"]),spec["shape"],False)
 forward={n:b.describe(t)for n,t in tensors.items()}
 details={"forward":{n:b.snapshot(t)for n,t in tensors.items()},"backwards":[],"released_intermediates":[]}
 for name in case["release_intermediates"]:
  need(name in sources and name!=case["output"],"existing intermediate selected for public release")
  t=nodes[name];details["released_intermediates"].append({"name":name,"before":b.snapshot(t),"release":b.release_parent(t)})
  del nodes[name],sources[name],tensors[name];del t;released.append(name)
 current_forward={n:b.describe(t)for n,t in tensors.items()}
 observation={"kind":case["kind"],"forward":forward,"released_public_intermediates":released,"forward_after_public_release":current_forward,"initial_gradients":{n:b.describe(b.grad(t))for n,t in sources.items()},"backwards":[]}
 need(all(v is None for v in observation["initial_gradients"].values()),"fresh graph gradients")
 held=[];previous={}
 tracked=b.describe(output)["requires_grad"]
 for ordinal in range(2 if tracked else 0):
  seed=tensors["seed"+str(ordinal)];retain=ordinal==0
  b.backward(output,seed,retain)
  current={n:b.grad(t)for n,t in sources.items()}
  keep.extend(x for x in current.values()if x is not None)
  snapshots={n:b.snapshot(t)for n,t in current.items()}
  row={"ordinal":ordinal+1,"retain_graph":retain,"seed":b.describe(seed),"gradients":{n:b.describe(t)for n,t in current.items()},"binding_relations":{},"held_gradients":[],"gradient_relations":[],"non_gradient_tensors_unchanged":{n:b.describe(t)==current_forward[n]for n,t in tensors.items()}}
  for n,t in current.items():
   prior=previous.get(n);row["binding_relations"][n]={"present":t is not None,"previous_present":prior is not None,"same_object_as_previous":t is not None and t is prior,"same_storage_as_previous":t is not None and prior is not None and b.storage_key(t)==b.storage_key(prior),"repeat_getter_same_object":b.grad(sources[n])is t}
  for origin,t,old in held:row["held_gradients"].append({"origin":origin,"unchanged":b.snapshot(t)==old,"current":b.describe(t)})
  names=list(current)
  for i,n in enumerate(names):
   for m in names[i+1:]:
    x,y=current[n],current[m];row["gradient_relations"].append({"left":n,"right":m,"same_object":x is not None and x is y,"same_storage":x is not None and y is not None and b.storage_key(x)==b.storage_key(y)})
  observation["backwards"].append(row);details["backwards"].append({"current_gradients":snapshots,"held_gradients":[{"origin":origin,"snapshot":b.snapshot(t)}for origin,t,_ in held]})
  for n,t in current.items():
   if t is not None:held.append((str(ordinal+1)+":"+n,t,snapshots[n]))
  previous=current
 observation["backward_performed"]=tracked
 observation["final_forward"]={n:b.describe(t)for n,t in tensors.items()}
 need(len(observation["backwards"])==(2 if tracked else 0),"complete measured graph execution")
 return observation,details
