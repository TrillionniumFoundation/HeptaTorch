import hashlib,json,pathlib,resource,subprocess,sys,time
P=pathlib.Path
q=json.loads(sys.argv[1])
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,e): return pin(b)=={k:e[k] for k in ("bytes","sha256")}
def checked(p,e):
 assert p.is_file() and not p.is_symlink(),str(p)
 a=p.stat(); b=p.read_bytes(); c=p.stat()
 assert (a.st_ino,a.st_mtime_ns,a.st_size)==(c.st_ino,c.st_mtime_ns,c.st_size) and same(b,e),str(p)
 return b
root=P(q["package"]); seen={}
for e in q["files"]:
 b=checked(root/e["path"],e); assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha1"]
 seen[e["path"]]=pin(b)
authority=json.loads(q["authority"])
for name,row in authority["files"].items(): assert same(row["whole_utf8"].encode(),row["pin"]),name
actuals={}
for name,row in authority["files"].items():
 if name.endswith("/ACTUAL.json"):
  v=json.loads(row["whole_utf8"]); assert v["exit_code"]==0 and not v["timed_out"] and v["output_complete"]
  actuals[name]=v
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 resource.setrlimit(resource.RLIMIT_CPU,(120,120))
t=time.monotonic()
p=subprocess.run([sys.executable,"-I","-S","-B",str(root/"VERIFY_RECORDS.py")],cwd=root,capture_output=True,timeout=120,preexec_fn=limits)
elapsed=time.monotonic()-t
for e in q["files"]:checked(root/e["path"],e)
r={"schema":"r47.complex32-warnings-root-records.v1","scope":"Record-only; no new native, Torch or source model execution.","command":[sys.executable,"-I","-S","-B",str(root/"VERIFY_RECORDS.py")],"wall_limit_seconds":120,"address_space_limit_bytes":2147483648,"actual_elapsed_seconds":elapsed,"exit_code":p.returncode,"stdout":{"whole_utf8":p.stdout.decode(),**pin(p.stdout)},"stderr":{"whole_utf8":p.stderr.decode(),**pin(p.stderr)},"whole_package_files":seen,"whole_authority_records":len(authority["files"]),"original_actuals":actuals}
out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
(out/"REQUEST.json").write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
(out/"CONTROLLER.py").write_text(q["controller"])
rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(rb)
print(json.dumps({"report":{"path":str(out/"REPORT.json"),**pin(rb)},"actual":r},sort_keys=True))
assert p.returncode==0 and not p.stderr
