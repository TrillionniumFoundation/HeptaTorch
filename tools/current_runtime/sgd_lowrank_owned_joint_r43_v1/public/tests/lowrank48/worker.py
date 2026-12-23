import argparse,contextlib,hashlib,importlib.util,json,math,os,struct,sys,traceback,zlib
from pathlib import Path
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--backend",choices=("torch","native"),required=True);ap.add_argument("--client");ap.add_argument("--binary");ap.add_argument("--expected-image-sha256");ap.add_argument("--observer");ap.add_argument("--physical-decoder");ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();O=a.output;O.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def js(p,x):return put(p,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if a.backend=="native":
 sys.path.insert(0,a.client);import heptatorch as T
 raw=Path(a.observer).read_bytes();assert pin(raw)==dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
 sp=importlib.util.spec_from_file_location("lowrank_owned",a.observer);own=importlib.util.module_from_spec(sp);sp.loader.exec_module(own)
 full_raw=Path(a.physical_decoder).read_bytes();assert pin(full_raw)==dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318")
 full_spec=importlib.util.spec_from_file_location("lowrank_full_owner",a.physical_decoder);full_owner=importlib.util.module_from_spec(full_spec);full_spec.loader.exec_module(full_owner)
 class Reader(own.OwnerSession):
  def __init__(self,n):self.pid=n._process.pid;self.process=n._process;self.base=None;self.native=n
  def poll(self):return self.process.poll()
else:
 import torch as T;T.set_num_threads(1);assert T.__version__=="2.15.0+cpu"
def flatten(x):
 if isinstance(x,(list,tuple)):
  for y in x:yield from flatten(y)
 else:yield x
def nested(values,shape):
 if not shape:return values[0]
 if len(shape)==1:return values
 width=math.prod(shape[1:]);return[nested(values[i*width:(i+1)*width],shape[1:])for i in range(shape[0])]
def meta(x):
 v=list(flatten(x.tolist()));gf=x.grad_fn
 return dict(shape=list(x.shape),stride=list(x.stride()),dtype="float64",logical_bytes=struct.pack("<"+"d"*len(v),*v).hex(),requires_grad=bool(x.requires_grad),is_leaf=bool(x.is_leaf),version=int(x._version),grad_fn=None if gf is None else type(gf).__name__)
def owner(reader,directory,label):
 d=reader.owner();raw=d.pop("bytes");memory=full_owner.Memory(raw);reader.last_memory=memory;descriptors=[];next_node=memory.q(8);assert 1<=next_node<=65536
 tables={str(kind):{str(token):list(row)for token,row in full_owner.live_rows(memory,kind).items()}for kind in range(1,9)}
 for node in range(1,next_node):
  words=full_owner.indexed_node(memory,node);assert words[38]in(0,1)
  if words[38]:descriptors.append(dict(node=node,words=list(words)))
 for token,row in tables["1"].items():
  node=full_owner.indexed_node(memory,row[6]);assert node[24]==int(token)and node[38]==node[30]==1
  assert list(row[2:5])==list(node[27:30]);memory.row(2,node[27]);memory.row(3,node[28])
 if label=="before-release":assert len(descriptors)>=3,"actual input/product/loss descriptors must be observed"
 if label=="after-release":assert full_owner.descriptor_only_contract(raw,*reader.root)
 return dict(**d,frame=reader.native._completed,raw=pin(raw),compressed=put(directory/(label+".zlib"),zlib.compress(raw,9)),complete_live_descriptors=descriptors,all_eight_live_tables=tables,live_counts=memory.live_counts(),next_node=next_node)
