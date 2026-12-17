#!/usr/bin/env python3
"""Extend actual2885 with exact bounded three-active-axis nonoverlap leaf mapping."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path

PARENT_BYTES=9417336
PARENT_SHA256='68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071'
SOURCE_BYTES=9461791
SOURCE_SHA256='757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5'
KERNEL_SHA256='940bd3a6d39478f8383dc209c678ace385f7b863112fd6a8d6c22e4ac7dbd5d8'
CHECKER_SHA256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
PUBLIC=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
HELPERS=['trileaf2885_unique','trileaf2885_geometry','trileaf2885_axis',
         'trileaf2885_plan','trileaf2885_pair_decode','trileaf2885_decode']
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode('ascii')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(text,count):
    matches=list(FUNCTION.finditer(text));result={m[1]:m[0]for m in matches}
    need(len(matches)==len(result)==len(re.findall(r'^fn ',text,re.M))==count,'complete unique function population')
    return result
def rename(body,before,after):
    a='fn '+before+'(';b='fn '+after+'('
    need(body.startswith(a)and body.count(a)==1,'whole declaration rename')
    return body.replace(a,b,1)
def replace(text,before,after):
    need(before!=after and text.count(before)==1,'exact unique complete substitution')
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,'whole complete substitution inverse')
    return result
def graph(functions):
    edges={name:set(CALL.findall(body))for name,body in functions.items()};seen=set();active=set()
    def visit(name):
        need(name not in active,'acyclic complete native graph')
        if name in seen:return
        active.add(name)
        for target in sorted(edges[name]&functions.keys()):visit(target)
        active.remove(name);seen.add(name)
    for name in sorted(functions):visit(name)
    return set().union(*edges.values())-functions.keys()
def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'whole exact frozen actual2885 source')
    source=raw.decode('ascii');original=bodies(source,2885)
    kernel_path=Path(__file__).with_name('kernels.hepta');kernel_raw=kernel_path.read_bytes()
    need(pin(kernel_raw)['sha256']==KERNEL_SHA256,'complete frozen authored three-active-axis HIA bodies')
    kernels=bodies(kernel_raw.decode('ascii'),9)
    need(set(kernels)==set(PUBLIC+HELPERS)and FUNCTION.sub('',kernel_raw.decode('ascii'))=='','only nine complete explicit HIA bodies')
    changed={name:kernels[name]for name in PUBLIC};added={name:kernels[name]for name in HELPERS}
    aliases={name:'trileaf2885_previous_'+name.removeprefix('leaflayout2849_')for name in PUBLIC}
    for name,alias in aliases.items():
        need(alias not in original and alias not in added,'fresh whole original-body alias')
        added[alias]=rename(original[name],name,alias)
    need(not(set(added)&set(original))and len(added)==9,'exact six helpers plus three full old-body aliases')
    combined=source
    for name in PUBLIC:combined=replace(combined,original[name],changed[name])
    suffix=''.join(added.values());combined+=suffix
    need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),'whole frozen successor source identity')
    current=bodies(combined,2894)
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original top-level nonfunction bytes unchanged')
    need(set(current)==set(original)|set(added),'whole exact successor function population')
    inverse=combined[:-len(suffix)]
    for name in reversed(PUBLIC):
        preserved=rename(current[aliases[name]],aliases[name],name)
        need(preserved==original[name],'whole preserved original body '+name)
        inverse=replace(inverse,current[name],preserved)
    need(inverse.encode('ascii')==raw,'independent entire exact2885 parent byte inverse')
    need(all(current[name]==body for name,body in original.items()if name not in changed),'all2882 untouched parent functions')
    need(graph(current)==graph(original),'entire acyclic graph with identical external symbol population')
    arities={name:(len(signature.split(','))if(signature:=re.match(r'^fn [^(]+\(([^)]*)\)',body)[1])else 0)
             for name,body in current.items()};calls=0
    for name in set(changed)|set(added):
        for arguments,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(arguments.split(','))if arguments else 0)==arities[target],'complete new call arity '+name+' -> '+target);calls+=1
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']==CHECKER_SHA256,'whole exact original SSA/block checker')
    spec=importlib.util.spec_from_file_location('trileaf_complete_original_source_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in current.items():checker.check_function(name,body.encode('ascii'))
    need(parent.read_bytes()==raw and kernel_path.read_bytes()==kernel_raw and checker_path.read_bytes()==checker_raw,
         'every complete producer input unchanged')
    protected=['typedclone2711_leaf_valid','typedclone2711_identity_gradient','typed_autograd217_backward',
        'typed_autograd217_accumulate','typedclone2711_retained_fill','leafversion2873_initial','leaflayout2849_allocate',
        'leaflayout2849_dense','leaflayout2849_tensor','leaflayout2849_scatter','typed_autograd217_gradient_structure',
        'typedclone2711_leaf_structure','rankn_make_descriptor','rankn_checked_linear_offset','multizero2831_stages',
        'rankn_as_strided_vjp_overlap_add','hold_release','finish_command','tensor_row_release',
        'interleaf2876_gcd','interleaf2876_inverse','interleaf2876_geometry','interleaf2876_axis',
        'interleaf2876_plan','interleaf2876_decode']
    need(all(current[name]==original[name]for name in protected),'every original arithmetic/Version/allocation/Owner and two-axis primitive unchanged')
    readonly=['trileaf2885_unique','trileaf2885_geometry','trileaf2885_axis','trileaf2885_pair_decode','trileaf2885_decode']
    forbidden={'alloc','putw','put4','typed_store','memory_fill','hold_release','bump_version'}
    need(all(not(set(CALL.findall(current[name]))&forbidden)for name in readonly),'new predicates/decode have no direct allocator or state writer calls')
    need(set(CALL.findall(current['trileaf2885_unique']))=={'interleaf2876_gcd','interleaf2876_inverse'},'complete pure injectivity helper call population')
    need(not CALL.findall(current['trileaf2885_pair_decode']),'complete pure plane decoder has no calls or Owner access')
    need(current['trileaf2885_plan'].count('"function":"alloc"')==1,'exact single private plan allocation site')
    report=dict(schema='heptatorch.typed-leaf-three-axis2894.source.v1',
        status='PASS_COMPLETE_ACTUAL2885_SOURCE_INVERSE_ONLY',parent=pin(raw),source=pin(combined),
        parent_functions=2885,functions=2894,changed_functions=PUBLIC,added_functions=list(added),
        unchanged_parent_functions=2882,complete_parent_source_inverse=True,complete_original_public_function_aliases=aliases,
        complete_top_level_nonfunction_bytes_unchanged=True,kernels=pin(kernel_raw),source_checker=pin(checker_raw),
        all_function_SSA_and_block_arities_checked=True,new_internal_call_arities_checked=calls,
        native_call_graph_acyclic=True,no_new_external_calls=True,
        complete_unchanged_primitives={name:pin(original[name])for name in protected},
        new_leaf_domain='Half/BF16; rank<=64; count<=262144; exactly three nonsingleton positive-stride axes; positive sizes; entire actual Storage span; exact injectivity',
        remaining_excluded_domain='Overlapping input leaves and interleaved inputs with more than three active axes that fail the complete original sufficient predicate',
        collision_theorem='Choose the smallest third extent k. Pair injectivity is exact gcd criterion. For each d=1..k-1, solve a*x+b*y=c*d with signed bounds |x|<=m-1, |y|<=n-1 by bounded arithmetic progression after u=x+(m-1),v=y+(n-1). Any solution rejects the leaf.',
        shifted_collision=dict(T='c*d+a*(m-1)+b*(n-1)',g='gcd(a,b)',B='b/g after orienting m<=B',
            divisibility='T%g must be zero before quotient/residue',
            lower='0 when T<=2*(n-1)*b, otherwise ceil((T-2*(n-1)*b)/a) with branch before unsigned subtraction',
            upper='min(2*(m-1),T//a)',residue='((T/g)*inverse(a/g modulo B)) modulo B',
            first='L+((residue+B-(L%B))%B), only after L<=U',collision='first<=U'),
        plan=dict(bytes=128,marker=66,fields=['tag','a','m','u','b','n','v','c','k','w','g','B','inverse','available','count','reserved0'],
            modular_inverse_computed_once_per_plan=True,smallest_extent_at_most=64,injectivity_difference_checks_max=63,
            decode_plane_checks_per_element_max=64,decode_plane_checks_per_full_count_max=16777216,
            original_two_axis_marker65_route_unchanged=True,original_rank_markers_through64_unchanged=True,
            creation_predicate_allocates=False,decode_writes_Owner=False,
            original_success_saved_hold_release_unchanged=True,no_intermediate_graph_collection=True,
            allocation_or_later_failure_requires_original_host_shadow_transaction_rollback=True),
        integer_bounds=dict(available_elements_max=536870912,complete_span_strictly_less_than_available=True,
            logical_elements_max=262144,rank_max=64,active_extents_before_product_max=262144,
            complete_three_extent_product_before_capacity_check_at_most_2_pow=54,
            complete_three_span_sum_before_span_check_strictly_less_than_2_pow=49,
            shifted_T_strictly_less_than_2_pow=29,twice_pair_span_and_positive_ceil_numerator_strictly_less_than_2_pow=30,
            modular_products_and_pre_guard_coordinate_products_strictly_less_than_2_pow=58,
            accepted_coordinate_stride_product_strictly_less_than_2_pow=47,
            each_output_weight_product_strictly_less_than_2_pow=36,three_output_weight_sum_strictly_less_than_2_pow=38,
            all_modulo_and_division_positive_denominators_guarded=True,B_at_least2_before_inverse=True,
            all_minimum_axis_and_pair_permutations_carry_original_output_weights=True),
        original_sorted_stride_two_axis_empty_arithmetic_Version_and_Owner_paths_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['status','functions','source']}))
if __name__=='__main__':main()
