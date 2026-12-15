#!/usr/bin/env python3
"""Compose terminal mixed-view Add over the fully frozen2230 source."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_SHA="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
PARENT_BYTES=6896057
PARENT_FUNCTIONS=2230
FUNCTIONS=2280
CHECKER_SHA="3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
PREVIOUS_SHA="9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def load(path,name,expected=None):
    raw=path.read_bytes()
    if expected is not None:need(sha(raw)==expected,"whole frozen helper "+name)
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(path.read_bytes()==raw,"whole loaded helper unchanged");return m,raw
def compose(ancestor,parent):
    checker,checker_raw=load(HERE.parent/"cross_family_contract_v1"/"compose.py","cross224_checker",CHECKER_SHA)
    previous,previous_raw=load(HERE.parent/"cross_family_views_v3"/"compose.py","cross224_previous",PREVIOUS_SHA)
    E,emitter_raw=load(HERE/"emit.py","cross224_emit")
    parent=Path(parent).resolve(strict=True);ancestor=Path(ancestor).resolve(strict=True)
    raw=checker.read(parent);need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA),"whole exact2230 parent")
    receipt_path=parent.parent/"source-admission.json";receipt_raw=checker.read(receipt_path);receipt=json.loads(receipt_raw)
    reconstructed,old_proof=previous.compose(ancestor,Path(receipt["parent"]["path"]))
    need(reconstructed==raw and old_proof==receipt,"complete2230/2230role/2228/2191 source proofs reexecuted")
    before=checker.functions(raw)
    need(len(before)==PARENT_FUNCTIONS and not any(n.startswith(E.PREFIX)for n in before),"fresh namespace over all2230 functions")
    # This is an opcode check over the exact real dispatcher, not a function-count check.
    need(b'{"value":2301}' not in before["ua_frame_family"] and b'{"value":224}' not in before["state_header"],
         "new opcode2301 and owner family224 absent from frozen protocol")
    replacements_text,additions_text,adaptations=E.generate({n:b.decode()for n,b in before.items()})
    replacements={n:b.encode()for n,b in replacements_text.items()}
    additions=[b.encode()for b in additions_text]
    need(len(replacements)==20 and all(n in before for n in replacements),"exact20 shared gateway/protocol bodies")
    rewritten=raw
    for n,new in replacements.items():
        need(rewritten.count(before[n])==1 and checker.functions(new).keys()=={n},"one full replacement")
        rewritten=rewritten.replace(before[n],new,1)
    suffix=b"".join(additions);candidate=rewritten+suffix
    after=checker.functions(candidate);added=checker.functions(suffix)
    need(len(after)==FUNCTIONS and len(added)==50 and set(after)==set(before)|set(added),"entire2280 native inventory")
    need(all(after[n]==b for n,b in before.items()if n not in replacements),"all2210 other whole parent functions unchanged")
    frozen=["entry","tb221_chain_leaf","tb221_backward","tb221_create","tb221_graph_node_release_ordered",
            "tb220_grad_valid","tb220_grad_layout","tb220_bound_base_valid","tb_ieee_accumulation_pass",
            "typed_autograd217_accumulate","tad218_backward","tad218_create_add","tad218_create_view",
            "graph_collect_since","gradient_gc_enqueue","node_retain","node_release","finish_command",
            "cross217220_create220","cross217220_create217","cross217220_backward","cross217220_gradient_contract"]
    need(all(after[n]==before[n]for n in frozen),"whole prior numerical/gradient/GC/ordered-release core immutable")
    def renamed(body,old,new):
        start=("fn "+old+"(").encode();need(body.startswith(start),"whole rename header")
        return ("fn "+new+"(").encode()+body[len(start):]
    for n in replacements:
        alias=E.PREFIX+"previous_"+n
        need(after[alias]==renamed(before[n],n,alias),"whole original gateway preserved")
    restored=candidate[:-len(suffix)]
    for n,new in reversed(list(replacements.items())):
        need(restored.count(new)==1,"one complete inverse gateway")
        restored=restored.replace(new,before[n],1)
    need(restored==raw,"complete2230 byte inverse including nonfunction bytes")
    adapted_proofs={}
    for new,proof in adaptations.items():
        source=proof["source"];value=proof["after"]
        for old,changed,count in reversed(proof["changes"]):
            need(value.count(changed)==count,"complete adaptation inverse context")
            value=value.replace(changed,old)
        restored_body=renamed(value.encode(),new,source)
        need(restored_body==before[source] and after[new]==proof["after"].encode(),"entire adapted body inverse")
        adapted_proofs[new]=dict(source=source,before=pin(before[source]),after=pin(after[new]),
                                changes=proof["changes"],whole_body_inverse=True)
    signatures={m[1]:([p[1]for p in checker.parameters(m[2])],m[3])for m in checker.FUNCTION.finditer(candidate)}
    need({m[1]for m in checker.CALL.finditer(candidate)}-set(signatures)==
         {m[1]for m in checker.CALL.finditer(raw)}-set(signatures),"no new undeclared dependency")
    for n in set(replacements)|set(added):checker.check_ssa(n,after[n],signatures)
    closure={};stack=["cross224_add_common"]
    while stack:
        n=stack.pop()
        if n in closure:continue
        need(n in after,"resolved Add header closure")
        callees=sorted({m[1].decode()for m in checker.CALL.finditer(after[n])})
        closure[n]=dict(**pin(after[n]),callees=callees);stack.extend(callees)
    need(not({"cross224_add_leaf","cross224_public_state","u1542_rankn_adview_public_state_valid",
              "u1542_rankn_adview_descriptor_valid"}&set(closure)),"no indirect Add common/descriptor/public-state recursion")
    own={name:pin(checker.read(HERE/name))for name in ("compose.py","emit.py","contracts.py","schedule.py")}
    report=dict(schema="heptatorch.cross-family-terminal-add-source.v1",
        status="PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",
        parent=dict(path=str(parent),**pin(raw),functions=PARENT_FUNCTIONS),
        candidate=dict(**pin(candidate),functions=FUNCTIONS),
        complete2230_source_admission=dict(path=str(receipt_path),**pin(receipt_raw)),
        producer_sources=own,frozen_checker=pin(checker_raw),frozen_previous=pin(previous_raw),
        parent_functions={n:pin(b)for n,b in before.items()},
        changed_functions={n:dict(before=pin(before[n]),after=pin(after[n]),alias=E.PREFIX+"previous_"+n)for n in replacements},
        added_functions={n:pin(b)for n,b in added.items()},adaptations=adapted_proofs,
        complete_header_closure=closure,complete_parent_byte_inverse=True,
        all2210_other_parent_bodies_unchanged=True,complete20_original_gateway_aliases_preserved=True,
        all_previous_source_inverses_reexecuted=True,typed_SSA_all_new_and_changed=True,
        opcode=2301,owner_family=224,metadata_bytes=64,metadata_fields=["magic","schema","self","selfUID","left","leftUID","right","rightUID"],
        shared_leaf_common_ancestor_merge=True,distinct_leaves_contributions_before_commit=True,
        terminal_add_only=True,retain_graph_required=True,
        legacy2300_and_all_original_parent_functions_preserved=True,
        native_compiler_executed=False,native_runtime_executed=False,actual_fixed_torch_reference_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,
        scope="Opt-in2301 terminal Add of two mixed217/220 canonical positive-contiguous rank5..64 Half/BF16 view chains, count2..262144, each depth1..8; same or distinct nonaliasing leaves; finite bounded Add math with complete error7 rollback on nonfinite forward/seed/prior/result. Original2300 IEEE scope unchanged. No nested Add, view-of-Add, arbitrary DAG, lower-rank or retain_graph=False qualification.")
    need(checker.read(parent)==raw and checker.read(receipt_path)==receipt_raw and (HERE/"emit.py").read_bytes()==emitter_raw,"all parent/producer inputs unchanged")
    return candidate,report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in("ancestor","parent","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();raw,report=compose(a.ancestor,a.parent)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").open("xb").write(raw)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in("status","candidate","complete_parent_byte_inverse","runtime_qualified")},sort_keys=True))
if __name__=="__main__":main()
