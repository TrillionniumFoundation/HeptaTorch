"""Bounded saved-result layout. Every replaced object has one complete original physical JSON file."""
from pathlib import Path

SCHEMA="heptatorch.cumsum-typed.complete-saved-json-layout.v1"

def pack(C,report):
    C.need("complete_saved_JSON_layout" not in report,"one explicit result-storage projection")
    saved=dict(report);slots=[]
    def reference(value,fact,slot):
        path=Path(fact["path"])
        raw,actual=C.whole(path,fact["identity"])
        C.need(actual==fact and raw==C.encode(value),
               "replace only a whole original JSON value already saved and fully read back")
        slots.append(dict(slot=slot,complete_original_file=fact))
        return dict(complete_saved_JSON_slot=len(slots)-1)
    facts=report.get("case_outputs",[])
    cases=report.get("cases",[])
    C.need(len(cases)==len(facts),"every confirmed case has one complete original file")
    saved["cases"]=[reference(value,fact,["cases",index])
                    for index,(value,fact) in enumerate(zip(cases,facts))]
    progress=report.get("complete_population_progress")
    if progress is not None:
        compact=[]
        for index,row in enumerate(progress):
            item=dict(row)
            if row["status"]=="COMPLETE_CASE_SAVED":
                C.need(index<len(facts) and row["complete_durable_case_receipt"]==facts[index]
                    and row["complete_result"]==cases[index],
                    "only a confirmed original per-case result is referenced")
                item["complete_result"]=reference(row["complete_result"],facts[index],
                    ["complete_population_progress",index,"complete_result"])
            else:
                C.need(index in (len(facts),len(facts)-1) and index==len(progress)-1
                    and row["status"]=="RETURNED_STORAGE_PENDING",
                    "at most the current complete unsaved case remains inline")
            compact.append(item)
        saved["complete_population_progress"]=compact
    observation=report.get("complete_population_observation")
    if observation is not None:
        C.need(observation["complete_original_cases"]==progress,
               "the unchanged observer returned the complete original progress list")
        saved["complete_population_observation"]=dict(observation)
        saved["complete_population_observation"]["complete_original_cases"]=[
            dict(row) for row in saved["complete_population_progress"]]
        # The same explicit slots reconstruct both aliases as equal JSON values.
    journals=[]
    for index,row in enumerate(report.get("complete_Owner_journals",[])):
        root=Path(row["root"]);item=dict(row)
        for key,filename in (("runtime","runtime.json"),("terminal","runtime-state.json"),
                             ("complete_event_readback","request-events-readback.json")):
            fact=C.whole(root/filename)[1]
            item[key]=reference(row[key],fact,["complete_Owner_journals",index,key])
        journals.append(item)
    saved["complete_Owner_journals"]=journals
    saved["complete_saved_JSON_layout"]=dict(schema=SCHEMA,complete_slots=slots,
        complete_case_count=len(cases),complete_Owner_count=len(journals),
        pending_case_inline=(progress is not None and len(progress)>len(cases)),
        no_original_value_discarded=True,original_member_cap_bytes=1<<24)
    return saved

def unpack(C,saved,inputs,root):
    layout=saved["complete_saved_JSON_layout"]
    C.need(layout["schema"]==SCHEMA and layout["no_original_value_discarded"] is True
        and layout["original_member_cap_bytes"]==1<<24,
        "complete explicit original-result reconstruction recipe")
    report=dict(saved);del report["complete_saved_JSON_layout"]
    root=Path(root);slots=layout["complete_slots"];used=[]
    def restore(value,slot,expected_path):
        C.need(type(value) is dict and set(value)=={"complete_saved_JSON_slot"}
            and type(value["complete_saved_JSON_slot"]) is int,
            "an explicit structural slot, not arbitrary JSON substitution")
        index=value["complete_saved_JSON_slot"]
        C.need(0<=index<len(slots) and index not in used and slots[index]["slot"]==slot,
               "exact original slot order and unique use")
        used.append(index);fact=slots[index]["complete_original_file"];path=Path(fact["path"])
        C.need(path==expected_path and C.whole(path,fact["identity"])[1]==fact,
               "complete original path and all seven physical identity fields")
        raw=inputs.read(path,fact["identity"])
        value=C.decode(raw)
        C.need(C.encode(value)==raw,"entire original canonical JSON bytes, without token rewriting")
        return value
    report["cases"]=[restore(value,["cases",index],root/"cases"/("%03d.json"%index))
                     for index,value in enumerate(saved["cases"])]
    if "complete_population_progress" in saved:
        rows=[]
        for index,row in enumerate(saved["complete_population_progress"]):
            item=dict(row)
            if row["status"]=="COMPLETE_CASE_SAVED":
                item["complete_result"]=restore(row["complete_result"],
                    ["complete_population_progress",index,"complete_result"],
                    root/"cases"/("%03d.json"%index))
            rows.append(item)
        report["complete_population_progress"]=rows
    if "complete_population_observation" in saved:
        C.need(saved["complete_population_observation"]["complete_original_cases"]==
               saved["complete_population_progress"],"same complete original observer projection")
        report["complete_population_observation"]=dict(saved["complete_population_observation"])
        report["complete_population_observation"]["complete_original_cases"]=[
            dict(row) for row in report["complete_population_progress"]]
    journals=[]
    for index,row in enumerate(saved["complete_Owner_journals"]):
        item=dict(row);owner=root/"native"/("owner-"+str(index))
        C.need(row["root"]==str(owner),"fixed complete Owner source path")
        for key,filename in (("runtime","runtime.json"),("terminal","runtime-state.json"),
                             ("complete_event_readback","request-events-readback.json")):
            item[key]=restore(row[key],["complete_Owner_journals",index,key],owner/filename)
        journals.append(item)
    report["complete_Owner_journals"]=journals
    C.need(used==list(range(len(slots)))
        and layout["complete_case_count"]==len(report["cases"])
        and layout["complete_Owner_count"]==len(journals),
        "all complete saved values restored exactly once, with no ignored slot")
    return report
