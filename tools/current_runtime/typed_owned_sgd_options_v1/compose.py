#!/usr/bin/env python3
"""Compose native dampening/Nesterov on the complete captured2299 parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PARENT_SHA="ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"
PARENT_FUNCTIONS=2299
RESULT_FUNCTIONS=2317
SUPPORT=HERE.parent/"typed_owned_sgd_v1"
UPSTREAM=HERE.parent/"typed_owned_sgd_maximize_v1"
CAPTURED=HERE.parent/"typed_owned_sgd_captured_v1"
SUPPORT_COMPOSER_SHA="2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
SUPPORT_EMITTER_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
CAPTURED_CLIENT_SHA="7b240b56deae3e04accb0777ce531fbeb19377c30fad7f10acf020cbd2ce13e9"
NUMERIC_FILES={
    "emit_numeric.py":(18935,"23d24da9aabd3f247d2c9bdec84966ba26617d3604cf26a9d94c522349fdb9e6"),
    "numeric-changes.hepta":(5302,"b01ad69cba4dc0a096137edb1c2de8ea1c0012f29c36ff3fdb22c1d36b960797"),
    "numeric-kernels.hepta":(22809,"f79cf94ea820dd21f439515c29de1f6ddc95a3052199882b02c38b1e8e641ce1"),
}
EXPECTED_CHANGES={"tosgd_word_valid","tosgd_config","tosgd_occurrence",
    "tosgd_try_occurrence","tosgd_try_catch_group","tosgd_try_payload"}

def load(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def compose(parent):
    if hashlib.sha256((SUPPORT/"compose.py").read_bytes()).hexdigest()!=SUPPORT_COMPOSER_SHA:
        raise ValueError("fixed whole-parent source validator")
    check=load(SUPPORT/"compose.py","options_parent_source_validator")
    need,read,identity,functions=check.need,check.read,check.identity,check.functions
    parent=Path(parent).absolute();raw=read(parent,PARENT_SHA);before=functions(raw,True)
    need(len(before)==PARENT_FUNCTIONS,"exact captured2299 parent function census")
    paths=[parent,*[HERE/name for name in ("compose.py","emit_numeric.py","emit_transport.py",
        "numeric-changes.hepta","numeric-kernels.hepta","transport-changes.hepta","protocol.json","client.py")],
        SUPPORT/"compose.py",SUPPORT/"emit.py",CAPTURED/"client.py",CAPTURED/"protocol.json",
        UPSTREAM/"upstream-source-lock.json"]
    lock=json.loads(read(UPSTREAM/"upstream-source-lock.json"))
    need(lock["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
        set(lock["files"])=={"upstream/sgd.py","upstream/LICENSE"},"fixed official Torch source lock")
    for name,row in lock["files"].items():
        body=read(UPSTREAM/name,row["sha256"]);need(len(body)==row["bytes"],"complete upstream bytes")
        paths.append(UPSTREAM/name)
    inputs={str(path):identity(read(path)) for path in paths}
    need(inputs[str(SUPPORT/"compose.py")]["sha256"]==SUPPORT_COMPOSER_SHA,"parent validator identity")
    need(inputs[str(SUPPORT/"emit.py")]["sha256"]==SUPPORT_EMITTER_SHA,"parent emitter identity")
    need(inputs[str(CAPTURED/"client.py")]["sha256"]==CAPTURED_CLIENT_SHA,"frozen old decoder identity")
    for filename,(size,digest) in NUMERIC_FILES.items():
        body=read(HERE/filename,digest)
        need(len(body)==size,"complete numeric r2 source file "+filename)
    protocol=json.loads(read(HERE/"protocol.json"))
    need(protocol["opcode"]==72 and protocol["optimizer_kind"]==3 and protocol["request_mode"]==1
        and protocol["version"]==1 and protocol["payload_words"]==8,"existing wire allocation")
    need(set(protocol["optimizer_exception"]["error_codes"])=={"1","2","3","4"},
         "exact extended exception codes")
    need(protocol["native_internal_encoding"]["occurrence_stride"]==8,"noncolliding internal code stride")
    numeric=load(HERE/"emit_numeric.py","options_numeric_r2")
    transport=load(HERE/"emit_transport.py","options_transport")
    numeric_changes,helpers=numeric.authored();codec_changes=transport.authored()
    for filename,table in (("numeric-changes.hepta",numeric_changes),
                           ("numeric-kernels.hepta",helpers),("transport-changes.hepta",codec_changes)):
        body=read(HERE/filename)
        need(body==b"".join(table.values()),"complete reproducible HIA file "+filename)
        need(functions(body)==table,"complete HIA function parsing "+filename)
    need(not set(numeric_changes)&set(codec_changes),"disjoint numeric and codec changes")
    changes={**numeric_changes,**codec_changes}
    additions=dict(helpers)
    need(set(changes)==EXPECTED_CHANGES,"exact six changed complete functions")
    need(len(numeric_changes)==4 and len(codec_changes)==2 and len(helpers)==12,"numeric/codec census")
    aliases=[]
    for name in changes:
        alias="tosgd_options_previous_"+name.removeprefix("tosgd_")
        old=before[name]
        retained=old.replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
        need(retained.replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)==old,
             "complete old function alias inverse "+name)
        need(alias not in additions,"distinct retained alias")
        additions[alias]=retained
        aliases.append(dict(original=name,alias=alias,parent=identity(old),retained=identity(retained),
                            complete_function_inverse=True))
    need(len(additions)==18 and not set(additions)&set(before),"18 distinct complete additions")
    candidate=raw
    for name,body in changes.items():
        need(candidate.count(before[name])==1,"one complete parent replacement "+name)
        candidate=candidate.replace(before[name],body,1)
    tail=b"".join(additions.values());candidate+=tail
    after=functions(candidate,True)
    need(len(after)==RESULT_FUNCTIONS,"exact options2317 successor census")
    need(set(before)&set(after)==set(before),"all original functions preserved")
    for name in before:
        if name not in changes:need(after[name]==before[name],"whole parent function unchanged "+name)
    for name in set(changes)|set(additions):check.check_ssa(name,after[name])
    need(check.external(before)==check.external(after),"no new external runtime imports")
    inverse=candidate[:-len(tail)]
    for name,body in reversed(list(changes.items())):
        need(inverse.count(body)==1,"complete replacement inverse "+name)
        inverse=inverse.replace(body,before[name],1)
    need(inverse==raw,"entire captured2299 parent byte inverse")
    for path,row in inputs.items():need(identity(read(path))==row,"complete input unchanged "+path)
    protected=("optimizer_defaults","tosgd_defaults","tosgd_create","tosgd_fill_group",
        "tosgd_plan_group","tosgd_commit_group","tosgd_try_step_execute","tosgd_try_command",
        "tosgd_try_emit_response","tosgd_try_dispose_plan","tosgd_state_inventory",
        "tosgd_publish","tosgd_drop","tosgd_audit_entry","tosgd_checked_alpha",
        "tosgd_momentum_update","tosgd_new_momentum","tsgd229_update","owned_optimizer_command")
    report=dict(schema="heptatorch.typed-owned-sgd.options-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=identity(raw),source=identity(candidate),source_sha256=identity(candidate)["sha256"],
        parent_functions=PARENT_FUNCTIONS,functions=RESULT_FUNCTIONS,
        changed_parent_functions=sorted(changes),unchanged_parent_functions=PARENT_FUNCTIONS-len(changes),
        added_functions=list(additions),retained_parent_aliases=aliases,complete_parent_inverse=True,
        input_files=inputs,numeric_source_revision="ad4aa2cf9d434cc918231e9ffc426668d92af1e6",
        numeric_files={name:identity(read(HERE/name)) for name in NUMERIC_FILES},
        protected_complete_parent_functions={name:identity(before[name]) for name in protected},
        new_opcodes=[],new_request_modes=[],optimizer_algorithm_kind=3,protocol=protocol,
        original_weight_decay_learning_rate_wire_payload_preserved=True,
        internal_occurrence_stride=8,external_exception_codes=[1,2,3,4],
        finite_original_f32_dampening=True,dampening_alpha_computed_as_binary64_one_minus_d=True,
        first_momentum_clone_does_not_apply_dampening=True,
        existing_momentum_multiply_completes_before_dampening_alpha_check=True,
        existing_momentum_multiply_and_add_have_separate_version_checks=True,
        nesterov_uses_a_separate_native_tensor=True,
        no_options_dispatch_uses_complete_previous_occurrence_aliases=True,
        no_tensor_numeric_runtime_in_python=True,ua_family_removed=False,
        transport_failures_retain_complete_frame_rollback=True,
        caught_optimizer_error_is_transport_success_not_optimizer_success=True,
        frozen_captured2299_mode_registry_unchanged=True,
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
    print(json.dumps({key:report[key] for key in ("status","source_sha256","functions","complete_parent_inverse")}))

if __name__=="__main__":main()
