import ast,hashlib,json,os,sys
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
O=Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-archive-source-v2");os.umask(0o077);O.mkdir(exist_ok=False);(O/"prepare.py").write_text(sys.argv[1])
raw=sys.stdin.buffer.read();(O/"prepare-input.json").write_bytes(raw);p=json.loads(raw);s=p["source"];up=p["upstream"];b=s.encode()
assert hashlib.sha256(up.encode()).hexdigest()=="e2f75fc46ee28fa38704842354d4b53adfc22ef2aa7916ad42121a249a287c0f"and len(b)==p["pin"]["bytes"]and hashlib.sha256(b).hexdigest()==p["pin"]["sha256"]
inverse=s
for e in reversed(p["edits"]):
 assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"])
assert inverse==up and len(p["edits"])==6
ast.parse(s);compile(s,"explicit-index866-transport-proof-archive-v2","exec")
(O/"producer.py").write_bytes(b);(O/"upstream-source-only-v1.py").write_text(up)
r=dict(status="PASS_SOURCE_ONLY_TRANSPORT_SEAL_REQUIRING_FULL_REQUEST_CENSUS",source=p["pin"],edits=p["edits"],whole_v1_source_inverse=True,actual_archive_executed=False,native_executed=False,Torch_executed=False)
(O/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
R=Path("/home/qian-qi/heptatorch-1b03-index866-all92-full-range-v1");results=[];errors=[]
for path in sorted((R/"requests").rglob("report.json")):
 try:
  a=path.stat();raw0=path.read_bytes();z=path.stat();assert(a.st_size,a.st_mtime_ns)==(z.st_size,z.st_mtime_ns)
  j=json.loads(raw0);results.append(dict(path=j.get("path"),status=j.get("status"),bytes=j.get("bytes",0),error=j.get("error"),chunks=len(j.get("chunks",[]))))
 except Exception as e:errors.append(dict(path=str(path),error=str(e)))
progress=dict(kind="read_only_nonterminal_observation",completed_or_failed_object_reports=len(results),passed=sum(x["status"]=="PASS_WHOLE_REMOTE_BLOB"for x in results),complete_remote_bytes=sum(x["bytes"]for x in results if x["status"]=="PASS_WHOLE_REMOTE_BLOB"),failures=[x for x in results if x["status"]!="PASS_WHOLE_REMOTE_BLOB"],unstable_reads=errors,actual_request_receipt_files=len(list((R/"requests").rglob("*.receipt.json"))))
(O/"range-nonterminal-observation.json").write_text(json.dumps(progress,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(source_status=r["status"],source=p["pin"],progress=progress),sort_keys=True),flush=True)
