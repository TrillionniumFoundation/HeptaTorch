#!/usr/bin/env python3
"""Apply one MSE-specific SumKernel-order change to the complete current common source."""
import argparse,contextlib,hashlib,importlib.util,io,json,re,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
BASE_MANIFEST={"bytes":73023,"sha256":"52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10"}
BASE_PARTITION="source-package/basis-core3692/basis-core3675/basis-core3670/partition.py"
BASE_SUPPORT="source-package/basis-core3692/basis-core3675/basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1"
ADDED=("mse_reduce_order_element","mse_reduce_order_cascade","mse_reduce_order_lane","mse_reduce_order_sum","mse_reduce_order_tensor")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input: "+str(path))
    return raw
def load(path,label):
    sp=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,raw):
    with Path(path).open("xb") as f:f.write(raw)
    need(read(path)==raw,"whole output readback")
    return pin(raw)
def inputs():
    locked=read(HERE/"source-lock.json");doc=json.loads(locked);need(doc["schema"]=="heptatorch.mse-sum-order.source-lock.v1","source lock schema")
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(doc["files"])|{"source-lock.json"},"complete focused source population")
    result={"source-lock.json":locked}
    for name,wanted in doc["files"].items():
        p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative source path")
        raw=read(HERE/p);need(pin(raw)==wanted,"whole fixed source: "+name);result[name]=raw
    return result
def body_inverse(before,after,record):
    need(pin(before)==record["original"] and pin(after)==record["derived"],"whole function inverse endpoints")
    f=before.decode()
    for e in record["edits"]:
        need(f.count(e["before"])==e["count"],"forward complete-body context")
        f=f.replace(e["before"],e["after"])
    need(f.encode()==after,"complete forward function")
    for e in reversed(record["edits"]):
        need(f.count(e["after"])==e["count"],"inverse complete-body context")
        f=f.replace(e["after"],e["before"])
    need(f.encode()==before,"every original function byte recovered")
def readonly_body(name,body,allowed):
    calls=set(re.findall(rb'"function":"([^"]+)"',body))
    need(calls=={n.encode() for n in allowed},"exact ordinary tensor-reading and F32 addition callees: "+name)
    need(not re.search(rb'"function":"(?:putw|put4|record|tnew|saved_create|so_[^"]+)"',body),"no additional ownership, allocation or Version writes: "+name)
