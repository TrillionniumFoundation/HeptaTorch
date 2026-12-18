#!/usr/bin/env python3
import ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
root=Path("/dev/shm/heptatorch-ng6-div48-reference-r154-v1")
raw=(root/"packet.json").read_bytes()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert pin(raw)=={"bytes":343386,"sha256":"e7fdba3a41a048b1b9bdc9bb3b2bcc30dba464c4641d011a93cbb7d0762b14db"}
packet=json.loads(raw);source=root/"source";source.mkdir(exist_ok=False)
for name,row in packet["files"].items():
 assert Path(name).name==name
 value=row["text"].encode();assert pin(value)==row["pin"]
 if name.endswith(".py"):ast.parse(value,filename=name)
 with (source/name).open("xb") as f:f.write(value)
 assert (source/name).read_bytes()==value
spec=importlib.util.spec_from_file_location("div48_complete_source_proof",source/"source-proof.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
result=m.verify(source)
assert result["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL48_LITERAL_CASES"
assert [result[k] for k in ("cases","events","backwards","errors","mutations")]==[48,144,126,12,12]
assert not result["Torch_executed_here"] and not result["native_executed_here"]
encoded=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (root/"source-admission.json").open("xb") as f:f.write(encoded)
assert (root/"packet.json").read_bytes()==raw and (root/"source-admission.json").read_bytes()==encoded
print(json.dumps(dict(status=result["status"],cases=result["cases"],events=result["events"],backwards=result["backwards"],errors=result["errors"],source_manifest=result["source_manifest"],report=pin(encoded))),flush=True)
