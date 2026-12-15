#!/usr/bin/env python3
"""Reject a ninth mixed-view edge before220 allocates a child."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_views_v2"
PARENT_SHA="16a403eb229abe0663c7f04af34319eb0cf736fb00fdaf9702860498208a0a9c"
COMPOSER_SHA="aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def load(path,name,wanted):
    raw=path.read_bytes();need(sha(raw)==wanted,"whole frozen producer "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(path.read_bytes()==raw,"whole loaded source unchanged");return m,raw
def replacement(emitter):
    f=emitter.F("cross217220_create220",["readbuf","mutbuf","u64","u64","u64"])
    r,s,offset,length,parent=f.args
    leaf=f.call("tb221_source_leaf",s,parent,f.c(1))
    r,s,offset,length,parent,leaf=f.req(f.cmp("ne",leaf,f.c(0)),[r,s,offset,length,parent,leaf],"error7",[s])
    valid=f.call("cross217220_leaf_contract",s,leaf)
    r,s,offset,length,parent,leaf=f.req(f.cmp("eq",valid,f.c(1)),[r,s,offset,length,parent,leaf],"error7",[s])
    f.br(f.cmp("eq",parent,leaf),"create",[r,s,offset,length,parent],"depth",[r,s,offset,length,parent])
    r,s,offset,length,parent=f.block("depth",["readbuf","mutbuf","u64","u64","u64"])
    metadata=f.call("tb221_metadata",s,parent)
    r,s,offset,length,parent,metadata=f.req(f.cmp("ne",metadata,f.c(0)),[r,s,offset,length,parent,metadata],"error9",[s])
    depth=f.get(s,metadata,48)
    r,s,offset,length,parent=f.req(f.cmp("lt",depth,f.c(8)),[r,s,offset,length,parent],"error7",[s])
    f.jump("create",[r,s,offset,length,parent])
    r,s,offset,length,parent=f.block("create",["readbuf","mutbuf","u64","u64","u64"])
    f.ret(f.call("tb221_create",r,s,offset,length,parent))
    return f.finish().encode()
def compose(parent,current):
    previous,previous_raw=load(PREVIOUS/"compose.py","cross2230_gradient_role_composer",COMPOSER_SHA)
    current=Path(current).resolve(strict=True);raw=current.read_bytes();need(sha(raw)==PARENT_SHA,"whole fixed role-corrected2230 parent")
    previous_report_path=current.parent/"source-admission.json";previous_report_raw=previous_report_path.read_bytes()
    prior=json.loads(previous_report_raw)
    reconstructed,proof=previous.compose(parent,Path(prior["parent"]["path"]))
    need(reconstructed==raw and proof==prior,"complete original2230 composition and full parent inverse reexecuted")
    first,_=previous.load(previous.PREVIOUS/"compose.py","cross2228_for_depth",previous.PREVIOUS_COMPOSER_SHA)
    checker,_=first.load(first.CONTRACT/"compose.py","cross_depth_complete_checker",first.CHECKER_SHA256)
    emitter,emit_raw=first.load(first.HERE/"emit.py","cross_depth_fixed_ssa_emitter",previous.PREVIOUS_EMITTER_SHA)
    before=checker.functions(raw);old=before["cross217220_create220"];new=replacement(emitter)
    need(len(before)==2230 and raw.count(old)==1,"one complete original creation body")
    candidate=raw.replace(old,new,1);after=checker.functions(candidate)
    need(set(after)==set(before)and len(after)==2230 and all(after[n]==b for n,b in before.items()if n!="cross217220_create220"),
         "all2229 other whole native bodies unchanged")
    need(candidate.count(new)==1 and candidate.replace(new,old,1)==raw,"complete original2230 byte inverse including nonfunction bytes")
    signatures={m[1]:([p[1]for p in checker.parameters(m[2])],m[3])for m in checker.FUNCTION.finditer(candidate)}
    checker.check_ssa("cross217220_create220",new,signatures)
    need({m[1]for m in checker.CALL.finditer(candidate)}-set(signatures)=={m[1]for m in checker.CALL.finditer(raw)}-set(signatures),"no new native dependency")
    report=dict(schema="heptatorch.cross-family-depth-boundary-source.v3",status="PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",
        parent=dict(path=str(current),**pin(raw),functions=2230),candidate=dict(**pin(candidate),functions=2230),
        original2191_source_admission=prior["original2191_source_admission"],
        previous2230_source_admission=dict(path=str(previous_report_path),**pin(previous_report_raw)),
        changed_function=dict(name="cross217220_create220",before=pin(old),after=pin(new)),
        all2229_other_functions_unchanged=True,whole2230_byte_inverse=True,whole2228_and2191_inverses_reexecuted=True,
        original_gradient_role_repair_preserved=True,depth9_returns_argument_error7_before_allocation=True,
        original220_creator_and_backward_release_bodies_unchanged=True,
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,
        producer_sources={"compose.py":pin((HERE/"compose.py").read_bytes()),"previous/compose.py":pin(previous_raw),"fixed-emitter.py":pin(emit_raw)})
    need(current.read_bytes()==raw and previous_report_path.read_bytes()==previous_report_raw,"all parent source/receipt inputs unchanged")
    return candidate,report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in("parent","current","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();raw,report=compose(a.parent.resolve(strict=True),a.current.resolve(strict=True));a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(raw);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in("status","candidate","whole2230_byte_inverse","runtime_qualified")},sort_keys=True))
if __name__=="__main__":main()
