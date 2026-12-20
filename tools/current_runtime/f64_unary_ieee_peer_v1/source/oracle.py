"""Measure frozen peer-eight F64 edge cases using the pinned finite Torch oracle."""
import argparse,fcntl,gc,hashlib,json,math,os,stat,struct,sys,time,traceback,weakref
from pathlib import Path
MATRIX="e8d7bb9f5a9b14757f2d740e519433d1e732b710b01ea366d0c1c1e0d9055086"
PYTHON="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"
LOCK=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
def encode(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(path):
    path=Path(path);digest=hashlib.sha256();size=0
    with path.open("rb") as f:
        before=physical(os.fstat(f.fileno()))
        while b:=f.read(65536):digest.update(b);size+=len(b)
        after=physical(os.fstat(f.fileno()))
    assert before==after and size==before[4]
    return dict(path=str(path),resolved_path=str(path.resolve()),bytes=size,sha256=digest.hexdigest(),physical=before)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--matrix",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    py=pin(sys.executable);assert py["bytes"]==32185208 and py["sha256"]==PYTHON
    raw_matrix=a.matrix.read_bytes();assert hashlib.sha256(raw_matrix).hexdigest()==MATRIX
    matrix=json.loads(raw_matrix)
    assert matrix["schema"]=="heptatorch.relu-sqrt.peer-eight.raw-binary64.v1" and len(matrix["cases"])==8
    fd=os.open(LOCK,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"r+b") as lock:
        assert stat.S_IMODE(os.fstat(fd).st_mode)==0o600
        waiting=time.monotonic()
        while True:
            try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
            except BlockingIOError:
                assert time.monotonic()-waiting<60,"finite oracle lock acquisition timeout"
                time.sleep(0.1)
        lock_before=physical(os.fstat(lock.fileno()))
        (a.output/"finite-lock.json").write_bytes(encode(dict(path=str(LOCK),physical=lock_before,
            scope="finite Torch comparisons only",original35_strict_lock=False,
            waiting_seconds=time.monotonic()-waiting)))
        import torch
        assert torch.__version__=="2.15.0+cpu"
        assert torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        torch.set_num_threads(1);torch.set_num_interop_threads(1)
        files=[Path(__file__).resolve(),a.matrix,Path(sys.executable),
               Path(torch.__file__),Path(torch._C.__file__),Path(torch.version.__file__)]
        before={str(f):pin(f) for f in files}
        (a.output/"inputs-before.json").write_bytes(encode(before))
        def logical_bytes(t):
            words=t.detach().contiguous().view(torch.int64).reshape(-1).tolist()
            return b"".join(struct.pack("<Q",word&((1<<64)-1)) for word in words)
        def value_record(b):
            bits=struct.unpack("<Q",b)[0];v=struct.unpack("<d",b)[0]
            kind="nan" if math.isnan(v) else "infinity" if math.isinf(v) else "zero" if v==0 else "finite"
            return dict(data_hex=b.hex(),classification=kind,sign_bit=bits>>63,float_hex=v.hex())
        def observe(t,label,row):
            if t is None:
                info=dict(label=label,present=False);row["observations"].append(info);return info
            b=logical_bytes(t)
            info=dict(label=label,present=True,data_hex=b.hex(),dtype=str(t.dtype),shape=list(t.shape),
                strides=list(t.stride()),requires_grad=t.requires_grad,is_leaf=t.is_leaf,
                retains_grad=t.retains_grad,version=t._version,storage=t.untyped_storage().data_ptr(),
                values=[value_record(b[i:i+8]) for i in range(0,len(b),8)])
            row["observations"].append(info);return info
        def make(spec,requires=False):
            values=struct.unpack("<"+"d"*math.prod(spec["shape"]),bytes.fromhex(spec["data_hex"]))
            result=torch.tensor(values,dtype=torch.float64).reshape(spec["shape"])
            if requires:result.requires_grad_(True)
            assert logical_bytes(result).hex()==spec["data_hex"]
            return result
        def run_case(case):
            row=dict(name=case["name"],operation=case["operation"],mode=case["mode"],
                status="FAIL",stage="create",checks=[],observations=[])
            def check(condition,label):
                row["checks"].append(dict(label=label,passed=bool(condition)))
                assert condition,label
            try:
                x=make(case["input"],True);seed=make(case["seed"])
                original_x=logical_bytes(x);original_seed=logical_bytes(seed)
                original_seed_metadata=(tuple(seed.shape),tuple(seed.stride()),seed.untyped_storage().data_ptr(),seed._version)
                observe(x,"input-before",row);observe(seed,"seed-before",row)
                op=getattr(torch,case["operation"]);mode=case["mode"]
                parent=None
                if mode=="strided_parent_release":parent=x.transpose(*case["transpose"]);y=op(parent)
                elif mode=="nested_parent_release":parent=op(x);y=op(parent)
                else:y=op(x)
                row["stage"]="forward";observe(y,"output-before",row)
                check(y.requires_grad and not y.is_leaf,"tracked non-leaf output")
                y.retain_grad();check(y.retains_grad,"output retain enabled")
                if parent is not None:
                    observe(parent,"parent-before-public-release",row)
                    reference=weakref.ref(parent);del parent;gc.collect()
                    row["torch_parent_release"]=dict(public_variable_removed=True,
                        object_alive_after_gc=reference() is not None,collection_required=False,
                        native_public_handle_release_is_separate_adapter_step=True)
                alias=None
                if mode=="saved_output_mutation":
                    alias=y.detach();observe(alias,"alias-before-mutation",row)
                    check(alias.untyped_storage().data_ptr()==y.untyped_storage().data_ptr(),"detached alias shares output storage")
                    with torch.no_grad():alias.fill_(7.0)
                    observe(y,"output-after-mutation",row);observe(alias,"alias-after-mutation",row)
                for iteration in range(1,case["backward_steps"]+1):
                    row["stage"]="backward-"+str(iteration)
                    caught=None
                    try:y.backward(seed,retain_graph=True)
                    except BaseException as error:
                        caught=dict(exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                    observe(x.grad,"input-grad-"+str(iteration),row)
                    observe(y.grad,"output-grad-"+str(iteration),row)
                    observe(seed,"seed-after-"+str(iteration),row)
                    observe(y,"output-after-"+str(iteration),row)
                    if alias is not None:observe(alias,"alias-after-backward-"+str(iteration),row)
                    check(logical_bytes(x)==original_x,"original input unchanged/"+str(iteration))
                    check(logical_bytes(seed)==original_seed,"seed complete bytes unchanged/"+str(iteration))
                    check((tuple(seed.shape),tuple(seed.stride()),seed.untyped_storage().data_ptr(),seed._version)==original_seed_metadata,
                          "seed shape stride storage version unchanged/"+str(iteration))
                    check(seed.grad is None,"seed gradient remains absent/"+str(iteration))
                    if mode=="saved_output_mutation":
                        expected=case["expected_reference_rejection"]
                        row["expected_failure_observed"]=caught
                        check(caught is not None and caught["exception"]==expected["exception"],
                              "Saved output version mutation rejects backward")
                        check(all(part in caught["message"] for part in expected["message_contains"]),
                              "actual error is the saved-version mismatch")
                        row["rollback_assumed"]=False
                        break
                    check(caught is None,"normal backward/"+str(iteration))
                    check(x.grad is not None and y.grad is not None,"both gradients present/"+str(iteration))
                    seed_values=struct.unpack("<"+"d"*(len(original_seed)//8),original_seed)
                    expected_retained=struct.pack("<"+"d"*len(seed_values),*[iteration*v for v in seed_values])
                    check(logical_bytes(y.grad)==expected_retained,
                          "retained output stores accumulated original seed, not transformed VJP/"+str(iteration))
                    expected=case.get("finite_analytic_leaf_gradient")
                    if expected is not None:
                        observed=struct.unpack("<"+"d"*(len(logical_bytes(x.grad))//8),logical_bytes(x.grad))
                        check(len(observed)==len(expected),"complete analytic gradient length")
                        for j,(value,wanted) in enumerate(zip(observed,expected,strict=True)):
                            target=iteration*float(wanted)
                            check(math.isfinite(value) and math.isclose(value,target,rel_tol=2e-14,abs_tol=2e-15),
                                  "independent finite gradient/"+str(iteration)+"/"+str(j))
                row["stage"]="complete";row["status"]="PASS"
            except BaseException:
                row["error"]=traceback.format_exc()
            return row
        rows=[]
        for case in matrix["cases"]:
            row=run_case(case);rows.append(row)
            with (a.output/"cases.jsonl").open("ab") as f:
                f.write(json.dumps(row,sort_keys=True,allow_nan=False).encode()+b"\n");f.flush();os.fsync(f.fileno())
            print(json.dumps({k:row[k] for k in ("name","status","stage")}),flush=True)
        after={str(f):pin(f) for f in files};assert before==after
        assert physical(os.fstat(lock.fileno()))==lock_before
        report=dict(schema="heptatorch.relu-sqrt.peer-eight.torch215.actual.v1",
            status="PASS" if all(r["status"]=="PASS" for r in rows) else "FAIL",
            total=len(rows),passed=sum(r["status"]=="PASS" for r in rows),cases=rows,
            total_checks=sum(len(r["checks"]) for r in rows),matrix_sha256=MATRIX,
            inputs_before=before,inputs_after=after,torch_version=torch.__version__,
            torch_git_version=torch.version.git_version,torch_executed=True,native_executed=False,
            raw_nonfinite_bits_preserved=True,oracle_results_not_inferred_from_finite_assertions=True,
            complete_installed_distribution_qualification=False,original35_strict_lock_used=False,
            source33_qualified=False,default_promoted=False,global_owner_qualified=False,
            elapsed_seconds=time.monotonic()-started)
        (a.output/"report.json").write_bytes(encode(report))
        print(json.dumps({k:report[k] for k in ("status","total","passed","total_checks")}),flush=True)
        return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
