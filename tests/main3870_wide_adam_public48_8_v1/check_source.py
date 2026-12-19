#!/usr/bin/env python3
"""Check every complete new source input and exact original48/8 derivation without starting children."""
import argparse,ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="8bc9f2810179c9124affacbb60c2cdc95e0006eec3035985d48caa91eaea38f8"
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("wide3870_application_source_checks",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    assert path.read_bytes()==raw
    return value
G=common()
def identity_text(text):return G.identity(text.encode("utf-8"))
def apply_coordinates(text,offsets,before,after):
    parts=[];cursor=0
    for at in offsets:
        G.need(type(at) is int and at>=cursor and text[at:at+len(before)]==before,
               "exact complete edit coordinates")
        parts.extend((text[cursor:at],after));cursor=at+len(before)
    parts.append(text[cursor:]);return "".join(parts)
def main():
    G.environment();p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.wide3870.complete-application-source-admission.v1",
        status="FAIL_APPLICATION_SOURCE",source=G.SOURCE,Python_children=0,
        native_executed=False,Torch_executed=False,qualification="HOLD")
    inputs=G.Inputs();code=1
    try:
        c,cpin=G.contract();inputs.read(HERE/"contract.json",cpin)
        actual_files={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
        G.need(actual_files==set(c["local_inputs"])|{"contract.json"},"exact whole new source package")
        sources={name:inputs.read(G.relative(HERE,name),pin) for name,pin in c["local_inputs"].items()}
        for name,raw in sources.items():
            if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        provenance=G.decode(sources["source-provenance.json"])
        profile=provenance["profile_generation"]
        G.need(profile["source"]==G.SOURCE and profile["Python_executed"] is False
               and profile["native_executed"] is False and profile["Torch_executed"] is False,
               "complete source generation is not execution evidence")
        for name,text in profile["files"].items():
            G.need(sources[name]==text.encode("utf-8"),"every full generated original-profile file")
        inverses=[]
        for row in profile["complete_derivations"]:
            original=row["complete_original"];current=original
            G.need(identity_text(original)==row["original"],"complete old input identity")
            for edit in row["edits"]:
                G.need(identity_text(current)==edit["before_source"]
                       and current.count(edit["before"])==edit["count"]==len(edit["before_offsets"]),
                       "all occurrences before each original edit")
                by_coordinate=apply_coordinates(current,edit["before_offsets"],edit["before"],edit["after"])
                following=current.replace(edit["before"],edit["after"])
                G.need(following==by_coordinate and identity_text(following)==edit["after_source"],
                       "whole positive source and coordinate derivation")
                G.need(apply_coordinates(following,edit["after_offsets"],edit["after"],edit["before"])==current,
                       "complete inverse coordinates for every source stage")
                G.need(following.replace(edit["after"],edit["before"])==current,
                       "whole global source inverse for every stage")
                current=following
            G.need(current==row["complete_current"] and identity_text(current)==row["current"],
                   "complete original-to-current derivation")
            back=current
            for edit in reversed(row["edits"]):
                back=apply_coordinates(back,edit["after_offsets"],edit["after"],edit["before"])
            G.need(back==original,"entire original file restored")
            paths=["public48/native.py","wide8/native.py"] if row["path"]=="shared/native.py" else [row["path"]]
            G.need(all(sources[name]==current.encode("utf-8") for name in paths),"whole frozen actual module")
            inverses.append(dict(path=row["path"],before=row["original"],after=row["current"],
                                 edits=len(row["edits"]),global_inverse=True,coordinate_inverse=True))
        old_native=provenance["profile_input"]["native"]
        def functions(raw):
            text=raw.decode() if isinstance(raw,bytes) else raw
            return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
                    if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        for name in ("public48/native.py","wide8/native.py"):
            G.need(functions(sources[name])==functions(old_native),
                   "all original actual observer functions and old guarded main stay byte-for-byte")
        wrapper=provenance["resource_wrapper_derivation"]
        G.need(sources["observe_resource.py"]==wrapper["after"].encode("utf-8"),"complete derived resource wrapper")
        for edit in wrapper["edits"]:
            G.need(wrapper["before"].count(edit["before"])==1
                   and wrapper["before"].replace(edit["before"],edit["after"])==wrapper["after"]
                   and wrapper["after"].replace(edit["after"],edit["before"])==wrapper["before"],
                   "complete resource wrapper positive and inverse")
        old_functions=functions(wrapper["before"]);new_functions=functions(wrapper["after"])
        G.need(set(old_functions)==set(new_functions)
               and [name for name in old_functions if old_functions[name]!=new_functions[name]]==["main"],
               "original four helpers and all resource constants remain unchanged")
        G.need(sources["basis-resource.py"]==provenance["complete_original_resource"].encode()
               and sources["basis-supervisor.py"]==provenance["complete_original_supervisor"].encode(),
               "entire original resource and PID/EOF supervisors unchanged")
        G.need(G.identity(sources["basis-resource.py"])==c["basis_resource"]
               and G.identity(sources["basis-supervisor.py"])==c["basis_supervisor"],
               "original independent supervisor pins")
        summaries={}
        for name in ("public48","wide8"):
            wanted=c["profiles"][name];raw=sources[name+"/cases.json"];plan=G.decode(raw)
            G.need(raw==provenance["profile_input"]["profiles"][name]["cases"].encode()
                   and G.identity(raw)==wanted["cases"],"all original complete case objects and words")
            G.need(plan["comparison"]==c["comparison"] and plan["expected_case_count"]==len(plan["cases"])==wanted["case_count"]
                   and plan["expected_cycle_count"]==sum(len(x["cycles"]) for x in plan["cases"])==wanted["cycle_count"]
                   and plan["expected_snapshot_count"]==sum(x["expected_snapshot_count"] for x in plan["cases"])==wanted["snapshot_count"],
                   "all exact original plans and declared populations")
            G.need(plan["native_tensor_fields"]==c["public_fields"] and plan["original_tensor_fields"]==c["archived_reference_fields"]
                   and len(c["public_fields"])==12 and len(c["archived_reference_fields"])==14,
                   "complete original field lists without fourteen-field qualification")
            lock=G.decode(sources[name+"/source-lock.json"])
            for row in lock["files"]:
                G.need(G.identity(sources[name+"/"+row["path"]])=={k:row[k] for k in ("bytes","sha256")},
                       "every complete original-profile lock entry")
            G.need({row["path"] for row in lock["files"]}==
                   {"cases.json","native.py","public_wire.py","reader.py","compare_component.py"},
                   "all five complete profile inputs")
            summaries[name]=dict(case_source=G.identity(raw),cases=wanted["case_count"],
                cycles=wanted["cycle_count"],snapshots=wanted["snapshot_count"],frames=wanted["frame_count"],
                public_fields=12,archived_fields=14,comparison=plan["comparison"])
        original_manifest=G.decode(sources["history/publication-manifest.json"])
        original_transport=G.decode(sources["history/transport-index.json"])
        historical=c["historical_reference"]
        G.need(G.identity(sources["history/publication-manifest.json"])==historical["publication"]
               and G.identity(sources["history/transport-index.json"])==historical["transport"]
               and original_manifest["archive"]==original_transport["archive"]==historical["archive"]
               and original_manifest["archive_index"]==original_transport["index"]==historical["index"]
               and len(original_manifest["files"])==81 and len(original_transport["parts"])==76,
               "complete exact immutable historical archive metadata")
        G.need(original_manifest["complete_original_files"]==historical["original_files"]==1630
               and original_manifest["total_original_file_bytes"]==historical["original_bytes"]==263679133,
               "complete full archive population remains required")
        offset=0
        for row in original_transport["parts"]:
            G.need(row["offset"]==offset
                   and {k:original_manifest["files"][row["path"]][k] for k in ("bytes","sha256")}==row["encoded"],
                   "all exact full encoded pieces and contiguous decoded ranges")
            offset+=row["decoded"]["bytes"]
        G.need(offset==historical["archive"]["bytes"],"complete historical whole XZ extent")
        for name,old_name in (("public48","actual_public48"),("wide8","actual_HTOPT065_wide8")):
            old=original_manifest[old_name];wanted=c["profiles"][name]
            G.need((old["cases"],old["cycles"],old["snapshots"],old["frames"])==
                   (wanted["case_count"],wanted["cycle_count"],wanted["snapshot_count"],wanted["frame_count"])
                   and old["negative_controls"]==c["original_comparator_negative_controls"],
                   "original complete transport/comparison populations retained as historical input")
        option=G.decode(sources["boundaries/option-fixture.json"])
        G.need(len(option["cases"])==426 and
               sum(x["function"]=="adam_scalar64_option_valid" for x in option["cases"])==280 and
               sum(x["function"]=="adam_scalar64_defaults_valid" for x in option["cases"])==146,
               "exact426 original option/default cases, decoded with Python arbitrary-precision integers")
        differences=G.decode(sources["boundaries/four-platform-ULP-differences.json"])
        G.need([x["index"] for x in differences]==[687,1042,1390,2551]
               and all(abs(x["result_word"]-x["platform_pow_word"])==1 for x in differences),
               "all four original platform differences retained without any tolerance relaxation")
        G.need(c["comparison"]==dict(f32_tolerance=0,f64_tolerance=0,
                   policy="exact_complete_finite_words_and_all_public_metadata",signed_zero_exact=True),
               "no historical one-ULP exemption becomes current runtime tolerance")
        result.update(status="PASS_COMPLETE_WIDE3870_APPLICATION_SOURCE_ONLY",contract=cpin,
            complete_source_inputs=inputs.finish(),complete_profile_inverses=inverses,
            complete_original_profiles=summaries,all_original_case_objects_unchanged=True,
            native_observer_functions_unchanged=True,complete_resource_main_inverse=True,
            entire_original_resource_and_supervisor_unchanged=True,
            historical_archive_received=False,current_runtime_image=None,
            option_fixture426_executed_on_current_image=False,
            four_prior_ULP_differences_preserved=G.identity(sources["boundaries/four-platform-ULP-differences.json"]),
            existing_Adam16_gate_unchanged=True)
        code=0
    except BaseException:result["complete_failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",result)
        print(json.dumps({k:result.get(k) for k in ("schema","status","source","native_executed","Torch_executed","qualification","complete_failure")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
