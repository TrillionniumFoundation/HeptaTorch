import ast,hashlib,json,subprocess,sys,yaml
from pathlib import Path
root=Path("/workspace/scratch/96be4b2d4f31/root_recovery_v973/archive_ci_v2")
expected=json.loads("{\"tools/ci/corrected2364_archive_recovery_v1/recover.py\":{\"bytes\":12154,\"sha256\":\"9123890eff4bbc57f3b9ffbb750ea6ade325e393d847752c76d10b9de79ef335\",\"git\":\"08d218a0599a3378ad5d246e51d4fb92b5a1e923\"},\"tools/ci/corrected2364_archive_recovery_v1/run.py\":{\"bytes\":4920,\"sha256\":\"f8c6f9b195530a41f528835c21785025d5f686139db81731144043bba548d51b\",\"git\":\"d8a9eacc3d70ab2f4a76ea81f8d10034c84e7e23\"},\"tools/ci/corrected2364_archive_recovery_v1/config.json\":{\"bytes\":16836,\"sha256\":\"da041b4fd9d4e3464781aa86ad1e31cc4a77069a8df38cfa35874ea9b8f28967\",\"git\":\"55595eed1bdf15137953b65553e9c188d2b2e585\"},\"tools/ci/corrected2364_archive_recovery_v1/README.md\":{\"bytes\":2077,\"sha256\":\"25a93ea19264d92a0a20fd75a533c7e206a5249ec146d83ea9529898753d8ee2\",\"git\":\"76c5d5b5e0c591582fbbc38403e0939632222885\"},\"tools/ci/corrected2364_archive_recovery_v1/source-lock.json\":{\"bytes\":1257,\"sha256\":\"766c4a2d745be24593a076e67e1ece6c17c21943fe639c758dfd158fca483953\",\"git\":\"bfb592f53506efa39b2193c03523091a79f58d29\"},\".github/workflows/corrected2364-archive-recovery.yml\":{\"bytes\":12556,\"sha256\":\"dd1b5d50510b4f4dd521d62b0e5d87beef9a4001657e9d6c64061a8608d07131\",\"git\":\"41f68827070f2e309599e326daf7f7e62ec76353\"},\"tests/current_runtime_process.py\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"git\":\"d4341ebeaea9423433f92b1ea19807445a843724\"},\"tools/archive_evidence.py\":{\"bytes\":10190,\"sha256\":\"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796\",\"git\":\"4419019b27ec187040e0252e89b864539e2b5a37\"}}")
report={"status":"PASS_EXACT_SOURCE_ONLY","inputs":{},"python_ast":[],"json":[],"shell_checks":[],"product_executed":False,"workflow_executed":False}
for name,pin in expected.items():
    p=root/name
    raw=p.read_bytes()
    actual={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
    assert actual==pin,name
    report["inputs"][name]=actual
    if name.endswith(".py"):ast.parse(raw,filename=name);report["python_ast"].append(name)
    if name.endswith(".json"):json.loads(raw);report["json"].append(name)
wf=yaml.load((root/".github/workflows/corrected2364-archive-recovery.yml").read_text(),Loader=yaml.BaseLoader)
assert wf["on"]["push"]["branches"]==["codex/hia-native-20261210-closure"]
assert wf["permissions"]=={"contents":"read"}
assert wf["concurrency"]["cancel-in-progress"]=="false"
assert len(wf["jobs"])==1
job=wf["jobs"]["restore-original-records"]
assert job["timeout-minutes"]=="20" and len(job["steps"])==11
for i,step in enumerate(job["steps"]):
    if "run" in step:
        q=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        report["shell_checks"].append({"index":i,"name":step["name"],"exit_code":q.returncode,"stdout":q.stdout.decode(),"stderr":q.stderr.decode()})
        assert q.returncode==0,step["name"]
assert len(report["python_ast"])==4 and len(report["json"])==2 and len(report["shell_checks"])==6
report["workflow"]={"name":".github/workflows/corrected2364-archive-recovery.yml","pin":expected[".github/workflows/corrected2364-archive-recovery.yml"],"push":wf["on"]["push"],"jobs":len(wf["jobs"]),"steps":len(job["steps"]),"loader":"PyYAML "+yaml.__version__+" BaseLoader"}
out=root.parent/"archive_ci_v2_root_preflight.json"
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({"status":report["status"],"AST":4,"JSON":2,"shell":6,"steps":11,"report":str(out)},sort_keys=True))
