#!/usr/bin/env python3
"""Map legitimate storage holes to no leaf contribution after the unchanged complete leaf admission."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT_BYTES=9461791
PARENT_SHA256="757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5"
SOURCE_BYTES=9470918
SOURCE_SHA256="c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556"
KERNEL_SHA256="5088a203fa35831a4cf477cb546df3ccf5a48bc7ea8ee984798c17bf6cf6c405"
CHECKER_SHA256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
NAME="leaflayout2849_scatter"
ALIAS="holeleaf2894_previous_scatter"
EDITS=[
  {
    "before": "  jump loop(geometry_s,geometry_view,geometry_seed,geometry_output,geometry_plan,geometry_delta,v31,v32,v33,geometry_seed_count,v34)",
    "after": "  hole_output_ptr:u64 = call(geometry_s,geometry_output) {\"function\":\"dptr\"}\n  hole_count_field:u64 = const() {\"value\":8}\n  hole_count_address:u64 = int.add.wrap(hole_output_ptr,hole_count_field)\n  hole_count:u64 = call(geometry_s,hole_count_address) {\"function\":\"getw\"}\n  hole_zero:u64 = const() {\"value\":0}\n  hole_origin:u64 = call(geometry_s,geometry_plan,hole_zero,hole_count) {\"function\":\"leaflayout2849_decode\"}\n  hole_one:u64 = const() {\"value\":1}\n  hole_origin_valid:bool = compare.eq(hole_origin,hole_one)\n  branch hole_origin_valid loop(geometry_s,geometry_view,geometry_seed,geometry_output,geometry_plan,geometry_delta,v31,v32,v33,geometry_seed_count,v34) no()"
  },
  {
    "before": "  branch v58 load(decode_s,decode_view,decode_seed,decode_output,decode_plan,decode_delta,decode_view_available,decode_injective,decode_dtype,decode_count,decode_index,decode_seed_offset,v56) no()",
    "after": "  branch v58 load(decode_s,decode_view,decode_seed,decode_output,decode_plan,decode_delta,decode_view_available,decode_injective,decode_dtype,decode_count,decode_index,decode_seed_offset,v56) next(decode_s,decode_view,decode_seed,decode_output,decode_plan,decode_delta,decode_view_available,decode_injective,decode_dtype,decode_count,decode_index)"
  }
]
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode("ascii")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(text,count):
    matches=list(FUNCTION.finditer(text));result={m[1]:m[0]for m in matches}
    need(len(matches)==len(result)==len(re.findall(r"^fn ",text,re.M))==count,"complete unique function population")
    return result
def rename(body,before,after):
    old="fn "+before+"(";new="fn "+after+"("
    need(body.startswith(old)and body.count(old)==1,"whole declaration rename")
    return body.replace(old,new,1)
def replace(text,before,after):
    need(before!=after and text.count(before)==1,"unique complete substitution")
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,"complete substitution inverse")
    return result
def graph(functions):
    edges={name:set(CALL.findall(body))for name,body in functions.items()};seen=set();active=set()
    def visit(name):
        need(name not in active,"acyclic whole native graph")
        if name in seen:return
        active.add(name)
        for target in sorted(edges[name]&functions.keys()):visit(target)
        active.remove(name);seen.add(name)
    for name in sorted(functions):visit(name)
    return set().union(*edges.values())-functions.keys()
def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"whole frozen actual2894 source")
    source=raw.decode("ascii");original=bodies(source,2894)
    kernel_path=Path(__file__).with_name("kernels.hepta");kernel_raw=kernel_path.read_bytes()
    need(pin(kernel_raw)["sha256"]==KERNEL_SHA256,"whole exact authored scatter")
    kernels=bodies(kernel_raw.decode("ascii"),1)
    need(set(kernels)=={NAME} and FUNCTION.sub("",kernel_raw.decode("ascii"))=="","only one complete explicit HIA body")
    derived=original[NAME]
    for edit in EDITS:derived=replace(derived,edit["before"],edit["after"])
    need(derived==kernels[NAME],"exact two guarded control-flow edits and no other original-body change")
    body_inverse=derived
    for edit in reversed(EDITS):body_inverse=replace(body_inverse,edit["after"],edit["before"])
    need(body_inverse==original[NAME],"whole original scatter byte inverse")
    need(ALIAS not in original,"fresh complete original-body alias")
    preserved=rename(original[NAME],NAME,ALIAS)
    combined=replace(source,original[NAME],derived)+preserved
    need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),"whole frozen successor source")
    current=bodies(combined,2895)
    need(set(current)==set(original)|{ALIAS} and FUNCTION.sub("",combined)==FUNCTION.sub("",source),"whole function set and unchanged top-level bytes")
    inverse=replace(combined[:-len(preserved)],current[NAME],rename(current[ALIAS],ALIAS,NAME))
    need(inverse.encode("ascii")==raw,"independent entire exact2894 parent byte inverse")
    need(all(current[name]==body for name,body in original.items()if name!=NAME),"all2893 untouched original functions")
    need(graph(current)==graph(original),"complete acyclic graph and unchanged external symbols")
    arities={name:(len(signature.split(","))if(signature:=re.match(r"^fn [^(]+\(([^)]*)\)",body)[1])else 0)for name,body in current.items()}
    calls=0
    for name in (NAME,ALIAS):
        for arguments,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(arguments.split(","))if arguments else 0)==arities[target],"complete changed/alias call arity");calls+=1
    checker_path=Path(__file__).with_name("basis-source-checker.py");checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)["sha256"]==CHECKER_SHA256,"whole original SSA/block checker")
    spec=importlib.util.spec_from_file_location("holeleaf_complete_original_checker",checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in current.items():checker.check_function(name,body.encode("ascii"))
    protected=["leaflayout2849_admit","leaflayout2849_geometry","leaflayout2849_available","leaflayout2849_view_span",
        "leaflayout2849_view_domain","leaflayout2849_plan","leaflayout2849_decode","leaflayout2849_allocate","leaflayout2849_tensor",
        "interleaf2876_previous_decode","interleaf2876_decode","trileaf2885_decode","trileaf2885_pair_decode",
        "rankn_checked_linear_offset","typed_load","typed_store","rankn_as_strided_vjp_overlap_add","multizero2831_stages",
        "typedclone2711_identity_gradient","typed_autograd217_accumulate","typedclone2711_retained_fill",
        "hold_release","finish_command","tensor_row_release"]
    need(all(current[name]==original[name]for name in protected),"entire original geometry/Storage/typed arithmetic/Version/Owner paths")
    need(set(CALL.findall(derived))==set(CALL.findall(original[NAME])),"no new direct allocator, writer, collection or public lookup target")
    need(parent.read_bytes()==raw and kernel_path.read_bytes()==kernel_raw and checker_path.read_bytes()==checker_raw,"all entire producer inputs unchanged")
    report=dict(schema="heptatorch.typed-leaf-hole2895.source.v1",status="PASS_COMPLETE_ACTUAL2894_SOURCE_INVERSE_ONLY",
        parent=pin(raw),source=pin(combined),parent_functions=2894,functions=2895,changed_functions=[NAME],added_functions=[ALIAS],
        unchanged_parent_functions=2893,complete_parent_source_inverse=True,complete_original_public_function_aliases={NAME:ALIAS},
        complete_top_level_nonfunction_bytes_unchanged=True,kernels=pin(kernel_raw),source_checker=pin(checker_raw),
        exact_two_body_edits=EDITS,complete_original_body_inverse=True,all_function_SSA_and_block_arities_checked=True,
        new_internal_call_arities_checked=calls,native_call_graph_acyclic=True,no_new_external_calls=True,
        complete_unchanged_primitives={name:pin(original[name])for name in protected},
        semantic_change="A legal as_strided output address inside the original Storage but invisible in the injective leaf contributes to no logical leaf gradient.",
        fixed_Torch_source="pytorch/pytorch@d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:torch/csrc/autograd/FunctionsManual.cpp:as_strided_backward",
        origin_witness="Nonempty scatter first requires unchanged decode(plan,0,output_count)==1.",
        plan_integrity_precondition="The original complete leaf admission, exact injectivity predicate, private plan constructor and unchanged stages produce the plan; origin decode is an additional witness, not a standalone arbitrary-memory validator.",
        visibility="Both original complete view and seed checked_linear_offset calls still succeed before decode. decode0 for an invisible physical address takes the unchanged next loop edge without load/store.",
        preserved_visible_path="All visible loads, duplicate-coordinate accumulation order, typed stores, bounds and Version/retain/clear/release paths remain byte-identical.",
        empty_path_unchanged=True,no_new_allocation_or_storage_capacity=True,no_new_division_or_modulo=True,
        original_saved_plan_hold_release_unchanged=True,host_transaction_rollback_still_required_on_original_failure=True,
        excluded_scope="No new overlapping input-leaf or more-than-three interleaved-axis admission; view offset before base remains outside this selected implementation.",
        native_executed=False,Torch_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode("ascii"),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(raw);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in ("status","functions","source")}),flush=True)
if __name__=="__main__":main()

