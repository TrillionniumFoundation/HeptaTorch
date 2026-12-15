"""Run immutable complete-input planning and complete archive/readback."""
import hashlib,json,subprocess,sys
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-saved-domain-complete-publication-v3")
def pin(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):
 with path.open("x")as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n")
stage=json.loads((BASE/"authority/source-stage.json").read_bytes())
assert stage["status"]=="PASS_SOURCE_ONLY_SYNTAX_AND_EXACT_STAGING"
assert all(pin(BASE/"source"/name)==identity for name,identity in stage["producer_files"].items())
for label,tail in [("plan",[str(BASE/"source/prepare_plan.py")]),
                   ("archive",[str(BASE/"source/pack.py"),"--plan",str(BASE/"plan.json"),"--output",str(BASE/"archive")])]:
 argv=["/usr/bin/python3.12","-I","-S","-B",*tail]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=14400)
 (BASE/(label+".stdout")).write_bytes(p.stdout);(BASE/(label+".stderr")).write_bytes(p.stderr)
 dump(BASE/(label+"-process.json"),dict(argv=argv,exit_code=p.returncode,stdout=pin(BASE/(label+".stdout")),
  stderr=pin(BASE/(label+".stderr")),stdout_EOF=True,stderr_EOF=True))
 assert p.returncode==0 and not p.stderr,(label,p.returncode,p.stderr.decode(errors="replace"))
 print(p.stdout.decode(),end="",flush=True)
assert all(pin(BASE/"source"/name)==identity for name,identity in stage["producer_files"].items())
print(json.dumps(dict(status="PASS_COMPLETE_FOUR_SAVED_DOMAIN_ARCHIVE",
 archive=pin(BASE/"archive/complete.tar.xz"),manifest=pin(BASE/"archive/files.json"),
 receipt=pin(BASE/"archive/archive-receipt.json"),qualification=pin(BASE/"authority/qualification-summary.json"),
 new_native_or_Torch_executed=False,old_failures_preserved=True),sort_keys=True),flush=True)
