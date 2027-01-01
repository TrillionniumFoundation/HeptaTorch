#!/usr/bin/env python3
"""Unchanged Adam frontend and native 77 admission; no numerical Adam, VM, or Torch."""
import argparse, hashlib, importlib.util, json, os, resource, signal, struct, sys, time, traceback
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
CLIENT=ROOT/"frontend-lowprecision-sgd-v5/client"
PARENT=ROOT/"owner/native-lowprecision-materialized42-v1/prepared-v1/CHECK_NATIVE_SGD20.v5.py"
PARENT_PIN=(43486,"e1f1f379fb14ddd621a1d567c423c2a732fab794438dda058e2d79543232492f")
BINDING=ROOT/"owner/native-lowprecision88f4-public20-v1/preparation/NATIVE_IMAGE_BINDING.json"
BINDING_PIN=(296071,"680958db0dd3fa3be3fa05c4aa53837e4196f6caac79ba49820090e81790e7bf")
IMAGE=ROOT/"source/native88f4da16-materialized-layout-local-v1/cold/heptatorch"
IMAGE_PIN=(16769024,"f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665")
PLAN=Path(__file__).with_name("PREDECLARED_OLD5.json")
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    with p.open("xb")as f:need(f.write(b)==len(b),"full create-only output");f.flush()
    need(p.read_bytes()==b,"whole output readback")
def module(path,name,wanted):
    b=path.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==wanted,"fixed helper")
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def snapshot(t):
    m=t.metadata();b=t.to_bytes();need(m.dtype.value==0 and len(b)==4*m.numel,"complete F32 snapshot")
    return dict(dtype=0,shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,requires_grad=m.requires_grad,is_leaf=m.is_leaf,storage_bytes=m.storage_bytes,storage_offset_bytes=m.storage_offset_bytes,logical_bits=list(struct.unpack("<"+"I"*m.numel,b)))
