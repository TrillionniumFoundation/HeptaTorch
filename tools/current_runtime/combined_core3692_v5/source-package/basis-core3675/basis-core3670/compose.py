#!/usr/bin/env python3
"""Compose complete approved source stages with explicit dependent parents."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11610531,sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
SOURCE=dict(bytes=11813908,sha256="a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5")
PRIOR_CORE=dict(bytes=11747550,sha256="01ea7d64bb424bd1b3728f1c5b569428f2f0c5de6a47b797aa5529d1a33f2641")
STAGES=[
 ("nan","saved3595",11610551,"8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247",3595,{"native_softmax_backward_add_f32","classweight3471_backward"},0),
 ("nd","nan",11667462,"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682",3613,{"classnll3410_admit","classnll3410_nll","classnll3410_cross_entropy","classweight3471_nll","classweight3471_cross_entropy","classnll3410_backward"},18),
 ("l1","saved3595",11625678,"7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00",3602,{"command"},7),
 ("adagrad","saved3595",11718419,"de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577",3633,{"owned_optimizer_command","optimizer_audit_record"},38),
 ("cumsum","saved3595",11631346,"6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940",3604,{"u1524_rankn_i64_cumsum_tensor"},9),
 ("metadata","cumsum",11633942,"b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed",3607,{"scalar_previous_typed_command","view_previous_typed_command"},3),
]
CHECKERS={
 "basis-call-checker.py":dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"),
 "basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "basis-ssa-slot-checker.py":dict(bytes=3762,sha256="512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
 "basis-dense-builder.py":dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),
}

def need(value,message):
    if not value:raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary complete source: "+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
         ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
    return raw

def module(name):
    spec=importlib.util.spec_from_file_location("core3670_"+name.replace("-","_"),HERE/name)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

def complete_inverse(before,after,record):
    need(pin(before)==record["before"] and pin(after)==record["after"] and record["complete_original_file_inverse"],
         "whole original and successor composer identities")
    value=before.decode()
    for row in reversed(record["edits"]):
        at=row["offset_before"]
        need(value[at:at+len(row["before"])]==row["before"],"complete original composer splice")
        value=value[:at]+row["after"]+value[at+len(row["before"]):]
    need(value.encode()==after,"whole forward composer reproduction")
    for row in reversed(record["edits"]):
        at=row["offset_after"]
        need(value[at:at+len(row["after"])]==row["after"],"complete successor composer splice")
        value=value[:at]+row["before"]+value[at+len(row["after"]):]
    need(value.encode()==before,"whole original composer byte inverse")

def source_inputs():
    raw=read(HERE/"source-lock.json");lock=json.loads(raw)
    expected=set(CHECKERS)|{"compose.py","component-derivations.json","basis-core3646-compose.py","composition-v3-inverse.json"}
    expected|={"components/"+name+"/"+suffix for name,*_ in STAGES for suffix in ("replace.hepta","add.hepta")}
    expected|={"prior-core3646/l1/replace.hepta","prior-core3646/l1/add.hepta"}
    need(set(lock["files"])==expected,"complete six-stage source population and previous core")
    result={"source-lock.json":raw}
    for name in sorted(expected):
        data=read(HERE/name);need(pin(data)==lock["files"][name],"whole frozen source: "+name)
        if name in CHECKERS:need(pin(data)==CHECKERS[name],"unchanged original checker: "+name)
        result[name]=data
    complete_inverse(result["basis-core3646-compose.py"],result["compose.py"],
                     json.loads(result["composition-v3-inverse.json"]))
    return result

def compose(parent):
    inputs=source_inputs();raw=read(parent);need(pin(raw)==PARENT,"complete exact Saved3595 parent")
    C=module("basis-call-checker.py");S=module("basis-source-checker.py")
    A=module("basis-ssa-slot-checker.py");B=module("basis-dense-builder.py")
    base=C.functions(raw.decode());need(len(base)==3595,"whole original parent population")
    record=json.loads(inputs["component-derivations.json"])
    need(record["parent"]==PARENT and record["combined_source"]==SOURCE and record["combined_functions"]==3670 and
         record["component_groups"]==["nan","nd","l1","adagrad","metadata_cumsum"] and
         [r["name"] for r in record["stages"]]==[s[0] for s in STAGES],"fixed complete stage order and identities")
    sources={"saved3595":raw};maps={"saved3595":base};stage_changes=[];proofs=[];parents={}
    for specification,row in zip(STAGES,record["stages"],strict=True):
        name,parent_name,size,digest,count,changed,added_count=specification
        need(parent_name in sources and row["parent_name"]==parent_name,"declared already reconstructed stage parent")
        prior=sources[parent_name];old=maps[parent_name];parents[name]=parent_name
        replacements_raw=inputs["components/"+name+"/replace.hepta"]
        additions_raw=inputs["components/"+name+"/add.hepta"]
        replacements=C.functions(replacements_raw.decode())
        additions=C.functions(additions_raw.decode()) if additions_raw else {}
        need(set(replacements)==changed and len(additions)==added_count and list(replacements)==row["changed"] and
             list(additions)==row["added"] and not set(additions).intersection(old),"all whole declared stage functions: "+name)
        need(pin(replacements_raw)==row["replacements"] and pin(additions_raw)==row["additions"] and
             pin(prior)==row["parent"],"entire stage patch and its actual parent")
        candidate=prior.decode()
        for n,body in replacements.items():
            need(candidate.count(old[n])==1 and body!=old[n] and pin(old[n].encode())==row["complete_original_functions"][n],
                 "one whole original donor replacement: "+n)
            candidate=candidate.replace(old[n],body,1)
        candidate+="".join(additions.values())
        expected=dict(bytes=size,sha256=digest)
        need(pin(candidate.encode())==expected==row["source"],"entire approved donor source reproduced: "+name)
        current=C.functions(candidate)
        need(len(current)==count and set(current)==set(old)|set(additions) and
             all(current[n]==body for n,body in old.items() if n not in replacements),
             "complete donor function population and unrelated original bodies")
        for n in list(replacements)+list(additions):
            need(pin(current[n].encode())==row["complete_candidate_functions"][n],"whole captured donor body")
        restored=candidate
        for body in reversed(list(additions.values())):
            need(restored.endswith(body),"entire declared donor suffix");restored=restored[:-len(body)]
        for n,body in reversed(list(replacements.items())):
            need(restored.count(body)==1,"one whole donor inverse");restored=restored.replace(body,old[n],1)
        need(restored.encode()==prior,"whole actual stage parent byte inverse: "+name)
        sources[name]=candidate.encode();maps[name]=current
        stage_changes.append((name,parent_name,replacements,additions))
        proofs.append(dict(name=name,parent_name=parent_name,parent=pin(prior),source=expected,functions=count,
            replaced=list(replacements),added=list(additions),whole_source_reproduced=True,whole_parent_inverse=True))
    text=raw.decode();current=dict(base);changed=set();added={}
    for name,parent_name,replacements,additions in stage_changes:
        need(not changed.intersection(replacements) and not set(additions).intersection(current),
             "all fourteen final dispatch changes and seventy-five helpers remain disjoint")
        for n,body in replacements.items():
            need(current[n]==maps[parent_name][n] and text.count(current[n])==1,
                 "actual final predecessor equals its complete approved stage parent: "+n)
            text=text.replace(current[n],body,1);current[n]=body
        text+="".join(additions.values());current.update(additions);changed.update(replacements);added.update(additions)
    candidate=text.encode();parsed=C.functions(text)
    need(pin(candidate)==SOURCE and len(parsed)==3670 and parsed==current and len(changed)==14 and len(added)==75,
         "whole exact combined source and population")
    need(sorted(changed)==record["combined_changed_functions"] and list(added)==record["combined_added_functions"],
         "all declared final function identities and order")
    need(all(current[n]==body for n,body in base.items() if n not in changed),"all 3581 unrelated original bodies unchanged")

    # Remove every unrelated stage, preserving the full ancestry of each target.
    all_parent_inverses=[]
    for target,expected_raw in sources.items():
        keep=set();node=target
        while node!="saved3595":
            keep.add(node);node=parents[node]
        restored=text
        for name,parent_name,replacements,additions in reversed(stage_changes):
            if name in keep:continue
            for body in reversed(list(additions.values())):
                need(restored.count(body)==1,"one whole final addition inverse")
                restored=restored.replace(body,"",1)
            for n,body in reversed(list(replacements.items())):
                need(restored.count(body)==1,"one whole final replacement inverse")
                restored=restored.replace(body,maps[parent_name][n],1)
        need(restored.encode()==expected_raw,"entire combined source reverses to exact "+target)
        all_parent_inverses.append(dict(name=target,source=pin(expected_raw),functions=len(maps[target]),
                                       retained_stages=sorted(keep),complete_byte_inverse=True))

    # Reconstruct and reverse to the complete previous combined3646 source.
    prior_text=raw.decode()
    for stage_name in ("nan","l1","adagrad","cumsum"):
        prefix="prior-core3646/l1/" if stage_name=="l1" else "components/"+stage_name+"/"
        r=C.functions(inputs[prefix+"replace.hepta"].decode())
        a_raw=inputs[prefix+"add.hepta"]
        a=C.functions(a_raw.decode()) if a_raw else {}
        for n,body in r.items():
            need(prior_text.count(base[n])==1,"one entire previous-core replacement")
            prior_text=prior_text.replace(base[n],body,1)
        prior_text+="".join(a.values())
    prior_bytes=prior_text.encode();need(pin(prior_bytes)==PRIOR_CORE,"whole exact previous3646 core reproduced")
    prior_functions=C.functions(prior_text)
    prior_added=[n for n in current if n not in prior_functions]
    prior_changed=[n for n in prior_functions if current[n]!=prior_functions[n]]
    need(len(prior_functions)==3646 and len(prior_added)==24 and len(prior_changed)==9,
         "complete previous-core change population")
    prior_restored=text
    for n in reversed(prior_added):
        need(prior_restored.count(current[n])==1,"whole added successor function inverse")
        prior_restored=prior_restored.replace(current[n],"",1)
    for n in reversed(prior_changed):
        need(prior_restored.count(current[n])==1,"whole previous-core replacement inverse")
        prior_restored=prior_restored.replace(current[n],prior_functions[n],1)
    need(prior_restored.encode()==prior_bytes,"all previous3646 core bytes recovered")
    all_parent_inverses.append(dict(name="prior_core3646",source=PRIOR_CORE,functions=3646,
        complete_byte_inverse=True,changed_functions=prior_changed,added_functions=prior_added,
        unchanged_functions=3637))

    nd_wrapped=next(s[5] for s in STAGES if s[0]=="nd")
    def lineage_check(functions):
        for n in ("native_softmax_backward_add_f32","classweight3471_backward"):
            need(functions[n]==maps["nan"][n]==maps["nd"][n] and functions[n]!=base[n],
                 "both complete NaN corrections survive N-D and final composition")
        for n in nd_wrapped:
            alias="classnd3595_previous_"+n
            before="fn "+n+"(";after="fn "+alias+"("
            need(functions[alias].count(after)==1 and functions[alias].replace(after,before,1)==maps["nan"][n],
                 "entire N-D predecessor alias comes from its actual NaN-corrected parent")
    lineage_check(current)
    aliases={}
    for original,alias in [("command","l1loss3595_previous_command"),
            ("owned_optimizer_command","adagrad_previous_owned_optimizer_command"),
            ("optimizer_audit_record","adagrad_previous_optimizer_audit_record"),
            ("u1524_rankn_i64_cumsum_tensor","publiccumsum3595_previous_tensor")]:
        need(current[alias].replace("fn "+alias+"(","fn "+original+"(",1)==base[original],
             "whole original dispatcher/fallback alias: "+alias)
        aliases[alias]=dict(original=pin(base[original].encode()),alias=pin(current[alias].encode()),complete_original_inverse=True)
    math=[n for n in base if n.startswith("rmsprop_math_")]
    need(len(math)==16 and all(current[n]==base[n] for n in math),"all original sixteen RMSprop math functions")
    need(all(current[n]==maps["adagrad"][n] for n in maps["adagrad"] if n.startswith("owned_adagrad_")),
         "every complete Adagrad implementation body preserved")
    need(all(current[n]==maps["cumsum"][n] for n in maps["cumsum"] if n.startswith("publiccumsum3595_")),
         "every complete cumsum implementation body preserved")
    response_pattern=r"(?ms)^block b36\(.*?(?=^block b38\()"
    original_response=re.findall(response_pattern,base["view_previous_typed_command"])
    new_response=re.findall(response_pattern,current["view_previous_typed_command"])
    need(len(original_response)==1 and original_response==new_response and
         all(current[n]==base[n] for n in ("entry","ua2019_entry","typed_command")),
         "whole original typed response and actual outer metadata routing")
    calls=C.check_calls(base,current);dense=B.parse_source(candidate)
    need(dense["functions"]==3670 and {n:b.decode() for n,b in dense["definitions"].items()}==current,
         "complete original dense parser consumes every byte")
    highest=0
    for n,body in current.items():
        S.check_function(n,body.encode());slot=A.highest_slot(body.encode())
        need(slot<=2047,"original SSA ceiling: "+n);highest=max(highest,slot)
    controls=[]
    def rejects(name,callback):
        try:callback()
        except ValueError as error:controls.append(dict(name=name,status="REJECTED",error=str(error)))
        else:raise ValueError("corrupted source admitted: "+name)
    rejects("duplicate_combined_function",lambda:B.parse_source(candidate+current["owned_adagrad_apply"].encode()))
    missing=dict(current);del missing["l1loss3595_tensor"]
    rejects("missing_combined_L1_helper",lambda:C.check_calls(base,missing))
    wrong=dict(current);old="call(ds,sub_operation,dx,dy)"
    need(wrong["l1loss3595_tensor"].count(old)==1,"original complete ABI corruption target")
    wrong["l1loss3595_tensor"]=wrong["l1loss3595_tensor"].replace(old,"call(ds,sub_operation,dx)",1)
    rejects("wrong_combined_call_ABI",lambda:C.check_calls(base,wrong))
    lost_nan=dict(current);lost_nan["classweight3471_backward"]=base["classweight3471_backward"]
    rejects("lost_inherited_NaN_backward",lambda:lineage_check(lost_nan))
    wrong_alias=dict(current);wrong_alias["classnd3595_previous_classnll3410_backward"]+="\n"
    rejects("changed_complete_ND_predecessor",lambda:lineage_check(wrong_alias))
    need(len(controls)==5 and all(row["status"]=="REJECTED" for row in controls),"all original and dependent-parent controls")
    for name,before in inputs.items():need(read(HERE/name)==before,"all frozen source inputs unchanged: "+name)
    need(read(parent)==raw,"entire original parent unchanged")
    report=dict(schema="heptatorch.combined-core3670.source.v3",status="PASS_COMPLETE_CORE3670_SOURCE_ONLY",
        parent=PARENT,source=SOURCE,functions=3670,replaced_functions=sorted(changed),added_functions=list(added),
        unchanged_parent_functions=3581,component_groups=record["component_groups"],component_proofs=proofs,
        whole_parent_byte_inverse=True,all_eight_whole_source_inverses=all_parent_inverses,
        complete_ND_predecessor_aliases={n:dict(original=pin(maps["nan"][n].encode()),
             alias=pin(current["classnd3595_previous_"+n].encode()),complete_original_inverse=True) for n in sorted(nd_wrapped)},
        previous_core=PRIOR_CORE,unchanged_previous_core_functions=3637,
        previous_core_numerical_qualification_transferred=False,
        both_NaN_corrections_preserved={n:pin(current[n].encode()) for n in ("native_softmax_backward_add_f32","classweight3471_backward")},
        whole_other_dispatcher_aliases=aliases,unchanged_original_RMSprop_math_functions=16,
        whole_Adagrad_component_bodies_unchanged=True,whole_cumsum_component_bodies_unchanged=True,
        complete_typed_metadata_response_unchanged=pin(new_response[0].encode()),
        complete_call_ABI_and_DAG=calls,highest_SSA_slot=highest,original_SSA_ceiling=2047,original_max_block_arguments=16,
        dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},negative_controls=controls,
        previous_three_source_controls_retained=True,complete_original_composer_inverse=True,
        inputs={n:pin(b) for n,b in sorted(inputs.items())},all_inputs_unchanged=True,
        donor_numerical_qualifications_transferred=False,original_donor_source_gates_reexecuted=False,
        native_compilation_executed=False,numerical_tests_executed=False,numerical_qualification_transferred=False,
        process_memory_accessed=False,full_PyTorch_rewrite_complete=False)
    return candidate,report

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();candidate,report=compose(args.parent)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    result=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    (args.output/"source-admission.json").write_bytes(result)
    need(read(args.output/"aggregate.hepta")==candidate and read(args.output/"source-admission.json")==result,"whole output readback")
    print(json.dumps({k:report[k] for k in ("status","source","functions","whole_parent_byte_inverse")}),flush=True)

if __name__=="__main__":main()
