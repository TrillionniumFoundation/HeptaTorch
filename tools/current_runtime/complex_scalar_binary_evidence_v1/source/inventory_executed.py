import hashlib,json,os,stat,time
from pathlib import Path
K=Path("/var/tmp/HeptaTorch-numeric-complex-binary-v1")
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
D.mkdir(exist_ok=False)
for name in ("source","operator","reports"): (D/name).mkdir()
idx=json.loads((K/"source-publication-v1/git-operator-v1.index.json").read_text())
sha=hashlib.sha256();data=bytearray()
for row in idx["parts"]:
 p=Path(row["path"]);b=p.read_bytes()
 assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"],str(p)
 data.extend(b);sha.update(b)
assert len(data)==idx["bytes"] and sha.hexdigest()==idx["sha256"]
records=json.loads(data)
assert len(records["records"])==idx["records"]
def write(path,obj):
 with path.open("x",encoding="utf8") as f:
  json.dump(obj,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
write(D/"reports/source-git-sdk-validation-v1.json",{"status":"PASS_COMPLETE_SDK_PARTS","records":idx["records"],"bytes":len(data),"sha256":sha.hexdigest(),"parts":len(idx["parts"]),"missing_alias_keys":idx["missing_keys_not_invented"]})
roots=[
 ("numeric_complex",str(K)),
 ("root_forward32","/var/tmp/HeptaTorch-complex-binary-frontend-root-v2"),
 ("root_reverse32","/var/tmp/HeptaTorch-complex-reverse32-root-v1"),
 ("root_client_selection","/var/tmp/HeptaTorch-complex-client-selection-root-v1"),
 ("root_legacy_binary","/var/tmp/HeptaTorch-complex-legacy-binary-root-v1"),
 ("root_torch_forward","/var/tmp/HeptaTorch-complex-binary-root-v1"),
 ("root_python_publication","/var/tmp/HeptaTorch-complex-python-publication-root-v1"),
]
result=[]
for label,root in roots:
 r=Path(root);files=[];other=[]
 for dp,dns,fns in os.walk(r,followlinks=False):
  for name in list(dns):
   p=Path(dp)/name
   if p.is_symlink():other.append({"path":str(p),"type":"symlink-directory"});dns.remove(name)
  for name in fns:
   p=Path(dp)/name;s=p.lstat()
   if stat.S_ISREG(s.st_mode):files.append({"path":str(p),"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"nlink":s.st_nlink})
   else:other.append({"path":str(p),"mode":s.st_mode})
 result.append({"label":label,"root":root,"exists":r.is_dir(),"files":len(files),"bytes":sum(f["bytes"] for f in files),"nonregular":other,"largest":sorted(files,key=lambda x:x["bytes"],reverse=True)[:5],"children":sorted(p.name for p in r.iterdir()) if r.is_dir() else []})
free=os.statvfs(K);report={"status":"INVENTORY_ONLY_NOT_SEALED","unix_time":time.time(),"roots":result,"free_bytes":free.f_bavail*free.f_frsize,"mutable_root_not_frozen":"root_python_publication"}
write(D/"reports/input-inventory-v1.json",report)
print(json.dumps(report,sort_keys=True))
