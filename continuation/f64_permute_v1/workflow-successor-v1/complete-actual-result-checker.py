import hashlib, json, os, stat, traceback
from pathlib import Path, PurePosixPath
PINS = json.loads("{\"public\":{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/contract.json\",\"blob_sha\":\"750ed09df79633af9c49f040503ddd06aaabe7ca\",\"bytes\":122217,\"sha256\":\"221704c1ccbbd6016dc6133a61f5bd88a4b882dc7d3921377c6050a1b3205e81\"},\"scalar\":{\"path\":\"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json\",\"blob_sha\":\"af06b379180c595bba46135a914892cc401905b0\",\"bytes\":11083,\"sha256\":\"bbe12d352723596e2439c67efc79a4c466184ac7ca4c331f5e5da07346d2ceac\"},\"diagnostic\":{\"path\":\"tools/public_tensor_permute_native_v1/execution.json\",\"blob_sha\":\"46dfed708bfcdfb63263e6d6295d8853f8cb6771\",\"bytes\":10598,\"sha256\":\"51d1790888c95ff3cbf647b79593ded3e9739d2f57ef70ce520d97718d2bfbb6\"}}")
COUNTS = json.loads("{\"reference_cases\":27,\"native_per_cold\":27,\"comparisons\":54,\"processes\":3,\"permute_calls_per_cold\":30,\"as_strided_calls_per_cold\":4,\"clone_calls_per_cold\":1,\"backward_calls_per_cold\":19,\"retain_calls_per_cold\":24,\"mutations_per_cold\":1,\"expected_refusals_per_cold\":5}")
root = Path(os.environ["MSE4005_PUBLIC_SCOPE"])
out = root/"permute27-diagnostic"
gate_path = root/"permute27-result-check.json"
gate = dict(schema="heptatorch.permute.fixed27.workflow-verification.v1",
    status="FAIL", checks=[], complete_report_identity=None,
    actual_diagnostic_native_complete=False, actual_diagnostic_Torch_complete=False,
    numeric_qualified=False, included_in_core61=False, full_PyTorch_qualified=False,
    original_populations_replaced=False)
def need(value, label):
    if not value:
        raise AssertionError(label)
    gate["checks"].append(label)
def unique(pairs):
    value={}
    for key,item in pairs:
        if key in value:
            raise ValueError("duplicate complete JSON key: "+key)
        value[key]=item
    return value
def invalid(value):
    raise ValueError("nonfinite complete JSON constant: "+value)
def decode(raw):
    return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=unique,parse_constant=invalid)
def whole(path, expected=None):
    path=Path(path)
    before=path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise AssertionError("complete regular single-link file "+str(path))
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        raw=stream.read()
        closed=os.fstat(stream.fileno())
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    original=tuple(getattr(before,k) for k in fields)
    if not all(tuple(getattr(s,k) for k in fields)==original for s in (opened,closed,after)):
        raise AssertionError("whole physical custody changed "+str(path))
    if len(raw)!=before.st_size:
        raise AssertionError("whole physical file length "+str(path))
    fact=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    if expected is not None:
        if fact != {k:expected[k] for k in ("bytes","sha256")}:
            raise AssertionError("whole complete file identity "+str(path))
        if "blob_sha" in expected:
            blob=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
            if blob != expected["blob_sha"]:
                raise AssertionError("whole Git blob identity "+str(path))
    return raw,fact
