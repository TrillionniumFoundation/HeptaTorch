#!/usr/bin/env python3
"""Compose allocation-free exact leaf admission onto immutable actual2925."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT_BYTES=9657236
PARENT_SHA256='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06'
SOURCE_BYTES=9679306
SOURCE_SHA256='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5'
KERNEL_SHA256='10a50ececeb14e85dd3cae1af91b2277a963cb80a1c704c1f8f87b41b031c990'
GENERATOR_SHA256='78f6e3bef2fedaa251c927d71c6a8be80325a9b6a2ffd9631f10436431fe89e7'
EMITTER_SHA256='0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd'
CHECKER_SHA256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
PUBLIC=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
CHANGED=['leafmap2912_geometry']
PREFIX='leafpure2925_'
HELPERS=[PREFIX+x for x in ['radices','difference','unique']]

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
    five=remove_previous_extension(parent_text,2925,'leafmap2912_',
        ['leafmap2912_'+x for x in ['domain','swap','sift','sort','fill','unique','discard','build','geometry','decode']],
        dict(bytes=9621655,sha256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'))
    four=remove_previous_extension(five,2912,'pentaleaf2904_',
        ['pentaleaf2904_'+x for x in ['unique','geometry','axis','plan','decode']],
        dict(bytes=9536677,sha256='07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6'))
    hole=remove_previous_extension(four,2904,'quadleaf2895_',
        ['quadleaf2895_'+x for x in ['pair_collision','unique','geometry','axis','plan','decode']],
        dict(bytes=9470918,sha256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'))
    return five,four,hole

def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'entire exact frozen2925 parent')
    source=raw.decode('ascii');original=bodies(source,2925);five,four,hole=ancestor_inverses(source)
    here=Path(__file__).resolve().parent
    paths={name:here/name for name in ['kernels.hepta','generate.py','basis-hia-emitter.py','basis-source-checker.py']}
    before={name:path.read_bytes()for name,path in paths.items()}
    fixed={'kernels.hepta':KERNEL_SHA256,'generate.py':GENERATOR_SHA256,'basis-hia-emitter.py':EMITTER_SHA256,'basis-source-checker.py':CHECKER_SHA256}
    need(all(pin(before[name])['sha256']==digest for name,digest in fixed.items()),'all entire producer input identities')
    generated=imported(paths['generate.py'],'readonly_frozen_hia_emitter').emit()
    need(generated==before['kernels.hepta'],'complete independent emitted kernel regeneration')
    kernels=bodies(generated.decode('ascii'),4)
    need(set(kernels)==set(CHANGED+HELPERS)and FUNCTION.sub('',generated.decode('ascii'))=='','only four complete authored HIA bodies')
    aliases={'leafmap2912_geometry':PREFIX+'previous_geometry'}
    added={name:kernels[name]for name in HELPERS}
    for name,alias in aliases.items():
        need(alias not in original and alias not in added,'fresh complete old body alias')
        added[alias]=rename(original[name],name,alias)
    need(len(added)==4 and not(set(added)&set(original)),'three pure helpers and complete prior geometry alias')
    combined=source
    for name in CHANGED:combined=substitute(combined,original[name],kernels[name])
    suffix=''.join(added.values());combined+=suffix
    need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),'entire frozen2929 source')
    current=bodies(combined,2929)
    need(set(current)==set(original)|set(added),'entire successor function names')
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original nonfunction bytes unchanged')
    recovered=combined[:-len(suffix)]
    for name in reversed(CHANGED):
        body=rename(current[aliases[name]],aliases[name],name)
        need(body==original[name],'entire prior geometry retained')
        recovered=substitute(recovered,current[name],body)
    need(recovered.encode('ascii')==raw,'complete independent entire2925 byte inverse')
    need(ancestor_inverses(recovered)==(five,four,hole),'complete2912/2904/2895 byte inverses')
    need(all(current[name]==body for name,body in original.items()if name not in CHANGED),'all2924 other original bodies unchanged')
    need(not(set(aliases.values())&set(CALL.findall(combined))),'preserved allocation-based geometry alias has no call sites')
    need(graph(current)==graph(original),'complete acyclic graph and unchanged external imports')
    arities={name:(len(sig.split(','))if(sig:=re.match(r'^fn [^(]+\(([^)]*)\)',body)[1])else 0)for name,body in current.items()}
    calls=0
    for name in set(CHANGED)|set(added):
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(args.split(','))if args else 0)==arities[target],'all new call arities '+name+' -> '+target);calls+=1
    checker=imported(paths['basis-source-checker.py'],'readonly_original_complete_ssa_checker')
    for name,body in current.items():checker.check_function(name,body.encode('ascii'))
    protected=['leafmap2912_domain','leafmap2912_swap','leafmap2912_sift','leafmap2912_sort',
        'leafmap2912_fill','leafmap2912_unique','leafmap2912_discard','leafmap2912_build','leafmap2912_decode',
        *PUBLIC,'leaflayout2849_available','leaflayout2849_allocate','leaflayout2849_dense',
        'leaflayout2849_tensor','leaflayout2849_scatter','leaflayout2849_admit',
        'typedclone2711_leaf_valid','typedclone2711_leaf_structure','typedclone2711_identity_gradient',
        'typedclone2711_retained_fill','typed_autograd217_gradient_structure',
        'typed_autograd217_backward','typed_autograd217_accumulate','rankn_checked_linear_offset',
        'rankn_make_descriptor','interleaf2876_gcd','interleaf2876_inverse','quadleaf2895_pair_collision',
        'alloc','hold_release','storage_capacity','so_slot_new','so_slot_drop','so_extent_allocate',
        'so_extent_release','terror','finish_command','tensor_row_release']
    need(all(current[n]==original[n]for n in protected),'all map/Owner/allocator/numeric/Version and pair solver bodies unchanged')
    authored=CHANGED+HELPERS
    direct={n:sorted(set(CALL.findall(current[n])))for n in authored}
    allowed={'getw','dptr','rankn_shape_base','rankn_stride_base','leafmap2912_domain',
        'interleaf2876_gcd','interleaf2876_inverse','quadleaf2895_pair_collision',*HELPERS}
    need(all(set(v)<=allowed for v in direct.values()),'new whole call population contains only declared integer/metadata readers')
    forbidden={'alloc','hold_release','putw','so_slot_new','so_slot_drop','so_storage_release','memory_fill'}
    need(not(set().union(*(set(v)for v in direct.values()))&forbidden),'no direct allocator or Owner writer on new admission path')
    need(all(not re.search(r'\b(?:store|write|copy|move|memory_fill)\(',current[n])for n in authored),'no direct buffer write instruction in new bodies')
    need(current['leafmap2912_geometry'].count('"function":"leafmap2912_domain"')==1,'complete parent domain precedes enumeration')
    need(current[PREFIX+'unique'].count('"function":"quadleaf2895_pair_collision"')==1,'whole original pair solver used')
    need(parent.read_bytes()==raw and all(p.read_bytes()==before[n]for n,p in paths.items()),'all entire source inputs unchanged')
    report=dict(schema='heptatorch.typed-leaf-readonly2929.source.v1',
        status='PASS_COMPLETE_2925_2912_2904_2895_SOURCE_INVERSES_ONLY',
        parent=pin(raw),ancestor2912=pin(five),ancestor2904=pin(four),ancestor2895=pin(hole),source=pin(combined),
        parent_functions=2925,functions=2929,changed_functions=CHANGED,added_functions=list(added),
        untouched_original_functions=2924,complete_old_function_aliases=aliases,
        complete_parent_byte_inverse=True,complete2912_byte_inverse=True,complete2904_byte_inverse=True,complete2895_byte_inverse=True,
        every_original_top_level_nonfunction_byte_unchanged=True,kernel=pin(generated),
        generator=pin(before['generate.py']),emitter=pin(before['basis-hia-emitter.py']),source_checker=pin(before['basis-source-checker.py']),
        complete_independent_kernel_regeneration=True,all2929_function_SSA_and_block_arity_checks=True,
        all_new_call_arities_checked=calls,acyclic_complete_graph=True,no_new_external_imports=True,
        complete_protected_original_bodies={n:pin(original[n])for n in protected},direct_new_call_targets=direct,
        readonly_geometry=dict(domain='Entire unchanged leafmap2912_domain: dtype5/6,rank1..64,positive N<=262144,positive active strides,full actual Storage span<available<=2^29.',
            pair='Choose the two largest active extents; reject a pair collision before mixed-radix traversal; orient m<=b/g.',
            all_other_difference_radices='2*size-1; singleton and the two selected axes omitted',
            half_space='D is odd; iterate index=(D-1)/2+1 through D-1; negation index D-1-index gives exact opposite and the centre is the excluded zero difference.',
            mixed_radix='Read original shape/stride for each digit, compute abs(sum(digit*stride)-sum((size-1)*stride))+1 without signed arithmetic or allocation.',
            solver='Invoke complete original quadleaf2895_pair_collision(pairspan+absR,a,m,b,n,g,b/g,inverse); R=0 is tested.',
            max_active_axes=18,max_remaining_axes=16,max_difference_product=43046721,max_half_space_queries=21523360,
            domain_not_reduced_by_difference_bound=True,selected_axis_identifiers='two one-based seven-bit identifiers in one u64',
            biased_positive_sum_strictly_less_than_2_pow=30,solver_T_strictly_less_than_2_pow=29,
            no_temporary_table_or_Hold=True,no_explicit_Owner_write_or_allocator_call=True,
            inherited_metadata_readers_require_the_original_valid_Owner_and_healthy_admission=True,
            arbitrary_corrupted_private_metadata_purity_claimed=False,
            actual_complete_Owner_readonly_preservation_pending=True,maximum_domain_native_latency_measured=False),
        reverse_mapping=dict(entire_original_map_table_constructor_heapsort_unique_and_binary_decoder_unchanged=True,
            actual_output_offset_plus_one_and_physical_keys_above_N_retained=True,
            live_plan_still_uses_original_saved_Hold_and_full_host_failure_rollback=True,
            no_manual_restore_of_generation_extent_or_slot_metadata=True,
            previous2925_temporary_allocation_body_retained_only_as_an_unreachable_whole_body_inverse=True),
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
