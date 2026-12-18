#!/usr/bin/env python3
"""Join the independent integer F32 tanh kernel to the complete 3348 graph."""
import argparse
import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10960271,sha256="d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a")
COMPONENT_PARENT=dict(bytes=10935987,sha256="1fe8abafa0ad4c2d38bc29ebb724cf6ce73227bfbd7cbec8c3759b0ab5495ec4")
DELTA=dict(bytes=11198,sha256="9bfc6f3d7a7d2026fc6de3406a009dd1fcebb3318da5851c6728b189e37d770c")
CHANGED="ranknf32nonleafmath_forward_word"
ADDED=["ranknf32nonleafmath_q60mul","ranknf32nonleafmath_q60ratio","ranknf32nonleafmath_tanh_word"]
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):
    raw=raw.encode() if isinstance(raw,str) else raw
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/name)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated complete source admission")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    C,S,K=(load(n) for n in ("basis-call-checker.py","basis-source-checker.py","basis-ssa-slot-checker.py"))
    index_raw=C.read(HERE/"source-index.json");index=json.loads(index_raw)
    need(all(f.is_file() and not f.is_symlink() for f in HERE.iterdir()) and
         {f.name for f in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"complete producer inventory")
    for name,want in index["files"].items():
        raw=C.read(HERE/name);need(pin(raw)==want,"complete frozen input "+name)
        if name.endswith(".py"):ast.parse(raw,filename=str(HERE/name))
    component_index=json.loads(C.read(HERE/"component-source-index.json"))
    for name,want in component_index.items():
        need(pin(C.read(HERE/("component-"+name)))==want,"whole original tanh component source "+name)
    parent=C.read(a.parent);need(pin(parent)==PARENT,"all bytes of exact3348 parent")
    old=C.functions(parent.decode());need(len(old)==3348,"entire parent function census")
    delta_raw=C.read(HERE/"component-delta.hepta");need(pin(delta_raw)==DELTA,"whole independent tanh delta")
    delta=C.functions(delta_raw.decode())
    need("".join(delta.values()).encode()==delta_raw and list(delta)==[CHANGED,*ADDED],
         "every component byte and exact whole function order")
    admission=json.loads(C.read(HERE/"component-admission.json"))
    component_inverse=json.loads(C.read(HERE/"component-inverse.json"))
    need(admission["status"]=="PASS_COMPLETE_SOURCE_ONLY" and admission["functions"]==3341 and
         admission["parent"]==component_inverse["parent"]==COMPONENT_PARENT and
         admission["delta"]==DELTA and admission["changed"]==[CHANGED] and admission["added"]==ADDED and
         admission["whole_parent_inverse"] and admission["all_SSA_checked"] and
         admission["all_calls_and_arity_checked"] and admission["native_call_DAG_checked"] and
         admission["all_inputs_unchanged"] and admission["float64_used"] is False and
         admission["expected_tensor_words_embedded"] is False and not admission["numerical_qualified"],
         "independent source-only component, no numerical qualification transferred")
    need(component_inverse["whole_before"]==old[CHANGED] and
         component_inverse["whole_after"]==delta[CHANGED] and
         component_inverse["changed"]==CHANGED and component_inverse["new_functions"]==ADDED and
         component_inverse["whole_parent_inverse"] and component_inverse["complete_original_function_inverse"],
         "entire component original math body equals the current3348 body")
    need(C.read(HERE/"component-basis-forward-v2.hepta").decode()==old[CHANGED],
         "whole independently frozen common forward body")
    need(all(n not in old for n in ADDED),"fresh mathematical function names")
    current={**old,**delta};need(len(current)==3351,"complete3351 function map")
    slots={}
    for name,body in current.items():
        S.check_function(name,body.encode());slots[name]=K.highest_slot(body.encode())
        need(slots[name]<=2047,"original fixed native highest SSA slot limit "+name)
    external=C.check_calls(old,current)
    before=old[CHANGED];after=delta[CHANGED]
    need(parent.decode().count(before)==1,"one exact original math body")
    appended="".join(delta[n] for n in ADDED)
    source=parent.decode().replace(before,after,1)+appended
    need(C.functions(source)==current,"all source bytes reproduce the full3351 function map")
    recovered=source[:-len(appended)]
    need(recovered.count(after)==1,"one exact changed body to invert")
    recovered=recovered.replace(after,before,1)
    need(recovered.encode()==parent,"entire3348 source including header and separators restored")
    for name in set(old)-{CHANGED}:need(current[name]==old[name],"every3347 unrelated function unchanged")
    for name,want in index["files"].items():need(pin(C.read(HERE/name))==want,"all source inputs unchanged")
    need(C.read(a.parent)==parent and C.read(HERE/"source-index.json")==index_raw,"whole parent and index unchanged")
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_text(source);(a.output/"complete-delta.hepta").write_bytes(delta_raw)
    inverse=dict(schema="heptatorch.f32-tanh3351.whole-parent-inverse.v1",parent=PARENT,source=pin(source),
        restored_parent=pin(recovered),changed=CHANGED,whole_before=before,whole_after=after,
        appended=pin(appended),append_order=ADDED,complete_parent_inverse=True)
    save(a.output/"whole-parent-inverse.json",inverse)
    report=dict(schema="heptatorch.f32-tanh3351.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),functions=3351,added=ADDED,changed=[CHANGED],untouched_functions=3347,
        source_inputs=index,source_index=pin(index_raw),whole_delta=pin(delta_raw),
        whole_parent_inverse=pin(C.read(a.output/"whole-parent-inverse.json")),complete_parent_inverse=True,
        component_parent=COMPONENT_PARENT,component_admission=pin(C.read(HERE/"component-admission.json")),
        component_inverse=pin(C.read(HERE/"component-inverse.json")),component_source=admission["source"],
        current_and_component_whole_original_math_body_identical=True,
        all3351_function_SSA_checked=True,original_native_highest_SSA_slot_limit=2047,
        actual_source_highest_SSA_slot=max(slots.values()),whole_call_arities_and_DAG_checked=True,
        external_calls=external,all3347_unrelated_functions_unchanged=True,
        all_graph_allocator_VJP_Version_Owner_and_57_58_protocol_functions_unchanged=True,
        every_F64_function_unchanged=True,F32_sigmoid_branch_unchanged=True,
        integer_Q60_tanh_no_F64_cast=True,expected_tensor_words_embedded=False,
        original16_cases_and_comparison_fields_unchanged=True,all_inputs_unchanged=True,
        native_built=False,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
    save(a.output/"source-admission.json",report)
    print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed","whole_delta")}),flush=True)
if __name__=="__main__":main()
