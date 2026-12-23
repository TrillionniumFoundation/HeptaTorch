import re,types
import argparse,concurrent.futures,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def stable(p,keep=True):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique regular input "+str(p))
  ph={k:str(getattr(s,k))for k in FIELDS};h=hashlib.sha256();parts=[];size=0
  while True:
   b=f.read(1<<20)
   if not b:break
   size+=len(b);h.update(b)
   if keep:parts.append(b)
  need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"descriptor changed while hashing "+str(p))
 need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"path changed while hashing "+str(p))
 return b"".join(parts)if keep else None,dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=ph)
def put(p,v):
 raw=enc(v)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 back,pin=stable(p);need(back==raw,"complete output readback");return pin
def inventory(root):
 names=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for d in dirs:need(not(Path(directory)/d).is_symlink(),"no source directory links")
  names.extend(str((Path(directory)/name).relative_to(root))for name in files)
 need(len(names)==len(set(names)),"source path inventory unique")
 def one(rel):return rel,stable(root/rel,keep=False)[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=dict(pool.map(one,sorted(names)))
 return rows
def main():
 root=Path(__file__).resolve().parent;out=root/"source-run-v1";need(not out.exists(),"fresh source-only run");out.mkdir()
 report=dict(schema="heptatorch.original-resource-storage-growth-source.v1",status="RUNNING",native_executed=False,all_resource7_qualified=False,full_pytorch_rewrite_complete=False)
 watched={}
 try:
  lock_raw,lock_pin=stable(root/"INPUTS.json");lock=json.loads(lock_raw)
  for name,want in lock["files"].items():
   raw,got=stable(root/name);need({k:got[k]for k in("bytes","sha256")}==want,"whole source input "+name);watched[name]=(raw,got)
  need(set(p for p in inventory(root)if not p.startswith("source-run-v1/"))==set(lock["files"])|{"INPUTS.json"},"complete frozen source package membership")
  extension=types.ModuleType("original_storage_guard_extension");extension.__file__=str(root/"guard.py")
  exec(compile(watched["guard.py"][0],extension.__file__,"exec",dont_inherit=True,optimize=0),extension.__dict__)
  G=extension.derive(watched["bounded_guard.py"][0],root/"bounded_guard.py")
  module=types.ModuleType("original_storage_capacity_domain");module.__file__=str(root/"capacity_growth_domain.py")
  exec(compile(watched["capacity_growth_domain.py"][0],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
  a={Path(name).stem:value[0]for name,value in watched.items()if name.startswith("actual/")}
  h={"storage_capacity":watched["historical/storage_capacity.hepta"][0]}
  proof=module.prove(a,h,G,None)
  need(proof["status"]=="PASS_COMPLETE_R4_BWD_STORAGE_GROWTH_DOMAIN","complete source proof")
  negatives=[]
  for name in sorted(a):
   body=a[name];match=re.search(rb'\{"value":([0-9]+)\}',body);need(match is not None,"whole source negative mutation anchor")
   replacement=b'{"value":'+str((int(match[1])+1)% (1<<64)).encode()+b'}'
   changed=body[:match.start()]+replacement+body[match.end():];mutated=dict(a);mutated[name]=changed
   try:module.prove(mutated,h,G,None)
   except ValueError as error:negatives.append(dict(input="actual/"+name,original_sha256=sha(body),mutated_sha256=sha(changed),rejected=True,error=str(error)))
   else:raise ValueError("whole source mutation accepted "+name)
  changed=h["storage_capacity"].replace(b'{"value":0}',b'{"value":1}',1)
  try:module.prove(a,{"storage_capacity":changed},G,None)
  except ValueError as error:negatives.append(dict(input="historical/storage_capacity",rejected=True,error=str(error)))
  else:raise ValueError("historical function mutation accepted")
  r4=json.loads(watched["original/r4-obligations.json"][0]);bwd=json.loads(watched["original/bwd-obligations.json"][0])
  need(r4["functions"]["storage_capacity"]==bwd["functions"]["storage_capacity"]==sha(h["storage_capacity"]),"both exact original resource source pins")
  need(bwd["functions"]["so_extent_allocate"]==sha(a["so_extent_allocate"]),"complete original first-fit allocator")
  need(bwd["recipe"]["count"]==65536 and r4["forward_oom"]["before_result_payload_exact_under_guard_conditions"]==32,"all original resource numerical budgets")
  report.update(status="PASS_COMPLETE_STORAGE_GROWTH_SOURCE_DOMAIN",source_proof=proof,negative_controls=negatives,negative_controls_rejected=len(negatives),source_inputs=len(watched),original_guard_inverse=G.complete_source_inverse,original_R4_BWD_contracts_unchanged=True)
 except BaseException as e:report.update(status="FAIL_STORAGE_GROWTH_SOURCE_DOMAIN",error=repr(e),traceback=traceback.format_exc())
 finally:
  try:
   for name,(raw,physical)in watched.items():need(stable(root/name)==(raw,physical),"complete source bytes/nine physical fields unchanged "+name)
   if watched:report["all_source_bytes_and_nine_fields_unchanged"]=True
  except BaseException as e:report.update(status="FAIL_STORAGE_GROWTH_SOURCE_DOMAIN",fence_error=repr(e))
 receipt=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],error=report.get("error"),fence_error=report.get("fence_error"),negative_controls_rejected=report.get("negative_controls_rejected"),report=dict(path=str(out/"REPORT.json"),bytes=receipt["bytes"],sha256=receipt["sha256"])),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_STORAGE_GROWTH_SOURCE_DOMAIN"else 1
if __name__=="__main__":raise SystemExit(main())
