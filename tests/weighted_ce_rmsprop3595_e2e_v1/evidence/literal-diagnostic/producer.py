import importlib.util,json,struct
from pathlib import Path
r=Path("/tmp/HeptaTorch-weighted-ce-rmsprop3595-e2e48-H-v1/source")
spec=importlib.util.spec_from_file_location("literal_diagnostic",r/"native/public_wire.py");W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
class Capture:
 def issue(self,body,opcodes):self.body=body;return [dict(value=1,payload=b"")]
plan=json.loads((r/"cases.json").read_bytes())
for name in ("parameter","target","weight"):
 d=plan["cases"][0][name];obj=Capture();W.Session.create(obj,d);b=obj.body
 print(json.dumps(dict(name=name,description=d,header=struct.unpack_from("<8s3Q",b)[1:],record=list(struct.unpack_from("<8Q",b,32)),config=list(struct.unpack_from("<8Q",b,96)),payload_hex=b[160:].hex(),length=len(b)),sort_keys=True),flush=True)
