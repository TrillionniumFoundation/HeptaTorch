#!/usr/bin/env python3
"""Compose the explicit captured-error owned SGD mode on strict-alpha 2278."""
import argparse
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_SHA="aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad"
PARENT_FUNCTIONS=2278
RESULT_FUNCTIONS=2299
SUPPORT=HERE.parent/"typed_owned_sgd_v1"
UPSTREAM=HERE.parent/"typed_owned_sgd_maximize_v1"
SUPPORT_COMPOSER_SHA="2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
SUPPORT_EMITTER_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"

def load(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def compose(parent):
    import hashlib
    if hashlib.sha256((SUPPORT/"compose.py").read_bytes()).hexdigest()!=SUPPORT_COMPOSER_SHA:
        raise ValueError("fixed whole parent source validator")
    check=load(SUPPORT/"compose.py","captured_parent_source_validator")
    need,read,identity,functions=check.need,check.read,check.identity,check.functions
    parent=Path(parent).absolute();raw=read(parent,PARENT_SHA);before=functions(raw,True)
    need(len(before)==PARENT_FUNCTIONS,"exact 2278 parent function census")
    paths=[parent,*[HERE/name for name in ("compose.py","emit.py","derive.py","changes.hepta",
        "kernels.hepta","derived-changes.hepta","derived-kernels.hepta","protocol.json","client.py")],
        SUPPORT/"compose.py",SUPPORT/"emit.py",UPSTREAM/"upstream-source-lock.json"]
    lock=json.loads(read(UPSTREAM/"upstream-source-lock.json"))
    need(lock["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
        set(lock["files"])=={"upstream/sgd.py","upstream/LICENSE"},"exact fixed Torch source lock")
    for name,row in lock["files"].items():
        body=read(UPSTREAM/name,row["sha256"]);need(len(body)==row["bytes"],"complete upstream bytes")
        paths.append(UPSTREAM/name)
    inputs={str(p):identity(read(p)) for p in paths}
    need(inputs[str(SUPPORT/"compose.py")]["sha256"]==SUPPORT_COMPOSER_SHA,"parent validator identity")
    need(inputs[str(SUPPORT/"emit.py")]["sha256"]==SUPPORT_EMITTER_SHA,"parent emitter identity")
    protocol=json.loads(read(HERE/"protocol.json"))
    need(protocol["opcode"]==72 and protocol["optimizer_kind"]==3 and protocol["request_mode"]==1
         and protocol["payload_words"]==8 and protocol["version"]==1,"exact new wire mode")
    emitter=load(HERE/"emit.py","captured_authoring")
    deriver=load(HERE/"derive.py","captured_complete_derivations")
    authored,helpers=emitter.authored();derived,variants,derivations=deriver.derived(before)
    for filename,table in (("changes.hepta",authored),("kernels.hepta",helpers),
                           ("derived-changes.hepta",derived),("derived-kernels.hepta",variants)):
        body=read(HERE/filename)
        need(body==b"".join(table.values()),"complete reproducible HIA file "+filename)
        need(functions(body)==table,"complete HIA function parsing "+filename)
    need(not (set(authored)&set(derived)) and not(set(helpers)&set(variants)),"disjoint authoring and derivation")
    changes={**authored,**derived};additions={**helpers,**variants}
    need(set(changes)=={"tosgd_command","tosgd_state_inventory","tosgd_drop","tosgd_audit_entry","tosgd_publish"},
         "exact five changed public/state entry points")
    need(len(helpers)==9 and len(variants)==7,"exact caught-control helper census")
    aliases=[]
    for name in changes:
        alias="tosgd_try_previous_"+name.removeprefix("tosgd_");old=before[name]
        aliased=old.replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
        need(aliased.replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)==old,
             "complete old function alias inverse "+name)
        additions[alias]=aliased
        aliases.append(dict(original=name,alias=alias,parent=identity(old),retained=identity(aliased),
                            complete_function_inverse=True))
    need(len(additions)==21 and not(set(additions)&set(before)),"21 distinct complete added functions")
    candidate=raw
    for name,body in changes.items():
        need(candidate.count(before[name])==1,"one complete parent replacement "+name)
        candidate=candidate.replace(before[name],body,1)
    tail=b"".join(additions.values());candidate+=tail
    after=functions(candidate,True)
    need(len(after)==RESULT_FUNCTIONS,"exact 2299 successor function census")
    need(set(before)&set(after)==set(before),"all original functions preserved")
    for name in before:
        if name not in changes:need(after[name]==before[name],"whole parent function unchanged "+name)
    for name in set(changes)|set(additions):check.check_ssa(name,after[name])
    need(check.external(before)==check.external(after),"no new external runtime imports")
    inverse=candidate[:-len(tail)]
    for name,body in reversed(list(changes.items())):
        need(inverse.count(body)==1,"complete replacement inverse "+name)
        inverse=inverse.replace(body,before[name],1)
    need(inverse==raw,"entire strict-alpha 2278 parent byte inverse")
    for path,row in inputs.items():need(identity(read(path))==row,"complete input unchanged "+path)

    report=dict(schema="heptatorch.typed-owned-sgd.captured-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=identity(raw),source=identity(candidate),source_sha256=identity(candidate)["sha256"],
        parent_functions=PARENT_FUNCTIONS,functions=RESULT_FUNCTIONS,
        changed_parent_functions=sorted(changes),unchanged_parent_functions=PARENT_FUNCTIONS-len(changes),
        added_functions=list(additions),retained_parent_aliases=aliases,complete_derivations=derivations,
        complete_parent_inverse=True,input_files=inputs,new_opcodes=[],optimizer_algorithm_kind=3,
        protocol=protocol,
        atomic_mode0_numeric_functions_unchanged=True,
        transport_failures_retain_complete_frame_rollback=True,
        caught_optimizer_error_is_transport_success_not_optimizer_success=True,
        successful_earlier_groups_committed=True,
        successful_earlier_occurrences_in_failing_group_committed=True,
        existing_momentum_mutations_before_learning_rate_error_committed=True,
        new_momentum_in_failing_group_discarded_before_state_writeback=True,
        group_init_state_keys_and_their_parameter_ownership_retained=True,
        state_representation={"absent":[0,0,0],"empty_mapping":[1,0,0],
            "momentum":["present=1","nonzero node","nonzero incarnation"]},
        empty_state_publish_returns_zero_without_owner_access=True,
        complete_nonzero_publish_alias=identity(before["tosgd_publish"]),
        strict_alpha_helper=identity(before["tosgd_checked_alpha"]),
        original_numeric_functions={name:identity(before[name]) for name in
            ("tosgd_wd_gradient","tosgd_max_negative_gradient","tosgd_momentum_update",
             "tosgd_new_momentum","tsgd229_update","tosgd_plan_group","tosgd_commit_group")},
        all_none_step_delegates_complete_original_fastpath=True,
        old_optimizer_kinds_0_1_2_preserved=True,ua_family_removed=False,
        native_executed=False,actual_torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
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