results=[]
for case in json.loads(a.plan.read_text()):
 name=case["id"];D=O/name;D.mkdir();row=dict(id=name,status="FAIL");held=[];observed={};physical={}
 cm=T.TensorSession(a.binary,expected_sha256=a.expected_image_sha256,trace_directory=D/"wire")if a.backend=="native"else contextlib.nullcontext(None)
 try:
  with cm as session:
   if session:reader=Reader(session.native);physical["before"]=owner(reader,D,"before")
   count=math.prod(case["shape"]);values=[0.0 if case["zero"]else(-1.5,0.0,2.0,-0.0,.25,-.5)[i%6]for i in range(count)];data=nested(values,case["shape"])
   x=session.tensor(data,dtype=T.float64,requires_grad=case["requires"])if session else T.tensor(data,dtype=T.float64,requires_grad=case["requires"])
   held.append(x);observed["input"]=meta(x)
   if session:
    physical["root_created"]=owner(reader,D,"root-created");root_handle=session._handle(x);root_memory=reader.last_memory;root_words=root_memory.node(root_handle);reader.root=(root_memory.row(1,root_handle)[6],root_words[27],root_words[28])
   with T.set_grad_enabled(case["enabled"]):y=x*x
   held.append(y);observed["product"]=meta(y)
   if case["requires"]and case["enabled"]:
    y.retain_grad();loss=y.sum();held.append(loss);observed["loss"]=meta(loss)
    if case["release_parent"]:
     held.remove(x)
     if session:x.release()
     x=None
     if session:physical["parent_released"]=owner(reader,D,"parent-released")
    snapshots=[];old_leaf=None;old_output=None
    for i in range(2):
     loss.backward(retain_graph=i==0);gy=y.grad;held.append(gy);gx=None if x is None else x.grad
     if gx is not None:held.append(gx)
     snapshots.append(dict(output_gradient=meta(gy),leaf_gradient=None if gx is None else meta(gx),held_first_output_gradient=None if old_output is None else meta(old_output),held_first_leaf_gradient=None if old_leaf is None else meta(old_leaf)))
     if i==0:old_leaf=gx;old_output=gy
    observed["backward"]=snapshots
   else:
    loss=y.sum();held.append(loss);failed=False
    try:loss.backward()
    except RuntimeError as e:failed=True;row["backward_error"]=dict(type=type(e).__name__,message=str(e),native_status=getattr(e,"status",None))
    observed["backward_rejected"]=failed;observed["leaf_grad_is_none"]=x.grad is None;assert failed
   if session:
    physical["before_release"]=owner(reader,D,"before-release");seen=set()
    for t in reversed(held):
     if id(t)not in seen and not t._released:t.release();seen.add(id(t))
    assert session.audit();physical["after_release"]=owner(reader,D,"after-release");assert not physical["after_release"]["complete_live_descriptors"],"unreleased native descriptor after all public references released"
   row["observation"]=observed;row["physical"]=physical
  if session:
   terminal=json.loads((D/"wire/transport.json").read_text());assert terminal["clean_eof"]and terminal["process_stopped"]and terminal["exit_code"]==0 and not terminal["cleanup_errors"];row["transport"]=terminal
  row["status"]="PASS"
 except BaseException:row["error"]=traceback.format_exc();row["partial_observation"]=observed;row["physical"]=physical
 js(D/"report.json",row);results.append(row)
identity=dict(interpreter=sys.version,executable=str(Path(sys.executable).resolve()),executable_pin=pin(Path(sys.executable).resolve().read_bytes()))
if a.backend=="torch":
 root=Path(T.__file__).resolve().parent;paths=[root/"__init__.py",root/"version.py",Path(T._C.__file__).resolve(),*sorted((root/"lib").glob("*.so*"))];identity.update(torch=T.__version__,build_commit=T.version.git_version,cpu=T.backends.cpu.get_cpu_capability(),files={str(p):pin(p.read_bytes())for p in paths})
report=dict(schema="heptatorch.sgd-lowrank-selfmul-reference.r43.v1",status="PASS"if all(r["status"]=="PASS"for r in results)else"FAIL",backend=a.backend,passed=sum(r["status"]=="PASS"for r in results),total=len(results),plan=pin(a.plan.read_bytes()),source=pin(Path(__file__).read_bytes()),identity=identity,cases=results)
rp=js(O/"report.json",report);print(json.dumps(dict(status=report["status"],passed=report["passed"],total=len(results),report=rp)),flush=True)
sys.exit(0 if report["status"]=="PASS"else 2)
