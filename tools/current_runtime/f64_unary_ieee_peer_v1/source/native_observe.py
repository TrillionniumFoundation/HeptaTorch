"""Actual native peer-eight observations; fixed raw binary64 inputs, no Torch import."""
import argparse,dataclasses,hashlib,importlib.util,json,math,os,struct,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import record_tools as R
sys.path.insert(0,str(ROOT/"bindings"))
import heptatorch as ht
MATRIX="e8d7bb9f5a9b14757f2d740e519433d1e732b710b01ea366d0c1c1e0d9055086"
NATIVE="ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3"
SOURCE="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1"
BUILD="63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796"
def error_record(error):
    return dict(exception=type(error).__name__,message=str(error),
                native_status=getattr(error,"status",None),traceback=traceback.format_exc())
def value_record(b):
    bits=struct.unpack("<Q",b)[0];v=struct.unpack("<d",b)[0]
    kind="nan" if math.isnan(v) else "infinity" if math.isinf(v) else "zero" if v==0 else "finite"
    return dict(data_hex=b.hex(),classification=kind,sign_bit=bits>>63,float_hex=v.hex())
def metadata_record(meta):
    d=dataclasses.asdict(meta);d["dtype"]=meta.dtype.name
    d["shape"]=list(meta.shape);d["strides"]=list(meta.strides)
    return d
