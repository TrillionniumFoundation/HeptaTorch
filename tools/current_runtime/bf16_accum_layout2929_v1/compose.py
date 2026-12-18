#!/usr/bin/env python3
"""Compose layout-aware typed gradient accumulation on the immutable actual2929 source."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PARENT_BYTES=9679306
PARENT_SHA256="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"
SOURCE_BYTES=9706126
SOURCE_SHA256="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"
KERNEL_SHA256="dea3b3e08c73a7c37a2cc0a9caef82ef143492ae39e2880666c79d77c04c5974"
GENERATOR_SHA256="8f9e5d14d01d55a68fcc610d09a6684351499bab4e180c44953dba09dab2440b"
BASIS_SHA256="faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749"
CHECKER_SHA256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
CHANGED=["typedclone2711_backward","typed_autograd217_backward"]
HELPERS=["accumlayout2929_canonical_extent","accumlayout2929_fill","accumlayout2929_accumulate"]
ALIASES={"typedclone2711_backward":"accumlayout2929_previous_clone_backward","typed_autograd217_backward":"accumlayout2929_previous_view_backward"}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode("ascii")
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def bodies(text,count):
    found=list(FUNCTION.finditer(text));rows={m[1]:m[0] for m in found}
    need(len(found)==len(rows)==len(re.findall(r"^fn ",text,re.M))==count,"entire unique function population");return rows
def rename(body,before,after):
    token="fn "+before+"("
    need(body.startswith(token) and body.count(token)==1,"whole old body declaration alias")
    return body.replace(token,"fn "+after+"(",1)
def substitute(text,before,after):
    need(before!=after and text.count(before)==1,"unique whole body edit")
    result=text.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==text,"whole body edit inverse");return result
def ancestors(source,basis):
    f=bodies(source,2929);names=["leafpure2925_radices","leafpure2925_difference","leafpure2925_unique","leafpure2925_previous_geometry"]
    suffix="".join(f[n] for n in names);need(source.endswith(suffix),"complete readonly2929 old extension suffix")
    recovered=source[:-len(suffix)]
    recovered=substitute(recovered,f["leafmap2912_geometry"],rename(f["leafpure2925_previous_geometry"],"leafpure2925_previous_geometry","leafmap2912_geometry"))
    need(pin(recovered)=={"bytes":9657236,"sha256":"9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06"},"entire frozen2925 inverse")
    five,four,hole=basis.ancestor_inverses(recovered)
    return recovered,five,four,hole
def compose(parent):
    parent=Path(parent);raw=parent.read_bytes()
    need(pin(raw)=={"bytes":PARENT_BYTES,"sha256":PARENT_SHA256},"whole exact2929 parent")
    source=raw.decode("ascii");original=bodies(source,2929);here=Path(__file__).resolve().parent
    expected={"kernels.hepta":KERNEL_SHA256,"generate.py":GENERATOR_SHA256,"basis-parent-composer.py":BASIS_SHA256,"basis-source-checker.py":CHECKER_SHA256}
    paths={n:here/n for n in expected};before={n:p.read_bytes() for n,p in paths.items()}
    need(all(pin(before[n])["sha256"]==sha for n,sha in expected.items()),"all full fixed producer bytes")
    basis=load(paths["basis-parent-composer.py"],"accumlayout2929_frozen_parent_composer")
    old2925,five,four,hole=ancestors(source,basis)
    generator=load(paths["generate.py"],"accumlayout2929_independent_emitter")
    generated=generator.emit(raw);need(generated==before["kernels.hepta"],"all complete emitted kernel bytes independently reproduced")
    authored=bodies(generated.decode("ascii"),5)
    need(set(authored)==set(CHANGED+HELPERS) and FUNCTION.sub("",generated.decode("ascii"))=="","only five complete new bodies")
    added={n:authored[n] for n in HELPERS}
    for name,alias in ALIASES.items():
        need(alias not in original and alias not in added,"fresh complete original alias")
        added[alias]=rename(original[name],name,alias)
    combined=source
    for name in CHANGED:combined=substitute(combined,original[name],authored[name])
    suffix="".join(added.values());combined+=suffix;current=bodies(combined,2934)
    need(set(current)==set(original)|set(added),"exact successor function set")
    need(FUNCTION.sub("",combined)==FUNCTION.sub("",source),"all nonfunction original bytes unchanged")
    recovered=combined[:-len(suffix)]
    for name in reversed(CHANGED):
        previous=rename(current[ALIASES[name]],ALIASES[name],name)
        need(previous==original[name],"complete original backward body alias")
        recovered=substitute(recovered,current[name],previous)
    need(recovered.encode("ascii")==raw,"independent complete2929 whole byte inverse")
    need(ancestors(recovered,basis)==(old2925,five,four,hole),"all complete2925/2912/2904/2895 source inverses")
    need(all(current[n]==b for n,b in original.items() if n not in CHANGED),"all2927 remaining original functions unchanged")
    need(basis.graph(current)==basis.graph(original),"complete acyclic graph and no new external imports")
    checker=load(paths["basis-source-checker.py"],"accumlayout2929_original_complete_ssa_checker")
    for name,body in current.items():checker.check_function(name,body.encode("ascii"))
    arities={n:len(m[1].split(",")) if (m:=re.match(r"fn [^(]+\(([^)]*)\)",b))[1] else 0 for n,b in current.items()};calls=0
    for name in [*CHANGED,*added]:
        for args,target in re.findall(r'call\(([^)]*)\)\s+\{"function":"([^"]+)"\}',current[name]):
            if target in arities:
                need((len(args.split(",")) if args else 0)==arities[target],"every authored full call arity "+name+" -> "+target);calls+=1
    need(current["typedclone2711_backward"].count('"function":"accumlayout2929_accumulate"')==1 and
         current["typed_autograd217_backward"].count('"function":"accumlayout2929_accumulate"')==1,"two explicit original backward callers")
    canonical_callers=[n for n,b in current.items() if '"function":"accumlayout2929_canonical_extent"' in b]
    need(canonical_callers==["accumlayout2929_fill"],"private canonical helper has only full admitted accumulation caller")
    need('compare.eq(ca_left,ca_output)' in current["accumlayout2929_fill"] and
         'compare.eq(ca_action,ca_one)' in current["accumlayout2929_fill"],"canonical selector restricted to original inplace addition")
    protected=["typed_autograd217_accumulate","rankn_half_arithmetic_fill","rankn_half_arithmetic_value","rankn_half_arithmetic_inner_extent","rankn_half_arithmetic_inner_stride","rankn_half_arithmetic_position","rankn_half_arithmetic_priority","rankn_half_arithmetic_load","rankn_half_unary_store","half_narrow_bf16","half_mul_cast","typedclone2711_identity_gradient","leaflayout2849_allocate","leaflayout2849_accumulate_fill","typedclone2711_retained_capture","typedclone2711_retained_fill","tvjp216_tensor","leafmap2912_geometry","leaflayout2849_geometry","alloc","hold_release","terror","finish_command","gradient_reference_retain","bump_version","version_can_bump"]
    need(all(current[n]==original[n] for n in protected),"whole original geometry/numeric/allocator/Version/retained/cleanup bodies unchanged")
    if SOURCE_BYTES:
        need(pin(combined)=={"bytes":SOURCE_BYTES,"sha256":SOURCE_SHA256},"whole frozen2934 source")
    need(parent.read_bytes()==raw and all(p.read_bytes()==before[n] for n,p in paths.items()),"all source inputs unchanged")
    report=dict(schema="heptatorch.bf16-accum-layout2934.source.v1",status="PASS_COMPLETE_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY",
        parent=pin(raw),ancestor2925=pin(old2925),ancestor2912=pin(five),ancestor2904=pin(four),ancestor2895=pin(hole),source=pin(combined),
        parent_functions=2929,functions=2934,changed_functions=CHANGED,added_functions=list(added),complete_old_function_aliases=ALIASES,
        complete_parent_byte_inverse=True,complete2925_byte_inverse=True,complete2912_byte_inverse=True,complete2904_byte_inverse=True,complete2895_byte_inverse=True,
        all2927_other_bodies_unchanged=True,every_original_nonfunction_byte_unchanged=True,output_identity_frozen=bool(SOURCE_BYTES),
        kernel=pin(generated),generator=pin(before["generate.py"]),basis_parent_composer=pin(before["basis-parent-composer.py"]),source_checker=pin(before["basis-source-checker.py"]),
        complete_independent_kernel_regeneration=True,all2934_function_SSA_and_block_arity_checks=True,all_new_call_arities_checked=calls,
        complete_graph_acyclic=True,no_new_external_imports=True,complete_protected_original_bodies={n:pin(original[n]) for n in protected},
        incoming_layout_contract=dict(identity="Original incoming seed geometry; clone derivative and retain hook leave incoming gradient geometry unchanged.",
            direct_view="For a nonempty view use original leaf geometry, matching final as_strided backward. A zero-element view returns canonical zeros of the input shape; private layout0 selects that logical incoming geometry even if the actual HIA contribution preserves a dense transposed leaf layout.",
            numeric_storage="All value loads and output writes remain on original actual left/right/output tensors.",
            selector="Nonzero context uses the three unchanged original scalar/inner-extent/right-inner-stride selectors. Private layout0 is restricted to inplace action1 and computes the longest common logical canonical trailing extent from the already admitted output; singleton axes are skipped. All output positions and arithmetic value operations remain original.",
            empty="Complete original empty accumulation wrapper still handles count0.",
            ownership="Original contribution retain/unpublish/leaf binding, Version checks and bumps, finish_command, retained capture and cleanup bodies remain unchanged.",
            no_new_temporary_allocation=True,global_rounding_or_nan_encoder_changed=False,
            failure_expected_nan="0x7fc0",failure_actual_nan_before_repair="0xffff",
            private_zero_context_is_not_a_tensor=True,canonical_context_requires_left_equals_output_and_action1=True,canonical_extent_uses_admitted_output_count_without_new_count_cap=True,canonical_extent_rank_limit=64,
            arbitrary_corrupt_layout_metadata_accepted=False),
        native_executed=False,Torch_executed=False,runtime_qualified=False,prior_numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return combined.encode("ascii"),report
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw,report=compose(a.parent.resolve());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(raw);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ["status","functions","source","output_identity_frozen"]}),flush=True)
if __name__=="__main__":main()
