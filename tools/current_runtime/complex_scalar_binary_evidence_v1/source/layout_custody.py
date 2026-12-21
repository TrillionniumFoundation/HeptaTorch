import gzip,hashlib,json,os
from pathlib import Path
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
p=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a295feee1c-d253-142a/stdout.log")
s=p.stat();raw=p.read_bytes();t=p.stat()
phys=lambda q:{"dev":str(q.st_dev),"ino":str(q.st_ino),"mode":q.st_mode,"nlink":q.st_nlink,"bytes":q.st_size,"mtime_ns":str(q.st_mtime_ns),"ctime_ns":str(q.st_ctime_ns)}
assert phys(s)==phys(t) and len(raw)==2103149
assert hashlib.sha256(raw[:802816]).hexdigest()=="0233d8475e7700786e86615f010db3e05719b918f2e9e36544c76ebd5263b4c2"
def save(path,b):
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
save(D/"operator/layout-inspection-complete-stdout.json",raw)
compressed=gzip.compress(raw,compresslevel=1,mtime=0)
save(D/"operator/layout-inspection-complete-stdout.json.gz",compressed)
o=json.loads(raw);reports=[]
for r in o["reports"]:
 if r["root"]=="numeric_complex"and r["path"]not in("regressions-v9-v1/report.json","nested24-v9-v1/actual/report.json"):continue
 q=dict(r);q["counts"]={k:({"length":len(v)}if isinstance(v,list)else v)for k,v in q["counts"].items()};reports.append(q)
summary={"reports":reports,"trace_filenames":o["trace_filenames"],"trace_examples":o["trace_examples"],"original":{"path":str(p),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":phys(s)},"compressed":{"bytes":len(compressed),"sha256":hashlib.sha256(compressed).hexdigest()},"captured_process_read_prefix":{"bytes":802816,"sha256":"0233d8475e7700786e86615f010db3e05719b918f2e9e36544c76ebd5263b4c2"}}
save(D/"reports/layout-inspection-summary-v1.json",(json.dumps(summary,indent=2,sort_keys=True)+"\n").encode())
print(json.dumps({"reports":reports,"trace_filenames":o["trace_filenames"],"trace_examples":o["trace_examples"],"complete_bytes":len(raw),"compressed_bytes":len(compressed)},sort_keys=True))
