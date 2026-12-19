"""Exact original16 source preservation inside the existing3884 application profile."""
import json
def admit(here,G,c,inputs,check,extension):
    check(extension["schema"]=="heptatorch.step3884.original-adam16.complete-source-extension.v1"
          and extension["source"]==G.SOURCE,"complete fixed original16 source extension")
    def apply(text,edits):
        for row in edits:
            check(text.count(row["before"])==row["occurrences"],"whole original16 forward source context")
            text=text.replace(row["before"],row["after"])
        return text
    def invert(text,edits):
        for row in reversed(edits):
            check(text.count(row["after"])==row["occurrences"],"whole original16 reverse source context")
            text=text.replace(row["after"],row["before"])
        return text
    original=G.decode(extension["complete_original_contract"])
    profile_raw=inputs.read(here/"original16/contract.json",c["local_inputs"]["original16/contract.json"])
    profile=G.decode(profile_raw)
    check(profile["schema"]=="heptatorch.main3884-original-adam16.complete-application-contract.v1"
          and profile["namespace"]==c["original_adam16_replay"]["namespace"]
          and profile["source"]==G.SOURCE and profile["native_namespace"]==c["native_producer"]["namespace"]
          and profile["native_contract"]==c["native_producer"]["contract"]
          and profile["Owner_source"]==c["Owner_source"]
          and profile["execution_enabled"] is True,"same current3884 source/native/Owner binding for original16")
    for name,row in extension["complete_original_file_bindings"].items():
        check(row["identity"]==original["files"][name],"original complete file identity "+name)
    for row in extension["derived_original16_sources"]:
        current=inputs.read(here/row["name"]).decode("utf-8","strict")
        check(current==row["complete_after"] and apply(row["complete_before"],row["edits"])==current
              and invert(current,row["edits"])==row["complete_before"],
              "whole original16 source forward and inverse "+row["name"])
        check(G.identity(row["complete_before"].encode())==row["before_identity"]
              and G.identity(current.encode())==row["after_identity"],"complete original16 source identity "+row["name"])
    changed={row["name"].split("/",1)[1] for row in extension["derived_original16_sources"]}
    for name,pin in profile["files"].items():
        raw=inputs.read(here/"original16"/name,pin)
        if name not in changed:
            check(G.identity(raw)==original["files"][name],"entire unchanged original16 input "+name)
    plan_raw=inputs.read(here/"original16/cases.json",original["fixed_case_source"])
    plan=G.decode(plan_raw)
    check(profile["fixed_case_source"]==original["fixed_case_source"]
          and profile["fixed_reference"]==original["fixed_reference"]
          and profile["reference_observed_files"]==original["reference_observed_files"]
          and profile["original_reference_files"]==original["original_reference_files"]
          and profile["staged_source_map"]==original["staged_source_map"],
          "complete original16 cases/reference/source staging retained")
    check(plan["expected_case_count"]==len(plan["cases"])==16
          and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3104
          and all(p["dtype"]==0 for case in plan["cases"] for p in case["parameters"]),
          "all original16 F32-parameter cases retained independently of the32 F64-parameter cases")
    check(plan["comparison"]==profile["comparison"]==c["comparison"]
          and tuple(plan["public_tensor_fields"])==tuple(c["public_fields"])
          and set(plan["original_tensor_fields"])==set(c["archived_reference_fields"]),
          "original12 fields/archived14 fields/finite-word tolerances and exact signed zero")
    original_native=next(row for row in extension["derived_original16_sources"] if row["name"]=="original16/native.py")
    def observe(text):
        start=text.index("def observe(");end=text.index("\ndef main(",start)
        check(text.count("def observe(")==1,"one complete original16 native observation function")
        return text[start:end]
    check(observe(original_native["complete_before"])==observe(original_native["complete_after"]),
          "entire original16 native observe and original lazy-step dtype assertion unchanged")
    for name in ("compare.py","public_wire.py","run_native.py","cases.json","basis-resource.py","basis-supervisor.py"):
        check(G.identity(inputs.read(here/"original16"/name))==original["files"][name],
              "entire original comparison/reader/wire/resource implementation "+name)
    for key in ("comparison","planned_per_image","planned_images","planned_native_case_processes",
                "planned_actual_reference_processes","original_resource_limits",
                "original_observer_outer_timeout_seconds","original_public_command_timeout_seconds",
                "original_public_EOF_timeout_seconds","current_controller_outer_phase_timeout_seconds"):
        check(profile[key]==original[key],"all original16 gates retained "+key)
    check(profile["actual_runtime_image"] is None and profile["historical_reference_only"] is True
          and profile["actual_Torch_reexecuted"] is False and profile["original_private_environment_reopened"] is False,
          "original historical reference facts not transferred to a new process or image")
    for name,pin in c["local_inputs"].items():
        if name.startswith("original16/"):
            raw=inputs.read(G.relative(here,name),pin)
            if name.endswith(".py"):compile(raw,str(here/name),"exec",dont_inherit=True,optimize=0)
    check(c["combined_expected_populations"]==dict(
        per_image=dict(cases=48,cycles=384,snapshots=9440,fields=113280,frames=37984),
        both_images=dict(cases=96,cycles=768,snapshots=18880,fields=226560,frames=75968),
        independent_native_case_processes=96,runtime_compiler_linker_children=128,separate_fresh_linker_children=8),
        "complete original32 plus original16 population per current image")
    return dict(status="PASS_ORIGINAL_ADAM16_SOURCE_ONLY",cases_preserved=True,original_comparator_preserved=True,
                contract=G.identity(profile_raw),historical_reference=profile["fixed_reference"],
                native_executed=False,Torch_executed=False,application_qualified=False)
