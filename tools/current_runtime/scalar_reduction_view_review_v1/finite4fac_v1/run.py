"""Frozen F64 scalar reduction -> view -> backward lifecycle regression."""
import argparse,dataclasses,importlib.util,json,struct,sys,traceback
from pathlib import Path
W=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("record_tools",W/"record_tools.py")
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
sys.path.insert(0,str(W/"bindings"))
import heptatorch as ht

def describe(tensor):
 m=tensor.metadata();d=dataclasses.asdict(m);d["dtype"]=m.dtype.name
 d["shape"]=list(m.shape);d["strides"]=list(m.strides)
 return dict(handle=tensor._handle,metadata=d)

def run_case(session,spec,row):
 c=R.Checks(row);row["lifecycle"]=[]
 base=session.from_bytes(R.pack(spec["values"]),(len(spec["values"]),),dtype=ht.float64,requires_grad=True)
 original=base.to_bytes()
 reduced=getattr(base,spec["operation"])()
 c.tensor(reduced,spec["expected_reduction"],"reduction-before",[],ht.float64)
 red_info=describe(reduced);row["lifecycle"].append(dict(label="reduction-before",**red_info))
 c.check(red_info["metadata"]["requires_grad"] and not red_info["metadata"]["is_leaf"],"tracked-reduction")
 if spec["retain_reduce"]:reduced.retain_grad()
 current=reduced;intermediates=[]
 for index,transform in enumerate(spec["transforms"]):
  row["stage"]="view/"+str(index)+"/"+transform["op"]
  if transform["op"]=="unsqueeze":current=current.unsqueeze(transform["dim"])
  elif transform["op"]=="reshape":current=current.reshape(tuple(transform["shape"]))
  elif transform["op"]=="as_strided":current=current.as_strided(tuple(transform["shape"]),tuple(transform["stride"]),transform["offset"])
  else:raise AssertionError(transform)
  intermediates.append(current)
  row["lifecycle"].append(dict(label=row["stage"],**describe(current)))
 output=current
 c.tensor(output,spec["expected_view"],"view-before",spec["shape"],ht.float64)
 out_info=describe(output)
 c.check(out_info["metadata"]["strides"]==spec["strides"],"view-strides",(out_info["metadata"]["strides"],spec["strides"]))
 c.check(out_info["metadata"]["storage_id"]==red_info["metadata"]["storage_id"],"view-shares-reduction-storage")
 c.check(out_info["metadata"]["requires_grad"] and not out_info["metadata"]["is_leaf"],"tracked-view")
 output.retain_grad()
 c.check(output.retains_grad,"output-retains-grad")
 seed=session.from_bytes(R.pack(spec["seed"]),tuple(spec["shape"]),dtype=ht.float64)
 seed_bytes=seed.to_bytes();seed_meta=seed.metadata();seed_handle=seed._handle
 if spec["release_parent"]:
  token=reduced._handle;reduced.release();row["lifecycle"].append(dict(label="release-reduction",handle=token,status=0))
 if spec["release_intermediates"]:
  for i,item in enumerate(intermediates[:-1]):
   token=item._handle;item.release();row["lifecycle"].append(dict(label="release-intermediate/"+str(i),handle=token,status=0))
 c.check(session.audit(),"audit-after-view-and-release")
 for index,step in enumerate(spec["steps"]):
  label="step/"+str(index);row["stage"]=label+"/backward"
  output.backward(seed,retain_graph=step["retain_graph"])
  c.check(seed._handle==seed_handle,label+"/same-seed-handle")
  c.check(seed.to_bytes()==seed_bytes and seed.metadata()==seed_meta,label+"/seed-bytes-and-metadata-unchanged")
  c.check(seed.grad is None,label+"/seed-grad-none")
  c.check(base.to_bytes()==original,label+"/input-values-unchanged")
  c.gradient(base,step["expected_input_gradient"],label+"/input-gradient",[len(spec["values"])],ht.float64)
  c.gradient(output,step["expected_output_gradient"],label+"/retained-view-gradient",spec["shape"],ht.float64)
  if spec["retain_reduce"]:
   c.gradient(reduced,step["expected_reduction_gradient"],label+"/retained-reduction-gradient",[],ht.float64)
  c.tensor(output,spec["expected_view"],label+"/view-values-preserved",spec["shape"],ht.float64)
  c.check(session.audit(),label+"/native-audit")
 row["stage"]="complete"

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--binary",type=Path,required=True);p.add_argument("--sha256",required=True)
 p.add_argument("--matrix-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 tracked=[Path(__file__),W/"matrix.json",W/"freeze_matrix.py",W/"record_tools.py",W/"execute.py",a.binary]
 tracked+=sorted((W/"bindings/heptatorch").glob("*.py"))
 before={str(x):R.pin(x) for x in tracked}
 assert before[str(a.binary)]["sha256"]==a.sha256 and before[str(W/"matrix.json")]["sha256"]==a.matrix_sha256
 matrix=json.loads((W/"matrix.json").read_bytes())
 assert matrix["schema"]=="heptatorch.f64.scalar-reduction-view.rational-matrix.v1" and len(matrix["cases"])==8 and matrix["torch_executed"] is False
 (a.output/"inputs-before.json").write_bytes(R.encoded(before))
 rows=[]
 for case in matrix["cases"]:
  row=dict(name=case["name"],status="FAIL",stage="start")
  directory=a.output/case["name"]
  try:
   with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=directory) as session:
    try:
     run_case(session,case,row);row["status"]="PASS"
    except BaseException:
     row["error"]=traceback.format_exc()
     try:row["audit_after_failure"]=session.audit()
     except BaseException:row["audit_after_failure_error"]=traceback.format_exc()
  except BaseException:row["context_error"]=traceback.format_exc()
  try:row["transport"]=R.verify_transport(directory,before[str(a.binary)])
  except BaseException:row["transport_error"]=traceback.format_exc();row["status"]="FAIL"
  rows.append(row)
  with (a.output/"cases.jsonl").open("ab") as f:f.write(json.dumps(row,sort_keys=True).encode()+b"\n")
  print(json.dumps(dict(name=row["name"],status=row["status"],stage=row["stage"]),sort_keys=True),flush=True)
 after={str(x):R.pin(x) for x in tracked};assert before==after
 report=dict(schema="heptatorch.f64.scalar-reduction-view.actual.v1",status="PASS" if all(x["status"]=="PASS" for x in rows) else "FAIL",
  passed=sum(x["status"]=="PASS" for x in rows),total=len(rows),cases=rows,inputs_before=before,inputs_after=after,
  total_checks=sum(len(x.get("checks",[])) for x in rows),total_frames=sum(x.get("transport",{}).get("frames",0) for x in rows),
  torch_executed=False,reference=matrix["reference"],hia_modified=False,native_rebuilt=False,default_qualified=False,source33_qualified=False,global_ownership_qualified=False)
 (a.output/"report.json").write_bytes(R.encoded(report));return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
