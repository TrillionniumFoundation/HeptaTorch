"""Actual PyTorch execution for the frozen positive complex alias inputs."""
import argparse,hashlib,importlib,json,os,struct,sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common,fixture_data
def main():
    common.guard(site=True)
    p=argparse.ArgumentParser();p.add_argument("--fixture",type=Path,required=True);p.add_argument("--fixture-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw,ip=common.read(a.fixture/"FIXTURE_INPUTS.json");common.need(common.sha(raw)==a.fixture_sha256,"frozen fixture index")
    index=json.loads(raw);common.need(index["schema"]=="heptatorch.complex-rankn-alias64.fixture.r40.v1","fixture schema")
    watch={ip["path"]:ip}
    for name,pin in index["files"].items():
        _,r=common.read(a.fixture/name,pin);watch[r["path"]]=r
    for pin in index["reference_modules"].values():
        _,r=common.read(pin["path"],pin);watch[r["path"]]=r
    plan=json.loads((a.fixture/"plan.json").read_bytes());common.need(plan==fixture_data.generate_plan(),"fixed plan generator")
    torch=importlib.import_module("torch")
    common.need(Path(torch.__file__).resolve()==Path(index["reference_modules"]["torch"]["path"]),"actual pinned Torch module")
    common.need(Path(torch._C.__file__).resolve()==Path(index["reference_modules"]["torch_C"]["path"]),"actual pinned extension")
    a.output.mkdir(parents=True,exist_ok=False);common.put(a.output/"inputs-before.json",common.js(watch))
    rows=[]
    with (a.output/"reference.jsonl").open("xb") as f:
        for c in plan:
            if c["kind"]!="positive":continue
            dtype=getattr(torch,c["dtype"]);base_shape,shape,strides,offset=fixture_data.parameters(c)
            buf=bytearray(fixture_data.input_bytes(c));original=torch.frombuffer(buf,dtype=dtype);base=original.reshape(base_shape)
            source=base
            if c["variant"]=="nested":source=torch.as_strided(base,base_shape,base.stride(),0)
            view=torch.as_strided(source,shape,strides,offset)
            shared_storage=view.untyped_storage().data_ptr()==base.untyped_storage().data_ptr()
            shared_version=view._version==base._version
            if c["variant"]=="base_release_first":del base
            scalars=torch.view_as_real(view.contiguous()).reshape(-1).tolist()
            fmt="f" if c["dtype"]=="complex64" else "d";values=struct.pack("<"+str(len(scalars))+fmt,*scalars)
            observation={"shape":list(view.shape),"strides":list(view.stride()),"numel":view.numel(),"dtype":str(view.dtype).split(".")[-1],
                "element_size":view.element_size(),"storage_offset":view.storage_offset(),"storage_bytes":view.untyped_storage().nbytes(),
                "requires_grad":view.requires_grad,"is_leaf":view.is_leaf,"version":view._version,
                "shared_storage":shared_storage,"shared_version":shared_version,"data_hex":values.hex()}
            row={"case_id":c["id"],"observation":observation};f.write(common.line(row));f.flush();rows.append(row)
        os.fsync(f.fileno())
    common.put(a.output/"inputs-after.json",common.js(common.unchanged(watch)))
    report={"schema":"heptatorch.complex-rankn-alias64.actual-torch.r40.v1","status":"PASS_ACTUAL_TORCH_REFERENCE",
        "cases":len(rows),"reference":common.read(a.output/"reference.jsonl")[1],"torch_version":torch.__version__,
        "torch_git_version":torch.version.git_version,"torch_module":str(Path(torch.__file__).resolve()),
        "torch_extension":str(Path(torch._C.__file__).resolve()),"python":sys.executable,"full_pytorch_rewrite_complete":False}
    common.put(a.output/"report.json",common.js(report));print(json.dumps({k:report[k] for k in ("status","cases","torch_version","torch_git_version")}),flush=True)
if __name__=="__main__":main()
