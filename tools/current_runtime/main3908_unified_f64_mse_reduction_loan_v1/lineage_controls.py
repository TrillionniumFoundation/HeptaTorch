"""Finite CPython NON_NATIVE controls for the exact single-mutbuf SOURCE layer."""
import copy

def run(L, builder, component_raw, candidate_raw, parent_source_raw):
    rows = []
    def require(value, label):
        if not value:
            raise ValueError(label)
        rows.append(dict(name=label,passed=True,classification="CPYTHON_NON_NATIVE"))
    def reject(label, callback):
        try:
            callback()
        except (ValueError, KeyError, TypeError):
            rows.append(dict(name=label,rejected=True,classification="CPYTHON_NON_NATIVE"))
        else:
            raise ValueError("control accepted: " + label)
    L.whole(component_raw,L.COMPONENT,"exact new component for controls")
    L.whole(candidate_raw,L.CANDIDATE,"exact new two-body corpus for controls")
    L.whole(parent_source_raw,L.PARENT_CHECKER,"unchanged actual parent SOURCE checker")
    component = L.decode(component_raw)
    details = L.describe_component(component,candidate_raw,builder)
    require(details["complete_functions"] == L.EXPECTED_FUNCTIONS
            and sum(r["exact_edits"] for r in details["complete_functions"]) == 22,
            "actual complete component and all22 edits")
    for row in details["complete_functions"]:
        require(L.check_private_abi(row["name"],row["before_ABI"],row["ABI"]),
                "actual complete ABI " + row["name"])
    a,b = details["complete_functions"][0]["before_ABI"],details["complete_functions"][0]["ABI"]
    wrong = copy.deepcopy(b); wrong["parameters"].insert(1,"mutbuf")
    reject("retained duplicated mutable formal",lambda:L.check_private_abi("mse_f64_v1_run",a,wrong))
    wrong_result = copy.deepcopy(b); wrong_result["results"] = ["u32"]
    reject("changed result",lambda:L.check_private_abi("mse_f64_v1_run",a,wrong_result))
    wrong_effect = copy.deepcopy(b); wrong_effect["effects"].remove("write")
    reject("removed write effect",lambda:L.check_private_abi("mse_f64_v1_run",a,wrong_effect))
    wrong_type = copy.deepcopy(b); wrong_type["parameters"][0] = "buf"
    reject("changed mutable formal type",lambda:L.check_private_abi("mse_f64_v1_run",a,wrong_type))
    backward = details["complete_functions"][1]
    wrong_backward = copy.deepcopy(backward["ABI"]); wrong_backward["parameters"].pop()
    reject("changed public backward ABI",lambda:L.check_private_abi(
        "mse_f64_v1_backward",backward["before_ABI"],wrong_backward))
    reject("unlisted private ABI exception",lambda:L.check_private_abi("mse_f64_v1_apply",a,b))
    for label,change in (
        ("wrong parent source",lambda c:c["parent_source_contract"].update(sha256="0"*64)),
        ("more than one caller",lambda c:c.update(all_image_caller_count=2)),
        ("caller buffers not identical",lambda c:c.update(all_image_callers_use_identical_mutable_SSA=False)),
        ("inherited native qualification",lambda c:c["qualification"].update(native_executed=True)),
        ("reordered replacements",lambda c:c["replacements"].reverse()),
        ("unexpected addition",lambda c:c["additions"].append(dict(name="unexpected"))),
        ("unexpected move",lambda c:c["moves"].append(dict(name="mse_f64_v1_run"))),
    ):
        value = copy.deepcopy(component); change(value)
        reject(label,lambda value=value:L.describe_component(value,candidate_raw,builder))
    reject("changed complete corpus",lambda:L.describe_component(component,candidate_raw+b"\n",builder))
    if len(rows) != 17:
        raise ValueError("exact17 finite controls")
    return dict(schema="heptatorch.mse3997.single-mutbuf-lineage-controls.v1",
        status="PASS_FINITE_CPYTHON_NON_NATIVE_CONTROLS",checks=len(rows),
        complete_controls=rows,actual_native=False,actual_Torch=False,
        source_component=L.COMPONENT,parent_checker=L.PARENT_CHECKER)
