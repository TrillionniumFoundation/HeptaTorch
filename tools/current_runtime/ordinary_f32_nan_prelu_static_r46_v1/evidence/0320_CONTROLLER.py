import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import base64,re,collections
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);os.umask(0o022)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
mp=put(O/"FLAT_METADATA.py",q["module"].encode())
mod=types.ModuleType("flat_metadata");exec(compile(q["module"],str(O/"FLAT_METADATA.py"),"exec"),mod.__dict__)
P=Path(q["publication"]);originalC=read(P/"CONTROLLER.py",q["producer_pin"]).decode()
templateC=read(q["template"]["path"],q["template"]).decode()
names=("project_string","project_value","project_blob","number_leaves","identity_kind","decoded_texts","add_identity","discover_value","discover_text","check_sensitive_public","privacy")
tree=ast.parse(originalC);tt=ast.parse(templateC)
body={n.name:ast.get_source_segment(originalC,n)for n in tree.body if isinstance(n,ast.FunctionDef)}
tb={n.name:ast.get_source_segment(templateC,n)for n in tt.body if isinstance(n,ast.FunctionDef)}
assert all(body[n]==tb[n]for n in names)
assert "assert depth<20"in body["project_string"]and"assert depth<20"in body["project_value"]and"assert depth<20"in body["project_blob"]
proj=dict(json=json,base64=base64,re=re,hashlib=hashlib,enc=enc)
for name in names:exec(compile(body[name],"<unchanged original "+name+">","exec"),proj)
for node in tree.body:
 if isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id in("REPLACEMENTS","JOB_PATTERN","KEY_ID_PATTERN")for t in node.targets):
  exec(compile(ast.Module(body=[node],type_ignores=[]),"<original projection constants>","exec"),proj)
ip=read(P/"IDENTITY_MAP_PRIVATE.json");identity=json.loads(ip);proj["IDENTITY_MAP"]=identity["mapping"]
replacements=sorted(proj["IDENTITY_MAP"].items(),key=lambda x:(-len(x[0]),x[0]))+proj["REPLACEMENTS"]
rq=json.loads(read(P/"REQUEST.json"));rq["program"]=originalC
original_diagnosis=json.loads(read(q["diagnosis"]["path"],q["diagnosis"]))
assert original_diagnosis["first_limit"]["depth"]==20
changed=[];results=[];all_proofs=[];depths=[];total_bytes=0
try:
 for ordinal,(path,expected)in enumerate(identity["source_blobs"].items()):
  raw=enc(rq)if path=="current-control-request"else read(path,expected)
  assert pin(raw)==expected,(path,pin(raw),expected);total_bytes+=len(raw)
  try:
   public=proj["project_blob"](raw)
   proj["privacy"](public)
   assert proj["project_blob"](public)==public
  except AssertionError:
   typ,val,tbex=sys.exc_info();frames=[]
   while tbex:
    f=tbex.tb_frame
    if f.f_code.co_name in("project_string","project_value","project_blob"):
     frames.append(dict(function=f.f_code.co_name,depth=f.f_locals.get("depth")))
    tbex=tbex.tb_next
   assert any(x["depth"]==20 for x in frames),("failure is not the original depth boundary",path,frames,str(val))
   graph=mod.encode_flat(raw);gb=enc(graph)
   assert mod.decode_flat(graph)==raw
   pg=proj["project_blob"](gb);proj["privacy"](pg)
   assert proj["project_blob"](pg)==pg
   pgj=json.loads(pg)
   proof=mod.verify_projection(graph,pgj,proj["project_string"],replacements,proj["privacy"])
   rebuilt=mod.decode_flat(pgj);proj["privacy"](rebuilt)
   proof.update(original=dict(path=path,**pin(raw)),original_depth_frames=frames,
    original_graph=pin(gb),public_graph=pin(pg),assembled_public=pin(rebuilt))
   tag=str(ordinal).zfill(4)
   original_graph=put(O/"graphs"/(tag+"_original_private.json"),gb)
   public_graph=put(O/"graphs"/(tag+"_public.json"),pg)
   assembled=put(O/"assembled"/(tag+"_public.utf8"),rebuilt)
   pp=put(O/"proofs"/(tag+"_complete_projection_inverse_private.json"),enc(proof))
   row=dict(original=dict(path=path,**pin(raw)),representation="lossless_flat_typed_metadata",
    original_graph=original_graph,public_graph=public_graph,assembled_public=assembled,proof=pp,
    nodes=proof["nodes"],kinds=proof["kinds"],reconstructed_all_layers_scanned=proof["distinct_complete_layers_scanned"])
   changed.append(row);all_proofs.append(proof);depths.append(dict(path=path,frames=frames))
   print(json.dumps(dict(phase="complete_flat_record",ordinal=ordinal,original=pin(raw),nodes=proof["nodes"],kinds=proof["kinds"]),sort_keys=True),flush=True)
  else:
   row=dict(original=dict(path=path,**pin(raw)),representation="original_projector_success",public=pin(public),strict_privacy=True)
  results.append(row)
 assert changed and any(x["original"]["path"]==original_diagnosis["original"]["path"]for x in changed)
 summary=put(O/"COMPLETE_RECORD_RESULTS.json",enc(results))
 index=put(O/"COMPLETE_GRAPH_FORWARD_REVERSE_PRIVATE.json",enc(changed))
 unchanged=put(O/"ELEVEN_PROJECTION_FUNCTIONS_WHOLE_IDENTITY.json",enc(dict(
  original_producer=q["producer_pin"],original_template=q["template"],functions={n:dict(whole_before=tb[n],whole_after=body[n],exact=True)for n in names},
  original_depth20_preserved=True,all_identity_privacy_rejection_rules_unchanged=True)))
 finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
 rp=put(O/"REPORT.json",enc(dict(status="PASS_COMPLETE_LOSSLESS_FLAT_METADATA_PROJECTION_PROTOTYPE",
  controller=cp,request=qp,module=mp,identity_map=dict(path=str(P/"IDENTITY_MAP_PRIVATE.json"),**pin(ip)),
  original_depth_diagnosis=q["diagnosis"],records=len(results),original_bytes=total_bytes,
  unchanged_projector_records=len(results)-len(changed),depth_limited_records=len(changed),
  complete_results=summary,complete_private_inverse=index,unchanged_functions=unchanged,all_inputs=ap,
  every_typed_encoding_layer_and_concatenated_root_scanned=True,all_numeric_spellings_and_nonprivacy_bytes_preserved=True,
  all_original_metadata_reconstructable=True,no_pin_only_replacement=True,
  no_producer_local_product_runner_source_cold_native_Torch_or_ancestor_executed=True)))
 print(json.dumps(dict(report=rp,complete_results=summary,private_inverse=index,depth_limited_records=len(changed)),sort_keys=True),flush=True)
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(status="FAIL_FLAT_METADATA_PROTOTYPE",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),
  completed_records=len(results),current_path=locals().get("path"),no_original_source_cold_native_executed=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch))
 print(json.dumps(dict(failure=fp),sort_keys=True),file=sys.stderr,flush=True);raise