def compose(parent,base_package,output):
    captured=inputs();original=read(parent);need(pin(original)==PARENT,"entire qualified common3692 parent")
    base_package=Path(base_package).resolve(strict=True);bmraw=read(base_package/"native-source-manifest.json");need(pin(bmraw)==BASE_MANIFEST,"whole original native source manifest")
    bmanifest=json.loads(bmraw);need(bmanifest["source"]==PARENT and bmanifest["functions"]==3692,"original manifest parent identity")
    base_inputs={"native-source-manifest.json":bmraw}
    base_modes={}
    for name,wanted in bmanifest["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"ordinary previous-source path")
        raw=read(base_package/rel);need(pin(raw)==wanted,"complete previous source input: "+name);base_inputs[name]=raw;base_modes[name]=stat.S_IMODE((base_package/rel).stat().st_mode)
    C=load(HERE/"basis-call-checker.py","mse_sum_calls");S=load(HERE/"basis-source-checker.py","mse_sum_source");A=load(HERE/"basis-ssa-slot-checker.py","mse_sum_ssa");B=load(HERE/"basis-dense-builder.py","mse_sum_dense")
    before=C.functions(original.decode());need(len(before)==3692 and not set(ADDED)&set(before),"complete old population and unused private names")
    for source in ("captured-parent-functions.json","captured-layout-functions.json"):
        c=json.loads(captured[source]);need(c["source"]["bytes"]==PARENT["bytes"] and c["source"]["sha256"]==PARENT["sha256"],"actual complete-parent capture")
        for name,item in c["functions"].items():
            need(before[name].encode()==item["body"].encode() and pin(before[name].encode())=={"bytes":item["bytes"],"sha256":item["sha256"]},"actual complete dependency body: "+name)
    inv=json.loads(captured["whole-body-inverses.json"])
    old_reduce=captured["basis-reduce.hepta"];new_reduce=captured["functions/mse_reduce_order_tensor.hepta"]
    old_tensor=captured["basis-mse3602_tensor.hepta"];new_tensor=captured["functions/mse3602_tensor.hepta"]
    body_inverse(old_reduce,new_reduce,inv["reduce"]);body_inverse(old_tensor,new_tensor,inv["tensor"])
    need(before["l1loss3595_reduce"].encode()==old_reduce and before["mse3602_tensor"].encode()==old_tensor,"exact live callees")
    additions=b"".join(captured["functions/"+n+".hepta"] for n in ADDED)
    need(original.count(old_tensor)==1,"one complete MSE entry")
    candidate=original.replace(old_tensor,new_tensor,1)+additions
    need(candidate.endswith(additions) and candidate[:-len(additions)].replace(new_tensor,old_tensor,1)==original,"whole previous source byte inverse")
    current=C.functions(candidate.decode())
    need(set(current)-set(before)==set(ADDED) and len(current)==3697 and {n for n in before if current[n]!=before[n]}=={"mse3602_tensor"},"five helpers and one MSE-only callee replacement")
    for n in ADDED:need(current[n].encode()==captured["functions/"+n+".hepta"],"whole private function")
    need(current["l1loss3595_reduce"]==before["l1loss3595_reduce"],"L1 complete body unchanged")
    rules={"mse_reduce_order_element":{"dptr","getw","tget"},"mse_reduce_order_cascade":{"native_softmax_exact_add","mse_reduce_order_element"},"mse_reduce_order_lane":{"native_softmax_exact_add","mse_reduce_order_element","mse_reduce_order_cascade"},"mse_reduce_order_sum":{"native_softmax_exact_add","mse_reduce_order_element","mse_reduce_order_lane"}}
    for n,allowed in rules.items():readonly_body(n,current[n].encode(),allowed)
    callers=[n for n,b in current.items() if '"function":"mse_reduce_order_tensor"' in b]
    need(callers==["mse3602_tensor"],"private sum only consumes MSE-produced squared tensor")
    need('"function":"is_dense"' in current["mse_reduce_order_tensor"] and '"function":"tget"' in current["mse_reduce_order_element"],"dense guard and original full tensor reads preserved")
    calls=C.check_calls(before,current);dense=B.parse_source(candidate)
    need(dense["functions"]==3697 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"full original strict parser")
    highest=0
    for name,body in current.items():
        S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"original SSA ceiling");highest=max(highest,slot)
    controls=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,AssertionError) as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupted source admitted: "+name)
    reject("duplicate_private_sum",lambda:B.parse_source(candidate+current["mse_reduce_order_sum"].encode()))
    wrong=dict(current);needle='call(entry_s,entry_node,entry_lane,entry_rows,entry_step,mso1) {"function":"mse_reduce_order_cascade"}'
    # Corrupt one complete function call without relying on register numbering.
    bad=re.sub(r'call\(([^)\n]*),[^,)\n]+\) \{"function":"mse_reduce_order_cascade"\}',r'call(\1) {"function":"mse_reduce_order_cascade"}',wrong["mse_reduce_order_lane"],count=1)
    need(bad!=wrong["mse_reduce_order_lane"],"real call-ABI corruption");wrong["mse_reduce_order_lane"]=bad
    reject("wrong_cascade_ABI",lambda:C.check_calls(before,wrong))
    missing=dict(current);del missing["mse_reduce_order_element"]
    reject("missing_checked_tensor_reader",lambda:C.check_calls(before,missing))
    changed_l1=dict(current);changed_l1["l1loss3595_reduce"]=changed_l1["l1loss3595_reduce"].replace('{"value":0}','{"value":1}',1)
    reject("unrelated_L1_change",lambda:need({n for n in before if changed_l1[n]!=before[n]}=={"mse3602_tensor"},"L1 and all other full original bodies must remain unchanged"))
    corrupt=current["mse_reduce_order_element"].encode().replace(b'"function":"tget"',b'"function":"putw"',1)
    reject("ownership_write_in_element_reader",lambda:readonly_body("mse_reduce_order_element",corrupt,rules["mse_reduce_order_element"]))
    output=Path(output);resolved=output.resolve()
    need(resolved!=HERE and HERE not in resolved.parents and resolved!=base_package and base_package not in resolved.parents,"independent output outside both source trees")
    output.mkdir(parents=True,exist_ok=False)
    save(output/"aggregate.hepta",candidate)
    partition_source=read(base_package/BASE_PARTITION)
    need(pin(partition_source)=={"bytes":8991,"sha256":"2e98c8ad87f5280a0a3baf21a3775e169d824f5be4c7adbdf36a8c64aa314267"},"entire original capacity planner")
    argv=list(sys.argv);stream=io.StringIO()
    sys.argv=[str(base_package/BASE_PARTITION),"--runtime",str(output/"aggregate.hepta"),"--rng",str(base_package/BASE_SUPPORT/"rng03.hepta"),"--owners",str(base_package/BASE_SUPPORT/"owners.hepta"),"--name","mse-sum-order3697","--prefix","msesum3697","--output",str(output/"partition")]
    try:
        with contextlib.redirect_stdout(stream):
            try:runpy.run_path(str(base_package/BASE_PARTITION),run_name="__main__")
            except SystemExit as end:need(end.code in (None,0),"whole original partition exit0")
    finally:sys.argv=argv
    partition_raw=read(output/"partition/partition.json");partition=json.loads(partition_raw);cap=partition["partition_capacity"]
    need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["source_sha256"]==pin(candidate)["sha256"] and
         cap["status"]=="PASS_SOURCE_ONLY" and cap["source"]==pin(candidate) and cap["functions"]==3697 and
         cap["global_patch_capacity"]==32768 and cap["external_call_sites"]<=32768 and cap["units"]<=64 and
         cap["complete_original_partition_source_inverse"] and cap["all_original_unit_limits_preserved"] and
         cap["whole_aggregate_bytes_unchanged"] and cap["all_complete_function_bodies_unchanged"] and
         cap["original_topological_order_unchanged"] and cap["unchanged_support_sources"] and
         cap["partition_derivation"]["complete_original_file_inverse"] and
         cap["partition_derivation"]["original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved"] and
         cap["partition_derivation"]["all_original_limits_preserved"] and not cap["numerical_qualification_granted"],
         "complete original partition and every original capacity")
    for name,raw in captured.items():need(read(HERE/name)==raw,"whole focused source reread: "+name)
    for name,raw in base_inputs.items():
        need(read(base_package/name)==raw,"whole previous source reread: "+name)
        if name in base_modes:need(stat.S_IMODE((base_package/name).stat().st_mode)==base_modes[name],"actual previous source mode unchanged")
    need(read(parent)==original and read(output/"aggregate.hepta")==candidate,"whole parent and successor reread")
    proof={"schema":"heptatorch.mse-sum-order3697.complete-source.v1","status":"PASS_COMPLETE_MSE_SUM_ORDER_SOURCE_ONLY",
      "parent":PARENT,"source":pin(candidate),"functions":3697,"changed_functions":["mse3602_tensor"],"added_functions":list(ADDED),
      "unchanged_previous_functions":3691,"whole_previous_source_byte_inverse":True,"complete_private_reducer_inverse":inv["reduce"],
      "complete_MSE_callee_inverse":inv["tensor"],"L1_all_original_bytes_unchanged":True,"all_Adam_Saved_gradient_Version_bodies_unchanged":True,
      "complete_original_call_ABI_and_DAG":calls,"dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},
      "highest_SSA_slot":highest,"original_SSA_ceiling":2047,"original_max_block_arguments":16,
      "complete_original_partition_report":partition,"partition_report_identity":pin(partition_raw),"partition_stdout":stream.getvalue(),
      "negative_controls":controls,"all_inputs_unchanged":True,"source_inputs":{n:pin(v) for n,v in sorted(captured.items())},
      "complete_previous_source_manifest":BASE_MANIFEST,"previous_source_input_count":len(base_inputs),
      "previous_source_inputs":{n:dict(pin(v),physical_mode=oct(base_modes.get(n,stat.S_IMODE((base_package/n).stat().st_mode)))) for n,v in sorted(base_inputs.items())},
      "private_reduction_domain":{"dense_intermediate_guard":"complete existing is_dense","loads":"original tget after dense physical-to-logical index conversion","dtype":"F32 only under original valid_f32","scalar_width":1,"AVX2_vector_width":8,"ilp_factor":4,"cascade_levels":4,"minimum_cascade_step":16,"tail_before_vector_lanes":True,"non_dense_original_fallback_preserved":True},
      "native_compilation_executed":False,"Torch_reference_executed":False,"numerical_qualification_transferred":False,
      "old_same_parent63_FAIL_four_words_preserved":True,"old_full35_status":"OPEN"}
    save(output/"source-admission.json",encode(proof))
    return candidate,proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--base-package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    raw,p=compose(a.parent,a.base_package,a.output)
    print(json.dumps({"status":p["status"],"source":pin(raw),"functions":p["functions"],"source_proof":pin(read(a.output/"source-admission.json")),"units":p["complete_original_partition_report"]["partition_capacity"]["units"],"external_call_sites":p["complete_original_partition_report"]["partition_capacity"]["external_call_sites"],"limit":32768,"negative_controls":len(p["negative_controls"])}),flush=True)
if __name__=="__main__":main()
