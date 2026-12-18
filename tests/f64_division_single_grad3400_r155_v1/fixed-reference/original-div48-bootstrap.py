import hashlib,importlib.util,json,os,sys
from pathlib import Path
raw=sys.stdin.buffer.read();assert len(raw)==343386 and hashlib.sha256(raw).hexdigest()=="e7fdba3a41a048b1b9bdc9bb3b2bcc30dba464c4641d011a93cbb7d0762b14db"
D=json.loads(raw);R=Path(D["root"]);os.umask(0o022);R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir()
for name,row in D["files"].items():
 assert Path(name).name==name
 value=row["text"].encode();assert len(value)==row["pin"]["bytes"] and hashlib.sha256(value).hexdigest()==row["pin"]["sha256"]
 with (S/name).open("xb") as f:f.write(value)
 assert (S/name).read_bytes()==value
with (R/"frozen-package.json").open("xb") as f:f.write(raw)
spec=importlib.util.spec_from_file_location("div48_before_Torch_complete_source_admission",S/"source-proof.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
proof=m.verify(S);assert "torch" not in sys.modules and proof["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL48_LITERAL_CASES"
with (R/"source-admission.json").open("x") as f:json.dump(proof,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
print(json.dumps(dict(status=proof["status"],cases=proof["cases"],events=proof["events"],backwards=proof["backwards"],Torch_executed=False)),flush=True)
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(S/"run.py"),"--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json","--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","--source-manifest-sha256","ea9e45ffbd7481fbcf16b7502f5cea1b652acaeb04db4d8343558758c8ca70fa","--output",str(R/"actual")])
