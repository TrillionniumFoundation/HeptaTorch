import ast,hashlib,inspect,json,sys,types
from pathlib import Path
r=Path("/tmp/heptatorch-f64-typed-static-v2");r.mkdir(exist_ok=False)
spec=json.loads(Path("/tmp/heptatorch-f64-typed-static-v2-files.json").read_bytes())
for name,text in spec["files"].items():
 p=r/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode());ast.parse(text)
 if name in spec["manifest"]:
  pin=spec["manifest"][name]
  assert len(text.encode())==pin["bytes"] and hashlib.sha256(text.encode()).hexdigest()==pin["sha256"]
sys.path.insert(0,str(r/"tests"))
from f64_view import run
m=types.ModuleType("typed_control_contract");m.__file__=str(r/"contract.py")
exec(compile((r/"contract.py").read_bytes(),m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
packet,proof=m.native_adapter(run,{"rows":{},"payloads":{}})
replay,replayproof=m.replay_adapter(run,packet,Path("/tmp/unused-no-native"))
answer=dict(status="PASS_EXACT_SOURCE_INVERSES_ONLY",original_files_verified=sum(name in spec["manifest"] for name in spec["files"]),native_executed=False,Torch_executed=False,
 packet_and_complete_owner=proof,original_1175_qualifier=replayproof,
 unchanged_source_body_pins={key:hashlib.sha256(inspect.getsource(obj).encode()).hexdigest() for key,obj in [
 ("original_owner",run.native.OwnerModel),("original_packet_controls",run.native.packet_controls),("original_qualify",run.qualify)]})
(r/"report.json").write_text(json.dumps(answer,sort_keys=True,indent=2)+"\n")
print(json.dumps(answer,sort_keys=True))
