#!/usr/bin/env python3
"""Fresh fixed reference: retain=True Saved errors and complete retained .grad effects."""
import fcntl,hashlib,importlib.util,json,os,struct,sys,time,traceback,warnings
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"targeted-grad-retaintrue-saved-errors-draft-v1/reference-v1"
STRICT=T/"parameterized_elu_layout_f32/qualify.py"
STRICT_SHA="83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
CUSTODY_SHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
POOL=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1")
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def save(p,v):
 with p.open("x") as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def load(p,name,pin):
 raw=p.read_bytes();need(sha(raw)==pin,"complete source identity "+str(p))
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
GEOMETRIES=[
 dict(name="scalar",shape=[],strides=[],seed_strides=[],offset=0),
 dict(name="contiguous",shape=[2,3],strides=[3,1],seed_strides=[3,1],offset=0),
 dict(name="transposed",shape=[2,3],strides=[1,2],seed_strides=[1,2],offset=1),
 dict(name="broadcast",shape=[2,3],strides=[0,1],seed_strides=[0,1],offset=1),
 dict(name="empty",shape=[2,0,3],strides=[3,1,1],seed_strides=[3,1,1],offset=0),
]
TOPOLOGIES=["retained-output","retained-ancestor","retained-ancestor-and-intermediate","retained-stop"]
SCENARIOS=["version-before-first","version-after-success","freed-after-consume"]
def specifications():
 rows=[]
 for g in GEOMETRIES:
  for topology in TOPOLOGIES:
   for scenario in SCENARIOS:
    sequence=[(True,True),(True,False)]if scenario=="version-before-first"else[(scenario!="freed-after-consume",False),(True,scenario=="version-after-success"),(True,False)]
    rows.append(dict(index=len(rows),geometry=g,topology=topology,scenario=scenario,calls=[dict(retain_graph=r,mutate_before=m)for r,m in sequence],input_words=[0xbf800000,0x80000000,0,0x3f000000,0x3f800000,0x40000000],seed_words=[0x3f800000,0xbf800000,0x40000000,0x80000000],create_graph=False,allow_unused=False))
 return rows
def verify_derivation():
 p=Path(__file__).with_name("reference-retained-saved-retaintrue-v1-derivation.json")
 d=json.loads(p.read_bytes());candidate=Path(__file__).read_bytes()
 need(d["parent_sha256"]=="301d119daa42639c3c1b7e8db8744c5214a226a43da47f0e3da4e7595eae942b"and sha(candidate)==d["derived_sha256"],"complete fixed source derivation")
 prior=candidate.decode()
 for e in reversed(d["edits"]):
  need(prior.count(e["after"])==1,"unique inverse "+e["reason"]);prior=prior.replace(e["after"],e["before"],1)
 original=Path(d["parent_path"]).read_bytes()
 need(sha(original)==d["parent_sha256"]and prior.encode()==original,"whole original reference inverse")
 return p
