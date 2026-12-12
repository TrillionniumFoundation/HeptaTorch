#!/usr/bin/env python3
"""Independent fixed-wheel resource3 whole-storage/query/fresh-C-copy observations."""
from pathlib import Path
import argparse,ctypes,fcntl,gc,hashlib,importlib.util,itertools,json,sys,traceback,warnings,weakref
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def dump(p,x):
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(p,n,h):
 b=p.read_bytes();need(sha(b)==h,"whole pinned source "+str(p))
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);sys.modules[n]=m;exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
COMMON=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
def gradvalue(x):
 # Reading .grad on a non-leaf is an observation, not a request to retain it.
 # Suppress that observation-only warning without changing the Tensor or query.
 with warnings.catch_warnings():
  warnings.simplefilter("ignore",UserWarning)
  return x.grad
ARTIFACT_DIRECTORY=None
def whole_blob(raw):
 need(type(raw)is bytes and len(raw)<=67108864 and ARTIFACT_DIRECTORY is not None,"bounded complete fixed-reference storage/logical bytes")
 pin=sha(raw);p=ARTIFACT_DIRECTORY/(pin+".bin")
 if p.exists():need(p.is_file()and p.read_bytes()==raw,"content-addressed exact original bytes")
 else:
  with p.open("xb")as f:f.write(raw)
 return dict(path="raw/"+p.name,bytes=len(raw),sha256=pin)
def snapshot(x):
 need(x.device.type=="cpu"and x.dtype.__str__()=="torch.float32","declared fixed CPU F32 reference domain")
 storage=x.untyped_storage();size=storage.nbytes();address=storage.data_ptr()
 need(type(size)is int and 0<=size<=67108864 and(size==0 or address>0),"actual allocated Tensor storage extent")
 raw=ctypes.string_at(address,size)if size else b""
 if size<=4096:need(raw==bytes(storage),"ordinary byte observation and bounded direct storage capture agree")
 w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 if x.is_contiguous():logical=raw[offset*w:(offset+x.numel())*w]
 elif all(s==0 for s in strides):logical=raw[offset*w:(offset+1)*w]*x.numel()
 else:raise AssertionError("reference input outside frozen C or all-zero-stride3 domain")
 need(len(logical)==x.numel()*w,"complete actual logical byte extent")
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset,storage_byte_offset=offset*w,storage_bytes=len(raw),version=x._version,
  dtype=str(x.dtype),requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,is_view=bool(x._is_view()),base_is_none=x._base is None,
  physical_blob=whole_blob(raw),logical_blob=whole_blob(logical),gradient_is_none=gradvalue(x)is None)
def pair_snapshot(x,y):
 return dict(left=snapshot(x),right=snapshot(y),same_tensor=x is y,same_storage=x.untyped_storage()._cdata==y.untyped_storage()._cdata,
  same_gradient_tensor=gradvalue(x)is gradvalue(y))
def observe(torch,spec):
 raw=bytearray.fromhex(spec["physical_hex"]);root=torch.frombuffer(raw,dtype=getattr(torch,spec["dtype_name"]))
 x=torch.as_strided(root,spec["shape"],spec["strides"],spec["offset"]).detach().requires_grad_(False)
 del root
 before=snapshot(x);storage=x.untyped_storage()._cdata;grad=gradvalue(x);observations=[];copies=[]
 for repetition in range(3):
  query=dict(rank=x.dim(),sizes=[x.size(i)for i in range(x.dim())],strides=[x.stride(i)for i in range(x.dim())],
   numel=x.numel(),storage_offset=x.storage_offset(),dtype=str(x.dtype),requires_grad=x.requires_grad,
   is_leaf=x.is_leaf,is_view=bool(x._is_view()),base_is_none=x._base is None,contiguous=x.is_contiguous())
  after=snapshot(x)
  need(after==before and x.untyped_storage()._cdata==storage and gradvalue(x)is grad,"query changed the original Tensor")
  observations.append(dict(repetition=repetition,query=query,after=after))
 for repetition in range(2):
  y=x.clone(memory_format=torch.contiguous_format);actual=snapshot(y);ref=weakref.ref(y)
  relations=dict(same_tensor=y is x,same_storage=y.untyped_storage()._cdata==storage,is_set_to=y.is_set_to(x))
  need(y.is_contiguous()and not relations["same_tensor"]and not relations["same_storage"],"real fresh contiguous clone")
  need(actual["logical_blob"]==before["logical_blob"],"fixed Torch raw clone bytes")
  need(snapshot(x)==before and x.untyped_storage()._cdata==storage and gradvalue(x)is grad,"clone changed original Tensor")
  copies.append(dict(repetition=repetition,output=actual,relations=relations,input_after_copy=snapshot(x)))
  del y;gc.collect()
  released=ref()is None
  need(released and snapshot(x)==before and gradvalue(x)is grad,"release changed original or kept a Python Tensor reference")
  copies[-1]["released_python_tensor"]=released;copies[-1]["input_after_release"]=snapshot(x)
 return dict(spec=spec,before=before,status="SUCCESS",observations=observations,copies=copies)

def main(a):
 global ARTIFACT_DIRECTORY
 common=load(COMMON,"is_set_to_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);ARTIFACT_DIRECTORY=a.output/"raw";ARTIFACT_DIRECTORY.mkdir();cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","is_set_to_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","is_set_to_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","is_set_to_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","is_set_to_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,query_calls=0,copy_calls=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["query_calls"]+=len(row["observations"]);counts["copy_calls"]+=len(row["copies"])
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.tensor-rankn-geometry-resource3.reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
   source_contract_sha256=a.expected_contract_sha256,cases_sha256=c["cases_sha256"],observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   candidate_executed=False,native_executed=False,full_upstream_contract_qualified=False)
  dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,a.output)
   except BaseException:cleanup=traceback.format_exc()
  dump(a.output/"failure.json",dict(status="FAIL_FIXED_REFERENCE",traceback=traceback.format_exc(),custody=cleanup));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--oracle-lock",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-contract-sha256",required=True);main(p.parse_args())
