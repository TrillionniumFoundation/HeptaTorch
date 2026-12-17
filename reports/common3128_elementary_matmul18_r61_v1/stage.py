import ast,hashlib,importlib.util,inspect,json,os,pathlib,sys
P=pathlib.Path("/data/heptatorch-elementary-matmul18-r61-source-packet-v1.json")
raw=P.read_bytes();assert len(raw)==103499 and hashlib.sha256(raw).hexdigest()=="b3cfb5268db2e27858bf580c8dc923aaa3ad86efbc70973743ec5ef9df194e63"
R=pathlib.Path("/data/heptatorch-elementary-matmul18-r61-v1");R.mkdir();D=R/"source";D.mkdir()
docs=json.loads(raw);assert len(docs)==12
for name,content in docs.items():
 assert pathlib.Path(name).name==name
 p=D/name
 with p.open("xb") as f:f.write(content.encode())
 os.chmod(p,0o644)
 if name.endswith(".py"):ast.parse(content,filename=str(p));compile(content,str(p),"exec")
indexraw=(D/"source-index.json").read_bytes();assert hashlib.sha256(indexraw).hexdigest()=="a62d65d66c23e6fd87c7a1c10604e7e317620f0dc3cd0fa65dc10e6e02332caa"
index=json.loads(indexraw)
for name,w in index["files"].items():
 b=(D/name).read_bytes();assert len(b)==w["bytes"] and hashlib.sha256(b).hexdigest()==w["sha256"]
assert (D/"process.py").stat().st_size==9586
s=importlib.util.spec_from_file_location("original9586",D/"process.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
out=R/"source-stage";out.mkdir();command=["/usr/bin/python3","-I","-S","-B",str(D/"normal18.py"),"--help"]
inspect.signature(m.execute).bind(command,out,120,cwd=R)
(out/"request-intent.json").write_text(json.dumps(dict(argv=command,cwd=str(R),source_index_sha256="a62d65d66c23e6fd87c7a1c10604e7e317620f0dc3cd0fa65dc10e6e02332caa"),sort_keys=True,indent=2)+"\n")
receipt=m.execute(command,out,120,cwd=R)
assert receipt["argv"]==command and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup")
for name,w in index["files"].items():
 b=(D/name).read_bytes();assert len(b)==w["bytes"] and hashlib.sha256(b).hexdigest()==w["sha256"]
report=dict(status="PASS_COMPLETE_SOURCE12_AND_ISOLATED_CLI_HELP",files=12,entry_bytes=11479,entry_sha256="623d0deba86b438f577a7ada868d7b77fca4e60a4c861ede5d5b9ed558f9e751",source_index_sha256="a62d65d66c23e6fd87c7a1c10604e7e317620f0dc3cd0fa65dc10e6e02332caa",process=receipt,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
(R/"source-stage-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report),flush=True)
