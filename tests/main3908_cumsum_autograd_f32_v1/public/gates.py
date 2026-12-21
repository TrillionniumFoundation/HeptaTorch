"""Complete same-job prerequisites, including original224 and the real dtype installation."""
from pathlib import Path
import common as C

CHILD_ENVIRONMENT={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}

def invocation(env,records,*,supervisor=False):
    raw=env["inputs"].bind(Path(records)/"invocation.json");v=C.decode(raw)
    C.need(v["schema"]=="heptatorch.cumsum-ad-f32.public-invocation.v1"
           and v["source"]==C.SOURCE and v["contract"]==env["contract"]
           and v["child_environment"]==CHILD_ENVIRONMENT
           and v["paths"]["repository"]==str(env["producer"])
           and v["paths"]["output"]==str(records),"exact current job and all invocation paths")
    C.need(type(v["context"]) is dict and
           (env["G"].context()==v["context"] if supervisor else env["G"].context()=={}),
           "actual supervisor context is explicit; original clean children inherit no GitHub environment")
    C.need(set(v["paths"])=={"repository","build","base","upstream","installation",
           "reference_preparation","forward224_records","output"},"complete fixed invocation fields")
    for name,path in v["paths"].items():
        p=Path(path);C.need(p.is_absolute() and p.resolve(strict=True)==p,"all canonical real prerequisite paths")
    return v,C.identity(raw)

def source(env,records,invocation_pin,context):
    raw=env["inputs"].bind(Path(records)/"source/report.json");r=C.decode(raw)
    C.need(r["schema"]=="heptatorch.cumsum-ad-f32.public-source-check.v1"
           and r["status"]=="PASS_COMPLETE_CUMSUM_AD_PUBLIC_SOURCE_AND_NON_NATIVE_INTERFACES"
           and r["source"]==C.SOURCE and r["contract"]==env["contract"]
           and r["context"]==context and r["invocation"]==invocation_pin
           and r["native_executed"] is False and r["Torch_executed"] is False
           and r["processes_started"]==0 and r["FFI_calls"]==0
           and r["network_connections"]==0 and r["forbidden_attempts"]==[],
           "actual same-job isolated source process, never inherited SOURCE qualification")
    C.need(r["compiled"]==env["config"]["python_compile_population"]
           and r["local_sources"]==env["config"]["local_inputs"]
           and r["original_sources"]==env["config"]["original_inputs"]
           and r["candidate_package"]==env["config"]["installed_candidate_files"],
           "every exact new and original source in the fresh checker population")
    C.need(r["controls"] and all(x["accepted"] is True for x in r["controls"]),
           "all declared positive and rejection SOURCE interfaces")
    C.need([x["name"] for x in r["controls"]]==env["config"]["source_control_names"],
           "complete fixed controls, with no missing or additional acceptance")
    C.recorded_inputs(env,r["complete_inputs"])
    return r,C.identity(raw)

def forward224(env,records,bound):
    records=Path(records);final_raw=env["inputs"].bind(records/"report.json");f=C.decode(final_raw)
    C.need(f["schema"]=="heptatorch.main3908.public-cumsum224.current64-final.v1"
           and f["status"]=="PASS_COMPLETE_CUMSUM224_CURRENT64_AND_FRESH_REFERENCE"
           and f["numerical_qualified"] is True and f["historical_numeric_qualification_inherited"] is False
           and f["historical_reference_result_reused"] is False and f["historical_population_identity_recreated"] is False
           and f["cases_per_image"]==f["cumsum_calls_per_image"]==224
           and f["axis_errors_per_image"]==12 and f["input_elements_per_image"]==2364,
           "entire original224 freshly required on the two candidate images")
    raw=env["inputs"].bind(records/"complete-readback/report.json",f["complete_readback"]);r=C.decode(raw)
    C.need(r["schema"]=="heptatorch.main3908.public-cumsum224.complete-current64-readback.v1"
           and r["status"]=="PASS_COMPLETE_CUMSUM224_CURRENT64_READBACK" and r["source"]==C.SOURCE
           and r["cases_both_images"]==r["cumsum_calls_both_images"]==448
           and r["axis_errors_both_images"]==24 and r["forbidden_attempts"]==[]
           and C.canonical(r["complete_current_image_admission"])==C.canonical(bound)
           and r["all_complete_inputs_unchanged"] is True
           and r["original_engine_wire_observer_unchanged"] is True,
           "full old engine/readback retains all words, Owner, EOF and failures on the same image")
    C.recorded_inputs(env,r["complete_inputs"])
    attempt=C.decode(env["inputs"].bind(records/"attempt.json",f["original_attempt"]))
    C.need(attempt["status"]=="OBSERVED_COMPLETE_CUMSUM224_ON_BOTH_CURRENT64_IMAGES"
           and attempt["failures"]==[],"complete original224 attempt")
    C.recorded_inputs(env,attempt["complete_inputs"])
    return dict(final=C.identity(final_raw),pure_readback=C.identity(raw),
                complete_original_final=f,complete_original_pure_readback=r,
                historical_tracked_status7_is_not_current_AD_qualification=True)

def identities(prerequisites):
    """Reference complete immutable reports instead of copying large admission objects."""
    return dict(source_report=prerequisites["source_report"],
        complete_build=C.identity(C.canonical(prerequisites["complete_build"]).encode()),
        installation=prerequisites["installation"],
        original224_final=prerequisites["complete_original224"]["final"],
        original224_pure_readback=prerequisites["complete_original224"]["pure_readback"])

def prerequisites(env,records):
    v,vid=invocation(env,records);p=v["paths"]
    source_result,source_id=source(env,records,vid,v["context"])
    bound=C.binding(env,Path(p["build"]),Path(p["base"]),Path(p["upstream"]),v["context"])
    installed,iid=C.installation(env,Path(p["installation"]))
    C.need(C.canonical(installed["complete_candidate_build_admission"])==C.canonical(bound)
           and installed["build_context"]==v["context"],"same full installed candidate build")
    old=forward224(env,Path(p["forward224_records"]),bound)
    return v,vid,dict(source_report=source_id,complete_source=source_result,
        complete_build=bound,installation=iid,complete_installation=installed,complete_original224=old)
