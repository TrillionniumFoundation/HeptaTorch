#!/usr/bin/env python3
"""Observe all frozen desktop tanh168 rows on one exact HIA image, without Torch."""
import hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
W=Path("/workspace/scratch/26f138161a0c/heptatorch-native-mixed3130-r121-v1")
BUILD=Path("/tmp/heptatorch-native-r4-tanh3136-r122-v2/paired/native-first")
REFERENCE=Path("/workspace/scratch/26f138161a0c/r122-tanh-target-profile/actual-normalized-reference.json")
CASES=Path("/workspace/scratch/26f138161a0c/r122-tanh-target-profile/repository/tests/f64_tanh_target_profile_r122_v1/cases.json")
OUT=Path("/tmp/heptatorch-native-r4-tanh3136-r122-v2/actual168-v2")
SOURCE=dict(bytes=10376416,sha256="3ede7d440a999e55b11259d5955ee026a811bdec5e84c1201bb5d13099cb50f6")
NATIVE_SHA="2f74f825dbd8620064fd966806b571197bd94786fbb71f4a870ce59d22002274"
REFERENCE_PIN=dict(bytes=279795,sha256="f7294a382abb6409e6009a9c5777be849316affea360a61176c486f9c2cb543a")
def need(v,m):
    if not v: raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):
    with path.open("x") as stream:json.dump(value,stream,indent=2,sort_keys=True);stream.write("\n")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated native-only full population")
    reference_raw=REFERENCE.read_bytes();cases_raw=CASES.read_bytes();source=(BUILD/"runtime.hepta").read_bytes();binary=(BUILD/"heptatorch").read_bytes();build_raw=(BUILD/"build.json").read_bytes()
    need(pin(reference_raw)==REFERENCE_PIN and pin(source)==SOURCE and pin(binary)["sha256"]==NATIVE_SHA,"whole exact reference and resulting HIA image")
    build=json.loads(build_raw);need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==SOURCE["sha256"] and build["native_sha256"]==NATIVE_SHA and build["functions"]==3136,"actual exact image build record")
    reference=json.loads(reference_raw);cases=json.loads(cases_raw)["cases"]
    need(reference["status"]=="PASS" and reference["cases"]==len(cases)==len(reference["rows"])==168 and reference["case_source"]==pin(cases_raw),"entire fixed168 source and all original reference rows")
    need(len(reference["provenance"]["checks"])==11 and all(reference["provenance"]["checks"].values()),"all eleven original fixed reference predicates")
    core=load(W/"observer/core.py","tanh168_frozen_physical_recorder");modules=core.modules(W/"project")
    OUT.mkdir(parents=True,exist_ok=False);cas=modules["cas"].Writer(OUT/"owner-cas")
    inputs=[REFERENCE,CASES,BUILD/"runtime.hepta",BUILD/"heptatorch",BUILD/"build.json",Path(__file__),*sorted((W/"observer").glob("*.py")),*modules["common"].source_paths()]
    capture=modules["common"].capture(inputs,OUT/"captured-inputs");dump(OUT/"input-capture.json",capture)
    results=[]
    def observed(state,token):
        memory=modules["observer"].Memory(state["bytes"]);value=memory.tensor(token)
        return dict(dtype="torch.float64" if value["dtype"]==4 else value["dtype"],is_leaf=True,
            logical_words=[value["logical_hex"][i:i+16] for i in range(0,len(value["logical_hex"]),16)],
            numel=value["numel"],offset=value["offset"],requires_grad=value["requires_grad"],
            shape=value["shape"],storage_hex=value["physical_hex"],strides=value["strides"],version=value["version"]),value
    for index,(case,reference_row) in enumerate(zip(cases,reference["rows"],strict=True)):
        need(case==reference_row["spec"] and reference_row["status"]=="OBSERVED_ACTUAL_FIXED_TORCH_TANH_LAYOUT","exact ordered original case and reference")
        directory=OUT/("case-%03d"%index);directory.mkdir();session=modules["wire"].Session(BUILD/"heptatorch",directory=directory/"transport")
        recorder=core.Recorder(modules,session,cas);result=dict(index=index,id=case["id"],status="FAIL",differences=[],error=None,logical_values_match=False);input_token=output_token=None
        def compare(label,actual,wanted):
            for key in sorted(set(actual)|set(wanted)):
                if actual.get(key)!=wanted.get(key):result["differences"].append(dict(stage=label,field=key,actual=actual.get(key),expected=wanted.get(key)))
        try:
            wanted=reference_row["input"]
            command=modules["basis"].create(modules["wire"],4,wanted["shape"],wanted["strides"],wanted["offset"],bytes.fromhex(wanted["storage_hex"]))
            record,state=recorder.required("literal-frozen-input",command);input_token=recorder.add(record["value"])
            actual,input_identity=observed(state,input_token);compare("input",actual,wanted);result["input"]=actual
            command=(170,1,15,input_token,0,0,0,0) if len(wanted["shape"])>4 else (3,15,input_token,0,0,0,0,0)
            record,state=recorder.required("actual-public-tanh",command);output_token=recorder.add(record["value"])
            actual,output_identity=observed(state,output_token);result["output"]=actual;compare("output",actual,reference_row["output"])
            result["logical_values_match"]=actual["logical_words"]==reference_row["output"]["logical_words"]
            again,after_identity=observed(state,input_token);compare("input-after",again,wanted)
            need(input_identity==after_identity,"all decoded source ownership and physical input bytes unchanged")
            need(input_identity["storage"]!=output_identity["storage"] and input_identity["version_handle"]!=output_identity["version_handle"],"independent output Storage and Version")
        except BaseException:result["error"]=traceback.format_exc()
        finally:
            for token in list(reversed(recorder.held)):
                try:
                    if len(wanted["shape"])>4:
                        record,state=recorder.required("release-held-rankn",(147,1,5,token,0,0,0,0));need(record["value"]==1,"rankN public release succeeds");recorder.held.remove(token)
                    else:recorder.release("release-held",token)
                except BaseException:result.setdefault("cleanup_errors",[]).append(traceback.format_exc())
            try:
                record,state=recorder.required("complete-owner-audit",(53,));need(record["value"]==1,"whole original Owner audit")
                memory=modules["observer"].Memory(state["bytes"]);memory.population([],[])
                result["all_resource_rows_and_descriptor_pages_reclaimed"]=True
            except BaseException:result["final_owner_error"]=traceback.format_exc()
            try:session.finish();result["whole_transport_finish"]=True
            except BaseException:result["finish_error"]=traceback.format_exc()
            result.update(actual_native_pid=session.pid,native_exit_code=session.exit_code,frames=recorder.frames,complete_owner_observations=recorder.events,physical_gaps=recorder.gaps)
        if not result["differences"] and not result["error"] and not recorder.gaps and not any(result.get(k) for k in ("cleanup_errors","final_owner_error","finish_error")) and session.exit_code==0:result["status"]="PASS"
        dump(directory/"result.json",result);results.append(result)
        print(json.dumps({k:result[k] for k in ("index","id","status","logical_values_match","error")}),flush=True)
    modules["common"].recheck(capture,OUT/"captured-inputs")
    need(REFERENCE.read_bytes()==reference_raw and CASES.read_bytes()==cases_raw and (BUILD/"runtime.hepta").read_bytes()==source and (BUILD/"heptatorch").read_bytes()==binary,"all original fixed cases, reference and exact runtime unchanged")
    failed=[r["id"] for r in results if r["status"]!="PASS"]
    report=dict(schema="heptatorch.actual-hia3136.fixed-desktop168.complete-values-and-layout.v2",status="FAIL" if failed else "PASS",cases=168,passed=168-len(failed),failed=failed,logical_value_cases_passed=sum(r["logical_values_match"] for r in results),source=SOURCE,native=pin(binary),build=pin(build_raw),fixed_reference=REFERENCE_PIN,case_source=pin(cases_raw),frames=sum(len(r["frames"]) for r in results),complete_owner_observations=sum(len(r["complete_owner_observations"]) for r in results),CAS=cas.report(),actual_native_executed=True,Torch_executed=False,MKL_full_domain_equivalence_claimed=False,full_rewrite_complete=False,rows=results)
    dump(OUT/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k!="rows"}),flush=True);return int(bool(failed))
if __name__=="__main__":raise SystemExit(main())
