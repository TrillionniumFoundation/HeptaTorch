"""New seven-case F64 Torch 2.15 measurement, isolated from HIA execution."""
import argparse,hashlib,json,math,os,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path
EXPECTED_PYTHON="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"
MATRIX="00c0fd4273ebfa3203beb3548de33be22a3f8fea2626d495e7596444e1aa647a"
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 p=Path(p);h=hashlib.sha256();count=0
 with p.open("rb") as f:
  before=physical(os.fstat(f.fileno()))
  for b in iter(lambda:f.read(65536),b""):h.update(b);count+=len(b)
  after=physical(os.fstat(f.fileno()))
 assert before==after and count==before[4]
 return dict(path=str(p),resolved_path=str(p.resolve()),bytes=count,sha256=h.hexdigest(),physical=before)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--matrix",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 python=pin(sys.executable);assert python["bytes"]==32185208 and python["sha256"]==EXPECTED_PYTHON
 matrix_raw=a.matrix.read_bytes();assert hashlib.sha256(matrix_raw).hexdigest()==MATRIX;matrix=json.loads(matrix_raw)
 assert matrix["schema"]=="heptatorch.functional-seven-f64.analytic-matrix.v1" and len(matrix["cases"])==7
 import torch
 assert torch.__version__=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 inputs=[Path(__file__).resolve(),a.matrix,Path(sys.executable),Path(torch.__file__),Path(torch._C.__file__),Path(torch.version.__file__)]
 before={str(x):pin(x) for x in inputs}
 (a.output/"inputs-before.json").write_bytes(enc(before))
 def raw(t):
  dtype="f" if t.dtype==torch.float32 else "d"
  values=t.detach().reshape(-1).tolist()
  return struct.pack("<"+str(len(values))+dtype,*values)
 rows=[];start=time.monotonic()
 for case in matrix["cases"]:
  row=dict(name=case["name"],status="FAIL",stage="start",checks=[],observations=[])
  def check(condition,label,detail=None):
   row["checks"].append(dict(label=label,passed=bool(condition)))
   assert condition,(label,detail)
  def observe(t,wanted,label,shape):
   b=raw(t);values=t.detach().reshape(-1).tolist();dtype=str(t.dtype).split(".")[-1]
   row["observations"].append(dict(label=label,data_hex=b.hex(),shape=list(t.shape),strides=list(t.stride()),dtype=dtype,requires_grad=t.requires_grad,is_leaf=t.is_leaf))
   check(dtype==case["dtype"] and list(t.shape)==shape,label+"/dtype-shape")
   check(len(values)==len(wanted),label+"/length")
   for i,(v,e) in enumerate(zip(values,wanted,strict=True)):
    target=float(Fraction(e));check(math.isfinite(v) and math.isclose(v,target,rel_tol=float(case["tolerance"]["relative"]),abs_tol=float(case["tolerance"]["absolute"])),label+"/value/"+str(i),dict(actual=v.hex(),expected=target.hex(),independent=e))
  try:
   dtype=getattr(torch,case["dtype"]);leaves=[];arguments=[];originals=[]
   for item in case["inputs"]:
    leaf=torch.tensor([float(Fraction(x)) for x in item["values"]],dtype=dtype).reshape(item["shape"]).requires_grad_(True)
    leaves.append(leaf);originals.append(raw(leaf));arguments.append(leaf.transpose(*item["transpose"]) if "transpose" in item else leaf)
   row["stage"]="top-level/"+case["operation"];output=getattr(torch,case["operation"])(*arguments)
   observe(output,case["expected_forward"],"forward",case["output_shape"]);check(output.requires_grad and not output.is_leaf,"tracked-nonleaf-output")
   if "output_strides" in case:check(list(output.stride())==case["output_strides"],"preserved-clone-strides")
   if case.get("require_distinct_storage"):check(output.untyped_storage().data_ptr()!=arguments[0].untyped_storage().data_ptr(),"new-clone-storage")
   output.retain_grad();check(output.retains_grad,"retains-output-grad")
   seed=torch.tensor([float(Fraction(x)) for x in case["seed"]],dtype=dtype).reshape(case["output_shape"])
   seed_raw=raw(seed);seed_shape=tuple(seed.shape);seed_stride=tuple(seed.stride());seed_pointer=seed.untyped_storage().data_ptr()
   row["stage"]="backward";output.backward(seed)
   check(seed.untyped_storage().data_ptr()==seed_pointer,"same-seed-storage")
   check(raw(seed)==seed_raw and tuple(seed.shape)==seed_shape and tuple(seed.stride())==seed_stride,"unchanged-seed-bytes-and-metadata")
   check(seed.grad is None,"seed-grad-none")
   for i,(leaf,original,wanted,item) in enumerate(zip(leaves,originals,case["expected_input_gradients"],case["inputs"],strict=True)):
    check(raw(leaf)==original,"unchanged-input/"+str(i));check(leaf.grad is not None,"input-gradient/"+str(i)+"/presence");observe(leaf.grad,wanted,"input-gradient/"+str(i),item["shape"])
   check(output.grad is not None,"retained-output-gradient/presence");observe(output.grad,case["expected_retained_output_gradient"],"retained-output-gradient",case["output_shape"])
   observe(output,case["expected_forward"],"forward-after-backward",case["output_shape"])
   row["stage"]="complete";row["status"]="PASS"
  except BaseException:row["error"]=traceback.format_exc()
  rows.append(row)
  with (a.output/"cases.jsonl").open("ab") as out:out.write(json.dumps(row,sort_keys=True,allow_nan=False).encode()+b"\n");out.flush();os.fsync(out.fileno())
  print(json.dumps(dict(name=row["name"],status=row["status"],stage=row["stage"])),flush=True)
 after={str(x):pin(x) for x in inputs};assert before==after
 report=dict(schema="heptatorch.functional-seven-f64.torch215.actual.v1",status="PASS" if all(x["status"]=="PASS" for x in rows) else "FAIL",passed=sum(x["status"]=="PASS" for x in rows),total=len(rows),cases=rows,total_checks=sum(len(x["checks"]) for x in rows),torch_version=torch.__version__,torch_git_version=torch.version.git_version,matrix_sha256=MATRIX,inputs_before=before,inputs_after=after,elapsed_case_seconds=time.monotonic()-start,torch_executed=True,native_executed=False,frozen_matrix_changed=False,complete_installed_distribution_qualification=False,source33_qualified=False,original35_qualified=False,default_qualified=False,global_ownership_qualified=False)
 (a.output/"report.json").write_bytes(enc(report));print(json.dumps({k:report[k] for k in ["status","passed","total","total_checks","torch_version"]}),flush=True)
 return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
