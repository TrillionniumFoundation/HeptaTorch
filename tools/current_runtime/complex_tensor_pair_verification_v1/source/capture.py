"""Capture a frozen Tensor/Tensor matrix on the pinned oracle or native profile."""
import argparse,fcntl,json,math,operator,os,stat,struct,sys,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import DTYPES,SHARED_FIELDS,check_python_values,descriptors,encode,flatten_python,logical_words,pin,read,save,snapshot

OPS={"add":operator.add,"sub":operator.sub,"mul":operator.mul,"div":operator.truediv}

def reject_torch(event,args):
    if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
        raise RuntimeError("native capture forbids Torch")

def observe(tensor,label,stage,backend,torch=None):
    if backend=="native":
        m=tensor.metadata();raw=tensor.to_bytes();dtype=m.dtype.name
        row=dict(shape=list(m.shape),strides=list(m.strides),numel=m.numel,dtype=dtype,
            requires_grad=m.requires_grad,is_leaf=m.is_leaf,incarnation=m.incarnation,
            storage_key=m.storage_id,version_id=m.version_id,version=m.version,
            storage_offset=m.storage_offset_bytes//m.dtype.itemsize,storage_bytes=m.storage_bytes,
            handle=tensor._handle)
    else:
        raw=bytes(tensor.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
        dtype=str(tensor.dtype).removeprefix("torch.")
        row=dict(shape=list(tensor.shape),strides=list(tensor.stride()),numel=tensor.numel(),dtype=dtype,
            requires_grad=tensor.requires_grad,is_leaf=tensor.is_leaf,storage_key=tensor.untyped_storage()._cdata,
            version=tensor._version,storage_offset=tensor.storage_offset(),storage_bytes=tensor.untyped_storage().nbytes())
    assert len(raw)==row["numel"]*DTYPES[dtype][1]
    check_python_values(raw,flatten_python(tensor.tolist(),row["shape"]),dtype)
    if row["numel"]==1:check_python_values(raw,[tensor.item()],dtype)
    row.update(label=label,stage=stage,words=raw.hex(),components=descriptors(raw,dtype))
    return row

def stable(row):
    return {k:v for k,v in row.items() if k!="stage"}

def build(spec,label,owned,backend,session,torch,ht):
    kind=spec["kind"]
    if kind=="literal":
        raw=bytes.fromhex(spec["words"]);shape=tuple(spec["shape"])
        if backend=="native":
            tensor=session.from_bytes(raw,shape,dtype=getattr(ht,spec["dtype"]),requires_grad=spec["requires_grad"])
        else:
            dtype=getattr(torch,spec["dtype"])
            tensor=(torch.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape).detach()
                    if raw else torch.empty(shape,dtype=dtype))
            if spec["requires_grad"]:tensor.requires_grad_(True)
    elif kind=="view":
        base=build(spec["base"],label+".base",owned,backend,session,torch,ht)
        tensor=base.as_strided(tuple(spec["shape"]),tuple(spec["strides"]),spec["offset"])
    elif kind=="scalar_result":
        base=build(spec["real"],label+".real",owned,backend,session,torch,ht)
        fmt=DTYPES[spec["real"]["dtype"]][2]
        scalar=complex(*struct.unpack("<2"+fmt,bytes.fromhex(spec["scalar_words"])))
        tensor=OPS[spec["scalar_operation"]](base,scalar)
    else:raise AssertionError(kind)
    owned.append((label,tensor,spec));return tensor

