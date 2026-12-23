import ast,hashlib,json,os,stat,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/leaf_view_lazy_metadata_r45_v1";C=R/"build/public-gradfn-mul5-client-r43-v1/heptatorch";O=R/"build/leaf-view-lazy-metadata-client-r45-v1";V=R/"build/leaf-view-lazy-metadata-client-r45-v1-reversed";data=json.load(sys.stdin)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 s=p.lstat();f=[getattr(s,k)for k in F];assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert f==[getattr(p.lstat(),k)for k in F]
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 if str(p)in watch:assert watch[str(p)]==(b,f)
 watch[str(p)]=(b,f);return b
def put(rel,b):
 p=P/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return pin(b)
assert not P.exists()and not O.exists()and not V.exists();P.mkdir(mode=0o700)
old_report=read(R/"build/lowrank-leafview-rebase16-native-S2-v1/report.json",{"bytes":105423,"sha256":"193bfa142aa742555ca4bfd4fb334445004bb6f500f025718caad588a6276962"});qualified=json.loads(old_report)["client"];assert len(qualified)==14
raws={n:read(C/n,expected)for n,expected in qualified.items()};assert set(raws)=={p.name for p in C.iterdir()}
before={n:{**pin(b),"mode":stat.S_IMODE((C/n).stat().st_mode)}for n,b in raws.items()};out=dict(raws);changes={}
for name,item in data["changes"].items():
 old=raws[name];assert old==item["before"].encode();new=old
 for e in item["edits"]:
  a,b=e["before"].encode(),e["after"].encode();assert new.count(a)==e.get("count",1);new=new.replace(a,b)
 assert new==item["after"].encode();inv=new
 for e in reversed(item["edits"]):
  a,b=e["before"].encode(),e["after"].encode();assert inv.count(b)==e.get("count",1);inv=inv.replace(b,a)
 assert inv==old;compile(new,name,"exec")
 changes[name]={"before":{**put("patch/before/"+name,old),"path":"patch/before/"+name},"after":{**put("patch/after/"+name,new),"path":"patch/after/"+name},"edits":item["edits"]};out[name]=new
def funcs(b):
 t=ast.parse(b);rows={}
 for n in t.body:
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):rows[("",n.name)]=ast.dump(n,include_attributes=False)
  elif isinstance(n,ast.ClassDef):
   for m in n.body:
    if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)):rows[(n.name,m.name)]=ast.dump(m,include_attributes=False)
 return rows
ast_changes={}
for name in changes:
 x,y=funcs(raws[name]),funcs(out[name]);assert set(x)==set(y);diff=[k for k in x if x[k]!=y[k]];ast_changes[name]=diff
 assert set(diff)==({("Tensor","metadata"),("Tensor","is_leaf")}if name=="_tensor.py"else{("","metadata")})
after={n:{**pin(b),"mode":before[n]["mode"]}for n,b in out.items()}
contract={"schema":"heptatorch.leafview-native-metadata-client.v1","before":before,"after":after,"changes":changes,"semantics":{"native_leaf_flags":[0,1,2],"metadata_unavailable_leaf_is_none":True,"explicit_tensor_is_leaf_raises_original_no_grad_rebase_RuntimeError":True,"native_grad_fn_query_and_error_path_unchanged":True,"native_numeric_or_observation_results_not_modified":True},"all_other_method_asts_unchanged":True,"changed_method_asts":ast_changes}
put("CONTRACT.json",enc(contract));put("apply.py",data["apply"].encode());put("prepare.py",data["prepare"].encode())
actual=read(R/"build/highrank-leafview-nograd-metadata-torch8-v1/report.json",{"bytes":21958,"sha256":"3236da49f835955f85f1a7d45ac214dd62c8b9034d1ea3650e9799feb72c634b"});put("ACTUAL_TORCH_METADATA8.json",actual)
sp=R/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";sb=read(sp,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"});M=types.ModuleType("fixed_client_transform_supervisor");M.__file__=str(sp);exec(compile(sb,str(sp),"exec"),M.__dict__)
phases=[]
for name,basis,output,extra in[("forward",C,O,[]),("reverse",O/"heptatorch",V,["--reverse"])]:
 D=P/(name+"-supervision");D.mkdir(mode=0o700);argv=[sys.executable,"-I","-S","-B",str(P/"apply.py"),"--basis",str(basis),"--output",str(output)]+extra;put(name+"-supervision/invocation.json",enc({"argv":argv,"timeout_seconds":120}));os.chdir(D)
 with(D/"stdout").open("xb")as stdout,(D/"stderr").open("xb")as stderr:r=M.supervise(argv,stdout,stderr,120)
 put(name+"-supervision/supervision.json",enc(r));assert not r["timed_out"]and all(r.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
 if r["exit_code"]!=0:print((D/"stderr").read_text(),file=sys.stderr,flush=True)
 assert r["exit_code"]==0;phases.append({"name":name,"exit_code":0,"report":pin(read(output/"report.json"))})
for n,b in raws.items():assert read(V/"heptatorch"/n)==b and stat.S_IMODE((V/"heptatorch"/n).stat().st_mode)==before[n]["mode"]
for n,b in out.items():assert read(O/"heptatorch"/n)==b and stat.S_IMODE((O/"heptatorch"/n).stat().st_mode)==after[n]["mode"]
for p,(b,f)in watch.items():assert Path(p).read_bytes()==b and [getattr(Path(p).lstat(),k)for k in F]==f
report={"status":"PASS_COMPLETE_14_FILE_FORWARD_INVERSE","phases":phases,"before":before,"after":after,"index":pin(read(O/"client-index.json")),"changed_modules":sorted(changes),"other_12_modules_unchanged":True,"all_other_method_asts_unchanged":True,"changed_method_asts":ast_changes,"all_original_inputs_bytes_and_nine_fields_unchanged":True,"native_qualification_pending":True}
rp=put("report.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"index":report["index"],"changed":{n:after[n]for n in changes},"candidate_client_parent":str(O)}),flush=True)