def run_case(session,case,row):
    checks=row["checks"];observations=row["observations"];acquisitions=row["gradient_getter_acquisitions"]
    def check(condition,label,detail=None):
        record=dict(label=label,passed=bool(condition))
        if detail is not None:record["detail"]=detail
        checks.append(record)
        return bool(condition)
    def observe(t,label):
        if t is None:
            info=dict(label=label,present=False);observations.append(info);return info
        try:
            raw=t.to_bytes();meta=t.metadata()
            info=dict(label=label,present=True,handle=t._handle,data_hex=raw.hex(),
                dtype="torch."+meta.dtype.name,shape=list(meta.shape),strides=list(meta.strides),
                requires_grad=meta.requires_grad,is_leaf=meta.is_leaf,retains_grad=t.retains_grad,
                version=meta.version,storage=meta.storage_id,metadata=metadata_record(meta),
                values=[value_record(raw[i:i+8]) for i in range(0,len(raw),8)])
            observations.append(info);return info
        except BaseException as error:
            info=dict(label=label,present=None,observation_error=error_record(error))
            observations.append(info);check(False,"observation/"+label);return info
    def gradient(t,label):
        try:g=t.grad
        except BaseException as error:
            info=dict(label=label,present=None,observation_error=error_record(error))
            observations.append(info);check(False,"gradient getter/"+label);return info
        info=observe(g,label)
        if g is not None:
            acquisitions.append(dict(label=label,handle=g._handle,
                lifetime="ordinary public gradient observation; no additional release before session EOF",
                manually_released=False))
        return info
    def make(spec,requires=False):
        t=session.from_bytes(bytes.fromhex(spec["data_hex"]),tuple(spec["shape"]),
                             dtype=ht.float64,requires_grad=requires)
        assert t.to_bytes().hex()==spec["data_hex"],"raw binary64 input transport"
        return t
    row["stage"]="create"
    x=make(case["input"],True);seed=make(case["seed"])
    original_x=x.to_bytes();original_seed=seed.to_bytes();original_seed_meta=seed.metadata();original_seed_handle=seed._handle
    observe(x,"input-before");observe(seed,"seed-before")
    mode=case["mode"];parent=None
    row["stage"]="forward/"+case["operation"]
    if mode=="strided_parent_release":
        parent=x.transpose(*case["transpose"]);y=getattr(parent,case["operation"])()
    elif mode=="nested_parent_release":
        parent=getattr(x,case["operation"])();y=getattr(parent,case["operation"])()
    else:y=getattr(x,case["operation"])()
    observe(y,"output-before")
    check(y.requires_grad and not y.is_leaf,"tracked non-leaf output")
    y.retain_grad();check(y.retains_grad,"output retain enabled")
    if parent is not None:
        row["stage"]="public-parent-release"
        observe(parent,"parent-before-public-release");token=parent._handle
        parent.release()
        row["native_parent_release"]=dict(handle=token,released=parent._released,
            public_handle_revoked=True,private_graph_dependency_must_survive=True)
        check(parent._released,"public parent release succeeded")
    alias=None
    if mode=="saved_output_mutation":
        row["stage"]="saved-output-mutation"
        alias=y.detach();observe(alias,"alias-before-mutation")
        before_y=y.metadata();before_alias=alias.metadata()
        check(before_y.storage_id==before_alias.storage_id,"detached alias shares output storage")
        check(before_y.version_id==before_alias.version_id,"detached alias shares output version")
        word=struct.unpack("<Q",struct.pack("<d",7.0))[0]
        # Whole actual HIA command body is separately captured and pinned.
        request=(201,1,1,alias._handle,word,1,0,0)
        response=session.native.command(*request)
        row["mutation_command"]=dict(words=list(request),response_value=response.value,response_payload_hex=response.payload.hex(),
            no_grad=True,raw_f64_word=word,source_binding="protocol-current-bodies/index.json")
        after_y=y.metadata();after_alias=alias.metadata()
        check(after_y.version==before_y.version+1,"actual output version bumped by one")
        check(after_alias.version==before_alias.version+1,"actual alias version bumped by one")
        check(y.to_bytes()==struct.pack("<d",7.0)*after_y.numel,"output changed through detached alias")
        observe(y,"output-after-mutation");observe(alias,"alias-after-mutation")
    for iteration in range(1,case["backward_steps"]+1):
        row["stage"]="backward-"+str(iteration);caught=None
        try:y.backward(seed,retain_graph=True)
        except BaseException as error:caught=error_record(error)
        row["backward_calls"].append(dict(iteration=iteration,retain_graph=True,error=caught))
        g=gradient(x,"input-grad-"+str(iteration))
        retained=gradient(y,"output-grad-"+str(iteration))
        observe(seed,"seed-after-"+str(iteration));observe(y,"output-after-"+str(iteration))
        if alias is not None:observe(alias,"alias-after-backward-"+str(iteration))
        check(x.to_bytes()==original_x,"original input unchanged/"+str(iteration))
        check(seed.to_bytes()==original_seed,"seed complete bytes unchanged/"+str(iteration))
        check(seed.metadata()==original_seed_meta and seed._handle==original_seed_handle,
              "seed full metadata and handle unchanged/"+str(iteration))
        seed_gradient=gradient(seed,"native-seed-grad-"+str(iteration))
        check(seed_gradient.get("present") is False,"seed gradient remains absent/"+str(iteration))
        if mode=="saved_output_mutation":
            row["expected_failure_observed"]=caught
            check(caught is not None,"Saved output mutation rejects backward")
            row["rollback_assumed"]=False
            break
        check(caught is None,"normal backward/"+str(iteration))
        check(g.get("present") is True and retained.get("present") is True,"both gradients present/"+str(iteration))
        if retained.get("data_hex") is not None:
            values=struct.unpack("<"+"d"*(len(original_seed)//8),original_seed)
            expected=struct.pack("<"+"d"*len(values),*[iteration*v for v in values])
            check(retained["data_hex"]==expected.hex(),
                  "retained output stores accumulated original seed, not transformed VJP/"+str(iteration))
        expected=case.get("finite_analytic_leaf_gradient")
        if expected is not None and g.get("data_hex") is not None:
            raw=bytes.fromhex(g["data_hex"]);observed=struct.unpack("<"+"d"*(len(raw)//8),raw)
            check(len(observed)==len(expected),"complete analytic gradient length")
            for j,(value,wanted) in enumerate(zip(observed,expected,strict=True)):
                target=iteration*float(wanted)
                check(math.isfinite(value) and math.isclose(value,target,rel_tol=2e-14,abs_tol=2e-15),
                      "independent finite gradient/"+str(iteration)+"/"+str(j),
                      dict(actual=value.hex(),expected=target.hex()))
        check(session.audit(),"native audit after backward/"+str(iteration))
    check(session.audit(),"final native audit")
    row["stage"]="complete"
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--binary",type=Path,required=True);p.add_argument("--build",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    paths=[Path(__file__).resolve(),ROOT/"matrix.json",ROOT/"record_tools.py",ROOT/"protocol-current-bodies/index.json",
           ROOT/"native-build-source.json",a.binary,a.build,a.source]
    paths+=sorted((ROOT/"bindings/heptatorch").glob("*.py"))
    paths+=sorted((ROOT/"protocol-current-bodies").glob("*.hepta"))
    before={str(path):R.pin(path) for path in paths}
    assert before[str(a.binary)]["sha256"]==NATIVE and before[str(a.binary)]["bytes"]==13869056
    assert before[str(a.build)]["sha256"]==BUILD
    assert before[str(a.source)]["sha256"]==SOURCE
    assert before[str(ROOT/"matrix.json")]["sha256"]==MATRIX
    assert (ROOT/"native-build-source.json").read_bytes()==a.build.read_bytes()
    build=json.loads(a.build.read_bytes())
    assert build["native_sha256"]==NATIVE and build["source_sha256"]==SOURCE
    assert build["all_inputs_unchanged"] and not build["objects_reused"]
    assert len(build["processes"])==32 and len(build["units"])==31
    (a.output/"inputs-before.json").write_bytes(R.encoded(before))
    matrix=json.loads((ROOT/"matrix.json").read_bytes());assert len(matrix["cases"])==8
    rows=[]
    for case in matrix["cases"]:
        row=dict(name=case["name"],operation=case["operation"],mode=case["mode"],status="FAIL",
                 stage="start",checks=[],observations=[],gradient_getter_acquisitions=[],backward_calls=[])
        directory=a.output/case["name"]
        try:
            with ht.TensorSession(a.binary,expected_sha256=NATIVE,trace_directory=directory) as session:
                try:
                    run_case(session,case,row)
                    row["status"]="PASS" if all(c["passed"] for c in row["checks"]) else "FAIL"
                except BaseException as error:
                    row["error"]=error_record(error)
                    try:row["audit_after_failure"]=session.audit()
                    except BaseException as audit_error:row["audit_after_failure_error"]=error_record(audit_error)
        except BaseException as error:row["transport_context_error"]=error_record(error)
        try:row["transport"]=R.verify_transport(directory,before[str(a.binary)])
        except BaseException as error:
            row["transport_verification_error"]=error_record(error);row["status"]="FAIL"
        rows.append(row)
        with (a.output/"cases.jsonl").open("ab") as f:
            f.write(json.dumps(row,sort_keys=True,allow_nan=False).encode()+b"\n");f.flush();os.fsync(f.fileno())
        print(json.dumps(dict(name=row["name"],status=row["status"],stage=row["stage"],
            checks=len(row["checks"]),frames=row.get("transport",{}).get("frames"))),flush=True)
    after={str(path):R.pin(path) for path in paths};assert before==after
    report=dict(schema="heptatorch.relu-sqrt.peer-eight.native.actual.v1",
        status="PASS" if all(r["status"]=="PASS" for r in rows) else "FAIL",
        total=len(rows),passed=sum(r["status"]=="PASS" for r in rows),cases=rows,
        total_checks=sum(len(r["checks"]) for r in rows),
        total_frames=sum(r.get("transport",{}).get("frames",0) for r in rows),
        inputs_before=before,inputs_after=after,all_inputs_physical_unchanged=True,
        native_executed=True,torch_executed=False,reference_matrix_sha256=MATRIX,
        native_sha256=NATIVE,source_sha256=SOURCE,build_sha256=BUILD,
        raw_nonfinite_bits_preserved=True,oracle_comparison_performed=False,
        full_numerical_interoperability_qualified=False,source33_qualified=False,
        default_promoted=False,global_owner_qualified=False)
    (a.output/"report.json").write_bytes(R.encoded(report))
    print(json.dumps({k:report[k] for k in ("status","total","passed","total_checks","total_frames")}),flush=True)
    return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
