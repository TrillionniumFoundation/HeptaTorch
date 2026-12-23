"""Execute actual pinned PyTorch on the frozen complex fill plan."""
import argparse,importlib,json,os,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common,fixture_data
def main():
 common.guard(site=True)
 p=argparse.ArgumentParser();p.add_argument("--fixture",type=Path,required=True);p.add_argument("--fixture-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw,ip=common.read(a.fixture/"FIXTURE_INPUTS.json");common.need(common.sha(raw)==a.fixture_sha256,"frozen whole fixture index");idx=json.loads(raw);watch={ip["path"]:ip}
 for name,pin in idx["files"].items():
  _,r=common.read(a.fixture/name,pin);watch[r["path"]]=r
 for pin in idx["reference_modules"].values():
  _,r=common.read(pin["path"],pin);watch[r["path"]]=r
 plan=json.loads((a.fixture/"plan.json").read_bytes());common.need(plan==fixture_data.generate_plan()and len(plan)==16,"entire fixed16 plan")
 sys.path.insert(0,str(Path(idx["reference_modules"]["torch"]["path"]).parent.parent))
 torch=importlib.import_module("torch")
 common.need(Path(torch.__file__).resolve()==Path(idx["reference_modules"]["torch"]["path"]),"actual pinned Torch")
 common.need(Path(torch._C.__file__).resolve()==Path(idx["reference_modules"]["torch_C"]["path"]),"actual pinned Torch extension")
 a.output.mkdir(parents=True,exist_ok=False);common.put(a.output/"inputs-before.json",common.js(watch));rows=[]
 def snap(t):
  values=torch.view_as_real(t.contiguous()).reshape(-1).tolist();fmt="f"if t.dtype is torch.complex64 else"d"
  return {"shape":list(t.shape),"strides":list(t.stride()),"numel":t.numel(),"dtype":str(t.dtype).split(".")[-1],
   "element_size":t.element_size(),"storage_offset":t.storage_offset(),"storage_bytes":t.untyped_storage().nbytes(),
   "requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"version":t._version,
   "data_hex":struct.pack("<"+str(len(values))+fmt,*values).hex()}
 def both(base,target):
  return {"base":snap(base),"target":snap(target),"shared_storage":base.untyped_storage().data_ptr()==target.untyped_storage().data_ptr()}
 with(a.output/"reference.jsonl").open("xb")as f:
  for c in plan:
   buffer=bytearray.fromhex(c["input_hex"]);base=torch.frombuffer(buffer,dtype=getattr(torch,c["dtype"])).reshape(c["base_shape"]);target=base
   if c["variant"]=="offset_stride2_alias":target=torch.as_strided(base,c["alias_shape"],c["alias_strides"],c["storage_offset"])
   before=both(base,target);result=target.fill_(complex(c["fill_real"],c["fill_imag"]));after=both(base,target)
   semantic={"status":"CAPTURED","before":before,"after":after,"fill_return_same":result is target,
    "version_delta":{"base":after["base"]["version"]-before["base"]["version"],"target":after["target"]["version"]-before["target"]["version"]}}
   row={"case_id":c["id"],"semantic":semantic};f.write(common.line(row));f.flush();rows.append(row)
  os.fsync(f.fileno())
 common.put(a.output/"inputs-after.json",common.js(common.unchanged(watch)))
 report={"schema":"heptatorch.complex-fill16.actual-torch.r40.v1","status":"PASS_ACTUAL_TORCH_REFERENCE","cases":len(rows),
  "reference":common.read(a.output/"reference.jsonl")[1],"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,
  "torch_module":str(Path(torch.__file__).resolve()),"torch_extension":str(Path(torch._C.__file__).resolve()),
  "python":sys.executable,"all_inputs_bytes_and_nine_fields_unchanged":True,"full_pytorch_rewrite_complete":False}
 common.put(a.output/"report.json",common.js(report));print(json.dumps(report),flush=True)
if __name__=="__main__":main()
