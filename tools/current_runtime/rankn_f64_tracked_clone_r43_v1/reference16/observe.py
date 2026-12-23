"""Measure owning F64 clone chains without precomputed gradients or mutation behavior."""
import struct
import traceback

def full_error(error):
 return {"type":type(error).__module__+"."+type(error).__qualname__,"message":str(error),"repr":repr(error),"traceback":traceback.format_exception(type(error),error,error.__traceback__)}

def need(x,m):
 if not x:raise AssertionError(m)
def values(raw):
 b=bytes.fromhex(raw);need(len(b)==48,"six complete binary64 values");return list(struct.unpack("<6d",b))
def error_kind(error):
 text=str(error).lower()
 if "modified by an inplace operation" in text or "version" in text:return "saved_version"
 if "second time" in text or "freed" in text:return "freed_graph"
 return "other"

def observe_case(b,case):
 nodes={};sources={};tensors={};keep=[];released=[]
 leaf=b.tensor(values(case["leaf_hex"]),case["shape"],True)
 nodes["leaf"]=leaf;sources["leaf"]=leaf;tensors["leaf"]=leaf;b.retain_grad(leaf)
 for i in range(case["depth"]):
  name="clone"+str(i+1);parent=nodes["leaf" if i==0 else "clone"+str(i)]
  t=b.clone(parent);nodes[name]=t;sources[name]=t;tensors[name]=t;b.retain_grad(t)
 output=nodes["clone"+str(case["depth"])]
 for i,raw in enumerate(case["seed_hex"]):tensors["seed"+str(i)]=b.tensor(values(raw),case["shape"],False)
 forward={n:b.describe(t)for n,t in tensors.items()}
 details={"forward":{n:b.snapshot(t)for n,t in tensors.items()},"backwards":[],"mutations":[],"released_intermediates":[]}
 for name in case["release"]:
  need(name in sources and nodes[name]is not output,"existing non-output public wrapper")
  t=nodes[name];details["released_intermediates"].append({"name":name,"before":b.snapshot(t),"release":b.release_parent(t)})
  del nodes[name],sources[name],tensors[name];del t;released.append(name)
 if "leaf" in released:leaf=None
 parent=None;t=None
 current_forward={n:b.describe(t)for n,t in tensors.items()}
 observation={"kind":case["kind"],"forward":forward,"released_public_nodes":released,"forward_after_public_release":current_forward,"initial_gradients":{n:b.describe(b.grad(t))for n,t in sources.items()},"mutations":[],"backwards":[]}
 need(all(v is None for v in observation["initial_gradients"].values()),"fresh clone graph gradients")
 held=[];previous={}
 for ordinal in range(2):
  if case["mutation_before_round"]==ordinal+1:
   need("leaf"in sources,"mutation needs live owning leaf")
   before={n:b.describe(t)for n,t in tensors.items()}
   prior_held=[b.snapshot(t)for _,t,_ in held]
   b.no_grad_fill(sources["leaf"],float.fromhex(case["fill_hex"]))
   after={n:b.describe(t)for n,t in tensors.items()}
   observation["mutations"].append({"before_round":ordinal+1,"before":before,"after":after,"held_gradients_unchanged":[b.snapshot(t)==old for (_,t,_),old in zip(held,prior_held)]})
   details["mutations"].append({"before_round":ordinal+1,"after":{n:b.snapshot(t)for n,t in tensors.items()}})
   current_forward=after
  seed=tensors["seed"+str(ordinal)];retain=case["retain_graph"][ordinal]
  error=None
  try:b.backward(output,seed,retain)
  except Exception as caught:error=caught
  current={n:b.grad(t)for n,t in sources.items()}
  keep.extend(x for x in current.values()if x is not None)
  snapshots={n:b.snapshot(t)for n,t in current.items()}
  row={"ordinal":ordinal+1,"retain_graph":retain,"raised":error is not None,"error_kind":None if error is None else error_kind(error),"seed":b.describe(seed),"gradients":{n:b.describe(t)for n,t in current.items()},"binding_relations":{},"held_gradients":[],"gradient_relations":[],"non_gradient_tensors_unchanged":{n:b.describe(t)==current_forward[n]for n,t in tensors.items()}}
  for n,t in current.items():
   prior=previous.get(n);row["binding_relations"][n]={"present":t is not None,"previous_present":prior is not None,"same_object_as_previous":t is not None and t is prior,"same_storage_as_previous":t is not None and prior is not None and b.storage_key(t)==b.storage_key(prior),"repeat_getter_same_object":b.grad(sources[n])is t}
  for origin,t,old in held:row["held_gradients"].append({"origin":origin,"unchanged":b.snapshot(t)==old,"current":b.describe(t)})
  names=list(current)
  for i,n in enumerate(names):
   for m in names[i+1:]:
    x,y=current[n],current[m];row["gradient_relations"].append({"left":n,"right":m,"same_object":x is not None and x is y,"same_storage":x is not None and y is not None and b.storage_key(x)==b.storage_key(y)})
  observation["backwards"].append(row);details["backwards"].append({"current_gradients":snapshots,"held_gradients":[{"origin":origin,"snapshot":b.snapshot(t)}for origin,t,_ in held],"error":None if error is None else full_error(error)})
  for n,t in current.items():
   if t is not None:held.append((str(ordinal+1)+":"+n,t,snapshots[n]))
  previous=current
 observation["final_forward"]={n:b.describe(t)for n,t in tensors.items()}
 need(len(observation["backwards"])==2,"complete measured clone execution")
 return observation,details
