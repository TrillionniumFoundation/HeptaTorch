from pathlib import Path
import hashlib,json,subprocess,sys,time,zipfile,stat
root=Path("/tmp/heptatorch-constructor2831-c10d-v2")
out=root/"formal-execution-v1";out.mkdir()
actual=Path("/tmp/heptatorch-fe99-source-c10d-v2/actual.hepta")
canonical=actual.with_name("canonical.hepta")
partition=actual.with_name("fe_partition.py");guard=actual.with_name("bounded_guard.py")
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(p.stat().st_mode))
inputs=[actual,canonical,partition,guard,*sorted(p for p in root.iterdir() if p.is_file())]
before={str(p):pin(p) for p in inputs}
stages=[]
for stage,script in (("source","run-source.py"),("controls","test-source-controls.py")):
 folder=out/stage;folder.mkdir();report=folder/"report.json"
 argv=[sys.executable,"-I","-S","-B",str(root/script),"--actual",str(actual),"--canonical",str(canonical),"--partition",str(partition),"--guard",str(guard),"--domain",str(root/"constructor_domain.py"),"--basis",str(root),"--output",str(report)]
 request=dict(argv=argv,cwd=str(root),timeout_seconds=30)
 (folder/"request.json").write_text(json.dumps(request,indent=2,sort_keys=True)+"\n")
 started=time.monotonic()
 result=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
 (folder/"stdout.log").write_bytes(result.stdout);(folder/"stderr.log").write_bytes(result.stderr)
 receipt=dict(stage=stage,elapsed_seconds=time.monotonic()-started,exit_code=result.returncode,stdout_eof=True,stderr_eof=True,timed_out=False,stdout=pin(folder/"stdout.log"),stderr=pin(folder/"stderr.log"))
 (folder/"terminal.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
 assert result.returncode==0 and not result.stderr
 receipt["report"]=pin(report);stages.append(receipt)
assert {str(p):pin(p) for p in inputs}==before
(out/"inputs-before-after.json").write_text(json.dumps(dict(inputs=before,all_original_inputs_unchanged=True),indent=2,sort_keys=True)+"\n")
(out/"summary.json").write_text(json.dumps(dict(status="PASS_ACTUAL2831_CONSTRUCTOR27_SOURCE_AND_CONTROLS",stages=stages,source_only=True,original35_native_still_required=True),indent=2,sort_keys=True)+"\n")
print(json.dumps(dict(status="PASS_ACTUAL2831_CONSTRUCTOR27_SOURCE_AND_CONTROLS",stages=stages,source_only=True),sort_keys=True))
