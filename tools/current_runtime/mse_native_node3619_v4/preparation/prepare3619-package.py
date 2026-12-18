from pathlib import Path
import hashlib,json
R=Path("/tmp/HeptaTorch-root-recovery-v1");O=R/"mse_native_node3619_v4";O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def copy(p,q):
 b=p.read_bytes();q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 q.chmod(0o644);assert q.read_bytes()==b
for src,label,manifest in [(R/"mse_loss3608_v2","basis-mse3608","native-source-manifest.json"),(R/"mse_native_node3617_v3","basis-core3617","source-lock.json"),(Path("/tmp/heptatorch-mse-gradient-hooks-v1/package"),"basis-hooks","source-lock.json")]:
 lock=json.loads((src/manifest).read_bytes())
 names=set(lock["files"])|{manifest}
 if (src/"README.md").exists():names.add("README.md")
 for name in sorted(names):
  raw=(src/name).read_bytes()
  if name in lock["files"]:assert pin(raw)==lock["files"][name],name
  copy(src/name,O/label/name)
for name in ("basis-mse3608_backward.hepta","mse3608_backward.hepta","whole-inverse.json"):
 copy(Path("/tmp/heptatorch-mse3619-edge-caller-review-v1")/name,O/"edge"/name)
copy(R/"mse-native-node-v2-preparation/compose3619-template.py",O/"compose.py")
interface=dict(schema="heptatorch.public-mse-native-node3619.interface.v4",source=dict(bytes=11677336,sha256="6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"),functions=3619,opcode=60121,request_words=[60121,1,1,"input","target","reduction",0,0],dtype="F32",reductions=dict(none=0,mean=1,sum=2),dedicated_two_parent_graph=True,explicit_edge_slots=[0,1],scalar_data_capacity="max(1,broadcast_numel)*4",native_qualification=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
(O/"interface.json").write_text(json.dumps(interface,sort_keys=True,indent=2)+"\n")
(O/"README.md").write_text("""# Dedicated public F32 MSE graph, explicit incoming edges

This package composes the complete admitted 3,602-function parent through the original 3,608 MSE source, the dedicated 3,617 graph core, the two incoming contribution hooks, and the two explicit edge calls. Every intermediate aggregate, original source gate and whole-source inverse is retained.

The VJP separately evaluates norm * (input - target) * grad and norm * (target - input) * grad. The first and second parent edges receive their own contributions even when both refer to the same tensor. Incoming ownership and dense layout follow the original gradient contract. Reduced scalar outputs keep actual broadcast-sized data capacity while their logical shape and AD scratch remain scalar.

The fixed public opcode, 192-case reference, all twelve observation fields, signed-zero/NaN rules and original comparison tolerances are unchanged. Full source admission grants no numerical qualification. The original 648-difference result remains preserved.

    python3 -I -S -B compose.py --parent /absolute/aggregate3602.hepta --output /fresh/source-output
""")
files={str(p.relative_to(O)):pin(p.read_bytes()) for p in sorted(O.rglob("*")) if p.is_file()}
(O/"source-lock.json").write_text(json.dumps(dict(schema="heptatorch.mse3619.complete-source-lock.v4",files=files),sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status="PREPARED_COMPLETE_MSE3619_SOURCE",files=len(files)+1,source=interface["source"])))

