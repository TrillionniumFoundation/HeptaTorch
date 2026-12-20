"""Freeze eight new cases; no native or Torch process executes here."""
import hashlib,json,math,struct
from pathlib import Path
W=Path("/tmp/HeptaTorch-relu-sqrt-peer-edge-v1")
W.mkdir(exist_ok=False)
def raw(values):
 return struct.pack("<"+"d"*len(values),*[float.fromhex(x) for x in values]).hex()
def vec(shape,values):return dict(shape=shape,values_hex=values,data_hex=raw(values))
cases=[
 dict(name="relu_signed_zero_repeat",operation="relu",mode="boundary",
      input=vec([4],["-0x1p+1","-0x0p+0","0x0p+0","0x1.8p+1"]),
      seed=vec([4],["0x1p+0","-0x1p+1","0x1.8p+1","-0x1p+2"]),backward_steps=2,
      oracle_observation_required=["negative-zero output sign","zero leaf-gradient signs"],
      finite_analytic_leaf_gradient=["0","0","0","-4"]),
 dict(name="sqrt_nonfinite_seed_retention",operation="sqrt",mode="boundary",
      input=vec([7],["-0x1p+0","0x0p+0","0x0p+0","-0x0p+0","-0x0p+0","0x1p+2","0x1.2p+3"]),
      seed=vec([7],["0x1p+0","0x0p+0","0x1p+1","0x0p+0","-0x1.8p+1","0x1p+2","0x1.8p+2"]),backward_steps=2,
      oracle_observation_required=["NaN from negative sqrt input","NaN or infinity at each signed-zero/seed cell",
                                   "original finite seed remains output.grad even where leaf.grad is nonfinite"],
      finite_analytic_leaf_gradient=None),
 dict(name="relu_strided_parent_release",operation="relu",mode="strided_parent_release",
      input=vec([2,3],["-0x1p+1","-0x0p+0","0x1.8p+1","0x0p+0","0x1p+2","-0x1.4p+2"]),
      transpose=[0,1],seed=vec([3,2],["0x1p+0","0x1p+1","0x1.8p+1","0x1p+2","0x1.4p+2","0x1.8p+2"]),
      backward_steps=1,finite_analytic_leaf_gradient=["0","0","5","0","4","0"]),
 dict(name="sqrt_strided_parent_release",operation="sqrt",mode="strided_parent_release",
      input=vec([2,3],["0x1p+0","0x1p+2","0x1.2p+3","0x1p+4","0x1.9p+4","0x1.2p+5"]),
      transpose=[0,1],seed=vec([3,2],["0x1p+1","0x1p+3","0x1p+2","0x1.4p+3","0x1.8p+2","0x1.8p+3"]),
      backward_steps=1,finite_analytic_leaf_gradient=["1","1","1","1","1","1"]),
 dict(name="relu_nested_parent_release",operation="relu",mode="nested_parent_release",
      input=vec([3],["-0x1p+1","0x0p+0","0x1.8p+1"]),
      seed=vec([3],["0x1p+1","0x1.8p+1","0x1p+2"]),backward_steps=2,
      finite_analytic_leaf_gradient=["0","0","4"]),
 dict(name="sqrt_nested_parent_release",operation="sqrt",mode="nested_parent_release",
      input=vec([3],["0x1p+0","0x1p+4","0x1.44p+6"]),
      seed=vec([3],["0x1p+2","0x1p+5","0x1.bp+6"]),backward_steps=2,
      finite_analytic_leaf_gradient=["1","1","1"]),
 dict(name="relu_saved_output_mutation",operation="relu",mode="saved_output_mutation",
      input=vec([2],["-0x1p+0","0x1p+1"]),seed=vec([2],["0x1p+0","0x1p+1"]),backward_steps=1,
      mutation=dict(target="output.detach() sharing output storage",torch="with torch.no_grad(): alias.fill_(7.0)",
                    native_adapter_required="bind an existing actual in-place fill command and its grad-mode/version semantics; do not invent an opcode"),
      expected_reference_rejection=dict(exception="RuntimeError",message_contains=["modified","inplace","version"]),
      observe_failed_prefix=["leaf.grad","output.grad","output bytes and version","alias bytes and version",
                             "seed bytes/metadata","original input bytes"],
      rollback_assumed=False),
 dict(name="sqrt_saved_output_mutation",operation="sqrt",mode="saved_output_mutation",
      input=vec([2],["0x1p+0","0x1p+2"]),seed=vec([2],["0x1p+0","0x1p+1"]),backward_steps=1,
      mutation=dict(target="output.detach() sharing output storage",torch="with torch.no_grad(): alias.fill_(7.0)",
                    native_adapter_required="bind an existing actual in-place fill command and its grad-mode/version semantics; do not invent an opcode"),
      expected_reference_rejection=dict(exception="RuntimeError",message_contains=["modified","inplace","version"]),
      observe_failed_prefix=["leaf.grad","output.grad","output bytes and version","alias bytes and version",
                             "seed bytes/metadata","original input bytes"],
      rollback_assumed=False)]
for row in cases:
 for key in ("input","seed"):
  v=row[key];assert math.prod(v["shape"])*8==len(bytes.fromhex(v["data_hex"]))
  assert struct.pack("<"+"d"*math.prod(v["shape"]),*map(float.fromhex,v["values_hex"])).hex()==v["data_hex"]
matrix=dict(schema="heptatorch.relu-sqrt.peer-eight.raw-binary64.v1",dtype="float64",cases=cases,
 common_observations=["raw logical data bytes","shape","element strides","requires_grad","is_leaf","retains_grad",
 "complete seed bytes, shape, strides, storage identity before and after every backward",
 "leaf.grad and output.grad after every backward or failure","all available version counters"],
 native_lifetime_contract="Tensor.release revokes the public handle; actual retained graph edges must still support the recorded downstream backward.",
 torch_lifetime_operation="Remove only the public parent Python variable, retain the leaf/output, and record weakref liveness without requiring collection.",
 finite_comparison=dict(relative="2e-14",absolute="2e-15"),
 nonfinite_comparison="Record exact raw bits. Compare NaN classification, infinity sign and signed-zero sign explicitly; report NaN payload byte differences separately, never hide them in isclose.",
 source_scope=dict(baseline_projected="108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e",
                   baseline_image="07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003",
                   new_candidate_not_yet_bound=True),
 reference=dict(torch_version="2.15.0+cpu",torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
 interpreter_sha256="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574",
 complete_installed_distribution_qualification=False),
 original_seven_matrix_unchanged=True,prepared_only=True,torch_executed=False,native_executed=False,
 source33_qualified=False,default_promoted=False,global_owner_qualified=False)
raw_json=(json.dumps(matrix,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
(W/"matrix.json").write_bytes(raw_json)
print(json.dumps(dict(path=str(W/"matrix.json"),bytes=len(raw_json),sha256=hashlib.sha256(raw_json).hexdigest(),cases=8,prepared_only=True),sort_keys=True))
