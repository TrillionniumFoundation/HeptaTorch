"""Reconstruct the full combined HIA source and every donor inverse from a pinned fourway Hardswish tree."""
import argparse,hashlib,json,os,pathlib,stat,sys
P=pathlib.Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=P(p);assert p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode) and s.st_nlink==1;ph={k:str(getattr(s,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def tree(root,index):
 root=P(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(index),str(root)
 return {n:read(root/n,e)for n,e in index.items()}
def put(p,b):
 p=P(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return {"path":str(p),**pin(b)}
def write_tree(root,data,index):
 assert {n:pin(b)for n,b in data.items()}=={n:{k:e[k]for k in("bytes","sha256")}for n,e in index.items()}
 for n,b in data.items():put(P(root)/n,b)
 assert tree(root,index)==data
def one(raw,a,b):
 assert a!=b and raw.count(a)==1
 out=raw.replace(a,b,1);assert out.count(b)==1 and out.replace(b,a,1)==raw
 return out
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base",required=True);ap.add_argument("--client",required=True);ap.add_argument("--output",required=True)
 a=ap.parse_args();K=P(__file__).absolute().parent;I=json.loads(read(K/"INCREMENT.json"));O=P(a.output).absolute();assert not O.exists();O.mkdir(parents=True)
 assert I["schema"]=="heptatorch.hardswish.combined-increment.r46.v1"
 base=tree(P(a.base).absolute(),I["base_after"]);client=tree(P(a.client).absolute(),I["client_before"]);assert len(base)==80 and len(client)==14
 def payload(e):return read(K/e["file"],e)
 rn=I["runtime_path"];mn=I["manifest_path"];combined=dict(base);runtime=base[rn]
 changed=I["changed_functions"];added=I["new_functions"]
 for name,row in changed.items():runtime=one(runtime,payload(row["before"]),payload(row["after"]))
 for name in I["new_order"]:
  body=payload(added[name]["body"]);assert not runtime.count(body);runtime+=body
 combined[rn]=runtime;combined[mn]=payload(I["manifests"]["combined"])
 for path,row in I["unit_deltas"].items():
  if row["before"]is None:assert path not in base
  else:assert base[path]==payload(row["before"])
  if row["after"]is None:combined.pop(path,None)
  else:combined[path]=payload(row["after"])
 output_client=dict(client)
 for path,row in I["client_delta"].items():
  assert client[path]==payload(row["before"]);output_client[path]=payload(row["after"])
 assert [n for n in client if output_client[n]!=client[n]]==["heptatorch/_tensor.py"]
 write_tree(O/"candidate",combined,I["after"]);write_tree(O/"client14",output_client,I["client_after"])
 inverses={}
 for target,expect in [("base",{"after":I["base_after"],"client_after":I["client_before"]}),*I["donors"].items()]:
  inv=dict(combined);raw=inv[rn]
  for name in reversed(I["new_order"]):
   if target=="base"or added[name]["donor"]!=target:
    body=payload(added[name]["body"]);assert raw.count(body)==1;raw=raw.replace(body,b"",1)
   elif target in added[name].get("donor_versions",{}):
    raw=one(raw,payload(added[name]["body"]),payload(added[name]["donor_versions"][target]))
  for name,row in changed.items():
   dest=row["before"]if target=="base"else row.get("donor_versions",{}).get(target,row["after"]if row["donor"]==target else row["before"])
   if dest!=row["after"]:raw=one(raw,payload(row["after"]),payload(dest))
  inv[rn]=raw;inv[mn]=payload(I["manifests"][target])
  for path,row in I["unit_deltas"].items():
   dest=row["before"]if target=="base"else row.get("donor_versions",{}).get(target,row["after"]if row["donor"]==target else row["before"])
   if dest is None:inv.pop(path,None)
   else:inv[path]=payload(dest)
  inv_client=dict(output_client)
  for path,row in I["client_delta"].items():
   assert inv_client[path]==payload(row["after"])
   dest=row["before"]if target=="base"else row.get("donor_versions",{}).get(target,row["before"])
   inv_client[path]=payload(dest)
  root=O/"reverse-parent80"if target=="base"else O/"reverse-donors"/target/"source"
  cr=O/"reverse-client14"if target=="base"else O/"reverse-donors"/target/"client14"
  write_tree(root,inv,expect["after"]);write_tree(cr,inv_client,expect["client_after"])
  inverses[target]={"source":str(root),"client14":str(cr),"source_count":len(inv),"client_count":len(inv_client),"complete_source_inverse":True,"complete_client_inverse":True}
 previous_inverse=None
 if "previous_composition"in I:
  prev=I["previous_composition"];inv=dict(combined);raw=inv[rn]
  for e in prev.get("added_after_previous",[]):
   body=payload(e);assert raw.count(body)==1;raw=raw.replace(body,b"",1)
  for name,row in prev["functions"].items():
   raw=one(raw,payload(row["after"]),payload(row["before"]))
  inv[rn]=raw;inv[mn]=payload(prev["manifest"])
  for path,e in prev["unit_versions"].items():inv[path]=payload(e)
  cl=dict(output_client)
  for path,e in prev["client_versions"].items():cl[path]=payload(e)
  pr=O/"reverse-previous-combined"/"source";pc=O/"reverse-previous-combined"/"client14"
  write_tree(pr,inv,prev["after"]);write_tree(pc,cl,prev["client_after"])
  previous_inverse={"source":str(pr),"client14":str(pc),"source_count":len(inv),"client_count":len(cl),"complete_source_inverse":True,"complete_client_inverse":True,"previous":prev["source"]}
 for p,e in list(watch.items()):read(p,e)
 report={"schema":"heptatorch.hardswish.combined-reconstruction.r46.v1","status":"PASS_COMPLETE_SOURCE_RECONSTRUCTION_ONLY","candidate":str(O/"candidate"),"client14":str(O/"client14"),"source_files":len(combined),"client_files":len(output_client),"complete80_parent_inverse":True,"complete14_client_inverse":True,"complete13_client_unchanged":True,"complete14_client_unchanged":False,"donor_inverses":inverses,"previous_composition_inverse":previous_inverse,"all_bound_bytes_and_nine_fields_unchanged":True,"input_index":put(O/"ALL_INPUTS.json",enc(watch)),"native_or_tests_run":False}
 rp=put(O/"RECONSTRUCTION.json",enc(report));print(json.dumps({"report":rp,"candidate":report["candidate"],"client14":report["client14"]},sort_keys=True))
if __name__=="__main__":main()
