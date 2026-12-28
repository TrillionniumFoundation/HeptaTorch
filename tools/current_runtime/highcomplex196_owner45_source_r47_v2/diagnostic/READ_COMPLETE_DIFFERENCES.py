"""Read two complete preserved Owner results; no HIA/model/SOURCE execution."""
import base64,hashlib,json,os,resource,signal,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(45)
D=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1");OUT=D/"source45-record-comparison-v1";OUT.mkdir(exist_ok=False)
START=time.monotonic_ns();CPU=time.process_time_ns()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
inputs={}
def read(p,expected=None):
 a=p.stat();b=p.read_bytes();c=p.stat()
 need((a.st_size,a.st_mtime_ns,a.st_ino)==(c.st_size,c.st_mtime_ns,c.st_ino),"stable read")
 if expected is not None:need(pin(b)==expected,"exact input "+str(p))
 inputs[str(p)]=pin(b);return b
def put(name,b):
 p=OUT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full readback");return dict(path=str(p),**pin(b))
def dec(b,expected=None):
 z=zlib.decompressobj();data=z.decompress(b,64000000)
 need(z.eof and not z.unconsumed_tail and not z.unused_data,"complete bounded zlib")
 if expected is not None:need(pin(data)==expected,"decoded identity")
 return data
C=D/"source45-controls-v1"
parent=json.loads(read(C/"semantic_core/PARENT_REPORT.json",{"bytes":44088,"sha256":"f48975b90f228d216d6e7bce9f4cb468eccca964daee277165aa1719abec7bad"}))
old_packed=base64.b64decode(read(C/"semantic_core/PARENT_MODELS.json.zlib.b64").strip(),validate=True)
need(pin(old_packed)=={k:parent["model_proof"]["file"][k]for k in("bytes","sha256")},"original compressed proof")
old=json.loads(dec(old_packed,parent["model_proof"]["decoded"]))["owner"]
new_comp=read(D/"source45-proposal-v1/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib")
new_raw=dec(new_comp);new=json.loads(new_raw)
S=json.loads(read(C/"SPEC38.json",{"bytes":1170396,"sha256":"71818e9d2fdb0ea6c07e2c12d02ceebc318de2256fe4183eb016fb8d81f1d06d"}))
diffs=[]
def compare(a,b,path=""):
 if type(a)is not type(b):diffs.append(dict(path=path,kind="type",before=a,after=b));return
 if isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   q=path+"/"+str(k).replace("~","~0").replace("/","~1")
   if k not in a:diffs.append(dict(path=q,kind="added",after=b[k]))
   elif k not in b:diffs.append(dict(path=q,kind="removed",before=a[k]))
   else:compare(a[k],b[k],q)
 elif isinstance(a,list):
  if len(a)!=len(b):diffs.append(dict(path=path,kind="length",before=a,after=b))
  else:
   for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i))
 elif a!=b:diffs.append(dict(path=path,kind="value",before=a,after=b))
compare(old,new);meta=("/runtime","/spec","/full_function_inverses","/complete_real_helpers")
dynamic=[r for r in diffs if not any(r["path"]==m or r["path"].startswith(m+"/")for m in meta)]
rows=[]
def calls(a,b):return {k:dict(before=a.get(k,0),after=b.get(k,0),delta=b.get(k,0)-a.get(k,0))for k in sorted(set(a)|set(b))if a.get(k,0)!=b.get(k,0)}
for key in("lifecycles","named_cases","graph_lifecycles"):
 if key=="named_cases":pairs=[(f"/named_cases/{i}/lifecycles/{j}",x,y)for i,(a,b)in enumerate(zip(old[key],new[key]))for j,(x,y)in enumerate(zip(a["lifecycles"],b["lifecycles"]))]
 else:pairs=[(f"/{key}/{i}",a,b)for i,(a,b)in enumerate(zip(old.get(key,[]),new.get(key,[])))]
 for path,a,b in pairs:
  rows.append(dict(path=path,order=a.get("order"),events=a.get("events"),before_steps=a.get("steps"),after_steps=b.get("steps"),step_delta=b.get("steps",0)-a.get("steps",0),calls_delta=calls(a.get("calls",{}),b.get("calls",{})),release_counts={n:a.get("calls",{}).get(n,0)for n in("ua2019_tensor_row_release","unifiedhalf2876_previous_tensor_row_release")}))
full=dict(schema="r47.owner45.source-v1.complete-record-difference.v1",original=pin(enc(old)),current_compressed=pin(new_comp),current_decoded=pin(new_raw),all_differences=diffs,dynamic_differences=dynamic,lifecycle_rows=rows,complete_release_functions={n:S["functions"][n]for n in("ua2019_tensor_row_release","unifiedhalf2876_previous_tensor_row_release")},no_models_reexecuted=True)
raw=enc(full);proof=put("COMPLETE_DIFFERENCES.json.zlib",zlib.compress(raw,9))
report=dict(schema=full["schema"],status="PASS_COMPLETE_RECORD_DIAGNOSTIC_ONLY",inputs=inputs,current_original_status=[old["status"],new["status"]],difference_count=len(diffs),dynamic_difference_count=len(dynamic),dynamic_differences=dynamic,lifecycle_rows=rows,proof=dict(compressed=proof,decoded=pin(raw)),elapsed_ns=time.monotonic_ns()-START,cpu_ns=time.process_time_ns()-CPU,limits=dict(cpu_seconds=30,address_space_bytes=1073741824,wall_seconds=45),HIA_executed=False,model_executed=False,SOURCE_executed=False,native_executed=False)
for path,p in list(inputs.items()):need(pin(Path(path).read_bytes())==p,"input unchanged")
r=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=r,differences=len(diffs),dynamic=len(dynamic)),sort_keys=True),flush=True)
