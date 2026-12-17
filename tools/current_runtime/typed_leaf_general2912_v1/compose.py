#!/usr/bin/env python3
"""Compose a bounded exact general-rank typed-leaf map onto immutable actual2912."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT_BYTES=9621655
PARENT_SHA256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'
SOURCE_BYTES=9657236
SOURCE_SHA256='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06'
KERNEL_SHA256='4ee365c2a85989c8414e28d9f4678c0ecb4008677a874f71f2f790d20cb62b33'
GENERATOR_SHA256='f205c4b19b8c0240c3aa03c4d36ed486cd73a68aa8ca2f3b9c7e64ae68636588'
EMITTER_SHA256='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
CHECKER_SHA256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
PUBLIC=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
PREFIX='leafmap2912_'
HELPERS=[PREFIX+x for x in ['domain','swap','sift','sort','fill','unique','discard','build','geometry','decode']]

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode('ascii')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(text,count):
    found=list(FUNCTION.finditer(text));out={m[1]:m[0]for m in found}
    need(len(found)==len(out)==len(re.findall(r'^fn ',text,re.M))==count,'entire unique HIA function population')
    return out
def rename(body,before,after):
    token='fn '+before+'('
    need(body.startswith(token)and body.count(token)==1,'whole declaration alias')
    return body.replace(token,'fn '+after+'(',1)
def substitute(text,before,after):
    need(before!=after and text.count(before)==1,'one entire function substitution')
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,'entire function substitution inverse')
    return result
def graph(functions):
    edges={n:set(CALL.findall(b))for n,b in functions.items()};seen=set();active=set()
    def visit(name):
        need(name not in active,'complete native call graph acyclic')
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
def remove_previous_extension(source,count,prefix,helpers,expected):
    original=bodies(source,count)
    aliases={n:prefix+'previous_'+n.removeprefix('leaflayout2849_')for n in PUBLIC}
    suffix=''.join(original[n]for n in helpers+list(aliases.values()))
    need(source.endswith(suffix),'whole preserved earlier extension suffix')
    recovered=source[:-len(suffix)]
    for name in reversed(PUBLIC):
        body=rename(original[aliases[name]],aliases[name],name)
        recovered=substitute(recovered,original[name],body)
    need(pin(recovered)==expected,'complete earlier source byte inverse')
    bodies(recovered,count-len(helpers)-len(aliases))
    return recovered
def ancestor_inverses(parent_text):
    four=remove_previous_extension(parent_text,2912,'pentaleaf2904_',
        ['pentaleaf2904_'+x for x in ['unique','geometry','axis','plan','decode']],
        dict(bytes=9536677,sha256='07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6'))
    hole=remove_previous_extension(four,2904,'quadleaf2895_',
        ['quadleaf2895_'+x for x in ['pair_collision','unique','geometry','axis','plan','decode']],
        dict(bytes=9470918,sha256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'))
    return four,hole

def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'entire exact actual2912 parent')
    source=raw.decode('ascii');original=bodies(source,2912);four,hole=ancestor_inverses(source)
    here=Path(__file__).resolve().parent
    paths={name:here/name for name in ['kernels.hepta','generate.py','basis-hia-emitter.py','basis-source-checker.py']}
    before={name:path.read_bytes()for name,path in paths.items()}
    fixed={'kernels.hepta':KERNEL_SHA256,'generate.py':GENERATOR_SHA256,
           'basis-hia-emitter.py':EMITTER_SHA256,'basis-source-checker.py':CHECKER_SHA256}
    need(all(pin(before[name])['sha256']==digest for name,digest in fixed.items()),'all entire producer input identities')
    generated=imported(paths['generate.py'],'generalrank_frozen_hia_emitter').emit()
    need(generated==before['kernels.hepta'],'complete independent emitted kernel regeneration')
    kernels=bodies(generated.decode('ascii'),13)
    need(set(kernels)==set(PUBLIC+HELPERS)and FUNCTION.sub('',generated.decode('ascii'))=='','only thirteen complete authored HIA bodies')
    aliases={n:PREFIX+'previous_'+n.removeprefix('leaflayout2849_')for n in PUBLIC}
    added={n:kernels[n]for n in HELPERS}
    for name,alias in aliases.items():
        need(alias not in original and alias not in added,'fresh full old body alias')
        added[alias]=rename(original[name],name,alias)
    need(len(added)==13 and not(set(added)&set(original)),'ten helpers and three old body aliases')
    combined=source
    for name in PUBLIC:combined=substitute(combined,original[name],kernels[name])
    suffix=''.join(added.values());combined+=suffix
    need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),'entire frozen actual2925 source')
    current=bodies(combined,2925)
    need(set(current)==set(original)|set(added),'entire exact successor function names')
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original nonfunction bytes unchanged')
    recovered=combined[:-len(suffix)]
    for name in reversed(PUBLIC):
        body=rename(current[aliases[name]],aliases[name],name)
        need(body==original[name],'entire old body retained '+name)
        recovered=substitute(recovered,current[name],body)
    need(recovered.encode('ascii')==raw,'complete independent entire2912 parent inverse')
    need(ancestor_inverses(recovered)==(four,hole),'independent entire2904 and2895 inverses from recovered parent')
    need(all(current[n]==b for n,b in original.items()if n not in PUBLIC),'all2909 other original bodies unchanged')
    need(graph(current)==graph(original),'all call graphs acyclic and no new imported symbol')
    arities={name:(len(sig.split(','))if(sig:=re.match(r'^fn [^(]+\(([^)]*)\)',body)[1])else 0)for name,body in current.items()}
    calls=0
    for name in set(PUBLIC)|set(added):
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(args.split(','))if args else 0)==arities[target],'new whole call arity '+name+' -> '+target);calls+=1
    checker=imported(paths['basis-source-checker.py'],'generalrank_original_complete_ssa_checker')
    for name,body in current.items():checker.check_function(name,body.encode('ascii'))
    protected=[
      'typedclone2711_leaf_valid','typedclone2711_leaf_structure','typedclone2711_identity_gradient',
      'typedclone2711_retained_fill','typed_autograd217_gradient_structure','typed_autograd217_backward',
      'typed_autograd217_accumulate','leafversion2873_initial','leaflayout2849_allocate',
      'leaflayout2849_dense','leaflayout2849_tensor','leaflayout2849_scatter','leaflayout2849_admit',
      'leaflayout2849_available','rankn_checked_linear_offset','u1555_rankn_typed_view_vjp_same_shape',
      'rankn_make_descriptor','multizero2831_stages','rankn_as_strided_vjp_overlap_add',
      'alloc','hold_release','storage_capacity','so_extent_allocate','so_extent_release','so_slot_new',
      'so_slot_drop','so_storage_release','terror','finish_command','tensor_row_release',
      'interleaf2876_geometry','interleaf2876_plan','interleaf2876_decode',
      'trileaf2885_geometry','trileaf2885_plan','trileaf2885_decode',
      'quadleaf2895_geometry','quadleaf2895_plan','quadleaf2895_decode',
      'pentaleaf2904_geometry','pentaleaf2904_plan','pentaleaf2904_decode']
    need(all(current[n]==original[n]for n in protected),'all original allocators/Owner/math/Version and prior mappings unchanged')
    direct={n:sorted(set(CALL.findall(current[n])))for n in HELPERS}
    need(not(set(direct[PREFIX+'domain'])&{'alloc','putw','hold_release','memory_fill'}),'new metadata guard has no direct allocator/writer')
    need(set(direct[PREFIX+'decode'])=={'getw'},'new binary decoder reads only')
    need(current[PREFIX+'build'].count('"function":"alloc"')==1,'one bounded raw allocation in common table constructor')
    need(current[PREFIX+'swap'].count('"function":"putw"')==4,'every swap moves both whole key/value records')
    need(current[PREFIX+'fill'].count('"function":"rankn_checked_linear_offset"')==2,'independent base and actual output geometry address calculation')
    need(current[PREFIX+'fill'].count('"function":"putw"')==2,'two exact u64 record words')
    need(current[PREFIX+'discard'].count('"function":"hold_release"')==1 and current[PREFIX+'discard'].count('"function":"putw"')==1,'exact saved-Hold release and previous state80 restoration')
    need(PREFIX+'previous_geometry' in direct[PREFIX+'build'],'dense output checked by entire original pure geometry')
    need(parent.read_bytes()==raw and all(p.read_bytes()==before[n]for n,p in paths.items()),'all entire input sources unchanged')
    report=dict(schema='heptatorch.typed-leaf-general2925.source.v1',
      status='PASS_COMPLETE_2912_2904_2895_SOURCE_INVERSES_ONLY',
      parent=pin(raw),ancestor2904=pin(four),ancestor2895=pin(hole),source=pin(combined),
      parent_functions=2912,functions=2925,changed_functions=PUBLIC,added_functions=list(added),
      untouched_original_functions=2909,complete_old_function_aliases=aliases,
      complete_parent_byte_inverse=True,complete2904_byte_inverse=True,complete2895_byte_inverse=True,
      every_original_top_level_nonfunction_byte_unchanged=True,
      kernel=pin(generated),generator=pin(before['generate.py']),emitter=pin(before['basis-hia-emitter.py']),source_checker=pin(before['basis-source-checker.py']),
      complete_independent_kernel_regeneration=True,all2925_function_SSA_and_block_arity_checks=True,
      all_new_call_arities_checked=calls,acyclic_complete_graph=True,no_new_external_imports=True,
      complete_protected_original_bodies={n:pin(original[n])for n in protected},
      direct_new_call_targets=direct,
      domain='Half/BF16; 1<=rank<=64; positive count<=262144; positive sizes; positive active strides; nonnegative signed-range singleton strides; full actual Storage span; exactly injective physical logical-index mapping',
      previous_empty_scalar_dense_sorted_stride_two_through_five_axis_routes_run_first_and_preserve_complete_old_bodies=True,
      arbitrary_active_axis_count_limited_only_by_original_rank_and_element_count=True,
      logical_elements_max=262144,rank_max=64,available_elements_max=536870912,
      negative_strides_zero_active_strides_overlapping_input_leaves_and_invalid_products_remain_rejected=True,
      plan=dict(marker=69,header_bytes=64,record_bytes=16,bytes_formula='64+16*N',max_bytes=4194368,
        header_fields=['marker69','N','actual_available','actual_fullspan','rank','record_bytes16','complete_unique1','reserved0'],
        record_fields=['physical_relative_element_offset','actual_output_relative_element_offset+1'],
        key_is_not_bounded_by_logical_count=True,key_strictly_less_than_actual_available=True,
        value_in_closed_interval_1_to_N=True,zero_decode_means_hole_or_out_of_range=True,
        complete_unique_header_written_only_after_full_fill_heapsort_and_strict_adjacent_check=True,
        output_shape_count_dtype_match=True,output_entire_original_geometry_must_accept=True,
        output_span_plus1_equals_N=True,
        output_is_original_allocator_canonical_or_permuted_dense_layout=True,
        largest_record_end_equals_allocation_end='64+16*(N-1)+8+8=64+16*N',
        private_complete_constructor_provenance_required=True,arbitrary_corrupted_private_plan_validation_claimed=False),
      algorithm=dict(fill='Every C-order logical index is mapped through the complete unchanged checked base and actual output geometry offset routines.',
        injectivity='In-place heapsort moves each complete physical-key/output-value pair. Strict adjacent increase of every key is equivalent to injectivity.',
        decode='Half-open binary search of all N complete sorted records; returns actual stored output offset+1 only on exact key equality.',
        work='O(N*rank+N*log(N)) construction, O(log(N)) per decode; no hash-probe or pairwise-alias worst case',
        heapsort_levels_max=18,complete_fill_and_scan_entries_max=262144,
        geometry_reconstructs_and_releases_a_temporary_table=True,performance_measured=False),
      ownership=dict(raw_allocation_uses_entire_original_alloc=True,temporary_geometry_hold_released=True,
        caller_state80_restored_to_prior_exact_value=True,
        live_plan_Hold_is_saved_and_released_by_unchanged_leaflayout2849_tensor=True,
        no_new_intermediate_global_graph_collection=True,first_error_terror3_is_preserved_by_original_terror=True,
        successful_temporary_allocations_can_change_slot_generations_and_allocator_metadata=True,
        unchanged_last_Hold_and_live_count_are_not_claimed_to_restore_entire_Owner=True,
        failed_command_full_byte_and_length_rollback_requires_original_host_shadow_transaction=True,
        actual_full_Owner_atomicity_and_host_retry_tests_pending=True),
      native_executed=False,Torch_executed=False,runtime_qualified=False,
      prior_numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'),report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['status','functions','source']}))
if __name__=='__main__':main()
