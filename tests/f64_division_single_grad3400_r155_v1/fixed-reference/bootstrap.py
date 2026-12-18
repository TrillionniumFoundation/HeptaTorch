import hashlib,importlib.util,json,os,sys,zlib
from pathlib import Path
g=Path("/data/heptatorch-ng6-singlediv80-reference-input-r155-v1.json.gz").read_bytes();assert len(g)==64624 and hashlib.sha256(g).hexdigest()=="962ea666d8d4c469bea6ea9a3c83e6737ad152f3ddfd296498e1c481fa775089"
d=zlib.decompressobj(31);raw=d.decompress(g,532286+1);assert not d.unconsumed_tail;raw+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==532286 and hashlib.sha256(raw).hexdigest()=="647cf8da96dddbd4ea1f3f94803889024f4d6840f1003e81b234f1ec389e6ea0"
D=json.loads(raw);R=Path(D["root"]);os.umask(0o022);R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir()
for name,row in D["files"].items():
 assert Path(name).name==name
 value=row["text"].encode();assert len(value)==row["pin"]["bytes"] and hashlib.sha256(value).hexdigest()==row["pin"]["sha256"]
 with (S/name).open("xb") as f:f.write(value)
 assert (S/name).read_bytes()==value
with (R/"frozen-package.json").open("xb") as f:f.write(raw)
spec=importlib.util.spec_from_file_location("singlediv80_before_Torch_complete_source_admission",S/"source-proof.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
proof=m.verify(S);assert "torch" not in sys.modules and proof["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"
with (R/"source-admission.json").open("x") as f:json.dump(proof,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
print(json.dumps(dict(status=proof["status"],cases=proof["cases"],events=proof["events"],backwards=proof["backwards"],Torch_executed=False)),flush=True)
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(S/"run.py"),"--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json","--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","--source-manifest-sha256","24e1b17401f50920fbcd235bfec6ba086d47839242dbf1e59c45a0df4bb044cb","--output",str(R/"actual")])
