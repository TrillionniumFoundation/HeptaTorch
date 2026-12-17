#!/usr/bin/env python3
"""Compose a reversible native F64 rank-N nonleaf partial-backward extension."""
import argparse,ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10759185,sha256="727df5263050ec299956620eca9e93886770858b26c3e236bd3c91cbffad65f4")
CHANGED={"partial_command"}
PROTECTED=("command","command_argument","unary","int64mm2962_publish","public_node","valid",
 "gradient_assign","gradient_object_command","rankn_previous_public_node","rankn_previous_valid",
 "ranknf64prefix_contains","u1524_rankn_fill_admit","u1524_rankn_fill_lookup",
 "partial_parent","partial_push","partial_pop","history_order","history_key_less","retained_row",
 "ranknmmad3128_backward","ranknf64suffix_backward","ranknf64suffix_preflight",
 "ranknf64suffix_local","ranknf64suffix_basic","ranknf64suffix_geometry","ranknf64suffix_step",
 "ranknf64suffix_make","ranknf64suffix_forward","ranknf64suffix_forward_word",
 "ranknmmad3128_node","ranknmmad3128_leaf","ranknmmad3128_plain","ranknmmad3128_basic",
 "ranknmmad3128_geometry","ranknmmad3128_make","ranknmmad3128_tensor",
 "ranknmmad3128_contribution","ranknmmad3128_contract","ranknmmad3128_accumulate",
 "ranknmmad3128_accumulate_pair","ranknmmad3128_accumulate_fill","ranknmmad3128_record",
 "ranknmmad3128_record_body","ranknmmad3128_saved_side","ranknmmad3128_binding",
 "rankn_f64_unary_command","f64ad_precise_tanh_word","f64ad_vjp_word",
 "graph_saved_check","release_backward_saved_body","finish_command","tensor_row_release",
 "graph_collect_since","stridedchain2414_incoming_valid","so_audit","f64_dtype_audit",
 "rankn_geometry_hold_valid","rankn_created_result")
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(name):
    p=HERE/name;s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    index_raw=(HERE/"source-index.json").read_bytes();index=json.loads(index_raw)
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(index["files"])|{"source-index.json"},"complete source inventory")
    for name,wanted in index["files"].items():
        raw=(HERE/name).read_bytes();need(pin(raw)==wanted,"whole producer input "+name)
        if name.endswith(".py"):ast.parse(raw,filename=str(HERE/name))
    C,S,B,E=(load(n) for n in ("basis-call-checker.py","basis-source-checker.py","basis-hia-dsl.py","emit.py"))
    parent=C.read(a.parent);need(pin(parent)==PARENT,"whole exact3268 parent")
    old=C.functions(parent.decode());need(len(old)==3268 and E.PREFIX not in parent.decode(),"complete parent census")
    new,replaced,inverses=E.emit(B,old)
    need(len(new)==15 and set(replaced)==CHANGED,"exact nonleaf partial58 extension surface")
    current={**old,**new,**replaced}
    for name,body in {**new,**replaced}.items():S.check_function(name,body.encode())
    dependencies=C.check_calls(old,current);source=parent.decode()
    for name,body in replaced.items():
        need(source.count(old[name])==1,"whole unique original "+name);source=source.replace(old[name],body,1)
    appended="".join(new.values());source+=appended
    need(C.functions(source)==current,"complete generated source equals checked map")
    inverse=source[:-len(appended)]
    for name,body in replaced.items():
        need(inverse.count(body)==1,"whole replacement inverse "+name);inverse=inverse.replace(body,old[name],1)
    need(inverse.encode()==parent,"every byte of complete3268 parent recovered")
    for name in set(old)-set(replaced):need(current[name]==old[name],"all untouched old function bytes")
    for name in PROTECTED:need(current[name]==old[name],"protected complete body "+name)
    for name,wanted in index["files"].items():need(pin(C.read(HERE/name))==wanted,"whole producer reread "+name)
    need(C.read(a.parent)==parent and (HERE/"source-index.json").read_bytes()==index_raw,"whole parent and index unchanged")
    a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_text(source)
    (a.output/"complete-delta.hepta").write_text("".join(replaced.values())+appended)
    report=dict(schema="heptatorch.rankn-f64-nonleaf-partial.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),functions=len(current),added=sorted(new),changed=sorted(replaced),
        complete_parent_inverse=True,untouched_functions=len(old)-len(replaced),
        complete_specialization_and_wrapper_inverses=inverses,all_new_and_changed_SSA_checked=True,
        all_call_arities_and_DAG_checked=True,external_calls=dependencies,source_inputs=index,source_index=pin(index_raw),
        protected_function_pins={n:pin(old[n]) for n in PROTECTED},
        scope="Partial58 for exact frozen3268 F64 rank5..64 nonleaf family: unary prefixes/suffixes and bounded two-matmul graphs; original ready priority and actual per-node failure commits; active retain_grad refused before VJP",
        matmul_parent_acceptance_extended=False,full_graph_qualification_inherited=False,
        ordinary57_unchanged=True,original_ready_heap_and_history_priority_reused=True,
        per_edge_dependency_counts=True,shared_contributions_merged_before_node_VJP=True,
        partial_runtime6_and10_keep_prior_node_commits=True,active_retain_grad_explicitly_refused=True,
        all_math_kernels_unchanged=True,all_Saved_and_Owner_primitives_unchanged=True,
        partial58_original_fallback_unchanged=True,partial58_new_nonleaf_domain_implemented=True,
        fill_original_fallback_unchanged=True,fill_lookup_original_fallback_unchanged=True,fill_new_prefix_domain_explicitly_refused=True,opcode92_implementation_unchanged=True,
        native_built=False,native_executed=False,numerical_qualified=False,full_pytorch_rewrite_complete=False)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed","untouched_functions","native_executed")}),flush=True)
    return 0
if __name__=="__main__":raise SystemExit(main())