try:
    P=decode(whole(PINS["public"]["path"],PINS["public"])[0])
    E=decode(whole(PINS["scalar"]["path"],PINS["scalar"])[0])
    D=decode(whole(PINS["diagnostic"]["path"],PINS["diagnostic"])[0])
    plan=decode(whole(D["basis_files"]["population"]["path"],D["basis_files"]["population"])[0])
    raw,fact=whole(out/"report.json")
    report=decode(raw)
    gate["complete_report_identity"]=fact
    need(D["schema"]=="heptatorch.permute.fixed27.execution-source.v1"
        and D["counts"]==COUNTS and D["process_seconds"]==600,
        "whole final fixed27 declaration and original600-second population")
    need(D["public_installation_contract"]==PINS["public"]
        and D["parent_scalar_execution"]==PINS["scalar"]
        and E["public_installation_contract"]==PINS["public"],
        "complete same-image public and scalar declaration identities")
    need(report["schema"]=="heptatorch.permute.fixed27.actual-join.v1"
        and report["status"]=="MATCH_OBSERVED_DIAGNOSTIC_ONLY"
        and report["primary_present"] is False,
        "actual complete supervisor returned an observed match without primary failure")
    need(report["public_installation_contract"]==PINS["public"]
        and report["execution_contract"]=={k:PINS["scalar"][k] for k in ("bytes","sha256")}
        and report["diagnostic_contract"]=={k:PINS["diagnostic"][k] for k in ("bytes","sha256")},
        "actual returned physical execution and diagnostic identities")
    need(report["actual_diagnostic_native_complete"] is True
        and report["actual_diagnostic_Torch_complete"] is True
        and report["actual_comparisons"]==54
        and report["complete_source_owned_counts"]==COUNTS,
        "all54 actual comparisons and all27 native/reference case counts completed")
    need(all(report[k] is False for k in ("numeric_qualified","full_PyTorch_qualified",
        "full_MSE_qualified","included_in_core61","old_image_qualification_transferred",
        "original_19_135_126_21_and_shared_populations_replaced",
        "original_gates_executed_by_this_diagnostic")),
        "finite diagnostic preserves every original population and qualification boundary")
    need(report["source"]==P["candidate_source"]==E["candidate_source"]==D["candidate_source"]
        and report["complete_actual_binding"]["source"]==report["source"]
        and report["complete_actual_binding"]["native"]==report["native"]
        and report["complete_new_image_admission_before"]==report["complete_new_image_admission_after"]
        and report["complete_observer_inputs_before"]==report["complete_observer_inputs_after"],
        "actual whole same image admission and immutable observer custody before and after")
    processes=report["processes"]
    need([(r["population"],r["label"]) for r in processes]==
        [("permute-fixed27",label) for label in ("a","b","reference")],
        "two independent actual cold Owners and one actual fixed-wheel reference process")
    for row in processes:
        terminal=row["complete_return"]
        need(row["status"]=="COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK"
            and terminal["started"] is True and terminal["exit_code"]==0
            and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
            and not terminal["forced_cleanup"] and not terminal.get("timed_out")
            and not terminal.get("error") and not terminal.get("execution_error")
            and not terminal["cleanup_errors"] and not terminal["running_descendants_after_cleanup"]
            and not terminal["terminated_process_groups"] and not row["complete_retention_errors"],
            "original complete process terminal and cleanup "+row["label"])
    need(len(report["complete_populations"])==1,"exactly one independent fixed27 population")
    family=report["complete_populations"][0]
    compared=family["complete_comparison"]
    checks=compared["complete_checks"]
    need(family["population"]=="permute-fixed27"
        and family["status"]==compared["status"]=="MATCH_OBSERVED_DIAGNOSTIC_ONLY"
        and compared["schema"]=="heptatorch.permute.fixed27.diagnostic-comparison.v1"
        and compared["complete"] is True and compared["counts"]==COUNTS
        and compared["source"]==report["source"] and compared["native"]==report["native"],
        "complete actual comparison result binds the admitted image and exact population")
    need([(r["side"],r["ordinal"],r["name"]) for r in checks]==
        [(side,c["ordinal"],c["name"]) for side in ("a","b") for c in plan["cases"]]
        and len(checks)==54
        and all(r["equal"] is True and r["complete_native"]==r["complete_Torch"]
                and r["complete_native_original"] and r["complete_Torch_original"] for r in checks),
        "all54 whole native-versus-Torch case results match without projection loss")
    retained=report["complete_comparison_retention"]
    need(retained["status"]=="COMPLETE" and retained["primary_present"] is False
        and retained["complete_checks"]==checks and retained["complete_return"]==compared,
        "the entire original comparison retention equals the complete returned result")
    need(set(family["native"])=={"a","b"} and family["reference"] is not None,
        "complete observed native/reference returns retained")
    owner_roots=[]
    refusal_receipts=[]
    for side in ("a","b"):
        native=family["native"][side]["complete_wire_readback"]
        need(native["schema"]=="heptatorch.permute.fixed27.native-readback.v1"
            and native["complete"] is True and native["source"]==report["source"]
            and native["native"]==report["native"],
            "whole original packet reader bound actual cold "+side)
        names=("complete_permute_bindings","complete_as_strided_bindings","complete_clone_bindings",
            "complete_retain_bindings","complete_backward_bindings","complete_mutation_bindings",
            "complete_detach_bindings")
        need(tuple(len(native[k]) for k in names)==(30,4,1,24,19,1,1),
            "all real command payload windows and counts cold "+side)
        refused=[r for r in native["complete_permute_bindings"] if r["native_status"]!=0]
        need([(r["case_ordinal"],r["stage_index"],r["native_status"]) for r in refused]==
            [(22,0,7),(23,0,2),(24,0,2),(25,0,7),(26,0,7)],
            "only the five exact expected local116 statuses cold "+side)
        owner=native["complete_original_Owner"]
        owner_roots.append(owner["root"])
        bad=[(i+1,f) for i,f in enumerate(owner["rows"]) if f["status"]!=0]
        need([i for i,f in bad]==[r["window"]["last_frame"] for r in refused],
            "all and only actual original nonzero Owner frames are the five local refusals cold "+side)
        for binding,(ordinal,frame) in zip(refused,bad):
            need(binding["window"]["owner_root"]==owner["root"]
                and frame["status"]==binding["native_status"]
                and len(frame["commands"])==1 and frame["commands"][0][0]==116
                and frame["records"]==[] and frame["response"]["bytes"]==32
                and frame["request"]==binding["request"] and frame["response"]==binding["response"],
                "complete original32-byte refusal and actual command frame cold "+side+" case"+str(binding["case_ordinal"]))
        refusal_receipts.append(dict(side=side,complete_bindings=refused))
    need(len(set(owner_roots))==2,"two distinct actual cold Owner packet journals")
    reference=family["reference"]["complete_observations"]["complete_component_result"]
    need(reference["schema"]=="heptatorch.permute.fixed27.profiled-reference.v1"
        and reference["complete"] is True and reference["defaults_restored"] is True
        and reference["profile"]["num_threads"]==1
        and reference["profile"]["reported_CPU_capability"]=="AVX2"
        and reference["complete_observations"]["torch_version"]=="2.15.0+cpu",
        "complete original profiled fixed Torch reference with defaults restored")
    receipt=family["complete_result_receipt"]
    need(Path(receipt["path"])==out/"population-results"/"permute-fixed27.json",
        "actual complete family result physical path")
    saved=decode(whole(receipt["path"],receipt["identity"])[0])
    need(saved=={k:v for k,v in family.items() if k!="complete_result_receipt"},
        "whole persisted population equals the entire returned native/reference/comparison family")
    custody_raw,custody_fact=whole(out/"custody.json")
    custody=decode(custody_raw)
    need(custody["schema"]=="heptatorch.permute.fixed27.complete-actual-custody.v1"
        and custody["self_exclusions"]==["custody.json"],
        "complete original output custody excludes only itself")
    physical=[]
    for path in sorted(out.rglob("*")):
        need(not path.is_symlink() and (path.is_dir() or path.is_file()),
            "regular complete output path "+path.relative_to(out).as_posix())
        if path.is_file() and path!=out/"custody.json":
            physical.append(path.relative_to(out).as_posix())
    files=custody["complete_files"]
    need(sorted(files)==sorted(physical) and custody["files"]==len(files),
        "all actual original output files and no omitted failure or process streams")
    total=0
    for name,row in files.items():
        relative=PurePosixPath(name)
        need(not relative.is_absolute() and str(relative)==name
            and all(part not in ("",".","..") for part in relative.parts),
            "canonical complete custody path "+name)
        data,identity=whole(out/name,row["identity"])
        total+=len(data)
    need(total==custody["bytes"],"all complete raw packet/process/reference output bytes re-read")
    gate.update(status="PASS_FIXED27_ACTUAL_COMPLETE_COMPARISON",
        actual_diagnostic_native_complete=True,actual_diagnostic_Torch_complete=True,
        complete_source=report["source"],complete_native=report["native"],
        complete_source_owned_counts=COUNTS,actual_comparisons=54,actual_processes=3,
        complete_expected_refusal_bindings=refusal_receipts,
        complete_original_custody_identity=custody_fact,
        complete_output_files=len(files),complete_output_bytes=total)
except BaseException as error:
    gate["complete_primary"]=dict(type_module=type(error).__module__,
        type_name=type(error).__qualname__,message=str(error),repr=repr(error),
        notes=list(getattr(error,"__notes__",[])),complete_traceback=traceback.format_exc())
    raise
finally:
    encoded=(json.dumps(gate,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    with gate_path.open("xb") as stream:
        assert stream.write(encoded)==len(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    assert whole(gate_path)[0]==encoded
    print("COMPLETE_FIXED27_ACTUAL_OBSERVATION "+json.dumps(dict(
        status=gate["status"],checks=len(gate["checks"]),report=gate["complete_report_identity"],
        actual_diagnostic_native_complete=gate["actual_diagnostic_native_complete"],
        actual_diagnostic_Torch_complete=gate["actual_diagnostic_Torch_complete"],
        numeric_qualified=False,full_PyTorch_qualified=False),sort_keys=True,allow_nan=False),flush=True)