def observe(P,h,spec,out,deadline):
    P.guard(deadline);row=dict(case=spec["case"],spec=spec,status="FAIL",diagnostic_only=True,numerical_step_executed=False,probes=[])
    starting=P.children();session=None;trace=out/("case-%02d"%spec["case"]);row["observer_construction_entered"]=True
    try:
        with h.TensorSession(IMAGE,expected_sha256=IMAGE_PIN[1],trace_directory=trace,timeout=15)as session:
            row.update(native_process_started=True,native_pid=session.native.pid,native_process_identity=P.process_identity(session.native.pid))
            p=session.from_bytes(struct.pack("<"+"I"*len(spec["parameter_bits"]),*spec["parameter_bits"]),tuple(spec["shape"]),dtype=h.float32,requires_grad=True)
            g=session.from_bytes(struct.pack("<"+"I"*len(spec["gradient_bits"]),*spec["gradient_bits"]),tuple(spec["shape"]),dtype=h.float32)
            p.grad=g;need(p.grad is g,"actual public92/91 identity")
            row["parameter_before"]=snapshot(p);row["gradient_before"]=snapshot(g)
            try:public=h.optim.Adam([p])
            except NotImplementedError as e:
                row["frontend"]=dict(accepted=False,error_type=type(e).__name__,message=str(e))
                need(spec["expected_frontend_accepted"]is False and str(e)=="native Adam currently exposes rank-0..4 parameters","exact original frontend rejection")
            else:
                row["frontend"]=dict(accepted=True,state_empty=not public.state)
                need(spec["expected_frontend_accepted"]is True and not public.state,"original low-rank positive")
                public.close()
            # Exact existing private methods isolate the native public wire gate, not frontend compatibility.
            anchor=session.from_bytes(struct.pack("<I",1065353216),(),dtype=h.float32,requires_grad=True)
            opt=h.optim.Adam([anchor]);group=opt.param_groups[0]
            for mode,label in((6,"initialize"),(5,"bind")):
                P.guard(deadline);states=[]
                if mode==5:states=[session.zeros((),dtype=h.float32),session.zeros(tuple(spec["shape"]),dtype=h.float32),session.zeros(tuple(spec["shape"]),dtype=h.float32)]
                handle=opt._new_handle([p],group);probe=dict(mode=mode,label=label,optimizer_handle=handle,creation_status=0,frame=None,status=None);row["probes"].append(probe)
                try:
                    probe["frame"]=session.native._attempted+1;fields=[handle,0,0,mode]
                    if mode==5:fields.append(h.Payload(struct.pack("<4Q",*(session._handle(t)for t in states),0),8))
                    try:reply=opt._command(77,*fields)
                    except h.NativeError as e:probe.update(status=e.status,error_type=type(e).__name__,message=str(e))
                    else:
                        probe.update(status=0,value=reply.value,payload_hex=reply.payload.hex());need(reply.value==1 and not reply.payload,"complete77 success")
                    need(probe["status"]==spec["expected_native_"+label+"_status"],"exact native77 old-domain observation")
                finally:
                    P.guard(deadline);opt._drop_handle(handle)
                P.guard(deadline);need(session.audit(),"public53 after state admission");probe["post_public53"]=True
            opt.close();row["parameter_after"]=snapshot(p);row["gradient_after"]=snapshot(g)
            need(row["parameter_before"]==row["parameter_after"]and row["gradient_before"]==row["gradient_after"],"all parameter/gradient fields unchanged")
            need(p.grad is g and session.audit(),"gradient identity/final53");P.guard(deadline)
        row["native_terminal"]=P.ensure_session_gone(session,starting);row["wire"]=P.audit_trace(trace)
        requests=P.frames((trace/"requests.frames.bin").read_bytes(),b"HTOWNR01");responses=P.frames((trace/"responses.frames.bin").read_bytes(),b"HTOWNS01")
        expected={p["frame"]:p for p in row["probes"]if p["status"]};observed={}
        for index,((q,qw),(r,rw))in enumerate(zip(requests,responses),1):
            if q[:8]==b"HTOPT067":
                need(struct.unpack_from("<3Q",q,8)==(1,len(q),1),"exact67 envelope")
                op=struct.unpack_from("<Q",q,32)[0];need(71<=op<=79 and op!=72,"no numerical Adam step")
            status=struct.unpack_from("<Q",r,24)[0]
            if status:
                need(index in expected,"only expected77 refusals");pr=expected[index];words=struct.unpack_from("<8Q",q,32)
                need(q[:8]==b"HTOPT067"and words[:5]==(77,pr["optimizer_handle"],0,0,pr["mode"]),"exact refusal frame role")
                need(r==struct.pack("<8s3Q",b"HTORSP03",3,0,9),"complete empty status9");observed[index]=status
        need(set(observed)==set(expected),"all expected refusal frames exactly once")
        row["status"]="PASS_DIAGNOSTIC_EXPECTED_OLD_ADMISSION_ONLY"
    except BaseException as e:
        if session is None:row["native_process_started"]=None
        row["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
        if trace.exists():row["preserved_trace_files"]={p.name:pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
        raise
    finally:put(out/("case-%02d.json"%spec["case"]),enc(row))
    return row
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError("original120-second Adam admission cohort")
    signal.signal(signal.SIGALRM,expired);signal.alarm(120);start,cpu=time.monotonic(),time.process_time();deadline=start+120
    report=dict(status="FAIL",schema="heptatorch.adam-rankn.old-admission-observation.v1",cases=[],limits=LIMITS,native_executed=False,numerical_Adam_executed=False,Torch_executed=False,source_VM_executed=False,source_modified=False,frontend_modified=False,aggregate_cgroup_qualification=False,full_Owner_qualification=False,PyTorch_compatibility_qualification=False)
    try:
        P=module(PARENT,"fixed_parent_helpers",PARENT_PIN);original=P.binding(BINDING,BINDING_PIN);proof,ip=P.validate_image_binding(BINDING.read_bytes(),IMAGE);need(ip==IMAGE_PIN,"fixed88f4 image")
        initial=[original,P.binding(PLAN),P.binding(Path(__file__).resolve()),P.binding(PARENT,PARENT_PIN)]
        need(proof["runtime"]["content"]["sha256"]=="88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81","fixed88f4 source")
        for item in proof["checked_inputs"]:initial.append(P.binding(Path(item["path"]),(item["content"]["bytes"],item["content"]["sha256"])))
        plan=json.loads(PLAN.read_bytes());need(plan["limits"]==LIMITS and plan["image"]==list(IMAGE_PIN)and len(plan["cases"])==5,"complete plan")
        need({p.name for p in(CLIENT/"heptatorch").glob("*.py")}==set(plan["client_pins"]),"complete14 client")
        for name,w in plan["client_pins"].items():initial.append(P.binding(CLIENT/"heptatorch"/name,tuple(w)))
        report["whole_inputs_before"]=initial;need(P.children()==[],"isolated worker")
        sys.path.insert(0,str(CLIENT));import heptatorch as h
        for spec in plan["cases"]:
            report["native_executed"]=True;row=observe(P,h,spec,a.output,deadline);report["cases"].append(row)
            print(json.dumps(dict(case=spec["case"],rank=spec["rank"],status=row["status"],frontend=row["frontend"],probes=[dict(mode=x["mode"],status=x["status"])for x in row["probes"]])),flush=True)
        final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"whole inputs and this execution's physical identities unchanged");report["whole_inputs_after"]=final
        report["final_direct_children"]=P.children();need(report["final_direct_children"]==[],"all children gone")
        need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.nice(0)==19,"original resource readback")
        report["observed_original_resource_bounds"]=True;report["frames"]=sum(x["wire"]["frames"]for x in report["cases"])
        report["frontend_rejections"]=sum(not x["frontend"]["accepted"]for x in report["cases"]);report["native77_rejections"]=sum(p["status"]==9 for x in report["cases"]for p in x["probes"])
        need(report["frontend_rejections"]==3 and report["native77_rejections"]==6,"complete old-domain outcome");P.guard(deadline);report["status"]="PASS_COMPLETE_OLD5_DIAGNOSTIC_WITH_REPRODUCED_HIGH_RANK_BLOCKERS"
    except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","frames","frontend_rejections","native77_rejections","CPU_seconds","wall_seconds","failure")}),flush=True)
    return int(report["status"]!="PASS_COMPLETE_OLD5_DIAGNOSTIC_WITH_REPRODUCED_HIGH_RANK_BLOCKERS")
if __name__=="__main__":raise SystemExit(main())
