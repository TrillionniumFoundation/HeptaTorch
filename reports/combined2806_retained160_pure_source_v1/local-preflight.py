import ast,hashlib,importlib.util,inspect,json,pathlib,subprocess,sys
q=json.loads(pathlib.Path("/tmp/heptatorch-native-combined2806-pure160-source-inputs-v1.json").read_bytes())
R=pathlib.Path("/tmp/heptatorch-native-combined2806-pure160-source-preflight-v1");R.mkdir();S=R/"source";S.mkdir()
for n,t in q["files"].items():
 p=S/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.encode())
 if n.endswith(".py"):ast.parse(t,filename=n)
launcher=q["files"]["desktop-launcher.py"];cut="report_path=NEW/'native160-v1/report.json';native=json.loads(report_path.read_bytes())"
assert launcher.count(cut)==1
gate=launcher.split(cut)[0]+"print('PASS_COMPLETE_CURRENT_AND_PRIOR160_PURE_SOURCE_INVERSES')\n"
cmd=[sys.executable,"-I","-S","-B","-c",gate]
result=subprocess.run(cmd,input=q["request"]["stdin"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=R)
(R/"stdout.bin").write_bytes(result.stdout);(R/"stderr.bin").write_bytes(result.stderr)
raw=(S/"process.py").read_bytes();assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("exact_process_signature",S/"process.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
inspect.signature(m.execute).bind([sys.executable,"-I","-S","-B","placeholder.py"],R,3600,cwd=R)
native_files=json.loads(pathlib.Path("/tmp/heptatorch-native-combined2806-original160-source-inputs-v1.json").read_bytes())["files"]
tree=ast.parse(q["files"]["replay.py"])
edits=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="edits" for t in node.targets))
native=native_files["runtime/run.py"];derived=native
for before,after in edits:
 assert derived.count(before)==1 and after not in derived
 derived=derived.replace(before,after)
ast.parse(derived)
for before,after in reversed(edits):
 assert derived.count(after)==1
 derived=derived.replace(after,before)
assert derived==native
p=dict(status="PASS" if result.returncode==0 and not result.stderr else "FAIL",argv=cmd,actual_original_reference_or_native_executed=False,exit_code=result.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),original_supervisor_signature_bound=True,complete_python_source_files=sum(n.endswith(".py") for n in q["files"]))
(R/"report.json").write_text(json.dumps(p,sort_keys=True,indent=2)+"\n")
print(result.stdout.decode());print(result.stderr.decode());print(json.dumps({k:v for k,v in p.items() if k!="argv"},sort_keys=True));sys.exit(result.returncode)
