"""Source-only controls; synthetic records never grant numerical qualification."""
import copy,hashlib,importlib.util,json
from pathlib import Path
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def verify(root):
    root=Path(root);inverse=json.loads((root/"binding-inverses.json").read_bytes())
    for row in inverse["records"]:
        original=(root/row["basis"]).read_bytes();current=(root/row["derived"]).read_bytes()
        need(pin(original)==row["original"] and pin(current)==row["successor"],"complete frozen producer identities")
        restored=current.decode()
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"whole declared inverse multiplicity")
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==original and row["complete_original_file_inverse"] is True,"whole original controller/source reader recovered")
    spec=importlib.util.spec_from_file_location("exact_CE_prerequisite_controls",root/"native/ce_prerequisite.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # JSON fixtures exercise report association only. They are never published
    # as actual CE, Torch, native or replay evidence.
    source=pin(b"source-control-only source");native=pin(b"source-control-only native");paired=pin(b"source-control-only pair")
    comparison=dict(schema=module.COMPARISON_SCHEMA,status=module.COMPARISON_STATUS,
        cases=203,rejection_cases=12,compared_snapshots=2667,compared_fields=37338,
        reference_cycles=387,reference_snapshots=2667,all_fourteen_fields=list(module.FIELDS),
        differences=[],failed_native_cases=[],failed_native_rejections=[],
        native_executed=False,Torch_executed=False,host_expected_numeric_values_computed=False,
        numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
        complete_physical_replay_separately_required=True)
    raw=encoded(comparison)
    base=dict(schema=module.SCHEMA,status=module.STATUS,source=source,native=native,pair=paired,
        numerical_qualification_granted=True,parent_numerical_qualification_transferred=False,
        cases=203,rejection_cases=12,snapshots=2667,backward_cycles=387,
        compared_snapshots=2667,compared_fields=37338,frames=12382,complete_Owner_endpoints=24764,
        all_original_fourteen_fields=True,all_original_frames_and_physical_Owner_replayed=True,
        all_original_resources_and_process_gates=True,
        native_executed=False,Torch_executed=False,reference_recollected=False,
        audit={"process_attempts":0,"Torch_import_attempts":0})
    for key,filename in module.COMPARISONS:base[key]=pin(raw)
    def evaluate(q,contents):
        opened=[]
        def get(path):
            need(Path(path).parent==Path("/source-control-only"),"comparison in its acceptance directory")
            opened.append(Path(path).name);return contents[Path(path).name]
        result=module.admit(q,source,native,paired,Path("/source-control-only"),get,pin)
        need(opened==[filename for _,filename in module.COMPARISONS],"both complete comparisons read")
        return result
    contents={filename:raw for _,filename in module.COMPARISONS}
    evaluate(copy.deepcopy(base),contents);rejected=[]
    def refusal(label,change):
        q=copy.deepcopy(base);files=dict(contents);change(q,files)
        try:evaluate(q,files)
        except ValueError:rejected.append(label)
        else:raise ValueError("invalid prerequisite accepted: "+label)
    for name in ("source","native","pair"):
        refusal("different-"+name,lambda q,f,name=name:q.__setitem__(name,pin(("other-"+name).encode())))
    refusal("observation-only",lambda q,f:q.__setitem__("status","PASS_COMPLETE_NATIVE_OBSERVATION_ONLY"))
    refusal("operator-declaration-without-reader-grant",lambda q,f:q.__setitem__("numerical_qualification_granted",False))
    refusal("parent-image-credit",lambda q,f:q.__setitem__("parent_numerical_qualification_transferred",True))
    refusal("missing-cases",lambda q,f:q.__setitem__("cases",201))
    refusal("missing-rollback-cases",lambda q,f:q.__setitem__("rejection_cases",11))
    refusal("incomplete-numerical-fields",lambda q,f:q.__setitem__("compared_fields",37142))
    refusal("missing-physical-replay",lambda q,f:q.__setitem__("all_original_frames_and_physical_Owner_replayed",False))
    refusal("nonzero-join-processes",lambda q,f:q["audit"].__setitem__("process_attempts",1))
    refusal("boolean-audit-counter",lambda q,f:q["audit"].__setitem__("process_attempts",False))
    refusal("incomplete-endpoints",lambda q,f:q.__setitem__("complete_Owner_endpoints",12382))
    def comparison_change(q,files,field,value):
        record=copy.deepcopy(comparison);record[field]=value;changed=encoded(record)
        for key,filename in module.COMPARISONS:files[filename]=changed;q[key]=pin(changed)
    refusal("retained-numerical-difference",lambda q,f:comparison_change(q,f,"differences",[{"field":"logical_hex"}]))
    refusal("failed-observation",lambda q,f:comparison_change(q,f,"failed_native_cases",["held-case"]))
    refusal("failed-rollback",lambda q,f:comparison_change(q,f,"failed_native_rejections",["held-case"]))
    refusal("signed-zero-normalization",lambda q,f:comparison_change(q,f,"signed_zero_normalized",True))
    refusal("missing-original-field",lambda q,f:comparison_change(q,f,"all_fourteen_fields",list(module.FIELDS[:-1])))
    def differing(q,files):
        key,filename=module.COMPARISONS[1];changed=raw+b" ";files[filename]=changed;q[key]=pin(changed)
    refusal("independent-replay-not-byte-identical",differing)
    return dict(status="PASS_EXACT_CE_PREREQUISITE_SOURCE_CONTROLS_ONLY",positive_source_controls=1,
        rejected_source_controls=len(rejected),rejected=rejected,whole_original_controller_inverses=2,
        synthetic_control_records_only=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
