import base64,hashlib,json,pathlib,subprocess,sys,time
raw=pathlib.Path("/tmp/HeptaTorch-current-clone3143-build-sourcecheck-input.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="e8e47717c6137edf0c925f891645b560710a7d3915a1fbe86f3968635f415a22"
payload=json.loads(raw);d=pathlib.Path("/tmp/HeptaTorch-current-clone3143-build-sourcecheck-v1");d.mkdir(exist_ok=False);r=d/"repository"
for f in payload["files"]:
 p=pathlib.PurePosixPath(f["path"]);assert not p.is_absolute() and ".." not in p.parts
 data=f["content"].encode();assert len(data)==f["bytes"] and hashlib.sha256(data).hexdigest()==f["sha256"]
 out=r/p;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open("xb") as w:w.write(data)
 if out.suffix==".py":compile(data,str(out),"exec")
entry=r/"tools/current_runtime/current_f64_clone_chain_v1/build.py"
argv=[sys.executable,"-I","-S","-B",str(entry),"--project",str(r),"--parent","/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta","--help"]
start=time.monotonic();p=subprocess.run(argv,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
(d/"help.stdout").write_bytes(p.stdout);(d/"help.stderr").write_bytes(p.stderr)
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
report=dict(schema="heptatorch.current-f64-clone3143.actual-Python-sourcecheck.v1",files=len(payload["files"]),all_new_python_sources_compiled=True,argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,HIA_source_compose_executed=False,native_executed=False,Torch_executed=False)
(d/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report))
assert p.returncode==0 and not p.stderr and b"--parent3125" in p.stdout
