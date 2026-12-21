"""Finite CPython SOURCE controls for the new exact3991 inverse; never native."""
import copy

def run(L, builder, component_raw, candidate_raw, original_checker_raw):
    L.whole(component_raw,L.COMPONENT,"complete actual component for controls")
    L.whole(original_checker_raw,L.PARENT_CHECKER,"complete actually invoked parent checker")
    component = L.decode(component_raw)
    details = L.describe_component(component,candidate_raw,builder)
    L.need(details["complete_functions"] == L.EXPECTED_FUNCTIONS,"complete positive component")
    rows = []
    def reject(name, call):
        try:
            call()
        except ValueError:
            rows.append(dict(name=name,rejected=True,classification="NON_NATIVE_SOURCE_CONTROL"))
        else:
            raise ValueError("accepted source control: "+name)
    for name,mutate in (
        ("parent-checker",lambda b:b["parent_checker"].update(sha256="0"*64)),
        ("current-source",lambda b:b["current_source"].update(bytes=b["current_source"]["bytes"]+1)),
        ("missing-current-unit",lambda b:b["current_units"].pop()),
        ("changed-parent-unit",lambda b:b["parent_units"][0].update(sha256="0"*64)),
    ):
        changed = copy.deepcopy(L.BINDING); mutate(changed)
        reject(name,lambda changed=changed:L.validate_binding(changed))
    changed = copy.deepcopy(component)
    changed["wire"]["reduction"]["none"] = 2
    reject("wire-mode",lambda:L.describe_component(changed,candidate_raw,builder))
    changed_abi = copy.deepcopy(component)
    changed_abi["additions"][0]["ABI"]["results"] = ["bool"]
    reject("new-result-ABI",lambda:L.describe_component(changed_abi,candidate_raw,builder))
    reject("complete-corpus-trailing-byte",
           lambda:L.describe_component(component,candidate_raw+b"\n",builder))
    row = component["replacements"][0]
    changed_edit = copy.deepcopy(row["edits"]); changed_edit[0]["offset"] += 1
    reject("wrong-original-edit-coordinate",lambda:L.exact_edits(
        row["complete_before"].encode("ascii"),row["complete_after"].encode("ascii"),
        changed_edit,row["name"]))
    L.need(len(rows) == 8,"all eight finite source rejection cases")
    return dict(status="PASS_FINITE_CPYTHON_NON_NATIVE_CONTROLS",
        complete_component=L.COMPONENT,complete_parent_checker=L.PARENT_CHECKER,
        complete_function_bodies=11,complete_replacement_edits=8,
        positive_complete_component=True,cases=rows,
        actual_native=False,actual_Torch=False,qualification_granted=False)
