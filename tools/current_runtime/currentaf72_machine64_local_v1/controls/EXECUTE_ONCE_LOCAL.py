import hashlib,json,os,pathlib,signal,subprocess,sys,time
root=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/owner/machine64-af72-v1")
started=time.monotonic()
argv=[sys.executable,"-I","-S","-B",str(root/"RUN_MACHINE64_LOCAL.py")]
p=subprocess.Popen(argv,cwd=str(root),env={"PATH":""},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timeout=False
try:out,err=p.communicate(timeout=max(0,600-(time.monotonic()-started)))
except subprocess.TimeoutExpired:
 timeout=True
 os.killpg(p.pid,signal.SIGKILL)
 out,err=p.communicate(timeout=15)
row={"schema":"heptatorch.actual-local-machine64-parent-terminal.v1","argv":argv,"cwd":str(root),"env":{"PATH":""},"pid":p.pid,"exit_code":p.returncode,"timed_out":timeout,"elapsed_seconds":time.monotonic()-started,"stdout_EOF":True,"stderr_EOF":True,"stdin":"DEVNULL","stdout":{"bytes":len(out),"sha256":hashlib.sha256(out).hexdigest()},"stderr":{"bytes":len(err),"sha256":hashlib.sha256(err).hexdigest()},"native_compiler_or_application_invoked":False,"hard_resource_qualification":False,"original_reader_outer_timeout_seconds":600}
for name,b in (("reader.stdout",out),("reader.stderr",err),("PARENT_TERMINAL.json",(json.dumps(row,indent=2,sort_keys=True)+"\n").encode())):
 with (root/name).open("xb") as f:f.write(b)
 assert (root/name).read_bytes()==b
print(json.dumps(row,sort_keys=True),flush=True)
print(out.decode(),end="",flush=True)
if err:print(err.decode(),file=sys.stderr,end="",flush=True)
raise SystemExit(p.returncode or int(timeout))
