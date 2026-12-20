"""New seven-case F64 unary regression; explicit fixed native image required."""
import argparse, importlib.util, inspect, json, math, struct, sys, traceback
from fractions import Fraction
from pathlib import Path
W = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("record_tools", W/"record_tools.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
sys.path.insert(0,str(W/"bindings"))
import heptatorch as ht


def packed(values,dtype):
    return struct.pack("<"+str(len(values))+dtype.format,*[float(Fraction(x)) for x in values])


class Checks(R.Checks):
    def __init__(self,row,tolerance):
        super().__init__(row)
        self.relative=float(tolerance["relative"])
        self.absolute=float(tolerance["absolute"])

    def tensor(self,tensor,expected,label,shape,dtype):
        raw,meta=tensor.to_bytes(),tensor.metadata()
        self.row["observations"].append(dict(label=label,data_hex=raw.hex(),shape=list(meta.shape),
            strides=list(meta.strides),dtype=meta.dtype.name,requires_grad=meta.requires_grad,is_leaf=meta.is_leaf))
        self.check(meta.dtype is dtype and meta.shape==tuple(shape),label+"/dtype-shape")
        values=struct.unpack("<"+str(meta.numel)+dtype.format,raw)
        self.check(len(values)==len(expected),label+"/length")
        for i,(value,reference) in enumerate(zip(values,expected,strict=True)):
            target=float(Fraction(reference))
            self.check(math.isfinite(value) and math.isclose(value,target,rel_tol=self.relative,abs_tol=self.absolute),
                label+"/value/"+str(i),dict(actual=value.hex(),expected=target.hex(),independent=reference))


def run_case(session,spec,row):
    c=Checks(row,spec["tolerance"])
    dtype=getattr(ht,spec["dtype"])
    leaves,arguments,originals=[],[],[]
    for item in spec["inputs"]:
        leaf=session.from_bytes(packed(item["values"],dtype),tuple(item["shape"]),dtype=dtype,requires_grad=True)
        leaves.append(leaf)
        originals.append(leaf.to_bytes())
        arguments.append(leaf.transpose(*item["transpose"]) if "transpose" in item else leaf)
    row["stage"]="top-level/"+spec["operation"]
    output=getattr(ht,spec["operation"])(*arguments)
    c.tensor(output,spec["expected_forward"],"forward",spec["output_shape"],dtype)
    c.check(output.requires_grad and not output.is_leaf,"tracked-nonleaf-output")
    if "output_strides" in spec:
        c.check(list(output.metadata().strides)==spec["output_strides"],"preserved-clone-strides")
    if spec.get("require_distinct_storage"):
        c.check(output.metadata().storage_id!=arguments[0].metadata().storage_id,"new-clone-storage")
    output.retain_grad()
    c.check(output.retains_grad,"retains-output-grad")
    seed=session.from_bytes(packed(spec["seed"],dtype),tuple(spec["output_shape"]),dtype=dtype)
    seed_raw,seed_meta,seed_handle=seed.to_bytes(),seed.metadata(),seed._handle
    row["stage"]="backward"
    output.backward(seed)
    c.check(seed._handle==seed_handle,"same-seed-handle")
    c.check(seed.to_bytes()==seed_raw and seed.metadata()==seed_meta,"unchanged-seed-bytes-and-metadata")
    c.check(seed.grad is None,"seed-grad-none")
    for i,(leaf,original,wanted,item) in enumerate(zip(leaves,originals,spec["expected_input_gradients"],spec["inputs"],strict=True)):
        c.check(leaf.to_bytes()==original,"unchanged-input/"+str(i))
        c.gradient(leaf,wanted,"input-gradient/"+str(i),item["shape"],dtype)
    c.gradient(output,spec["expected_retained_output_gradient"],"retained-output-gradient",spec["output_shape"],dtype)
    c.tensor(output,spec["expected_forward"],"forward-after-backward",spec["output_shape"],dtype)
    c.check(session.audit(),"native-audit")
    row["stage"]="complete"


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--matrix-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    files=[Path(__file__),W/"matrix.json",W/"freeze_matrix.py",W/"record_tools.py",W/"execute.py",a.binary]
    files+=sorted((W/"bindings/heptatorch").glob("*.py"))
    before={str(path):R.pin(path) for path in files}
    assert before[str(a.binary)]["sha256"]==a.sha256
    assert before[str(W/"matrix.json")]["sha256"]==a.matrix_sha256
    matrix=json.loads((W/"matrix.json").read_bytes())
    assert matrix["schema"]=="heptatorch.functional-seven-f64.analytic-matrix.v1" and len(matrix["cases"])==7
    (a.output/"inputs-before.json").write_bytes(R.encoded(before))
    frontend=[]
    for name in matrix["functions"]:
        fn=getattr(ht,name)
        names=["input","other"] if name=="matmul" else ["input"]
        assert list(inspect.signature(fn).parameters)==names and name in ht.__all__
        arguments=[object(),object()] if name=="matmul" else [object()]
        try:
            fn(*arguments)
        except TypeError:
            frontend.append(dict(name=name,status="PASS",signature=names,no_tensor_created=True))
        else:
            raise AssertionError(name+": non-Tensor accepted")
    rows=[]
    for case in matrix["cases"]:
        row=dict(name=case["name"],status="FAIL",stage="start")
        directory=a.output/case["name"]
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=directory) as session:
                try:
                    run_case(session,case,row)
                    row["status"]="PASS"
                except BaseException:
                    row["error"]=traceback.format_exc()
                    try: row["audit_after_failure"]=session.audit()
                    except BaseException: row["audit_after_failure_error"]=traceback.format_exc()
        except BaseException:
            row["context_error"]=traceback.format_exc()
            row["status"]="FAIL"
        try: row["transport"]=R.verify_transport(directory,before[str(a.binary)])
        except BaseException:
            row["transport_error"]=traceback.format_exc()
            row["status"]="FAIL"
        rows.append(row)
        with (a.output/"cases.jsonl").open("ab") as stream:
            stream.write(json.dumps(row,sort_keys=True).encode()+b"\n")
        print(json.dumps(dict(name=row["name"],status=row["status"],stage=row["stage"]),sort_keys=True),flush=True)
    after={str(path):R.pin(path) for path in files}
    assert before==after
    report=dict(schema="heptatorch.functional-seven-f64.actual.v1",
        status="PASS" if all(row["status"]=="PASS" for row in rows) else "FAIL",
        passed=sum(row["status"]=="PASS" for row in rows),total=len(rows),cases=rows,frontend=frontend,
        inputs_before=before,inputs_after=after,total_checks=sum(len(row.get("checks",[])) for row in rows),
        total_frames=sum(row.get("transport",{}).get("frames",0) for row in rows),reference=matrix["reference"],
        torch_executed=False,hia_modified=False,native_rebuilt=False,default_qualified=False,
        source33_qualified=False,global_ownership_qualified=False)
    (a.output/"report.json").write_bytes(R.encoded(report))
    return 0 if report["status"]=="PASS" else 1


if __name__=="__main__": raise SystemExit(main())
