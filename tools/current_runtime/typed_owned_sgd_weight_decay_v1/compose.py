#!/usr/bin/env python3
"""Add bounded weight decay to the fixed combined typed-owned SGD 2269 runtime."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PARENT_SHA="184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"
PARENT_FUNCTIONS=2269
RESULT_FUNCTIONS=2275
SUPPORT=HERE.parent/"typed_owned_sgd_v1"
UPSTREAM=HERE.parent/"typed_owned_sgd_maximize_v1"
SUPPORT_COMPOSER_SHA="2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
SUPPORT_EMITTER_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"

def load(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def compose(parent):
    import hashlib
    support_raw=(SUPPORT/"compose.py").read_bytes()
    if hashlib.sha256(support_raw).hexdigest()!=SUPPORT_COMPOSER_SHA:
        raise ValueError("fixed whole parent source validator")
    check=load(SUPPORT/"compose.py","weight_decay_parent_source_validator")
    need,read,identity,functions=check.need,check.read,check.identity,check.functions
    parent=Path(parent).absolute();raw=read(parent,PARENT_SHA);before=functions(raw,True)
    need(len(before)==PARENT_FUNCTIONS,"exact 2269 parent function census")
    paths=[parent,HERE/"compose.py",HERE/"emit.py",HERE/"changes.hepta",HERE/"kernels.hepta",
           SUPPORT/"compose.py",SUPPORT/"emit.py"]
    lock=json.loads(read(UPSTREAM/"upstream-source-lock.json"))
    need(lock["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and set(lock["files"])=={"upstream/sgd.py","upstream/LICENSE"},"exact fixed Torch source lock")
    paths.append(UPSTREAM/"upstream-source-lock.json")
    for name,row in lock["files"].items():
        body=read(UPSTREAM/name,row["sha256"]);need(len(body)==row["bytes"],"complete upstream source bytes")
        paths.append(UPSTREAM/name)
    inputs={str(p):identity(read(p)) for p in paths}
    need(inputs[str(SUPPORT/"compose.py")]["sha256"]==SUPPORT_COMPOSER_SHA,"parent validator identity")
    need(inputs[str(SUPPORT/"emit.py")]["sha256"]==SUPPORT_EMITTER_SHA,"parent emitter identity")
    emitter=load(HERE/"emit.py","weight_decay_authoring")
    changes,helpers=emitter.authored()
    need(set(changes)=={"tosgd_config","tosgd_defaults","tosgd_word_valid","tosgd_occurrence"},
         "exact four changed entry points")
    need(read(HERE/"changes.hepta")==b"".join(changes.values()),"complete authored replacement file")
    need(read(HERE/"kernels.hepta")==b"".join(helpers.values()),"complete authored helper file")
    need(functions(read(HERE/"changes.hepta"))==changes,"complete replacement function parsing")
    need(functions(read(HERE/"kernels.hepta"))==helpers,"complete helper function parsing")
    additions=dict(helpers);aliases=[]
    for name in changes:
        alias="tosgd_wd_previous_"+name.removeprefix("tosgd_")
        old=before[name]
        aliased=old.replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
        need(aliased.replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)==old,
             "whole alias inverse "+name)
        additions[alias]=aliased
        aliases.append(dict(original=name,alias=alias,before=identity(old),after=identity(aliased),
                            complete_function_inverse=True))
    need(len(additions)==6 and not (set(additions)&set(before)),"six disjoint added complete functions")
    candidate=raw
    for name,body in changes.items():
        need(candidate.count(before[name])==1,"one exact replacement "+name)
        candidate=candidate.replace(before[name],body,1)
    tail=b"".join(additions.values());candidate+=tail
    after=functions(candidate,True)
    need(len(after)==RESULT_FUNCTIONS,"exact 2275 successor function census")
    need(set(before)&set(after)==set(before),"all original function names preserved")
    for name in before:
        if name not in changes:need(after[name]==before[name],"unchanged whole parent function "+name)
    for name in set(changes)|set(additions):check.check_ssa(name,after[name])
    need(check.external(before)==check.external(after),"no new runtime imports")
    inverse=candidate[:-len(tail)]
    for name,body in reversed(list(changes.items())):
        need(inverse.count(body)==1,"complete replacement inverse "+name)
        inverse=inverse.replace(body,before[name],1)
    need(inverse==raw,"entire byte-for-byte 2269 parent inverse")
    for path,row in inputs.items():need(identity(read(path))==row,"complete producer input unchanged "+path)
    report=dict(schema="heptatorch.typed-owned-sgd.weight-decay-source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE",parent=identity(raw),source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],parent_functions=PARENT_FUNCTIONS,functions=RESULT_FUNCTIONS,
        changed_parent_functions=sorted(changes),unchanged_parent_functions=PARENT_FUNCTIONS-len(changes),
        added_functions=list(additions),complete_parent_inverse=True,retained_parent_aliases=aliases,input_files=inputs,
        new_opcodes=[],existing_opcodes=list(range(71,80)),optimizer_algorithm_kind=3,
        option_expansion=dict(weight_decay="nonnegative finite F32 wire scalar",
                              step_alpha="must narrow to finite Half or BFloat16"),
        old_zero_decay_occurrence_preserved_as_complete_alias=True,
        inherited_options=dict(dampening=0,nesterov=False,maximize=[False,True]),
        gradient_transform=dict(
            operation_order=["typed negation when maximize","typed grad.add(param, alpha=weight_decay)",
                             "unchanged momentum","unchanged parameter update"],
            complete_inherited_functions={name:identity(before[name]) for name in
                ("half_neg_value","tsgd229_value","tsgd229_finite","tosgd_momentum_update","tsgd229_update")},
            actual_private_temporary_tensor=True,temporary_version=0,defined_empty_allocates_real_tensor=True,
            original_gradient_mutated=False,original_gradient_version_changed=False,
            vector_width_elements=32,scalar_tail_nan_rules_preserved=True,
            zero_test_uses_original_f32_scalar_not_narrowed_alpha=True),
        temporary_released_on_success=True,failures_use_complete_owner_transaction_rollback=True,
        all_none_steps_delegate_unchanged=True,old_optimizer_kinds_0_1_2_preserved=True,ua_family_removed=False,
        genuine_owned_momentum_views_preserved=True,
        native_executed=False,actual_torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path);args=parser.parse_args()
    if args.output.exists():raise ValueError("fresh output directory required")
    source,report=compose(args.parent);args.output.mkdir(parents=True)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source_sha256","functions","complete_parent_inverse")}))
if __name__=="__main__":main()
