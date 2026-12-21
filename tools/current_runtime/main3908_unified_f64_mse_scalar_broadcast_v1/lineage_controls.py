"""Finite CPython NON_NATIVE controls for the exact scalar-broadcast SOURCE layer."""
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
    L.whole(component_raw,L.COMPONENT,"exact scalar component for controls")
    L.whole(candidate_raw,L.CANDIDATE,"exact complete thirteen-body corpus")
    L.whole(parent_source_raw,L.PARENT_CHECKER,"unchanged actual parent SOURCE checker")
    component = L.decode(component_raw)
    details = L.describe_component(component,candidate_raw,builder)
    require(details["complete_functions"] == L.EXPECTED_FUNCTIONS
            and sum(r["exact_edits"] for r in details["complete_functions"]) == 11,
            "actual complete component and all eleven edits")
    for row in details["complete_functions"][:5]:
        require(L.check_replacement_abi(row["name"],row["before_ABI"],row["ABI"]),
                "actual unchanged original ABI " + row["name"])
    first = details["complete_functions"][0]
    name,a,b = first["name"],first["before_ABI"],first["ABI"]
    wrong_result = copy.deepcopy(b); wrong_result["results"] = ["u32"]
    reject("changed result",lambda:L.check_replacement_abi(name,a,wrong_result))
    wrong_effect = copy.deepcopy(b); wrong_effect["effects"].remove("write")
    reject("removed write effect",lambda:L.check_replacement_abi(name,a,wrong_effect))
    wrong_type = copy.deepcopy(b); wrong_type["parameters"][0] = "buf"
    reject("changed mutable formal type",lambda:L.check_replacement_abi(name,a,wrong_type))
    reject("unlisted original ABI",lambda:L.check_replacement_abi("mse_f64_v1_run",a,b))
    for label,change in (
        ("wrong parent source",lambda c:c["parent"]["source_contract"].update(sha256="0"*64)),
        ("wrong floating dtype",lambda c:c["scope"].update(dtype=0)),
        ("inherited native qualification",lambda c:c.update(native_execution=True)),
        ("reordered replacements",lambda c:c["replacements"].reverse()),
        ("unexpected addition",lambda c:c["additions"].append(dict(name="unexpected"))),
        ("unexpected move",lambda c:c["moves"].append(dict(name="mse_f64_v1_run"))),
    ):
        value = copy.deepcopy(component); change(value)
        reject(label,lambda value=value:L.describe_component(value,candidate_raw,builder))
    reject("changed complete corpus",lambda:L.describe_component(component,candidate_raw+b"\n",builder))
    if len(rows) != 17:
        raise ValueError("exact seventeen finite controls")
    return dict(schema="heptatorch.mse4005.scalar-broadcast-lineage-controls.v1",
        status="PASS_FINITE_CPYTHON_NON_NATIVE_CONTROLS",checks=len(rows),
        complete_controls=rows,actual_native=False,actual_Torch=False,
        source_component=L.COMPONENT,parent_checker=L.PARENT_CHECKER)
