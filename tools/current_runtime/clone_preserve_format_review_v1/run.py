"""Two frozen default-clone format checks. No HIA modifications or Torch execution."""
from pathlib import Path
import argparse,dataclasses,importlib.util,json,struct,sys,traceback
W=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("record_tools",W/"record_tools.py")
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
sys.path.insert(0,str(W/"bindings"))
import heptatorch as ht
BINARY=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-mean-ad-v1/native-successor-v1/heptatorch")
SHA="7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae"

def meta(m):
    d=dataclasses.asdict(m);d["dtype"]=m.dtype.name
    d["shape"]=list(m.shape);d["strides"]=list(m.strides)
    return d

def run_case(session,case,row):
    dtype=getattr(ht,case["dtype"])
    pack=lambda values:struct.pack("<"+str(len(values))+dtype.format,*values)
    def check(value,label,actual=None,expected=None):
        row["checks"].append(dict(label=label,passed=bool(value),actual=actual,expected=expected))
    def observe(tensor,label):
        m=tensor.metadata();raw=tensor.to_bytes()
        row["observations"].append(dict(label=label,metadata=meta(m),data_hex=raw.hex(),
            values=list(struct.unpack("<"+str(m.numel)+dtype.format,raw))))
        return m,raw
    base=session.from_bytes(pack(case["values"]),case["shape"],dtype=dtype,requires_grad=True)
    bm,br=observe(base,"base-before")
    view=base.transpose(0,1)
    vm,vr=observe(view,"transpose-before")
    check(vm.shape==tuple(case["transpose_shape"]),"transpose-shape",list(vm.shape),case["transpose_shape"])
    check(vm.strides==tuple(case["preserved_strides"]),"transpose-strides",list(vm.strides),case["preserved_strides"])
    check(vm.storage_id==bm.storage_id,"transpose-shares-base-storage",vm.storage_id,bm.storage_id)
    check(vr==pack(case["logical_values"]),"transpose-values",vr.hex(),pack(case["logical_values"]).hex())
    clone=view.clone()
    cm,cr=observe(clone,"clone-before")
    check(cm.shape==tuple(case["transpose_shape"]),"clone-shape",list(cm.shape),case["transpose_shape"])
    check(cm.dtype is dtype,"clone-dtype",cm.dtype.name,dtype.name)
    check(cm.strides==tuple(case["preserved_strides"]),"clone-default-preserve-format",list(cm.strides),case["preserved_strides"])
    check(cm.storage_id!=vm.storage_id and cm.storage_id!=0,"clone-independent-storage",cm.storage_id,dict(input=vm.storage_id,relation="distinct and nonzero"))
    check(cm.version_id!=vm.version_id and cm.version_id!=0,"clone-independent-version",cm.version_id,dict(input=vm.version_id,relation="distinct and nonzero"))
    check(cm.storage_offset_bytes==0,"clone-offset",cm.storage_offset_bytes,0)
    check(cm.storage_bytes>=len(cr),"clone-storage-covers-values",cm.storage_bytes,len(cr))
    check(cr==vr==pack(case["logical_values"]),"clone-values",cr.hex(),pack(case["logical_values"]).hex())
    check(cm.requires_grad and not cm.is_leaf,"clone-differentiable-nonleaf",
          dict(requires_grad=cm.requires_grad,is_leaf=cm.is_leaf),dict(requires_grad=True,is_leaf=False))
    check(session.audit(),"audit-before-backward",True,True)
    seed=session.from_bytes(pack(case["seed"]),case["transpose_shape"],dtype=dtype)
    sm,sr=observe(seed,"seed-before")
    clone.backward(seed)
    row["backward_status"]=0
    grad=base.grad
    check(grad is not None,"base-gradient-present",grad is not None,True)
    if grad is not None:
        gm,gr=observe(grad,"base-gradient")
        check(gm.shape==tuple(case["shape"]) and gm.dtype is dtype,"base-gradient-shape-dtype",
              dict(shape=list(gm.shape),dtype=gm.dtype.name),dict(shape=case["shape"],dtype=case["dtype"]))
        check(gr==pack(case["base_gradient"]),"base-gradient-values",gr.hex(),pack(case["base_gradient"]).hex())
    sm2,sr2=observe(seed,"seed-after")
    check(sm2==sm and sr2==sr,"seed-unchanged",dict(metadata=meta(sm2),data_hex=sr2.hex()),dict(metadata=meta(sm),data_hex=sr.hex()))
    bm2,br2=observe(base,"base-after")
    vm2,vr2=observe(view,"transpose-after")
    cm2,cr2=observe(clone,"clone-after")
    check(br2==br and vr2==vr and cr2==cr,"all-forward-values-unchanged",True if br2==br and vr2==vr and cr2==cr else False,True)
    check(cm2.strides==cm.strides,"clone-strides-stable-after-backward",list(cm2.strides),list(cm.strides))
    check(session.audit(),"audit-after-backward",True,True)

def main():
    global BINARY,SHA
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--sha256",default=SHA)
    parser.add_argument("--output",type=Path,required=True)
    arguments=parser.parse_args();BINARY=arguments.binary;SHA=arguments.sha256
    output=arguments.output;output.mkdir(parents=True,exist_ok=False)
    matrix=json.loads((W/"matrix.json").read_bytes())
    tracked=[Path(__file__),W/"matrix.json",W/"reference.json",W/"record_tools.py",W/"execute.py",BINARY]
    tracked+=sorted((W/"bindings/heptatorch").glob("*.py"))
    before={str(p):R.pin(p) for p in tracked}
    native=before[str(BINARY)];assert native["sha256"]==SHA
    (output/"inputs-before.json").write_bytes(R.encoded(before))
    rows=[]
    for case in matrix["cases"]:
        row=dict(name=case["name"],status="FAIL",checks=[],observations=[])
        directory=output/case["name"]
        try:
            with ht.TensorSession(BINARY,expected_sha256=SHA,trace_directory=directory) as session:
                try:
                    run_case(session,case,row)
                except BaseException:
                    row["execution_error"]=traceback.format_exc()
                    try:row["audit_after_error"]=session.audit()
                    except BaseException:row["audit_after_error_exception"]=traceback.format_exc()
        except BaseException:
            row["context_error"]=traceback.format_exc()
        try:row["transport"]=R.verify_transport(directory,native)
        except BaseException:row["transport_error"]=traceback.format_exc()
        row["status"]="PASS" if not any(k.endswith("error") for k in row) and row["checks"] and all(x["passed"] for x in row["checks"]) else "FAIL"
        rows.append(row)
        with (output/"cases.jsonl").open("ab") as stream:stream.write(json.dumps(row,sort_keys=True).encode()+b"\n")
        print(json.dumps(dict(name=row["name"],status=row["status"],failed=[x for x in row["checks"] if not x["passed"]],execution_error=row.get("execution_error")),sort_keys=True),flush=True)
    after={str(p):R.pin(p) for p in tracked};assert before==after
    report=dict(schema="heptatorch.clone.preserve-format.finite-review.v1",status="PASS" if all(x["status"]=="PASS" for x in rows) else "FAIL",
        passed=sum(x["status"]=="PASS" for x in rows),total=len(rows),cases=rows,inputs_before=before,inputs_after=after,
        reference="Official documented preserve_format contract plus independent exact transpose permutation/gradient arithmetic",
        torch_executed=False,hia_modified=False,native_rebuilt=False,default_qualified=False,source33_qualified=False,global_ownership_qualified=False)
    (output/"report.json").write_bytes(R.encoded(report))
    return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
