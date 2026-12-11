import hashlib,json,os,pathlib,subprocess,sys
P=pathlib.Path
B=P("/home/qq/heptatorch-work/20261210-96be4b2d")
D=B/"native-source-review-logsoftmax-nan-publication-v1"
REST=B/"native-source-review-logsoftmax-nan-restored-v1"
W=P("/home/qq/heptatorch-work/20261211-1706-ci-forward")
payload=json.loads(sys.stdin.read())
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644)
def dump(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
assert not W.exists()
W.mkdir(mode=0o700)
for path,content in payload["files"].items():write(W/"source"/path,content.encode())
manifest_raw=(D/"manifest.json").read_bytes()
assert sha(manifest_raw)=="9babe00ef607980306f02ec075c18ae0d908312fd3d3f320381c0859fd2c6d6f"
manifest=json.loads(manifest_raw);prefix="workspace/HeptaTorch/"
rows=[r for r in manifest["members"] if r["name"].startswith(prefix)]
assert len(rows)==146
C=W/"checkout"
for row in rows:
 relative=row["name"][len(prefix):]
 source=REST/row["name"];assert source.is_file() and not source.is_symlink()
 raw=source.read_bytes()
 assert len(raw)==row["bytes"] and sha(raw)==row["sha256"],relative
 assert gitsha(raw)==payload["git_blobs"][relative],relative
 write(C/relative,raw)
profile="tools/current_runtime/logsoftmax_lastdim_nan_f32"
for name,h in {"manifest.json":"9babe00ef607980306f02ec075c18ae0d908312fd3d3f320381c0859fd2c6d6f","restore.py":"dbf4400d47d68de99e2eb47151070e6de000d040cfaaf0abdf8a90265450e5b1","run_isolated.py":"ccf88156e7012ced6b1686a4ec9705941c8381156d0ba4ca15341ba35de82022"}.items():
 raw=(D/name).read_bytes();assert sha(raw)==h
 write(C/profile/"recovery"/name,raw)
python=B/"native-activation-oracle-v1/python-base/bin/python3.12"
checker=W/"source/tests/check_frozen_softmax_inputs.py"
commands=[]
def run(name,expected):
 output=W/(name+".json")
 argv=[str(python),"-I","-S","-B",str(checker),"--repository",str(C),"--output",str(output)]
 child=subprocess.run(argv,capture_output=True,timeout=60)
 write(W/(name+".stdout"),child.stdout);write(W/(name+".stderr"),child.stderr)
 result=json.loads(output.read_bytes())
 commands.append(dict(name=name,argv=argv,exit_code=child.returncode,stdout_sha256=sha(child.stdout),stderr_sha256=sha(child.stderr),report_sha256=sha(output.read_bytes()),status=result["status"]))
 assert child.returncode==expected,(name,child.returncode,child.stderr.decode())
 return result
positive=run("complete-prospective-checkout",0)
assert positive["checked_files"]==146
target=C/profile/"native_logsoftmax_output_nan.hepta";original=target.read_bytes()
target.write_bytes(original+b"\n")
changed=run("changed-production-source",1)
assert "checkout differs" in changed["error"]
target.write_bytes(original);target.unlink()
missing=run("missing-production-source",1)
assert missing["exception_type"]=="FileNotFoundError"
write(target,original)
for row in rows:assert sha((C/row["name"][len(prefix):]).read_bytes())==row["sha256"]
dump(W/"report.json",dict(status="PASS_CHECKOUT_BINDING_AND_STALE_OR_MISSING_SOURCE_REFUSALS",bound_repo_files=146,all_repo_input_git_blob_identities_verified=True,positive=1,expected_refusals=2,commands=commands,source_code_sha256=sha(checker.read_bytes()),workflow_sha256=sha((W/"source/.github/workflows/native-softmax.yml").read_bytes()),native_execution_performed=False,frozen_inputs_modified=False))
print(json.dumps(dict(status="PASS_CHECKOUT_BINDING_AND_STALE_OR_MISSING_SOURCE_REFUSALS",bound_repo_files=146,expected_refusals=2,report=str(W/"report.json")),sort_keys=True),flush=True)
