#!/usr/bin/env python3
"""Compare real native optimizer trajectories with the completed fixed Torch run.

Torch is never imported here. All optimizer arithmetic executes in the HIA
native process; Python only encodes requests and compares observed F32 values.
"""
import argparse,hashlib,importlib.util,json,math,os,signal,struct,traceback
from pathlib import Path
Q=lambda words:struct.pack("<"+"Q"*len(words),*words)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(v,m):
    if not v:raise ValueError(m)
def load_json(p):return json.loads(p.read_bytes())
def val(bits):return struct.unpack("<f",struct.pack("<I",bits))[0]
def main():
    need(__debug__,"assertions enabled")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("binary","source","protocol","reference","reference-source","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--expected-native-sha256",required=True)
    ap.add_argument("--expected-source-sha256",required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    provenance=a.reference/"actual-provenance"
    cases_path=a.reference_source/"cases.json"
    index_path=a.reference_source/"source-index.json"
    reference_path=provenance/"amsgrad-report.json"
    original_path=provenance/"report.json"
    controller_path=a.reference/"report.json"
    client_path=a.protocol.parent.parent/"owned_sessions/client.py"
    input_paths=(Path(__file__).resolve(),a.binary,a.source,a.protocol,client_path,
                 cases_path,index_path,reference_path,original_path,controller_path)
    inputs={str(p.resolve()):pin(p.read_bytes()) for p in input_paths}
    need(inputs[str(a.binary.resolve())]["sha256"]==a.expected_native_sha256
         in ("29fe0981d7fc34033c68c2cc3195e5fa6eb83b512fc56c3030a1f67118889e31","3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944"),"exact dual-built native image")
    need(inputs[str(a.source.resolve())]["sha256"]==a.expected_source_sha256
         =={"29fe0981d7fc34033c68c2cc3195e5fa6eb83b512fc56c3030a1f67118889e31":"2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2","3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944":"c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb"}[a.expected_native_sha256],"exact admitted HIA source")
    need(pin(a.protocol.read_bytes())["sha256"]=="5b99b0e508c2093fe830e509fffbb46b709f65e85b669ab6d79a32d425aa95ac"
         and pin(client_path.read_bytes())["sha256"]=="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b","original complete independent transport")
    fixed=load_json(controller_path);reference=load_json(reference_path)
    original=load_json(original_path);specs=load_json(cases_path)
    index=load_json(index_path)
    need(fixed["status"]=="PASS_FIXED_TORCH_ADAM_LERP_TRACES_AND_FULL_CUSTODY"
         and fixed["entire_before_after_custody_equal"] and fixed["lock_released_before_native_join"]
         and fixed["all_inputs_unchanged"],"complete actual fixed reference first")
    need(reference["status"]=="OBSERVED_FIXED_TORCH_ADAM_LERP_TRACES"
         and reference["cases"]==68 and reference["snapshots"]==408,"complete actual reference matrix")
    need(pin(reference_path.read_bytes())==fixed["actual_amsgrad_report"]
         and pin(original_path.read_bytes())==fixed["actual_eleven_report"]==reference["original_eleven_report"]
         and pin(index_path.read_bytes())==fixed["source_manifest"]==reference["source_manifest"]
         and pin(cases_path.read_bytes())==reference["case_source"],"entire exact reference products")
    need(pin(index_path.read_bytes())["sha256"]=="858b6418c07025c80dc568b5493b878d2e371439aaa16882ba9de7a7f5cc4e2e","preregistered exact matrix and collector")
    for name,want in index["files"].items():
        p=a.reference_source/name;need(pin(p.read_bytes())==want,"complete reference source "+name)
        inputs[str(p.resolve())]=want
    need(original["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and reference["actual_process"]==original["actual_process"]
         and original["actual_process"]["pid"]==fixed["process"]["pid"]
         and fixed["process"]["exit_code"]==0 and fixed["process"]["stdout_EOF"]
         and fixed["process"]["stderr_EOF"] and fixed["process"]["stderr_bytes"]==0,"actual one proven Torch process")
    tolerance=specs["tolerance"]
    need(tolerance=={"absolute":1e-6,"relative":1e-5,"nan_equal":True,"signed_zero_exact":True},"fixed comparison policy")
    module=importlib.util.spec_from_file_location("amsgrad_fixed_wire",a.protocol)
    W=importlib.util.module_from_spec(module);module.loader.exec_module(W)
    report={"schema":"heptatorch.owned-adam-lerp3424.extended-native-comparison.v1","status":"RUNNING",
       "native_executed":False,"Torch_executed_here":False,"full_pytorch_rewrite_complete":False,
       "native":pin(a.binary.read_bytes()),"source":pin(a.source.read_bytes()),
       "fixed_reference":pin(reference_path.read_bytes()),"fixed_controller":pin(controller_path.read_bytes()),
       "comparison_policy":tolerance,"cases":[],"frames":0,"snapshots":0,
       "metadata_fields":["shape","strides","requires_grad","version","storage_offset","storage_bytes"],
       "is_leaf_observed_here":False,"scalar_modes_compared_separately":True}
    def save():
        (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    def tensor(shape,data,requires=0):
        if not isinstance(data,dict):return W.tensor(shape,data,requires)
        raw=struct.pack("<"+"I"*len(data["bits"]),*data["bits"])
        return (1,len(shape),requires,*shape,*([0]*(4-len(shape))),W.Payload(raw,4))
    def snapshot(s,t):
        meta_row,data_row=s.run([(13,t),(10,t)])
        m=W.meta(meta_row);need(data_row["value"]==m["numel"],"complete native logical values")
        need(len(data_row["payload"])==4*m["numel"],"complete F32 bytes")
        bits=list(struct.unpack("<"+"I"*m["numel"],data_row["payload"]))
        return {"shape":m["shape"][:m["rank"]],"strides":m["strides"][:m["rank"]],
             "requires_grad":bool(m["requires_grad"]),"version":m["version"],
             "storage_offset":m["storage_offset"],"storage_bytes":m["storage_bytes"],"bits":bits}
    def fields(s,opt,count):
        return [r["value"] for r in s.run([(77,opt,0,0,i) for i in range(1,count+1)])]
    def compare_tensor(want,got,where,counters,mismatches):
        for name in report["metadata_fields"]:
            counters["metadata"]+=1
            if want[name]!=got[name]:mismatches.append({"where":where+"."+name,"reference":want[name],"native":got[name]})
        need(want["dtype"]=="torch.float32","actual CPU F32 reference")
        if len(want["bits"])!=len(got["bits"]):
            mismatches.append({"where":where+".count","reference":len(want["bits"]),"native":len(got["bits"])})
            return
        for i,(wb,gb) in enumerate(zip(want["bits"],got["bits"],strict=True)):
            counters["values"]+=1;x=val(wb);y=val(gb);reason=None
            if wb==gb:counters["bit_exact"]+=1
            elif math.isnan(x) and math.isnan(y):counters["NaN_equivalent"]+=1
            elif math.isnan(x) or math.isnan(y):reason="NaN category"
            elif math.isinf(x) or math.isinf(y):reason="infinity or infinity sign"
            elif x==0.0 and y==0.0:reason="signed zero"
            else:
                error=abs(y-x);relative=error/abs(x) if x else error
                counters["max_absolute_error"]=max(counters["max_absolute_error"],error)
                counters["max_relative_error"]=max(counters["max_relative_error"],relative)
                if error<=tolerance["absolute"]+tolerance["relative"]*abs(x):counters["finite_within_tolerance"]+=1
                else:reason="finite tolerance"
            if reason:mismatches.append({"where":where+".bits["+str(i)+"]","reason":reason,"reference_bits":wb,"native_bits":gb})
    save()
    native_rows=[]
    for wanted,reference_row in zip(specs["cases"],reference["rows"],strict=True):
        need(wanted==reference_row["spec"] and wanted["name"]==reference_row["name"],"exact complete declared row")
        row={"name":wanted["name"],"scalar_mode":wanted["scalar_mode"],"status":"RUNNING",
             "snapshots":0,"frames":0,"counters":{"metadata":0,"values":0,"bit_exact":0,
             "NaN_equivalent":0,"finite_within_tolerance":0,"max_absolute_error":0.0,"max_relative_error":0.0},
             "mismatches":[]}
        report["cases"].append(row);save();s=None
        try:
            s=W.Session(a.binary,directory=a.output/wanted["name"],address_limit=512<<20)
            report["native_executed"]=True
            p=s.run([tensor(wanted["base_shape"],wanted["initial"],0 if wanted["transpose"] else 1)])[0]["value"]
            if wanted["transpose"]:
                p=s.run([(6,p,0,1)])[0]["value"];s.run([(90,p,1)])
            shape=list(wanted["base_shape"])
            if wanted["transpose"]:shape[0],shape[1]=shape[1],shape[0]
            o=wanted["options"];cfg=[W.bits(x) for x in (o["lr"],*o["betas"],o["eps"],o["weight_decay"])]
            cfg += [int(o["amsgrad"]),int(o["maximize"]),0]
            group=Q([1,0]+[0]*8+[p])
            opt=s.run([(71,1 if wanted["algorithm"]=="Adam" else 2,W.Payload(Q(cfg)),W.Payload(Q([1])+group))])[0]["value"]
            count=4 if o["amsgrad"] else 3;names=("step","exp_avg","exp_avg_sq","max_exp_avg_sq")[:count]
            actual_row={"name":wanted["name"],"spec":wanted,"wire_config_words":cfg,"cycles":[]}
            for cycle,(gradient,expected) in enumerate(zip(wanted["gradients"],reference_row["cycles"],strict=True)):
                mutations=[]
                for change in wanted.get("mutations",[]):
                    if change["before_step"]==cycle:
                        st=fields(s,opt,count);target=st[names.index(change["state"])]
                        need(target!=0,"existing actual state for mutation")
                        s.run([(95,target,change["add_bits"])])
                        mutations.append({"spec":change,"after":snapshot(s,target)})
                s.run([(73,opt,1)])
                if gradient is not None:
                    g=s.run([tensor(shape,gradient)])[0]["value"]
                    need(s.run([(58,p,g,0)])[0]["value"]==0,"native gradient seed")
                s.run([(72,opt)])
                inventory=s.run([(76,opt,0,0)])[0];iv=struct.unpack("<"+"Q"*(len(inventory["payload"])//8),inventory["payload"])
                st=fields(s,opt,count);state={}
                if any(st):
                    need(all(st) and len(set(st+[p]))==count+1,"independent complete actual state objects")
                    need(iv[1]==(30 if count==4 else 14) and len(iv)==(10 if count==4 else 8),"full state inventory")
                    state={name:snapshot(s,t) for name,t in zip(names,st,strict=True)}
                else:need(iv[1]==0 and len(iv)==8,"absent state remains absent")
                actual={"index":cycle,"gradient_is_None":gradient is None,"parameter":snapshot(s,p),"state":state,"mutations":mutations}
                actual_row["cycles"].append(actual)
                need(expected["index"]==cycle and expected["gradient_is_None"]==actual["gradient_is_None"],"same actual cycle")
                where=wanted["name"]+"["+str(cycle)+"]"
                compare_tensor(expected["parameter"],actual["parameter"],where+".parameter",row["counters"],row["mismatches"])
                if set(expected["state"])!=set(state):row["mismatches"].append({"where":where+".state_keys","reference":list(expected["state"]),"native":list(state)})
                for name in set(state)&set(expected["state"]):
                    compare_tensor(expected["state"][name],state[name],where+"."+name,row["counters"],row["mismatches"])
                need(len(expected["mutations"])==len(mutations),"same declared mutations")
                for i,(em,am) in enumerate(zip(expected["mutations"],mutations,strict=True)):
                    need(em["spec"]==am["spec"],"same mutation")
                    compare_tensor(em["after"],am["after"],where+".mutation["+str(i)+"]",row["counters"],row["mismatches"])
                row["snapshots"]+=1
            s.run([(53,)]);s.finish()
            row.update(status="PASS" if not row["mismatches"] else "FAIL_NUMERICAL_OR_METADATA",
                       frames=s.frames,exit_code=s.exit_code,all_responses_before_stdin_EOF=True)
            report["frames"]+=s.frames;report["snapshots"]+=row["snapshots"];native_rows.append(actual_row)
        except BaseException:
            row.update(status="FAIL_EXECUTION",error=traceback.format_exc())
            if s is not None and s.poll() is None:
                os.kill(s.pid,signal.SIGKILL)
                try:s.finish(expected=-signal.SIGKILL)
                except BaseException:row["cleanup_error"]=traceback.format_exc()
        save()
    trace_raw=(json.dumps({"schema":"heptatorch.owned-adam-lerp3424.extended-native-traces.v1","rows":native_rows},sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    (a.output/"native-traces.json").write_bytes(trace_raw)
    report["native_traces"]=pin(trace_raw)
    report["actual_maximum_semantics"]=reference["maximum_semantics"]
    report["input_files"]=inputs
    need(all(pin(Path(p).read_bytes())==want for p,want in inputs.items()),"all full inputs unchanged")
    report["all_inputs_unchanged"]=True
    report["artifact_manifest"]={str(p.relative_to(a.output)):pin(p.read_bytes()) for p in sorted(a.output.rglob("*")) if p.is_file() and p.name!="report.json"}
    report["mismatches"]=sum(len(c["mismatches"]) for c in report["cases"])
    report["cases_passed"]=sum(c["status"]=="PASS" for c in report["cases"])
    report["status"]="PASS_FIXED_TORCH_ADAM_LERP_NATIVE_COMPARISON" if report["cases_passed"]==68 and report["snapshots"]==408 else "FAIL_FIXED_TORCH_ADAM_LERP_NATIVE_COMPARISON"
    save();print(json.dumps({k:report[k] for k in ("status","cases_passed","snapshots","frames","mismatches")}),flush=True)
    return int(report["status"]!="PASS_FIXED_TORCH_ADAM_LERP_NATIVE_COMPARISON")
if __name__=="__main__":raise SystemExit(main())
