import base64,hashlib,json,pathlib,re,stat,sys,zlib
q=json.loads(sys.argv[1])
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def read(p,e):
 p=pathlib.Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path")
 before=p.stat()
 with p.open("rb")as f:b=f.read()
 after=p.stat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular original")
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable original")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole pin "+str(p));return b
root=pathlib.Path(q["root"])
raw={e["name"]:read(root/e["name"],e)for e in q["files"]}
M=parse(raw["MANIFEST.json"]);physical=parse(raw["PHYSICAL_FILES.json"]);idx=parse(raw["RECORDS_INDEX.json"])["files"]
encoded=b"".join(raw[e["file"]].strip()for e in M["parts"])
compressed=base64.b64decode(encoded,validate=True);need(base64.b64encode(compressed)==encoded,"canonical base64")
need(pin(compressed)==M["compressed"],"compressed pin")
z=zlib.decompressobj();b=z.decompress(compressed,M["decoded"]["bytes"]+1)
need(len(b)<=M["decoded"]["bytes"]and not z.unconsumed_tail,"decode bound")
b+=z.flush();need(z.eof and not z.unused_data and pin(b)==M["decoded"],"single complete compressed member")
X=parse(b);need(X["physical_index"]==physical,"physical index equality")
need(set(X["files"])==set(idx)and len(idx)==78 and len(physical)==173,"complete original membership")
for name,item in X["files"].items():
 value=item["whole_utf8"].encode()
 need(pin(value)==item["pin"]==idx[name]=={k:physical[name][k]for k in("bytes","sha256")},"archived original identity "+name)
total=0
for name,e in physical.items():
 value=read(e["path"],e);total+=len(value)
 if name in X["files"]:need(value==X["files"][name]["whole_utf8"].encode(),"archive equals actual original "+name)
J=parse(X["files"]["original-cold-v1/cold/build.json"]["whole_utf8"]);R=parse(X["files"]["original-cold-v1/REPORT.json"]["whole_utf8"]);rc=parse(X["files"]["operator-cold-v1/RECEIPT.json"]["whole_utf8"])
need(pin(X["files"]["original-cold-v1/cold/build.json"]["whole_utf8"].encode())==q["expected_build"],"root prior full build identity")
need(J["status"]=="FAIL"and J["error"]=="native tool refused: scan3920v1_27","original rejection")
need(J["units_planned"]==64 and len(J["units"])==28 and len(J["processes"])==len(R["children"])==29,"actual process population")
need(all(p["exit_code"]==0 for p in J["processes"][:-1]),"actual successful processes")
bad=J["processes"][-1];need(bad["name"]=="scan3920v1_27"and bad["exit_code"]==2 and bad["stdout_bytes"]==bad["stderr_bytes"]==0 and bad["stdout_EOF"]and bad["stderr_EOF"],"actual compiler refusal")
need(rc["exit_code"]==1 and rc["output_complete"]and not rc["supervisor_timeout"]and rc["error"]is None and rc["timeout_seconds"]==600 and rc["memory_max_bytes"]==4294967296,"actual original budget/failure")
unit=X["files"]["original-cold-v1/cold/scan3920v1_27.hepta"]["whole_utf8"]
m=re.search(r"(?m)^fn native_f32_owned_graph_query_r46_v1\(.*?(?=^end$)",unit,re.S)
need(m is not None,"failed complete query")
query=(m.group(0)+"end\n").encode()
need(pin(query)==q["failed_query"],"failed query whole pin")
name=r"[A-Za-z_][A-Za-z_0-9]*";decl=re.compile(r"("+name+r"):"+name);names=set()
for line in query.decode().splitlines():
 if line.startswith("fn ")or line.startswith("block "):
  a=line.find("(");b=line.find(")",a);lhs=line[a+1:b]
 elif line.startswith("  ")and" = "in line:lhs=line.split(" = ",1)[0].strip().strip("()")
 else:continue
 for n in decl.findall(lhs):names.add(n)
need(len(names)==2056,"independent all-result declaration count")
need(X["facts"]==M["facts"]and not X["facts"]["native_created"]and not X["facts"]["original318_started"],"failed source cannot qualify native")
print(json.dumps({"schema":"r47.failed-cold-root-readonly-archive-verification.v1","status":"PASS_COMPLETE_ORIGINAL_FAILURE_ARCHIVE","git_package_files":len(raw),"archived_original_records":len(idx),"actual_original_files_rechecked":len(physical),"actual_original_bytes_rechecked":total,"actual_compiler_processes":29,"actual_compiler_passed":28,"failed_unit":"scan3920v1_27","failed_unit_exit_code":2,"unstarted_units":35,"outer_exit_code":1,"source_query_declared_names":len(names),"source_query_highest_ssa_slot":len(names)-1,"link_executed":False,"new_native_created":False,"original318_executed":False,"compiler_executed_by_this_verifier":False},sort_keys=True))
