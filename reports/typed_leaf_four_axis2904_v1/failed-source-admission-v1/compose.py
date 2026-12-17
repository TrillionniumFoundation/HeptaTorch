#!/usr/bin/env python3
"""Compose exact actual2895 with bounded four-active-axis leaf geometry and decoding."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path

PARENT_BYTES=9470918
PARENT_SHA256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'
SOURCE_BYTES=9536677
SOURCE_SHA256='07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6'
KERNEL_SHA256='660d43722de5e2f3f699562df961b634eb638645c297af14d21cd70db8bc68d5'
GENERATOR_SHA256='1d19c94fb56999e44a423a05a864deeef5096680b635467a64dac94e9d7f8cb9'
EMITTER_SHA256='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
CHECKER_SHA256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
PUBLIC=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
HELPERS=['quadleaf2895_pair_collision','quadleaf2895_unique','quadleaf2895_geometry',
         'quadleaf2895_axis','quadleaf2895_plan','quadleaf2895_decode']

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
def imported(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'whole exact frozen actual2895 source')
    source=raw.decode('ascii');original=bodies(source,2895)
    here=Path(__file__).resolve().parent
    paths={name:here/name for name in ['kernels.hepta','generate.py','basis-hia-emitter.py','basis-source-checker.py']}
    before={name:path.read_bytes()for name,path in paths.items()}
    fixed={'kernels.hepta':KERNEL_SHA256,'generate.py':GENERATOR_SHA256,
           'basis-hia-emitter.py':EMITTER_SHA256,'basis-source-checker.py':CHECKER_SHA256}
    need(all(pin(before[name])['sha256']==digest for name,digest in fixed.items()),'all complete kernel/generator/emitter/checker source pins')
    kernel_raw=before['kernels.hepta']
    generated=imported(paths['generate.py'],'quadleaf_complete_frozen_emitter').emit()
    need(generated==kernel_raw,'independent complete kernel regeneration from exact generator and complete original emitter')
    kernels=bodies(kernel_raw.decode('ascii'),9)
    need(set(kernels)==set(PUBLIC+HELPERS)and FUNCTION.sub('',kernel_raw.decode('ascii'))=='',
         'only nine complete explicit authored HIA bodies')
    changed={name:kernels[name]for name in PUBLIC};added={name:kernels[name]for name in HELPERS}
    aliases={name:'quadleaf2895_previous_'+name.removeprefix('leaflayout2849_')for name in PUBLIC}
    for name,alias in aliases.items():
        need(alias not in original and alias not in added,'fresh full original-body alias')
        added[alias]=rename(original[name],name,alias)
    need(not(set(added)&set(original))and len(added)==9,'exact six helpers and three complete original-body aliases')
    combined=source
    for name in PUBLIC:combined=replace(combined,original[name],changed[name])
    suffix=''.join(added.values());combined+=suffix
    need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),'whole frozen successor source identity')
    current=bodies(combined,2904)
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original top-level nonfunction bytes unchanged')
    need(set(current)==set(original)|set(added),'complete exact successor function population')
    inverse=combined[:-len(suffix)]
    for name in reversed(PUBLIC):
        preserved=rename(current[aliases[name]],aliases[name],name)
        need(preserved==original[name],'complete preserved original body '+name)
        inverse=replace(inverse,current[name],preserved)
    need(inverse.encode('ascii')==raw,'independent entire exact2895 parent byte inverse')
    need(all(current[name]==body for name,body in original.items()if name not in changed),'all2892 untouched original functions')
    need(graph(current)==graph(original),'entire acyclic graph with identical external symbols')
    arities={name:(len(signature.split(','))if(signature:=re.match(r'^fn [^(]+\(([^)]*)\)',body)[1])else 0)
             for name,body in current.items()};calls=0
    for name in set(changed)|set(added):
        for arguments,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(arguments.split(','))if arguments else 0)==arities[target],
                     'complete new call arity '+name+' -> '+target);calls+=1
    checker=imported(paths['basis-source-checker.py'],'quadleaf_complete_original_source_checker')
    for name,body in current.items():checker.check_function(name,body.encode('ascii'))
    need(parent.read_bytes()==raw and all(path.read_bytes()==before[name]for name,path in paths.items()),
         'every complete producer input unchanged')
    protected=['typedclone2711_leaf_valid','typedclone2711_identity_gradient','typed_autograd217_backward',
        'typed_autograd217_accumulate','typedclone2711_retained_fill','leafversion2873_initial','leaflayout2849_allocate',
        'leaflayout2849_dense','leaflayout2849_tensor','leaflayout2849_scatter','leafhole2894_previous_scatter',
        'typed_autograd217_gradient_structure','typedclone2711_leaf_structure','rankn_make_descriptor',
        'rankn_checked_linear_offset','multizero2831_stages','rankn_as_strided_vjp_overlap_add',
        'hold_release','finish_command','tensor_row_release',
        'interleaf2876_gcd','interleaf2876_inverse','interleaf2876_geometry','interleaf2876_axis',
        'interleaf2876_plan','interleaf2876_decode','trileaf2885_unique','trileaf2885_geometry',
        'trileaf2885_axis','trileaf2885_plan','trileaf2885_pair_decode','trileaf2885_decode']
    need(all(current[name]==original[name]for name in protected),'all original arithmetic/Version/allocation/Owner and prior mapping primitives unchanged')
    readonly=[name for name in HELPERS if name!='quadleaf2895_plan']
    forbidden={'alloc','putw','put4','typed_store','memory_fill','hold_release','bump_version'}
    need(all(not(set(CALL.findall(current[name]))&forbidden)for name in readonly),
         'new predicates and decoder have no direct allocator or state writer calls')
    need(not CALL.findall(current['quadleaf2895_pair_collision']),'pure pair collision solver has no calls or Owner access')
    need(set(CALL.findall(current['quadleaf2895_unique']))=={'interleaf2876_gcd','interleaf2876_inverse','quadleaf2895_pair_collision'},
         'complete pure injectivity call population')
    need(current['quadleaf2895_plan'].count('"function":"alloc"')==1,'one private plan allocation site')
    report=dict(schema='heptatorch.typed-leaf-four-axis2904.source.v1',
        status='PASS_COMPLETE_ACTUAL2895_SOURCE_INVERSE_ONLY',parent=pin(raw),source=pin(combined),
        parent_functions=2895,functions=2904,changed_functions=PUBLIC,added_functions=list(added),
        unchanged_parent_functions=2892,complete_parent_source_inverse=True,complete_original_public_function_aliases=aliases,
        complete_top_level_nonfunction_bytes_unchanged=True,kernels=pin(kernel_raw),generator=pin(before['generate.py']),
        emitter=pin(before['basis-hia-emitter.py']),source_checker=pin(before['basis-source-checker.py']),
        entire_kernel_regenerated=True,all_function_SSA_and_block_arities_checked=True,
        new_internal_call_arities_checked=calls,native_call_graph_acyclic=True,no_new_external_calls=True,
        complete_unchanged_primitives={name:pin(original[name])for name in protected},
        new_leaf_domain='Half/BF16; rank<=64; positive count<=262144; exactly four nonsingleton positive-stride axes; positive sizes; complete actual Storage span; exact injectivity',
        remaining_excluded_domain='Overlapping input leaves and interleaved inputs with more than four active axes that fail every complete original predicate',
        collision_theorem='Sort all extent/stride/output-weight triples. Choose the two smallest extents k,l and orient the remaining exact-injective pair m<=b/g. Enumerate delta_w=0 with delta_z>0, then delta_w>0 with both signs of delta_z. Solve the bounded pair difference equation for abs(c*delta_z+d*delta_w), including zero.',
        shifted_collision=dict(T='a*(m-1)+b*(n-1)+abs(c*delta_z+d*delta_w)',
            signed_difference_domain='delta_w=0 and 1<=delta_z<=k-1, or 1<=delta_w<=l-1 and -(k-1)<=delta_z<=k-1',
            R_zero_is_collision=True,g='gcd(a,b)',B='b/g after orienting m<=B',
            divisibility='T%g must equal zero before quotient and residue',
            lower='0 if T<=2*(n-1)*b; otherwise ceil((T-2*(n-1)*b)/a), branching before unsigned subtraction',
            upper='min(2*(m-1),T//a)',residue='((T/g)*inverse(a/g modulo B)) modulo B',
            first='L+((residue+B-(L%B))%B), after rejecting L>U',collision='first<=U'),
        plan=dict(bytes=160,marker=67,
            fields=['tag','a','m','u','b','n','v','c','k','w','d','l','t','g','mod','inverse','available','count','reserved0','reserved1'],
            modular_inverse_computed_once_per_plan=True,two_smallest_extent_product_max=512,
            injectivity_difference_checks_strictly_less_than=1024,decode_plane_checks_per_element_max=512,
            decode_plane_checks_per_full_count_max=134217728,
            original_markers_0_through_66_route_unchanged=True,creation_predicate_allocates=False,decoder_writes_Owner=False,
            decoder_requires_complete_internal_plan_construction=True,arbitrary_corrupted_private_plan_validation_claimed=False,
            original_success_saved_hold_release_unchanged=True,no_intermediate_graph_collection=True,
            allocation_or_later_failure_requires_original_host_shadow_transaction_rollback=True),
        integer_bounds=dict(available_elements_max=536870912,complete_span_strictly_less_than_available=True,
            logical_elements_max=262144,rank_max=64,
            all_four_extent_products_sequentially_division_guarded_before_multiplication=True,
            maximum_admitted_partial_element_product=262144,
            unadmitted_complete_four_span_sum_strictly_less_than_2_pow=49,
            shifted_T_strictly_less_than_2_pow=29,
            positive_or_negative_difference_components_strictly_less_than_2_pow=30,
            modular_products_and_pre_guard_coordinate_products_strictly_less_than_2_pow=58,
            accepted_coordinate_stride_product_strictly_less_than_2_pow=47,
            four_output_weight_sum_strictly_less_than_2_pow=38,
            all_modulo_and_division_positive_denominators_guarded=True,B_at_least2_before_inverse=True,
            absolute_difference_uses_branch_before_subtraction=True,
            all_four_axis_sorting_and_pair_permutations_carry_original_output_weights=True),
        original_sorted_stride_two_three_axis_empty_arithmetic_Version_and_Owner_paths_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'),report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['status','functions','source']}))
if __name__=='__main__':main()
