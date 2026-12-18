#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,shutil
R=Path("/tmp/HeptaTorch-root-recovery-v1")
G=R/"mse-native-node-v2-preparation"
OUT=R/"mse_native_node3617_v3"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
OUT.mkdir(exist_ok=False)
old=(G/"generate.py").read_bytes();body=old.decode();changes=[]
for before,after in [
 ('ROOT=Path("/tmp/HeptaTorch-root-recovery-v1")','ROOT=HERE'),
 ('PARENT=ROOT/"mse3608-source-actual-v1/aggregate.hepta"','PARENT=Path(parent)'),
 ('OUT=ROOT/"mse-native-node-v2-preparation/generated-v3"','OUT=Path(out)'),
 ('capacity_path=Path("/tmp/heptatorch-mse-scalar-capacity-v1/package/scalar-capacity.hepta")','capacity_path=HERE/"capacity/scalar-capacity.hepta"')]:
 count=body.count(before);need(count==1,"one whole producer binding");body=body.replace(before,after);changes.append(dict(before=before,after=after,count=count))
new=body.encode();ast.parse(new);back=body
for e in reversed(changes):
 need(back.count(e["after"])==e["count"],"exact generator inverse");back=back.replace(e["after"],e["before"])
need(back.encode()==old,"all original producer bytes inverse")
(OUT/"basis-generate.py").write_bytes(old);(OUT/"producer-source.py").write_bytes(new)
wrapper='from pathlib import Path\nHERE=Path(__file__).resolve().parent\ndef generate(parent,out):\n    namespace={"__file__":str(HERE/"producer-source.py"),"HERE":HERE,"parent":parent,"out":out}\n    exec(compile((HERE/"producer-source.py").read_bytes(),str(HERE/"producer-source.py"),"exec"),namespace,namespace)\n    return namespace["source"].encode(),namespace["proof"]\n'
ast.parse(wrapper);(OUT/"producer.py").write_text(wrapper)
inverse=dict(schema="heptatorch.mse-node3617.whole-producer-inverse.v1",original=pin(old),derived=pin(new),changes=changes,literal_indentation_preserved=True,whole_original_byte_inverse=True)
(OUT/"generator-inverse.json").write_text(json.dumps(inverse,sort_keys=True,indent=2)+"\n")
(OUT/"compose.py").write_bytes((G/"compose-template-v3.py").read_bytes())
for name in ("basis-call-checker.py","basis-source-checker.py","basis-ssa-slot-checker.py","basis-dense-builder.py"):
 (OUT/name).write_bytes((R/"mse_loss3608_v2"/name).read_bytes())
shutil.copytree("/tmp/heptatorch-mse-scalar-capacity-v1/package",OUT/"capacity")
(OUT/"functions").mkdir();generated=G/"generated-v3";proof=json.loads((generated/"preparation.json").read_bytes())
for name in proof["added_functions"]+proof["changed_functions"]:
 (OUT/"functions"/(name+".hepta")).write_bytes((generated/(name+".hepta")).read_bytes())
official=OUT/"official";official.mkdir()
for name in ("Loss.cpp","LICENSE"):(official/name).write_bytes((R/"mse_loss3608_v2/official"/name).read_bytes())
for name in ("BinaryOpsKernel.cpp","PointwiseOpsKernel.cpp"):(official/name).write_bytes((R/"mse3608-official-kernels-v1"/name).read_bytes())
orig=json.loads((R/"mse_loss3608_v2/official/source-index.json").read_bytes())
rows=orig["files"]+[
 dict(path="BinaryOpsKernel.cpp",upstream="aten/src/ATen/native/cpu/BinaryOpsKernel.cpp",git_blob="1590e2ae24c75bb7c107bdc7d8996e25680b9b8c",**pin((official/"BinaryOpsKernel.cpp").read_bytes())),
 dict(path="PointwiseOpsKernel.cpp",upstream="aten/src/ATen/native/cpu/PointwiseOpsKernel.cpp",git_blob="b7ba5149b4b4d64ba74f20426488454296268554",**pin((official/"PointwiseOpsKernel.cpp").read_bytes()))]
(official/"source-index.json").write_text(json.dumps(dict(schema="heptatorch.mse-native-node3617.official-source.v1",repository="pytorch/pytorch",commit=orig["commit"],files=rows),sort_keys=True,indent=2)+"\n")
interface=dict(schema="heptatorch.mse-native-node3617.interface.v2",source=proof["source"],parent=proof["parent"],functions=3617,public_opcode=60121,graph_tags=[63280,63281,63282],input_dtype="F32",target_dtype="F32",reductions=dict(none=0,mean=1,sum=2),dedicated_two_parent_VJP=True,actual_reduced_data_capacity_retained=True,incoming_owned_and_direct_hooks_required=True,native_qualification=False,numerical_qualification=False,whole_PyTorch_rewrite_complete=False)
(OUT/"interface.json").write_text(json.dumps(interface,sort_keys=True,indent=2)+"\n")
(OUT/"README.md").write_text("""# Dedicated public F32 MSE graph core

This component replaces the arithmetic-composition MSE graph with a dedicated two-parent node. It retains the existing public opcode 60121 and fixed 192-case matrix.

The forward path preserves the admitted subtraction, square and reduction arithmetic. Reduced results receive actual data capacity max(1, broadcast_numel) * 4, while scalar geometry, owner span and AD scratch remain one F32 element. The backward path computes norm * (input - target) * grad and norm * (target - input) * grad separately, retaining each input through the original Saved mechanism. Whole original function inverses and the original source, call, DAG, SSA and block-argument gates remain required.

The 3,617-function source core still requires the incoming-owned and first-write graph hooks before native and numerical qualification. The original 648 observed differences are retained. Source admission grants no numerical result.

Reproduce from the complete pinned 3,608 parent:

    python3 -I -S -B compose.py --parent /absolute/aggregate3608.hepta --output /fresh/output
""")
for p in OUT.rglob("*"):
 if p.is_file():p.chmod(0o644)
files={str(p.relative_to(OUT)):pin(p.read_bytes()) for p in sorted(OUT.rglob("*")) if p.is_file()}
lock=dict(schema="heptatorch.mse-native-node3617.source-lock.v2",files=files)
(OUT/"source-lock.json").write_text(json.dumps(lock,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status="PREPARED_COMPLETE_MSE_GRAPH_CORE_SOURCE",files=len(files)+1,lock=pin((OUT/"source-lock.json").read_bytes()),source=proof["source"]),sort_keys=True))
