import ast,hashlib,json,subprocess,sys
from pathlib import Path
p=json.load(sys.stdin);root=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1/archive-optimization-v2");root.mkdir(exist_ok=False);control=root/"control";control.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
for name,text in p["files"].items():
 raw=text.encode();(control/name).write_bytes(raw)
 if name.endswith(".py"):ast.parse(raw,filename=str(control/name))
proof=json.loads(p["files"]["full-source-inverse.json"]);current=p["files"]["archive_evidence.py"];original=p["files"]["archive_evidence_original.py"]
assert sha(current.encode())==proof["candidate_sha256"]=="6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598"
assert sha(original.encode())==proof["original_sha256"]=="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
for before,after in reversed(proof["changes"]):
 assert current.count(after)==1;current=current.replace(after,before,1)
assert current==original
argv=[sys.executable,"-I","-S","-B",str(control/"transport_selfcheck.py")]
(root/"request.json").write_text(json.dumps({"argv":argv,"cwd":str(root)},sort_keys=True,indent=2)+"\n")
with(root/"child.stdout").open("xb")as out,(root/"child.stderr").open("xb")as err:
 result=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
identity=lambda q:{"bytes":q.stat().st_size,"sha256":sha(q.read_bytes())}
receipt={"argv":argv,"exit_code":result.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":identity(root/"child.stdout"),"stderr":identity(root/"child.stderr")}
(root/"receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
assert result.returncode==0
report=json.loads((root/"transport-selfcheck/report.json").read_bytes())
assert report["status"]=="PASS_ALL_ORIGINAL_TRANSPORT_ADMISSION_AND_BYTE_CONTROLS"and report["controls"]==8 and report["accepted"]==report["rejected"]==4
assert report["HIA_native_executed"]is False and report["Torch_executed"]is False
print(json.dumps({"status":"PASS_OWN_NAMESPACE_COMPLETE_PACKER_INVERSE_AND_ORIGINAL8_CONTROLS","control_report":identity(root/"transport-selfcheck/report.json"),"receipt":receipt,"whole_inverse_exact":True,"prior_archive_job_not_modified":True},sort_keys=True))