def capture_one(spec,negative,backend,ht,torch,image,profile,out):
    row=dict(id=spec["id"],family=spec["family"],op=spec["op"],negative_case=negative,
             status="PENDING",observations=[],audits=[],released_handles=[],cleanup_errors=[])
    folder=out/"cases"/spec["id"];session=None;owned=[];output=None
    def observed(tensor,label,stage):
        item=observe(tensor,label,stage,backend,torch);row["observations"].append(item);return item
    def state(stage):
        result=[]
        for label,tensor,source in owned:
            item=observed(tensor,label,stage)
            assert item["shape"]==source["shape"] and item["dtype"]==source["dtype"]
            assert item["requires_grad"]==source["requires_grad"]
            assert item["words"]==source["expected_words"],(label,"input logical words")
            result.append(item)
        return result
    def audit(stage):
        if backend=="native":assert session.audit();row["audits"].append(stage)
    def release_inputs():
        if backend=="native":
            for label,tensor,_ in reversed(owned):
                if not tensor._released:
                    tensor.release();row["released_handles"].append(dict(label=label,handle=tensor._handle))
        owned.clear()
    def operation_body():
        nonlocal output
        left=build(spec["left"],"left",owned,backend,session,torch,ht)
        right=build(spec["right"],"right",owned,backend,session,torch,ht)
        row["inputs_before"]=state("before")
        row["operand_labels"]=["left","right"]
        if backend=="native":row["operand_handles"]=[left._handle,right._handle]
        error=None
        try:output=OPS[spec["op"]](left,right)
        except Exception as caught:
            error=caught;row["operation_error"]=dict(type=type(caught).__name__,message=str(caught),status=getattr(caught,"status",None))
        if not negative:
            if error is not None:raise error
            row["output"]=observed(output,"output","output")
            assert row["output"]["shape"]==spec["expected_shape"]
            assert row["output"]["dtype"] in ("complex64","complex128")
            assert not row["output"]["requires_grad"] and row["output"]["is_leaf"]
            row["aliases"]={item["label"]:row["output"]["storage_key"]==item["storage_key"] for item in row["inputs_before"]}
            assert not any(row["aliases"].values())
        elif backend=="native":
            assert isinstance(error,ht.NativeError) and error.status==spec["expected_native_status"],row.get("operation_error")
            assert output is None
            row["native_rejection_status"]=error.status
        else:
            expectation=spec["torch_expectation"]
            assert expectation in ("accept","reject","observe")
            if expectation=="accept":assert error is None,row.get("operation_error")
            if expectation=="reject":assert isinstance(error,RuntimeError),row.get("operation_error")
            row["reference_boundary_result"]="rejected" if error is not None else "accepted"
            if output is not None:row["reference_boundary_output"]=observed(output,"boundary-output","reference_boundary")
        row["inputs_after"]=state("after")
        assert [stable(x) for x in row["inputs_before"]]==[stable(x) for x in row["inputs_after"]]
        row["inputs_unchanged"]=True;audit("after_operation")
        if negative and backend=="native":
            probe_source=dict(kind="literal",dtype="float32",shape=[1],requires_grad=False,
                              words=struct.pack("<f",2.0).hex(),expected_words=struct.pack("<f",2.0).hex())
            probe=build(probe_source,"probe-input",owned,backend,session,torch,ht)
            probe_result=probe+probe
            row["probe_input"]=observed(probe,"probe-input","probe")
            row["probe_output"]=observed(probe_result,"probe-output","probe")
            assert row["probe_output"]["words"]==struct.pack("<f",4.0).hex()
            assert row["probe_output"]["dtype"]=="float32" and row["probe_output"]["shape"]==[1]
            row["probe_handles"]=[probe._handle,probe_result._handle]
            probe_result.release();row["released_handles"].append(dict(label="probe-output",handle=probe_result._handle))
            # The original operands are checked once more after a successful all-real operation.
            row["originals_after_probe"]=[observed(t,label,"after_probe") for label,t,_ in owned if label!="probe-input"]
            assert [stable(x) for x in row["inputs_before"]]==[stable(x) for x in row["originals_after_probe"]]
            audit("after_probe")
        release_inputs();left=right=None
        if not negative:
            row["output_after_inputs_release"]=observed(output,"output","after_inputs_release")
            assert stable(row["output"])==stable(row["output_after_inputs_release"])
            row["output_valid_after_inputs_release"]=True;audit("after_inputs_release")
        if backend=="native" and output is not None and not output._released:
            output.release();row["released_handles"].append(dict(label="output",handle=output._handle))
        output=None;audit("after_release")
        row["status"]="PASS_NATIVE_REJECTION" if negative and backend=="native" else "PASS_REFERENCE_BOUNDARY_OBSERVATION" if negative else "CAPTURED"
    try:
        if backend=="native":
            with ht.TensorSession(image,expected_sha256=profile["image"]["sha256"],trace_directory=folder/"trace") as active:
                session=active
                try:operation_body()
                except Exception as error:
                    row.update(status="ERROR",exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                finally:
                    for label,tensor in ([("output",output)] if output is not None else [])+[(label,t) for label,t,_ in reversed(owned)]:
                        if tensor is None or tensor._released:continue
                        try:tensor.release();row["released_handles"].append(dict(label=label,handle=tensor._handle))
                        except Exception as error:row["cleanup_errors"].append(dict(label=label,type=type(error).__name__,message=str(error)))
                    if row["cleanup_errors"]:row["status"]="ERROR"
        else:
            try:operation_body()
            except Exception as error:
                row.update(status="ERROR",exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    except Exception as error:
        row.update(status="ERROR",session_exception=type(error).__name__,session_message=str(error),session_traceback=traceback.format_exc())
    terminal=None
    if backend=="native":
        try:
            transport=json.loads(read(folder/"trace/transport.json")[0])
            assert transport["exit_code"]==0 and transport["clean_eof"] and transport["process_stopped"]
            assert not transport["cleanup_errors"] and transport["error"] is None and not transport["automatic_request_retry"]
            assert transport["binary_before"]==transport["binary_after"]=={k:profile["image"][k] for k in ("bytes","sha256")}
            assert read(folder/"trace/stderr.bin")[0]==read(folder/"trace/stdout-after-responses.bin")[0]==b""
            terminal=dict(id=spec["id"],frames=transport["completed_frames"],exit_code=0,clean_eof=True)
        except Exception as error:
            row.update(status="ERROR",terminal_exception=type(error).__name__,terminal_message=str(error))
    save(folder/"observation.json",encode(row))
    return row,terminal

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--backend",choices=("torch","native"),required=True)
    ap.add_argument("--frozen",type=Path,required=True);ap.add_argument("--plan-sha256",required=True)
    ap.add_argument("--profile",type=Path);ap.add_argument("--profile-sha256");ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    root=Path(__file__).resolve().parent
    plan_raw,_=read(args.frozen/"frozen-plan.json");assert pin(plan_raw)["sha256"]==args.plan_sha256
    plan=json.loads(plan_raw);assert plan["status"]=="FROZEN_BEFORE_ANY_PAIR_REFERENCE_OR_NATIVE_OBSERVATION"
    fixture_raw,_=read(args.frozen/"cases-v1.json",plan["fixture"]);fixture=json.loads(fixture_raw)
    assert fixture["schema"]=="heptatorch.complex-tensor-pair.frozen.v1"
    assert len(fixture["cases"])==640 and len(fixture["negative_cases"])==48
    paths=[root/name for name in plan["source_files"]]+[args.frozen/"frozen-plan.json",args.frozen/"cases-v1.json",Path(sys.executable).resolve()]
    for name,wanted in plan["source_files"].items():read(root/name,wanted)
    out=args.output.absolute();assert not out.exists();out.mkdir(parents=True,exist_ok=False)
    torch=ht=None;image=profile=None;lock_fd=None
    try:
        if args.backend=="torch":
            ref=fixture["reference"]
            assert pin(read(paths[-1])[0])==dict(bytes=ref["interpreter_bytes"],sha256=ref["interpreter_sha256"])
            lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
            lock_fd=os.open(lock,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW);ls=os.fstat(lock_fd)
            assert stat.S_ISREG(ls.st_mode) and ls.st_nlink==1 and stat.S_IMODE(ls.st_mode)==0o600
            fcntl.flock(lock_fd,fcntl.LOCK_EX)
            save(out/"oracle-lock.json",encode(dict(path=str(lock),device=ls.st_dev,inode=ls.st_ino,original35_strict_lock=False)))
            import torch
            assert torch.__version__==ref["torch_version"] and torch.version.git_version==ref["torch_git_version"]
            ti=Path(torch.__file__).resolve();tc=Path(torch._C.__file__).resolve()
            assert pin(read(ti)[0])["sha256"]==ref["torch_init_sha256"]
            assert pin(read(tc)[0])["sha256"]==ref["torch_C_sha256"]
            paths.extend([ti,tc]);torch.set_num_threads(1)
        else:
            assert sys.flags.no_site and args.profile is not None and args.profile_sha256 is not None
            raw,_=read(args.profile);assert pin(raw)["sha256"]==args.profile_sha256
            profile=json.loads(raw);assert profile["schema"]=="heptatorch.complex-pair.native-profile.v1"
            assert profile["tensor_kind_bias"] in (0,256)
            image=Path(profile["image"]["path"]).resolve(strict=True)
            assert pin(read(image)[0])=={k:profile["image"][k] for k in ("bytes","sha256")}
            bindings=Path(profile["bindings"]["root"]).resolve(strict=True)
            for name,wanted in profile["bindings"]["files"].items():read(bindings/"heptatorch"/name,wanted);paths.append(bindings/"heptatorch"/name)
            paths.extend([image,args.profile]);sys.addaudithook(reject_torch);sys.path.insert(0,str(bindings))
            import heptatorch as ht
            assert Path(ht.__file__).resolve()==bindings/"heptatorch/__init__.py"
        before=snapshot(paths);save(out/"inputs-before.json",encode(before))
        for name,wanted in plan["source_files"].items():save(out/"executed-source"/name,read(root/name,wanted)[0])
        save(out/"executed-source/cases-v1.json",fixture_raw);save(out/"executed-source/frozen-plan.json",plan_raw)
        if profile is not None:
            save(out/"executed-source/native-profile.json",read(args.profile)[0])
            for name,wanted in profile["bindings"]["files"].items():save(out/"executed-source/bindings"/name,read(bindings/"heptatorch"/name,wanted)[0])
        rows=[];terminals=[];started=time.monotonic()
        for negative,specs in ((False,fixture["cases"]),(True,fixture["negative_cases"])):
            for spec in specs:
                row,terminal=capture_one(spec,negative,args.backend,ht,torch,image,profile,out);rows.append(row)
                if terminal is not None:terminals.append(terminal)
        save(out/"cases-result.json",encode(rows));save(out/"terminals.json",encode(terminals))
        after=snapshot(paths);save(out/"inputs-after.json",encode(after));assert before==after
        failed=[r["id"] for r in rows if r["status"]=="ERROR"]
        assert len(rows)==688
        report=dict(schema=fixture["schema"],status="FAIL_CAPTURE" if failed else "PASS_COMPLETE_CAPTURE",
            backend=args.backend,positive_cases=640,negative_cases=48,total_cases=688,
            positive_captured=sum(not r["negative_case"] and r["status"]=="CAPTURED" for r in rows),
            negative_observed=sum(r["negative_case"] and r["status"]!="ERROR" for r in rows),
            failed_ids=failed,sessions=len(terminals),frames=sum(t["frames"] for t in terminals),
            fixture=pin(fixture_raw),plan=pin(plan_raw),profile=pin(read(args.profile)[0]) if profile else None,
            all_inputs_physically_unchanged=True,native_executed=ht is not None,torch_executed=torch is not None,
            semantic_qualification=False,source33_qualified=False,original35_qualified=False,default_promoted=False,
            complete_installed_distribution_qualified=False,full_rewrite_complete=False,
            elapsed_seconds=time.monotonic()-started)
        save(out/"report.json",encode(report))
        print(json.dumps({k:v for k,v in report.items() if k!="failed_ids"},sort_keys=True),flush=True)
        return int(bool(failed))
    finally:
        if lock_fd is not None:fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
if __name__=="__main__":raise SystemExit(main())
