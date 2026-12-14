import json,pathlib,shutil,hashlib,os
root=pathlib.Path("/home/qq/heptatorch-work")
audit=root/"20261213-7806b6816f33/original35-archive-audit-v1"
prep=json.loads((audit/"selected-010-rankn-preparation.json").read_bytes())
paths=[
root/"20261210-96be4b2d/native-activation-oracle-v1",
root/"20261210-96be4b2d/exact1247-original35-wrapped-dispatch-continuation-v2",
root/"20261212-d6378243294f/kernels-original35-v1/work-v1",
root/"20261209-4aeb/isolated-original35-1009-v1/oracle/bin",
root/"20261213-b0926bb42477/half-oracle-private-v1/bin"]
result={"schema":"heptatorch.original35-current1888.dependency-location-audit.v1","paths":[],"bindings":{"existing":0,"missing":0},"missing_roots":{},"tools":{n:shutil.which(n) for n in ["zstd","g++","gcc","git"]},"native_executed":False,"Torch_executed":False}
for p in paths:
 d={"path":str(p),"exists":p.exists(),"is_dir":p.is_dir()}
 if p.is_dir():
  q=list(sorted(p.iterdir()));d["entries"]=[{"name":x.name,"bytes":x.lstat().st_size,"mode":x.lstat().st_mode&0o7777,"dir":x.is_dir(),"symlink":x.is_symlink()} for x in q[:100]];d["entries_count"]=len(q)
 result["paths"].append(d)
for spelling,pin in prep["inputs"].items():
 p=pathlib.Path(spelling)
 if p.is_file():result["bindings"]["existing"]+=1
 else:
  result["bindings"]["missing"]+=1
  parts=p.parts
  key="/".join(parts[:7]);result["missing_roots"][key]=result["missing_roots"].get(key,0)+1
result["bindings"]["total"]=len(prep["inputs"])
out=audit/"dependency-locations.json"
out.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True,separators=(",",":")))
