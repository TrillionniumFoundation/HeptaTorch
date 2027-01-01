from pathlib import Path
import hashlib,importlib.util,json,os,re,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(19)
start,cpu=time.monotonic(),time.process_time();root=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-rankn-state-v2");p=root/"source-v2/package";bpath=p/"tools/current_runtime/build.py";bb=bpath.read_bytes();assert len(bb)==18797 and hashlib.sha256(bb).hexdigest()=="e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"
s=importlib.util.spec_from_file_location("original_builder",bpath);B=importlib.util.module_from_spec(s);s.loader.exec_module(B)
build=json.loads((root/"native82680f16-adam-state-local-v1/cold/build.json").read_bytes());rows=[]
for u in build["units"]:
 b=(root/"native82680f16-adam-state-local-v1/cold"/(u["name"]+".hepta")).read_bytes();assert hashlib.sha256(b).hexdigest()==u["source_sha256"]
 d=B.parse_source(b,unit=True);calls=[m[1].decode()for m in re.finditer(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',b)];assert len(calls)==b.count(b" = call(")and set(calls)==set().union(*d["calls"].values())
 rows.append(dict(unit=u["name"],source_bytes=len(b),source_sha256=u["source_sha256"],definitions=len(d["definitions"]),exports=len(d["exports"]),imports=len(d["imports"]),call_instructions=len(calls),imported_call_instructions=sum(n in d["imports"]for n in calls),imported_targets=sorted(d["imports"])))
r=dict(status="PASS_COMPLETE64_SOURCE_CALL_POPULATION",units=rows,totals={k:sum(x[k]for x in rows)for k in("definitions","exports","imports","call_instructions","imported_call_instructions")},stack=build["stack"],limits=B.LIMITS,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_executed=False,machine_code_decoded=False)
out=root/"COMPLETE64_SOURCE_CALL_POPULATION.v2.json";raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with out.open("xb")as f:assert f.write(raw)==len(raw)
assert out.read_bytes()==raw
print(json.dumps(dict(totals=r["totals"],stack=r["stack"],report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()),CPU_seconds=r["CPU_seconds"],wall_seconds=r["wall_seconds"])))
