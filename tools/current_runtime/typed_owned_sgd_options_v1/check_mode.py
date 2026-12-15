#!/usr/bin/env python3
"""Check the explicit options profile without changing captured2299 registration."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD_CHECK_PATH="tools/protocol_extensions_v1/check_modes.py"
OLD_CHECK_SHA="f1366362734b7a4c220748e92277a82060dfeab3989daf5ff0cf306c3e187d9e"
OLD_REGISTRY_PATH="tools/protocol_extensions_v1/request-modes.json"
OLD_REGISTRY_SHA="7c7871f079f2495d7ddaccb9607fae4187f91ef188827f63c4447b6951ed6dae"
CHANGED={"tosgd_word_valid","tosgd_config","tosgd_occurrence","tosgd_try_occurrence",
         "tosgd_try_catch_group","tosgd_try_payload"}
INHERITED={"tosgd_command","tosgd_state_inventory","tosgd_publish",
           "tosgd_try_command","tosgd_try_emit_response"}
HELPERS={"tosgd_options_"+name for name in (
    "dampening_alpha","alpha64_valid","alpha_cast","alpha_error","finish_optional",
    "update","multiply","add_buffer","add_out","momentum_update","nesterov_gradient","occurrence")}

def identity(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(ok,message):
    if not ok:raise ValueError(message)

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--profile",type=Path,default=HERE/"request-mode-profile.json")
    p.add_argument("--runtime",type=Path);p.add_argument("--require",action="store_true")
    p.add_argument("--output",type=Path);a=p.parse_args()
    checker=(a.root/OLD_CHECK_PATH).read_bytes()
    need(hashlib.sha256(checker).hexdigest()==OLD_CHECK_SHA,"frozen captured2299 checker")
    old_registry=(a.root/OLD_REGISTRY_PATH).read_bytes()
    need(hashlib.sha256(old_registry).hexdigest()==OLD_REGISTRY_SHA,"frozen captured2299 registration")
    spec=importlib.util.spec_from_file_location("options_frozen_mode_parser",a.root/OLD_CHECK_PATH)
    base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
    profile_raw=a.profile.read_bytes();profile=json.loads(profile_raw)
    need(profile["schema"]=="heptatorch.request-mode-profile.v1","profile schema")
    need(profile["profile"]=="typed-owned-options2317-v1","explicit implementation profile")
    need(profile["scope"]==[{"opcode":72,"optimizer_kind":3,"mode":1}],"same partial mode allocation")
    need(profile["new_opcode_allocations"]==[] and profile["new_mode_allocations"]==[],"no new allocation")
    need(profile["extends"]=={"path":OLD_REGISTRY_PATH,"sha256":OLD_REGISTRY_SHA},"frozen registration ancestry")
    need(profile["internal_occurrence_stride"]==8 and profile["external_error_codes"]==[1,2,3,4],
         "disjoint internal and unchanged external encoding")
    inputs={OLD_CHECK_PATH:identity(checker),OLD_REGISTRY_PATH:identity(old_registry)}
    bodies={}
    for item in profile["functions"]:
        raw=(a.root/item["path"]).read_bytes();inputs[item["path"]]=identity(raw)
        table=base.functions(raw)
        name=item["function"];need(name not in bodies,"unique registered function")
        need(name in table and identity(table[name])==item["body"],"whole registered function "+name)
        bodies[name]=table[name]
    need(set(bodies)==CHANGED|INHERITED|HELPERS and len(bodies)==23,"complete options profile census")
    need(set(profile["files"])=={"protocol","client","old_client","composer","numeric_emitter","transport_emitter"},
         "complete protocol, decoder and producer file census")
    for label,item in profile["files"].items():
        raw=(a.root/item["path"]).read_bytes();inputs[item["path"]]=identity(raw)
        need(identity(raw)==item["body"],"complete registered file "+label)
    protocol=json.loads((a.root/profile["files"]["protocol"]["path"]).read_bytes())
    need((protocol["opcode"],protocol["optimizer_kind"],protocol["request_mode"],
          protocol["version"],protocol["payload_words"])==(72,3,1,1,8),"exact version-one wire contract")
    need(set(protocol["optimizer_exception"]["error_codes"])=={"1","2","3","4"},"exact four exception codes")
    need(protocol["native_internal_encoding"]["occurrence_stride"]==8,"contract location stride")
    choices=base.selector(bodies["tosgd_command"])
    need(len(choices)==1 and choices[0][0]=={(0,72),(16,1)},"unchanged joint request selector")
    base.response_opcode(bodies["tosgd_try_emit_response"])
    for name,alias in (("tosgd_occurrence","tosgd_options_previous_occurrence"),
                       ("tosgd_try_occurrence","tosgd_options_previous_try_occurrence")):
        need(('"function":"'+alias+'"').encode() in bodies[name],"complete old numeric delegation")
        need(b'"function":"tosgd_options_occurrence"' in bodies[name],"new numeric helper dispatch")
    aliases=profile["complete_parent_aliases"]
    need({row["original"] for row in aliases}==CHANGED and len(aliases)==6,"six complete retained originals")
    for row in aliases:
        need(row["alias"]=="tosgd_options_previous_"+row["original"].removeprefix("tosgd_"),
             "unambiguous parent alias name")
    need(not a.require or a.runtime is not None,"--require needs --runtime")
    report=dict(schema="heptatorch.request-mode-profile.check.v1",status="PASS_OPTIONS_MODE_PROFILE_SOURCE",
        profile=identity(profile_raw),scope=profile["scope"],inputs=inputs,
        frozen_captured2299_registry_unchanged=True,unlisted_modes_audited=False,
        global_router_reachability_qualified=False,native_executed=False,
        actual_torch_executed=False,runtime_qualified=False)
    if a.runtime:
        raw=a.runtime.read_bytes();runtime=base.functions(raw,True)
        markers=HELPERS|{row["alias"] for row in aliases}
        present=bool(markers&set(runtime))
        if present:
            for name,body in bodies.items():
                need(runtime.get(name)==body,"whole current options mode function "+name)
            for row in aliases:
                body=runtime.get(row["alias"])
                need(body is not None and identity(body)==row["retained"],"complete parent alias "+row["alias"])
                inverse=body.replace(("fn "+row["alias"]+"(").encode(),
                                     ("fn "+row["original"]+"(").encode(),1)
                need(identity(inverse)==row["parent"],"complete parent alias inverse "+row["original"])
            for name,pin in profile["protected_runtime_functions"].items():
                need(name in runtime and identity(runtime[name])==pin,"complete inherited route/state function "+name)
        need(not a.require or present,"required options profile is present")
        report["runtime"]={"source":identity(raw),"functions":len(runtime),"present":present}
        report["status"]="PASS_OPTIONS_MODE_PROFILE_RUNTIME_SOURCE"
    for path,pin in inputs.items():
        need(identity((a.root/path).read_bytes())==pin,"complete input unchanged "+path)
    need(a.profile.read_bytes()==profile_raw,"profile unchanged")
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(report,sort_keys=True))

if __name__=="__main__":main()
