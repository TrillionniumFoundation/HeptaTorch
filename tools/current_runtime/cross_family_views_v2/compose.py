#!/usr/bin/env python3
"""Repair gradient-role geometry over the complete frozen2228 source."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_views_v1"
FIRST_SHA="95f1ae2ddd27d766589afc13cad2db175c8019d18f8109f97fdc60bf245ce8bb"
FIRST_BYTES=6890340
PREVIOUS_COMPOSER_SHA="7cbab8f54fce74bcc37683d8bfa6eb9c896aa998ba8ff73c8283d60b797ce750"
PREVIOUS_EMITTER_SHA="9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb"
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def load(path,name,wanted):
    raw=path.read_bytes();need(sha(raw)==wanted,"whole fixed source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(path.read_bytes()==raw,"whole loaded source unchanged")
    return module,raw
def once(raw,old,new):
    need(raw.count(old)==1,"one whole exact adaptation context")
    return raw.replace(old,new,1)
def compose(parent,first):
    old,old_raw=load(PREVIOUS/"compose.py","cross2228_complete_composer",PREVIOUS_COMPOSER_SHA)
    emit_raw=(PREVIOUS/"emit.py").read_bytes()
    need(sha(emit_raw)==PREVIOUS_EMITTER_SHA,"entire original emitter")
    check,checker_raw=old.load(old.CONTRACT/"compose.py","cross2230_complete_checker",old.CHECKER_SHA256)
    previous,inherited=old.compose(parent);raw=check.read(first)
    need(previous==raw and pin(raw)==dict(bytes=FIRST_BYTES,sha256=FIRST_SHA),"whole original2228 reconstructed from exact2191")
    before=check.functions(raw);need(len(before)==2228,"all2228 complete first functions")
    canonical=once(before["cross217220_canonical"],b"fn cross217220_canonical(",b"fn cross217220_gradient_canonical(")
    canonical=once(canonical,b'"function":"u1542_rankn_adview_header_valid"',b'"function":"tb220_grad_valid"')
    storage=once(before["cross217220_exact_storage"],b"fn cross217220_exact_storage(",b"fn cross217220_gradient_exact_storage(")
    storage=once(storage,b'"function":"cross217220_canonical"',b'"function":"cross217220_gradient_canonical"')
    old_contract=before["cross217220_gradient_contract"]
    new_contract=once(old_contract,b'"function":"cross217220_exact_storage"',b'"function":"cross217220_gradient_exact_storage"')
    suffix=canonical+storage;candidate=once(raw,old_contract,new_contract)+suffix;after=check.functions(candidate)
    names={"cross217220_gradient_canonical","cross217220_gradient_exact_storage"}
    need(len(after)==2230 and set(after)==set(before)|names,"exact complete2230 population")
    need(all(after[n]==body for n,body in before.items() if n!="cross217220_gradient_contract"),"all2227 other complete functions byte-identical")
    restored=once(candidate[:-len(suffix)],new_contract,old_contract)
    need(restored==raw and sha(restored)==FIRST_SHA,"entire first2228 byte inverse including all nonfunction bytes")
    need(once(once(canonical,b"fn cross217220_gradient_canonical(",b"fn cross217220_canonical("),
        b'"function":"tb220_grad_valid"',b'"function":"u1542_rankn_adview_header_valid"')==before["cross217220_canonical"],
        "complete canonical role adaptation inverse")
    need(once(once(storage,b"fn cross217220_gradient_exact_storage(",b"fn cross217220_exact_storage("),
        b'"function":"cross217220_gradient_canonical"',b'"function":"cross217220_canonical"')==before["cross217220_exact_storage"],
        "complete Storage adaptation inverse")
    signatures={m[1]:([p[1]for p in check.parameters(m[2])],m[3])for m in check.FUNCTION.finditer(candidate)}
    for name in names|{"cross217220_gradient_contract"}:check.check_ssa(name,after[name],signatures)
    need({m[1]for m in check.CALL.finditer(candidate)}-set(signatures)=={m[1]for m in check.CALL.finditer(raw)}-set(signatures),"no new native dependency")
    protected=("tb220_grad_valid","tb220_grad_layout","typed_autograd217_gradient_valid","typed_autograd217_gradient_structure",
        "cross217220_canonical","cross217220_exact_storage","cross217220_leaf_contract","tb221_backward","tb_ieee_accumulation_pass","graph_collect_since")
    need(all(after[n]==before[n]for n in protected),"whole original role/mutation/lifetime predicates")
    report=dict(schema="heptatorch.cross-family-gradient-role-source.v2",status="PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",
        parent=dict(path=str(first),**pin(raw),functions=2228),original2191_source_admission=inherited,
        candidate=dict(**pin(candidate),functions=2230),changed_function=dict(name="cross217220_gradient_contract",before=pin(old_contract),after=pin(new_contract)),
        added_functions={n:pin(after[n])for n in sorted(names)},all2227_other_functions_unchanged=True,whole2228_byte_inverse=True,
        whole2191_inverse_through_frozen_composer=True,original_gradient_requires_grad_zero_preserved=True,
        original_leaf_and_view_requires_grad_one_preserved=True,both_original_gradient_role_validators_unchanged=True,
        all_geometry_and_storage_predicates_preserved=True,runtime_qualified=False,native_executed=False,full_pytorch_rewrite_complete=False,
        original_first_backward_failure_preserved=True,
        producer_sources={"compose.py":pin(check.read(HERE/"compose.py")),"previous/compose.py":pin(old_raw),
            "previous/emit.py":pin(emit_raw),"contract/compose.py":pin(checker_raw)})
    need(check.read(first)==raw and (PREVIOUS/"compose.py").read_bytes()==old_raw and (PREVIOUS/"emit.py").read_bytes()==emit_raw,
        "all complete source inputs unchanged")
    return candidate,report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("parent","first","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();raw,report=compose(a.parent.resolve(strict=True),a.first.resolve(strict=True))
    a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(raw)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in ("status","candidate","whole2228_byte_inverse","runtime_qualified")},sort_keys=True))
if __name__=="__main__":main()
