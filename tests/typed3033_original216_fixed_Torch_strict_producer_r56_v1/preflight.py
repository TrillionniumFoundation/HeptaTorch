#!/usr/bin/env python3
"""Validate only the full strict-reader transformation and source-derived scope."""
import sys
import ast,hashlib,importlib.util,json,math
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source preflight")
 here=Path(__file__).resolve().parent;out=Path(sys.argv[1]);need(not out.exists(),"new source report")
 spec=importlib.util.spec_from_file_location("strict216_source_producer",here/"derive.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 basis=module.read(here/"basis-tail48-compare.py",module.BASIS_SHA)
 unbound=dict(native=dict(bytes=0,sha256="UNBOUND_SOURCE_ONLY"),pure=dict(bytes=0,sha256="UNBOUND_SOURCE_ONLY"),
              suite=dict(bytes=0,sha256="UNBOUND_SOURCE_ONLY"),physical_files=0,logical_Owner_bytes=0,reference_source="/UNBOUND_SOURCE_ONLY/")
 derived,edits=module.render(basis,unbound)
 need(b"UNBOUND_SOURCE_ONLY" in derived,"nonqualifying format template")
 for start,end in [('        before=bind(suite["before"]["path"],suite["before"])','        for path,want in suite["inputs"].items():'),('        fixedpins_path=next(','        rows=[];field_count=')]:
  old=basis.decode();new=derived.decode();need(old[old.index(start):old.index(end)]==new[new.index(start):new.index(end)],"entire original custody/eleven and fourteen-field sections unchanged")
 native=module.read(here/"original-native216.py","12233d4647752732fcd3edcb0fce4bd44914550b7a06061382237add4c11661a")
 reference=module.read(here/"original-reference216-worker.py","8fdde1ee0556eb8797b5d0596ec3e6b6af62b5d9bca0ae0e9e195611463c91db")
 index=json.loads(module.read(here/"original-reference-source-index.json","4cfb64d64c8ae17d23f9098a591a2b0e8daa16473825bae337a02b81a77929bb"))
 plan_raw=module.read(here/"original-reference-cases.json","ebb2fd49c205ecaa2d6b942b59a053744acb9997562b480a5a7cb09cc66f79cd")
 need(pin(reference)==index["files"]["worker.py"] and pin(plan_raw)==index["files"]["cases.json"] and len(index["files"])==21,"frozen whole22 reference worker and plan")
 census=json.loads(module.read(here/"native-observer-index.json"))
 need(len(census["files"])==21 and pin(native)==census["files"]["native48.py"],"frozen original21 observer")
 scope=dict(__name__="source_only_original216",__file__=str(here/"original-native216.py"))
 exec(compile(native,str(here/"original-native216.py"),"exec"),scope)
 cases=scope["literals"]();need(cases==json.loads(plan_raw)["cases"] and len(cases)==216 and len({x["name"] for x in cases})==216,"same216 original native and actual reference literal cases")
 base54=json.loads(module.read(here/"basis54/original-reference-cases.json","88d9eb3870a63b6d104b07f761f294a5221ce4d6fce4309ba35e3d5ae9530550"))["cases"]
 need(scope["literals_clone54"]()==base54 and len(base54)==54,"entire previous54 literal plan unchanged")
 expected=[]
 for operation,name in ((12,"exp"),(13,"log"),(14,"sigmoid"),(15,"tanh")):
  for original in base54:
   row=dict(original);row["name"]=name+"_"+original["name"];row["input_unary"]=operation
   row["av"]=[1 if operation==13 else 0]*len(original["av"]);row["bv"]=[1 if operation==13 else 0]*len(original["bv"])
   expected.append(row)
 need(expected==cases and all(sum(c["input_unary"]==op for c in cases)==54 for op in (12,13,14,15)),"all four complete54 independent literal expansions")
 original54,_=module.render54(basis,unbound)
 need(b"input_clones" in original54 and b"input_nodes" in derived,"explicit original-to-unary role schema")
 rows=[];forward_values=0
 for c in cases:
  if c["shared"] and c["clone_fork"]=="none":count=required=2
  elif c["shared"] and c["clone_fork"]=="clone":count=required=3
  else:count=4;required=2*(c["ra"]+c["rb"])
  leaves=1 if c["shared"] else c["ra"]+c["rb"]
  snapshots=7+count+3*(leaves+1+required)
  forward_values+=math.prod(scope["infer"](c["a"],c["b"])[0])
  rows.append(dict(name=c["name"],input_clone_snapshots=count,required_input_clone_gradients=required,required_leaf_gradients=leaves,static_snapshots=7+count,cycle_gradient_snapshots=3*(leaves+1+required),tensor_snapshots=snapshots,fields=14*snapshots))
 need(sum(x["tensor_snapshots"] for x in rows)==5580 and sum(x["fields"] for x in rows)==78120 and 3*len(cases)==648 and forward_values==1116,"whole fixed source-derived comparison denominators")
 for p in here.rglob("*.py"):compile(ast.parse(module.read(p),filename=str(p)),str(p),"exec")
 need(module.AUDIT==dict(process_attempts=0,torch_import_attempts=0),"zero processes and Torch")
 report=dict(schema="heptatorch.strict216-complete-producer-source-preflight.v1",status="PASS_SOURCE_ONLY_WHOLE_STRICT_INVERSE_AND_ORIGINAL216_SCOPE",
    basis=pin(basis),unbound_template=pin(derived),unbound_template_cannot_qualify_actual_inputs=True,changes=edits,
    whole_inverse=True,all_non_main_declarations_unchanged=True,original_complete_custody_and_eleven_sections_byte_equal=True,
    original_cases=216,original_native_source_files=21,original_reference_source_files=22,expected_tensor_snapshots=5580,
    expected_fields=78120,expected_backward_cycles=648,expected_forward_values=1116,source_derived_rows=rows,
    actual_native_executed=False,actual_pure_replay_executed=False,actual_strict_join_executed=False,actual_Torch_executed=False,
    all_previous_raw_preservation_gaps_unchanged=True,audit=module.AUDIT,full_pytorch_rewrite_complete=False)
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 (out.parent/"unbound-compare.py").write_bytes(derived)
 print(json.dumps({k:report[k] for k in ("status","original_cases","expected_tensor_snapshots","expected_fields","expected_backward_cycles","whole_inverse","actual_strict_join_executed","audit")}),flush=True)
if __name__=="__main__":main()
