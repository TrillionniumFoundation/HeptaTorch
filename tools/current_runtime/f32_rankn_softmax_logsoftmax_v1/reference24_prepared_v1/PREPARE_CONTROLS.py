import ast,base64,hashlib,json,math,os,pathlib,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
start=time.monotonic();r=pathlib.Path("/tmp/heptatorch-rankn-softmax-reference-r76-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
raw=base64.b64decode("".join((r/("INSTALL_PAYLOAD.part"+str(i).zfill(4))).read_text() for i in range(6)),validate=True)
assert pin(raw)=={"bytes":195143,"sha256":"f275d3ef04adbbc834ab0a160ca2a2d7dbaa5d65847e3c3ecf0d41a214eebd70","git_blob_sha":"452cca6fdacc6df9eb403333caa93689a53e9ff2"}
p=json.loads(raw);assert p["root"]==str(r)
rows=[]
for row in p["files"]:
 n=pathlib.PurePosixPath(row["path"]);assert not n.is_absolute() and ".." not in n.parts
 b=row["raw"].encode();assert pin(b)==row["content"];f=r/str(n);f.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(f,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 with os.fdopen(fd,"wb") as g:g.write(b);g.flush();os.fsync(g.fileno())
 assert f.read_bytes()==b
 if f.suffix==".py":ast.parse(b)
 rows.append({"path":str(f),"content":pin(b)})
q=json.loads((r/"REQUEST_REFERENCE.v1.json").read_bytes());assert q["kind"]=="reference" and q["cohort"]=={"cases":24,"stages":72}
assert pin((r/"REQUEST_REFERENCE.v1.json").read_bytes())==p["request"]
for row in q["control_inputs"]:
 f=pathlib.Path(row["path"]);assert f.is_file() and not f.is_symlink() and pin(f.read_bytes())==row["content"]
m=json.loads(pathlib.Path(q["site_manifest"]["path"]).read_bytes());assert len(m)==15400 and sum(x["bytes"] for x in m.values())==794430212
plan=json.loads((r/"controls/PLAN24_SOFTMAX.json").read_bytes());assert plan["cohorts"]["rankn24"]==list(range(24)) and len(plan["cases"])==24
for x in plan["cases"]:
 b=bytes.fromhex(x["storage_hex"]);assert pin(b)==x["storage_pin"] and len(b)==4*len(x["storage_words"])
 assert x["storage_words"]==[int.from_bytes(b[i:i+4],"little") for i in range(0,len(b),4)]
 assert x["operations"]==["softmax","log_softmax"] and x["dtype"]==0 and x["requires_grad"] is False
 assert 5<=len(x["shape"])<=64 and x["logical_count"]==math.prod(x["shape"])<=262144 and -len(x["shape"])<=x["axis"]<len(x["shape"])
 assert x["normalized_axis"]==x["axis"]%len(x["shape"]) and math.prod(x["base_shape"])==len(x["storage_words"])
 if x["logical_count"]:assert x["storage_offset"]+sum((n-1)*s for n,s in zip(x["shape"],x["strides"]))<len(x["storage_words"])
ref=(r/"controls/CHECK_SOFTMAX24_REFERENCE.py").read_text();native=(r/"controls/CHECK_SOFTMAX24_NATIVE.template.py").read_text()
for name,nextname in [("audit_wire","run_case"),("run_case","main")]:
 a=ref[ref.index("def "+name):ref.index("def "+nextname)];b=native[native.index("def "+name):native.index("def "+nextname)];assert a==b
assert "IMAGE=(0, 'UNBOUND')" in native and "BINDING_SCHEMA='UNBOUND'" in native and "BINDING_INPUT_COUNT=0" in native
assert q["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
report={"status":"PASS_COMPLETE_CREATE_ONLY_CONTROLS_AST_AND_FIXED_PLAN_PREFLIGHT","files":rows,"request":p["request"],"site_manifest":q["site_manifest"],"site_population_manifest_only":{"files":15400,"bytes":794430212},"shared_run_case_and_wire_equal":True,"native_template_UNBOUND":True,"cases":24,"stages":72,"limits":{"CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456,"nice":19},"CPU_seconds":time.process_time(),"wall_seconds":time.monotonic()-start,"Torch_executed":False,"native_or_VM_executed":False,"full_site_audit_deferred_to_original_reference_worker":True}
assert report["CPU_seconds"]<10 and report["wall_seconds"]<15
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (r/"PREPARE_REPORT.json").open("xb") as f:f.write(b)
print(json.dumps({"status":report["status"],"REPORT":pin(b),"cases":24,"stages":72,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True))
