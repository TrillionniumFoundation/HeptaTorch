import ast,hashlib,json,os,pathlib,runpy,subprocess,sys,termios,tty
tty.setraw(sys.stdin.fileno())
print("READY_ONE_EXACT_SOURCE_PAYLOAD",flush=True)
p=json.loads(sys.stdin.buffer.readline())
root=pathlib.Path("/tmp/HeptaTorch-i64-cold-complete-source-v1")
root.mkdir(exist_ok=False)
repo=root/"repository";namespace="tools/current_runtime/training_fma3395_int64_argument_cold_v1"
pins={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,s in p.items():
 b=s.encode();q=repo/namespace/name;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 q.chmod(0o644);assert q.read_bytes()==b;pins[name]=pin(b)
 if name.endswith(".py"):ast.parse(b,filename=str(q));compile(b,str(q),"exec",dont_inherit=True)
here=repo/namespace
scope=runpy.run_path(str(here/"run.py"),run_name="source_only")
bound=scope["validate_controller"]()
inverses=[]
for before,after,journal in (("basis-actual-config.json","actual-config.json","config-inverse.json"),("basis-outer-bootstrap.py","outer-bootstrap.py","outer-bootstrap-inverse.json")):
 old=(here/before).read_bytes();new=(here/after).read_bytes();j=json.loads((here/journal).read_bytes())
 assert pin(old)==j["original"] and pin(new)==j["derived"]
 s=new.decode()
 for e in reversed(j["edits"]):
  assert s.count(e["after"])==e["count"];s=s.replace(e["after"],e["before"])
 assert s.encode()==old
 s=old.decode()
 for e in j["edits"]:
  assert s.count(e["before"])==e["count"];s=s.replace(e["before"],e["after"])
 assert s.encode()==new
 inverses.append(dict(original=pin(old),derived=pin(new),complete_inverse=True,complete_forward=True))
r=subprocess.run([sys.executable,"-I","-S","-B",str(here/"run.py"),"--help"],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
assert r.returncode==0 and r.stderr==b"" and b"--config" in r.stdout
for n,v in pins.items():assert pin((here/n).read_bytes())==v
result=dict(status="PASS_COMPLETE_I64_COLD_SOURCE_AND_ALL_DRIVER_CONFIG_OUTER_INVERSES",all14_inputs=pins,source_path=str(here),whole_driver_inverse_inputs=bound,config_and_outer_inverses=inverses,help=dict(argv=[sys.executable,"-I","-S","-B",str(here/"run.py"),"--help"],exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_text=r.stdout.decode(),stderr_text=r.stderr.decode()),all_inputs_unchanged=True,native_built=False,native_executed=False,Torch_executed=False)
(root/"source-preflight.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
