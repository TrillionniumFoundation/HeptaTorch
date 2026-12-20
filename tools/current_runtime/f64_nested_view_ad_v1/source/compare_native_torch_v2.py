"""Compare every recorded tensor value and portable metadata in the frozen native/Torch nested24 observations."""
import hashlib,json,os,pathlib,stat,time
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-nested-view-v1")
O=R/"native-torch-comparison-v2";O.mkdir()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
inputs={}
def read(p):
 before=ph(p);raw=p.read_bytes();assert before==ph(p)
 inputs[str(p)]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical=before);return raw
at=time.monotonic()
native=json.loads(read(R/"focused-new-v2/cases-result.json"));torch=json.loads(read(R/"focused-torch-v2/cases-result.json"))
nr=json.loads(read(R/"focused-new-v2/report.json"));tr=json.loads(read(R/"focused-torch-v2/report.json"))
fixture=json.loads(read(R/"focused-v2/cases-v1.json"))
assert len(native)==len(torch)==len(fixture["cases"])==24 and nr["passed"]==tr["passed"]==24
assert nr["fixture"]==tr["fixture"]==dict(bytes=103782,sha256="27deb3b65307cab35ce8855e6f019f856414dd0f8f6fd679176e728f3009f4f2")
assert tr["torch_version"]=="2.15.0+cpu"and tr["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
rows=[];differences=[];tensor_count=0;byte_count=0;comparisons=0
fields=["shape","strides","storage_offset","words","dtype","requires_grad","is_leaf"]
def compare(label,a,b):
 global tensor_count,byte_count,comparisons
 if a is None or b is None:
  comparisons+=1
  if a!=b:differences.append(dict(path=label,native=a,torch=b))
  return
 tensor_count+=1;byte_count+=len(bytes.fromhex(a["words"]))
 for key in fields:
  comparisons+=1
  if a[key]!=b[key]:differences.append(dict(path=label+"."+key,native=a[key],torch=b[key]))
def aliases(label,a,b):
 global comparisons
 assert len(a)==len(b)
 for i in range(len(a)):
  for j in range(i):
   if a[i]is None or a[j]is None or b[i]is None or b[j]is None:continue
   x=a[i]["storage"]==a[j]["storage"];y=b[i]["storage"]==b[j]["storage"];comparisons+=1
   if x!=y:differences.append(dict(path=f"{label}.storage_alias[{i},{j}]",native=x,torch=y))
for case,a,b in zip(fixture["cases"],native,torch):
 assert a["id"]==b["id"]==case["id"]and a["status"]==b["status"]=="PASS"
 start=len(differences);count=tensor_count;nbytes=byte_count;ncmp=comparisons
 assert len(a["forward"])==len(b["forward"])==len(case["nodes"])
 for i,(x,y)in enumerate(zip(a["forward"],b["forward"])):compare(case["id"]+f".forward[{i}]",x,y)
 aliases(case["id"]+".forward",a["forward"],b["forward"])
 assert a["released"]==b["released"]==sorted(case["release"])
 assert len(a["gradients"])==len(b["gradients"])==case["repeats"]
 for k,(x,y)in enumerate(zip(a["gradients"],b["gradients"])):
  assert len(x)==len(y)==len(case["nodes"])
  for i,(u,v)in enumerate(zip(x,y)):compare(case["id"]+f".gradients[{k}][{i}]",u,v)
  aliases(case["id"]+f".gradients[{k}]",x,y)
 assert a["seed_unchanged"]and b["seed_unchanged"]and a["live_values_unchanged"]and b["live_values_unchanged"]
 rows.append(dict(id=case["id"],tensors=tensor_count-count,tensor_bytes=byte_count-nbytes,comparisons=comparisons-ncmp,differences=len(differences)-start))
for path,old in list(inputs.items()):
 before=dict(old);read(pathlib.Path(path));assert inputs[path]==before
report=dict(status="PASS_EXACT_RECORDED_TENSOR_BYTES_AND_PORTABLE_METADATA"if not differences else"FAIL_RECORDED_TENSOR_COMPARISON",cases=len(rows),tensor_observations=tensor_count,tensor_bytes=byte_count,comparisons=comparisons,differences=differences,rows=rows,inputs=inputs,all_inputs_physically_unchanged=True,
 native_image_sha256="daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0",source_sha256="6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7",
 torch_version=tr["torch_version"],torch_git_version=tr["torch_git_version"],Torch_executed=False,comparison_of_existing_actual_runs=True,elapsed_seconds=time.monotonic()-at,source33_qualified=False,original35_qualified=False,default_promoted=False,complete_installed_distribution_qualified=False)
write(O/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k not in("inputs","rows")},sort_keys=True))
raise SystemExit(int(bool(differences)))
