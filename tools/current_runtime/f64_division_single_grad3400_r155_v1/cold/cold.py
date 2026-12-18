#!/usr/bin/env python3
"""Fresh paired native build for the complete admitted F64 single-gradient division candidate."""
import argparse, hashlib, importlib.util, json, os, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok: raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked native builder")
    config_raw=a.config.read_bytes();need(pin(config_raw)["sha256"]==a.config_sha256,"whole frozen configuration")
    C=json.loads(config_raw);original_raw=(HERE/"original-cold.py").read_bytes()
    need(pin(original_raw)==dict(bytes=17040,sha256="363f50bc6eb9cee63114f09e30a0dbefa56626fa37c2b44e7b2da8c36568f966"),"entire original cold controller")
    original=module(HERE/"original-cold.py","sub3398_original_cold")
    read,save=original.read,original.save
    inputs={str(a.config):pin(config_raw),str(Path(__file__).resolve()):pin(read(__file__))}
    for name,want in C["frozen_files"].items():
        relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts,"ordinary frozen relative path")
        path=HERE/relative;need(pin(read(path))==want,"whole frozen cold input "+name);inputs[str(path)]=want
    R=Path(C["output"]);os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.f64-division-single-grad3400.paired-cold.r155.v1",status="FAIL_COMPLETE_BUILD_RETAINED",native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
    phases=[]
    try:
        lock=json.loads(read(HERE/"original-portable-lock.json"))
        need(C["builder_pins"]==lock["builder_pins"] and C["tool_pins"]==lock["tool_pins"],"all8 original builders and both exact native tools")
        source=read(C["source"]);proof_raw=read(C["source_report"]);proof=json.loads(proof_raw)
        need(pin(source)==C["source_pin"]==proof["source"] and pin(proof_raw)==C["source_report_pin"],"whole source and complete source admission")
        need(proof["status"]=="PASS_FULL3400_SOURCE_AND_COMPLETE_41F7_PARENT_INVERSE" and proof["functions"]==3400 and proof["parent_functions"]==3399,"complete source population")
        changed=["binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"]
        need(proof["changed_functions"]==changed and proof["added_functions"]==["f64divad_constant_leaf_valid"] and proof["unchanged_parent_functions"]==3395,"only four original bodies and one addition")
        need(proof["whole_parent_inverse_exact"] and proof["all_inputs_unchanged"] and proof["all_original_SSA_function_checks"]==3400 and proof["highest_SSA_slot"]==1504,"complete original source and SSA gates")
        need(proof["strict_original_parser"]==dict(blocks=37118,functions=3400,instructions=157269),"complete original grammar census")
        need(proof["audit"]==dict(process_attempts=0,network_attempts=0) and not any(proof[k] for k in ("native_compilation_executed","native_executed","Torch_executed","numerical_qualification_transferred","default_runtime_promoted","full_pytorch_rewrite_complete")),"source-only original scope")
        need(set(proof["original_call_ABI_and_DAG"])=={"cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"},"whole external ABI and original DAG gate")
        inputs[C["source"]]=pin(source);inputs[C["source_report"]]=pin(proof_raw)
        for path,want in proof["inputs"].items():
            need(pin(read(path))==want,"entire original source input "+path);inputs[path]=want
        artifacts={}
        for name,spec in C["source_artifacts"].items():
            raw=read(spec["path"]);need(pin(raw)==spec["pin"]==proof[name],"whole source proof artifact "+name);inputs[spec["path"]]=pin(raw);artifacts[name]=json.loads(raw)
        need(set(artifacts)=={"whole_function_inverses","function_provenance"},"complete source proof population")
        producer=module(Path(C["source_producer"]),"sub3398_complete_source_functions")
        parent_raw=read(C["parent"]);need(pin(parent_raw)==proof["parent"]==producer.PARENT,"complete unchanged 41f7 parent")
        parent=producer.functions(parent_raw);current=producer.functions(source);inverse=artifacts["whole_function_inverses"]
        need(list(current)==[*parent,"f64divad_constant_leaf_valid"] and set(inverse)==set(changed+["f64divad_constant_leaf_valid"]),"exact complete function order")
        for name,row in inverse.items():
            effective=current[name];basis=parent["f64inplacead_constant_valid" if row["added"] else name]
            need(effective==row["effective_text"].encode() and basis==row["original_text"].encode() and pin(effective)==row["effective"] and pin(basis)==row["original"],"complete original and effective body "+name)
            restored=effective.decode()
            for edit in reversed(row["edits"]):
                need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence "+name);restored=restored.replace(edit["after"],edit["before"])
            need(restored.encode()==basis and row["complete_inverse"],"whole exact function inverse "+name)
        need(all(current[n]==body for n,body in parent.items() if n not in changed),"all3395 unchanged complete bodies")
        restored=producer.HEADER+b"".join(inverse[n]["original_text"].encode() if n in changed else current[n] for n in parent)
        need(restored==parent_raw,"all original parent bytes reconstructed")
        provenance=artifacts["function_provenance"];need(len(provenance)==3400 and [r["function"] for r in provenance]==list(current),"whole function provenance")
        for row in provenance:need(row["after"]==pin(current[row["function"]]),"every final function identity")
        start=b"  sup=Path(C['supervisor']);";end=b" except BaseException:result['error']=traceback.format_exc()"
        need(original_raw.count(start)==original_raw.count(end)==1,"whole original native block delimiters")
        extracted=original_raw[original_raw.index(start):original_raw.index(end)]
        extracted=b"\n".join(line[2:] if line.startswith(b"  ") else line for line in extracted.split(b"\n"))
        native_original=read(HERE/"original-native-block.py");need(extracted==native_original,"entire original native block")
        native_block=read(HERE/"native-block3400.py");record=json.loads(read(HERE/"native-block-inverse.json"));rewound=native_block.decode()
        need(record["original"]==pin(native_original) and record["effective"]==pin(native_block),"full native block identities")
        for edit in reversed(record["edits"]):
            need(rewound.count(edit["after"])==edit["count"],"native block inverse occurrence");rewound=rewound.replace(edit["after"],edit["before"])
        need(rewound.encode()==native_original and record["all_original_semantic_predicates_preserved"],"entire original native block inverse")
        owner_inverse=json.loads(read(HERE/"builder-owner-inverse.json"))
        need(owner_inverse["all_original_predicates_unchanged"] and owner_inverse["semantic_checks_removed"]==0,"whole existing Owner builder inverse")
        owner_builder_rows={r["path"]:r for r in owner_inverse["files"]};need(len(owner_builder_rows)==3,"all three original Owner adaptations")
        env=dict(__builtins__=__builtins__,Path=Path,sys=sys,json=json,importlib=importlib,read=read,pin=original.pin,need=original.need,save=save,inventory=original.inventory,C=C,R=R,inputs=inputs,owner_builder_rows=owner_builder_rows,source=source,proof_raw=proof_raw,phases=phases,result=result)
        exec(compile(native_block,str(HERE/"native-block3400.py"),"exec",dont_inherit=True,optimize=0),env)
        need(result["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and result["functions"]==3400 and result["complete_products_identical"] and result["complete_products_and_reports_reread_after_both_builds"] and result["all_inputs_unchanged"],"all unchanged complete native product and process predicates")
        result.update(native_block_only_count_and_names_changed=True,whole_original_native_block_inverse=True,all_original_semantic_predicates_preserved=True,full_original_controller_source_prefix_executed=False,complete_source_parent_inverse_rechecked=True)
    except BaseException:result["error"]=traceback.format_exc()
    result["processes"]=phases;save(R/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","functions","source","native","partition_units","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_PAIRED_COLD_BUILD")
if __name__=="__main__":raise SystemExit(main())
