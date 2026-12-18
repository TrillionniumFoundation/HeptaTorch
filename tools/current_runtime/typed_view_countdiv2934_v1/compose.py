#!/usr/bin/env python3
"""Compose the fixed Torch input-count division onto exact actual2934."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT_BYTES=9706126
PARENT_SHA256='3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b'
SOURCE_BYTES=9716085
SOURCE_SHA256='99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
KERNEL_SHA256='d1fdb788e1d82a5a54fd417d98b89a19f2318023dc626ea11be4ae32e99c8ab3'
GENERATOR_SHA256='50e34512c7955b9ed5a648bfa81b5386caf45ebae270a515dc708ed0cdb4530f'
BASIS_SHA256='faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749'
CHECKER_SHA256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
CHANGED=['leaflayout2849_scatter']
HELPERS=['leafdiv2934_span','leafdiv2934_normalize']
ALIASES={'leaflayout2849_scatter':'leafdiv2934_previous_scatter'}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode('ascii')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def bodies(text,count):
    found=list(FUNCTION.finditer(text));out={m[1]:m[0]for m in found}
    need(len(found)==len(out)==len(re.findall(r'^fn ',text,re.M))==count,'entire unique HIA function population');return out
def rename(body,before,after):
    token='fn '+before+'(';need(body.startswith(token)and body.count(token)==1,'whole declaration alias')
    return body.replace(token,'fn '+after+'(',1)
def substitute(text,before,after):
    need(before!=after and text.count(before)==1,'one whole function edit')
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,'entire function edit inverse');return result
def ancestors(source,basis):
    f=bodies(source,2934)
    names=['accumlayout2929_canonical_extent','accumlayout2929_fill','accumlayout2929_accumulate','accumlayout2929_previous_clone_backward','accumlayout2929_previous_view_backward']
    suffix=''.join(f[n]for n in names);need(source.endswith(suffix),'whole original2934 extension suffix')
    recovered=source[:-len(suffix)]
    for name,alias in [('typed_autograd217_backward','accumlayout2929_previous_view_backward'),('typedclone2711_backward','accumlayout2929_previous_clone_backward')]:
        recovered=substitute(recovered,f[name],rename(f[alias],alias,name))
    need(pin(recovered)==dict(bytes=9679306,sha256='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5'),'whole2929 source inverse')
    old2929=recovered;f=bodies(recovered,2929)
    names=['leafpure2925_radices','leafpure2925_difference','leafpure2925_unique','leafpure2925_previous_geometry']
    suffix=''.join(f[n]for n in names);need(recovered.endswith(suffix),'whole original2929 suffix')
    recovered=recovered[:-len(suffix)]
    recovered=substitute(recovered,f['leafmap2912_geometry'],rename(f['leafpure2925_previous_geometry'],'leafpure2925_previous_geometry','leafmap2912_geometry'))
    need(pin(recovered)==dict(bytes=9657236,sha256='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06'),'whole2925 source inverse')
    five,four,hole=basis.ancestor_inverses(recovered)
    return old2929,recovered,five,four,hole
def compose(parent):
    parent=Path(parent);raw=parent.read_bytes();need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),'entire frozen2934 parent')
    source=raw.decode('ascii');original=bodies(source,2934);here=Path(__file__).resolve().parent
    expected={'kernels.hepta':KERNEL_SHA256,'generate.py':GENERATOR_SHA256,'basis-parent-composer.py':BASIS_SHA256,'basis-source-checker.py':CHECKER_SHA256}
    paths={n:here/n for n in expected};before={n:p.read_bytes()for n,p in paths.items()}
    need(all(pin(before[n])['sha256']==sha for n,sha in expected.items()),'all complete fixed producer inputs')
    basis=load(paths['basis-parent-composer.py'],'countdiv2934_old_complete_ancestor_reader')
    old2929,old2925,five,four,hole=ancestors(source,basis)
    generated=load(paths['generate.py'],'countdiv2934_complete_emitter').emit()
    need(generated==before['kernels.hepta'],'complete independent kernel regeneration')
    authored=bodies(generated.decode('ascii'),3)
    need(set(authored)==set(CHANGED+HELPERS)and FUNCTION.sub('',generated.decode('ascii'))=='','exact three complete authored bodies')
    added={n:authored[n]for n in HELPERS}
    for n,alias in ALIASES.items():
        need(alias not in original and alias not in added,'fresh original scatter alias')
        added[alias]=rename(original[n],n,alias)
    combined=source
    for n in CHANGED:combined=substitute(combined,original[n],authored[n])
    suffix=''.join(added.values());combined+=suffix;current=bodies(combined,2937)
    need(set(current)==set(original)|set(added),'exact complete successor function names')
    need(FUNCTION.sub('',combined)==FUNCTION.sub('',source),'all original nonfunction bytes unchanged')
    recovered=combined[:-len(suffix)]
    for n in reversed(CHANGED):
        previous=rename(current[ALIASES[n]],ALIASES[n],n);need(previous==original[n],'whole original scatter body alias')
        recovered=substitute(recovered,current[n],previous)
    need(recovered.encode('ascii')==raw,'independent entire2934 byte inverse')
    need(ancestors(recovered,basis)==(old2929,old2925,five,four,hole),'all complete2929/2925/2912/2904/2895 byte inverses')
    need(all(current[n]==body for n,body in original.items()if n not in CHANGED),'all2933 other original functions unchanged')
    need(basis.graph(current)==basis.graph(original),'whole acyclic graph and unchanged external imports')
    checker=load(paths['basis-source-checker.py'],'countdiv2934_complete_SSA_checker')
    for n,body in current.items():checker.check_function(n,body.encode('ascii'))
    arities={n:(len(sig.split(','))if(sig:=re.match(r'^fn [^(]+\(([^)]*)\)',body)[1])else 0)for n,body in current.items()};calls=0
    for n in CHANGED+list(added):
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[n]):
            if target in arities:
                need((len(args.split(','))if args else 0)==arities[target],'complete authored call arity '+n+' -> '+target);calls+=1
    protected=['leaflayout2849_tensor','leaflayout2849_admit','leaflayout2849_nonoverlap','leaflayout2849_reduced_nonoverlap','leaflayout2849_geometry','leafmap2912_geometry','leaflayout2849_available','leaflayout2849_allocate','leaflayout2849_decode','multizero2831_stages','typedclone2711_backward','typed_autograd217_backward','accumlayout2929_canonical_extent','accumlayout2929_fill','accumlayout2929_accumulate','typed_autograd217_shape_equal','rankn_checked_linear_offset','rankn_half_arithmetic_value','rankn_half_arithmetic_load','rankn_half_unary_store','half_div_f32','half_mul_cast','half_narrow_bf16','rankn_as_strided_vjp_overlap_add','alloc','hold_release','terror','finish_command','gradient_reference_retain','bump_version','version_can_bump']
    need(all(current[n]==original[n]for n in protected),'whole original numeric/geometry/allocator/Version and lifecycle body population')
    callers=lambda target:[n for n,body in current.items()if '"function":"'+target+'"'in body]
    need(callers('leaflayout2849_scatter')==['leaflayout2849_tensor'],'only complete admitted original tensor caller')
    need(callers('leafdiv2934_previous_scatter')==['leaflayout2849_scatter'],'original scatter invoked only by exact wrapper')
    need(callers('leafdiv2934_normalize')==['leaflayout2849_scatter'],'count division only follows successful original scatter')
    need(callers('leafdiv2934_span')==['leafdiv2934_normalize'],'span helper private to full count division')
    direct={n:sorted(set(CALL.findall(current[n])))for n in CHANGED+HELPERS}
    need(not(set().union(*(set(v)for v in direct.values()))&{'alloc','hold_release','publish_tensor','bump_version'}),'no new direct allocation/publication/Version mutation')
    if SOURCE_BYTES:need(pin(combined)==dict(bytes=SOURCE_BYTES,sha256=SOURCE_SHA256),'entire frozen2937 source')
    need(parent.read_bytes()==raw and all(p.read_bytes()==before[n]for n,p in paths.items()),'all whole source inputs unchanged')
    report=dict(schema='heptatorch.typed-view-countdiv2937.source.v1',status='PASS_COMPLETE_2934_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY',
        parent=pin(raw),ancestor2929=pin(old2929),ancestor2925=pin(old2925),ancestor2912=pin(five),ancestor2904=pin(four),ancestor2895=pin(hole),source=pin(combined),
        parent_functions=2934,functions=2937,changed_functions=CHANGED,added_functions=list(added),complete_old_function_aliases=ALIASES,
        complete_parent_byte_inverse=True,complete2929_byte_inverse=True,complete2925_byte_inverse=True,complete2912_byte_inverse=True,complete2904_byte_inverse=True,complete2895_byte_inverse=True,
        all2933_other_bodies_unchanged=True,every_original_nonfunction_byte_unchanged=True,output_identity_frozen=bool(SOURCE_BYTES),
        kernel=pin(generated),generator=pin(before['generate.py']),basis_parent_composer=pin(before['basis-parent-composer.py']),source_checker=pin(before['basis-source-checker.py']),
        complete_independent_kernel_regeneration=True,all2937_function_SSA_and_block_arity_checks=True,all_new_call_arities_checked=calls,complete_graph_acyclic=True,no_new_external_imports=True,
        complete_protected_original_bodies={n:pin(original[n])for n in protected},direct_new_calls=direct,
        physical_division_contract=dict(admitted_input='The original full exact leaf geometry is injective. Every visible input storage location therefore has count exactly one. Truly overlapping leaves are outside this original domain.',
            conservative_input_route='The unchanged leaflayout2849_nonoverlap is the sufficient sorted-positive-stride test used by fixed Torch. Only its false branch executes count division.',
            original_output_scatter='The entire original copy-versus-index-add selection and all scatter, zero-axis reductions and hole handling are preserved in a complete old-body alias.',
            physical_extent='max(base relative span+1, (view byte offset-base byte offset)/2 + view relative span+1). Existing admitted offsets have view>=base, so the shared offset is base. Both spans use the original complete checked linear offset reader at logical count-1.',
            physical_position='Each input logical index is mapped through original base strides. That relative physical index, not logical ordinal or output-storage position, selects the floor(physical_extent/32)*32 AVX2 prefix.',
            arithmetic='The unchanged rankn_half_arithmetic_value(action4, actual output word, dtype one, dtype, selected NaN word, priority0) performs the division. BF16 vector/scalar conversion is FFFF/7FC0; all Half and finite arithmetic still use the original complete helpers.',
            output_layout='All numeric reads and writes use the actual admitted output shape and strides through the unchanged original readers and store.',
            empty_view='Original empty-view tensor path bypasses scatter and therefore this division.',
            temporary_owner_allocation=False,global_converter_changed=False,version_or_retain_or_release_body_changed=False,
            complete_original_transaction_rollback_still_required=True,arbitrary_corrupt_private_metadata_claimed=False),
        native_executed=False,Torch_executed=False,runtime_qualified=False,prior_numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode('ascii'),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['status','functions','source','output_identity_frozen']}),flush=True)
if __name__=='__main__':main()