def main():
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated reference execution")
 need(Path.cwd()==R and Path(sys.executable).resolve()==(POOL/"oracle/bin/python").resolve(),"exact fixed interpreter and checkout")
 derivation_path=verify_derivation();O.mkdir(parents=True,exist_ok=False);start=time.monotonic();state={};stage="source";rows=[]
 try:
  specs=specifications();need(len(specs)==60 and sum(len(x["calls"])for x in specs)==160,"complete new60/160 matrix");save(O/"cases.json",specs)
  watched={}
  for p,pin in ((Path(__file__),None),(derivation_path,None),(B/"continuation-inputs/reference-targeted-grad-f32-study-v1.py","301d119daa42639c3c1b7e8db8744c5214a226a43da47f0e3da4e7595eae942b"),(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da"),(STRICT,STRICT_SHA),(R/"tests/pinned_reference_custody.py",CUSTODY_SHA),(R/"tests/pytorch_oracle.py","ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"),(R/"compatibility/pytorch-oracle-lock.json","ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944")):
   raw=p.read_bytes();need(pin is None or sha(raw)==pin,"fixed source "+str(p));watched[str(p)]=dict(bytes=len(raw),sha256=sha(raw))
  (O/"source-inputs").mkdir()
  for p,row in watched.items():(O/"source-inputs"/(row["sha256"]+".bin")).write_bytes(Path(p).read_bytes())
  strict=load(STRICT,"targeted_grad_strict_reference",STRICT_SHA);custody=load(R/"tests/pinned_reference_custody.py","targeted_grad_reference_custody",CUSTODY_SHA)
  state=dict(custody=custody,sources=watched,cache=O/"NO_BYTECODE_CACHE");sys.pycache_prefix=str(state["cache"])
  lock=(POOL/"strict-oracle.lock").open("a+b");stage="strict-oracle-lock";print(json.dumps(dict(stage=stage)),flush=True);fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
  stage="strict-custody-before";torch=strict.start_oracle(state,O)
  def shaped(geometry,words,requires=False,seed=False):
   shape=geometry["shape"];strides=geometry["seed_strides"]if seed else geometry["strides"];off=geometry["offset"];count=1
   for n in shape:count*=n
   span=max(1,off+1+(sum((n-1)*s for n,s in zip(shape,strides))if count else 0))
   raw=struct.pack("<"+"I"*span,*[words[i%len(words)]for i in range(span)])
   base=torch.frombuffer(bytearray(raw),dtype=torch.float32).clone()
   return torch.as_strided(base,shape,strides,off).detach().requires_grad_(requires)
  def cap(x):
   if x is None:return None
   raw=x.detach().contiguous().clone();logical=bytes(raw.untyped_storage())if raw.numel()else b""
   return dict(shape=list(x.shape),strides=list(x.stride()),offset=x.storage_offset(),version=x._version,dtype=str(x.dtype),requires_grad=bool(x.requires_grad),is_leaf=bool(x.is_leaf),is_view=x._is_view(),base_is_none=x._base is None,storage_bytes=x.untyped_storage().nbytes(),physical_hex=bytes(x.untyped_storage()).hex(),words=list(struct.unpack("<"+"I"*x.numel(),logical)))
  def groups(values,key):
   ids=[];groups=[]
   for x in values:
    if x is None:ids.append(None);continue
    v=key(x)
    if v not in groups:groups.append(v)
    ids.append(groups.index(v))
   return ids
  with warnings.catch_warnings(record=True) as ws,(O/"observations.jsonl").open("x")as stream:
   warnings.simplefilter("always")
   for spec in specs:
    stage="case-%d"%spec["index"];g=spec["geometry"];x=shaped(g,spec["input_words"],True);seed=shaped(g,spec["seed_words"],False,True);a=x*x
    topology=spec["topology"];y=a if topology=="retained-output"else a*a
    targets=[x,a]if topology=="retained-ancestor-and-intermediate"else[a]if topology=="retained-stop"else[x]
    a.retain_grad();held_gradients=[];held_results=None
    def snapshot(extra=()):
     pairs=[("input",x),("retained",a),("output",y),("seed",seed),("input.grad",x.grad),("retained.grad",a.grad)]
     pairs += [("held.grad.%d"%j,v)for j,v in enumerate(held_gradients)]
     if held_results is not None:pairs += [("held.result.%d"%j,v)for j,v in enumerate(held_results)]
     pairs += list(extra);values=[v for _,v in pairs]
     return dict(labels=[k for k,_ in pairs],tensors=[cap(v)for v in values],object_classes=groups(values,id),storage_classes=groups(values,lambda t:t.untyped_storage()._cdata))
    row=dict(specification=spec,target_labels=["input"if t is x else"retained"for t in targets],initial=snapshot(),rounds=[])
    for number,call in enumerate(spec["calls"]):
     mutation=None
     if call["mutate_before"]:
      mutation=dict(before=snapshot())
      try:
       with torch.no_grad():x.add_(1)
       mutation["status"]="success"
      except Exception as exc:mutation.update(status="refusal",exception_type=type(exc).__name__,exception=str(exc))
      mutation["after"]=snapshot()
     before=[x.grad,a.grad];before_caps=[cap(v)for v in before];prior=snapshot();result=None
     try:
      result=list(torch.autograd.grad(y,targets,seed,retain_graph=call["retain_graph"],create_graph=False,allow_unused=False))
      observed=dict(status="success",results=[cap(v)for v in result],identity_classes=groups([seed,*result],id),storage_classes=groups([seed,*result],lambda t:t.untyped_storage()._cdata),is_seed=[v is seed for v in result])
      if held_results is not None:observed["held_first_results"]=[cap(v)for v in held_results];observed["same_object_as_first"]=[u is v for u,v in zip(result,held_results)]
      else:held_results=result
     except Exception as exc:observed=dict(status="refusal",exception_type=type(exc).__name__,exception=str(exc))
     after=[x.grad,a.grad];after_caps=[cap(v)for v in after]
     observed.update(round=number+1,retain_graph=call["retain_graph"],mutation=mutation,before=prior,after=snapshot([("result.%d"%j,v)for j,v in enumerate(result or[])]),public_gradients_before=before_caps,public_gradients_after=after_caps,public_gradient_identity_preserved=[u is v for u,v in zip(before,after)],public_gradient_storage_preserved=[u is v if u is None or v is None else u.untyped_storage()._cdata==v.untyped_storage()._cdata for u,v in zip(before,after)],public_gradient_contents_preserved=[u==v for u,v in zip(before_caps,after_caps)],leaf_grad_is_none=after[0]is None,retained_grad_is_none=after[1]is None)
     row["rounds"].append(observed)
     if after[1]is not None and not any(after[1]is v for v in held_gradients):held_gradients.append(after[1])
    row["final"]=snapshot()
    stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n");stream.flush();rows.append(row)
    if len(rows)%10==0:print(json.dumps(dict(stage="reference",completed=len(rows),total=len(specs))),flush=True)
   save(O/"warnings.json",[dict(category=w.category.__name__,message=str(w.message),filename=w.filename,lineno=w.lineno)for w in ws])
  stage="strict-custody-after";custody_result=strict.finish_oracle(state,O);fcntl.flock(lock.fileno(),fcntl.LOCK_UN);lock.close()
  counts={status:sum(r["status"]==status for row in rows for r in row["rounds"])for status in("success","refusal")}
  report=dict(status="PASS_FIXED_REFERENCE_STUDY_ONLY",cases=60,rounds=160,outcomes=counts,original250_reference_unchanged=True,retaintrue_domain_only=True,raw_addresses_compared_across_processes=False,complete_cap_fields_recorded=True,source_inputs=watched,case_sha256=sha((O/"cases.json").read_bytes()),observations_sha256=sha((O/"observations.jsonl").read_bytes()),original_eleven_checks=state["provenance"]["checks"],**{k:v for k,v in custody_result.items()if k!="original_eleven_checks"},Torch_executed=True,native_executed=False,cold_started=False,source_implementation_qualified=False,seconds=time.monotonic()-start)
  save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","cases","rounds","outcomes","case_sha256","observations_sha256","seconds")}),flush=True)
 except BaseException:save(O/"failure.json",dict(stage=stage,completed=len(rows),traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
