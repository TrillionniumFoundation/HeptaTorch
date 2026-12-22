"""Collect the unchanged frozen grad_fn observer against native bytes and exact saved wire."""
import argparse,importlib,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common,transport,observer

def error_row(error):
    return {"type":type(error).__name__,"message":str(error)}

def main():
    common.guard()
    parser=argparse.ArgumentParser()
    parser.add_argument("--profile",type=Path,required=True)
    parser.add_argument("--profile-sha256",required=True)
    parser.add_argument("--mode",choices=("native","replay"),required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--replay",type=Path)
    a=parser.parse_args()
    raw,pr=common.read(a.profile)
    common.need(common.sha(raw)==a.profile_sha256,"complete profile identity")
    profile=json.loads(raw);watch={pr["path"]:pr}
    common.need(profile["schema"]=="heptatorch.gradfn.native-observation.r40.v1","independent native observation schema")
    for pin in list(profile["source"].values())+list(profile["products"].values()):
        _,row=common.read(pin["path"],pin);watch[row["path"]]=row
    fixture=profile["fixture"]
    cases,contract,fw=common.fixture(fixture["root"],fixture["index"]["sha256"])
    watch.update(fw)
    common.need(len(cases)==profile["cases"] and contract["cases"]==profile["cases"],"complete frozen population")
    common.need(profile["groups"]==contract["groups"],"complete dtype groups")
    for name in ("observer.py","common.py"):
        original=fw[str(Path(fixture["root"])/"source"/name)]
        copied=profile["source"][name]
        common.need((original["bytes"],original["sha256"])==(copied["bytes"],copied["sha256"]),"observer and contracts unchanged")
    bindings=Path(profile["bindings"])
    common.need(len(profile["modules"])==13,"all thirteen explicit modules")
    for name,pin in profile["modules"].items():
        common.need(Path(name).name==name and name.endswith(".py"),"direct module filename")
        _,row=common.read(bindings/name,pin);watch[row["path"]]=row
    a.output.mkdir(parents=True,exist_ok=False)
    common.put(a.output/"inputs-before.json",common.js(watch))
    sys.path.insert(0,str(bindings.parent));api=importlib.import_module("heptatorch")
    common.need(Path(api.__file__).resolve()==bindings/"__init__.py","actual pinned frontend")
    if a.mode=="replay":
        common.need(a.replay is not None,"original native capture")
        transport.make_replay(api,a.replay)
    common.need("torch" not in sys.modules,"no reference backend loaded")
    class TrackingSession(api.TensorSession):
        def __init__(self,*args,**kwargs):
            self.observed_tensors={}
            super().__init__(*args,**kwargs)
        def _wrap(self,row,*,rankn=False):
            tensor=super()._wrap(row,rankn=rankn)
            handle=tensor._handle
            if handle not in self.observed_tensors:
                self.observed_tensors[handle]=("tensor-"+str(len(self.observed_tensors)+1),tensor)
            else:
                common.need(self.observed_tensors[handle][1] is tensor,"one wrapper per live handle")
            return tensor
    image=profile["products"]["image"];rows=[];metrics=[];lifetime=True
    with (a.output/"case-results.jsonl").open("xb") as stream:
        for case in cases:
            trace=a.output/"traces"/case["id"]
            with TrackingSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace) as session:
                semantic=observer.observe(api,session,case)
                checks=[];cleanup=[]
                try:
                    audit=session.audit()
                    checks.append({"stage":"before_cleanup","audit":audit})
                    lifetime=lifetime and audit is True
                except Exception as error:
                    checks.append({"stage":"before_cleanup","error":error_row(error)})
                    lifetime=False
                tracked=list(session.observed_tensors.items())
                for handle,(label,tensor) in reversed(tracked):
                    try:
                        tensor.release()
                        cleanup.append({"tensor":label,"status":"RELEASED"})
                    except Exception as error:
                        cleanup.append({"tensor":label,"status":"RAISED","error":error_row(error)})
                        lifetime=False
                try:
                    audit=session.audit()
                    checks.append({"stage":"after_cleanup","audit":audit})
                    lifetime=lifetime and audit is True
                except Exception as error:
                    checks.append({"stage":"after_cleanup","error":error_row(error)})
                    lifetime=False
                for handle,(label,tensor) in tracked:
                    try:
                        session.native.command(96,handle,0)
                        checks.append({"stage":"released_handle","tensor":label,"status":"UNEXPECTED_SUCCESS"})
                        lifetime=False
                    except api.NativeError as error:
                        checks.append({"stage":"released_handle","tensor":label,"status":"REJECTED","native_status":error.status})
                        lifetime=lifetime and error.status==1
                    except Exception as error:
                        checks.append({"stage":"released_handle","tensor":label,"status":"RAISED","error":error_row(error)})
                        lifetime=False
                row={"case_id":case["id"],"semantic":semantic,"cleanup":cleanup,"native_checks":checks}
            stream.write(common.line(row));stream.flush();rows.append(row)
            source_trace=trace if a.mode=="native" else a.replay/"traces"/case["id"]
            metrics.append({"case_id":case["id"],**transport.protocol(source_trace)})
        os.fsync(stream.fileno())
    for name,module in list(sys.modules.items()):
        if name=="heptatorch" or name.startswith("heptatorch."):
            path=getattr(module,"__file__",None)
            if path is not None:
                actual=Path(path).resolve()
                common.need(actual.parent==bindings and actual.name in profile["modules"],"only declared frontend modules")
    common.need("torch" not in sys.modules,"native observations computed without Torch")
    common.put(a.output/"inputs-after.json",common.js(common.unchanged(watch)))
    common.put(a.output/"transport-census.json",common.js(metrics))
    same=None
    if a.mode=="replay":
        same=(a.output/"case-results.jsonl").read_bytes()==(a.replay/"case-results.jsonl").read_bytes()
        common.need(same,"complete observations and lifetime checks equal original saved wire")
    report={"schema":"heptatorch.gradfn.native-observation-result.r40.v1",
        "status":"COMPLETE_NATIVE_OBSERVATION" if a.mode=="native" else "PASS_COMPLETE_SAVED_WIRE_REPLAY",
        "mode":a.mode,"cases":len(rows),"groups":profile["groups"],
        "captured":sum(r["semantic"]["status"]=="CAPTURED" for r in rows),
        "setup_or_observer_raised":sum(r["semantic"]["status"]!="CAPTURED" for r in rows),
        "sessions":len(metrics),"frames":sum(m["frames"] for m in metrics),
        "commands":sum(m["commands"] for m in metrics),
        "lifetime_pass":lifetime,"saved_wire_complete_bytes_equal":same,
        "all_native_processes_exit_zero_dual_eof":True,
        "all_inputs_bytes_and_nine_fields_unchanged":True,
        "case_results":common.read(a.output/"case-results.jsonl")[1],
        "Torch_executed":False,"native_processes_executed":len(rows) if a.mode=="native" else 0,
        "frozen_observer_modified":False,"expected_values_or_node_names_computed":False,
        "observer_events_normalized":False,"missing_fields_substituted":False,
        "production_oracle_qualified":False,"full_pytorch_rewrite_complete":False}
    common.put(a.output/"report.json",common.js(report))
    print(json.dumps({k:report[k] for k in ("status","cases","captured","setup_or_observer_raised","frames","commands","lifetime_pass")}),flush=True)
if __name__=="__main__":main()
