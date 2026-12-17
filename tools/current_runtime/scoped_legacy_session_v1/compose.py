#!/usr/bin/env python3
"""Restore complete scoped/legacy transaction families on the sealed depth8 and positive-depth64 pair."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER = {"bytes":965760,"sha256":"d42deb04add54d3bca7461255b2dea53ff8f9ae5b24055212b43ec428dc1db90"}
GATEWAYS = {"bytes":9872,"sha256":"17849e67b49d189b8a7a192153d5b34cf9bdaae01e40a4288f80cd1d847a7450"}
SUPPORT = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/compose.py": {
        "bytes": 13327,
        "sha256": "0bfeb3580f93ad2c6180631702caef5a6f0bfdb2089a8b83e1c777bcaaa4c615"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/source-edits.json": {
        "bytes": 867253,
        "sha256": "b14e5218f07985c6cd8df3a9db003efb8d91c567111a13eb7c71875495b33320"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/patches.hepta": {
        "bytes": 14248,
        "sha256": "0d386c1ebd8df90bea5002e9bcd2e46157da96df69740cb2d40100e9afddb65f"
    }
}
CHANGED = ("entry", "command", "state_header")
FAMILIES = (0,217,220,223)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def same(raw, fact):
    need(identity(raw) == {key:fact[key] for key in ("bytes","sha256")},
         "every complete exact source identity")


def positions(raw, token):
    result, at = [], 0
    need(token, "nonempty exact source token")
    while True:
        at = raw.find(token,at)
        if at < 0:
            return result
        result.append(at)
        at += 1


def rewrite(original, row):
    same(original,row["original"])
    current = original
    for edit in row["edits"]:
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        same(current,edit["input"])
        need(len(positions(current,before)) == edit["count"]
             and positions(current,before) == edit["positions"],
             "every whole-source forward multiplicity and original byte position")
        current = current.replace(before,after)
        same(current,edit["output"])
    same(current,row["current"])
    global_inverse = current
    for edit in reversed(row["edits"]):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        same(global_inverse,edit["output"])
        need(len(positions(global_inverse,after)) == edit["count"],
             "every complete inverse replacement multiplicity")
        global_inverse = global_inverse.replace(after,before)
        same(global_inverse,edit["input"])
    need(global_inverse == original, "whole global inverse recovers every original byte")
    positioned = original
    states = []
    for edit in row["edits"]:
        states.append(positioned)
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        for at in reversed(edit["positions"]):
            need(positioned[at:at+len(before)] == before, "exact complete positioned forward")
            positioned = positioned[:at]+after+positioned[at+len(before):]
    need(positioned == current, "complete positional forward equals full global forward")
    for edit, prior in zip(reversed(row["edits"]),reversed(states)):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        shifted = [at+i*(len(after)-len(before)) for i,at in enumerate(edit["positions"])]
        for at in reversed(shifted):
            need(positioned[at:at+len(after)] == after,"whole positioned inverse interval")
            positioned = positioned[:at]+before+positioned[at+len(after):]
        need(positioned == prior,"every complete positional inverse stage")
    need(positioned == original, "whole positioned inverse recovers all original source")
    return current


def load(relative, name, inputs):
    path = ROOT / relative
    raw = path.read_bytes()
    same(raw,SUPPORT[relative])
    inputs[path] = raw
    specification = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes() == raw,"whole fixed source remains unchanged while loading")
    return module


def wrap(source, profile, ledger, legacy, gateway_map):
    row = ledger["profiles"][profile]
    original = legacy.units(source,HEADER,2440)
    result = rewrite(source,row)
    current = legacy.units(result,HEADER,2444)
    expected_names = set(original) | {"scope2440_previous_"+name for name in CHANGED} | {"scope2440_frame_family"}
    need(set(current) == expected_names and len(current) == 2444,
         "all2440 original names and exactly four complete added functions")
    need(set(row["unchanged_original_functions"]) == set(original)-set(CHANGED)
         and len(row["unchanged_original_functions"]) == 2437,
         "the complete unmodified original function population")
    for name,pin in row["unchanged_original_functions"].items():
        same(original[name],pin)
        need(current[name] == original[name],"every untouched original complete function")
    for name in CHANGED:
        alias = "scope2440_previous_"+name
        expected = original[name].replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
        need(current[name] == gateway_map[name] and current[alias] == expected,
             "each complete original entry/command/header body retained under an exact alias")
        same(original[name],row["changed_functions"][name]["before"])
        same(current[name],row["changed_functions"][name]["after"])
    need(current["scope2440_frame_family"] == gateway_map["scope2440_frame_family"],
         "one complete explicit scoped/legacy frame classifier")
    for name,pin in row["new_functions"].items():
        same(current[name],pin)
    before_external = set(legacy.CALL.findall(source))-{name.encode() for name in original}
    after_external = set(legacy.CALL.findall(result))-{name.encode() for name in current}
    need(before_external == after_external,"no added undeclared native dependency")
    typed = legacy.typed_gateways(current,(*CHANGED,"scope2440_frame_family"))
    proof = dict(original=identity(source),current=identity(result),functions=2444,
        complete_original_functions=2440,complete_unchanged_functions=2437,
        complete_original_aliases={name:identity(current["scope2440_previous_"+name]) for name in CHANGED},
        complete_gateways={name:identity(current[name]) for name in (*CHANGED,"scope2440_frame_family")},
        complete_typed_SSA=typed,whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        undeclared_native_dependencies_added=False)
    return result,proof


def compose(base_parent, profile):
    need(profile == "2444","one explicit scoped session paired profile")
    inputs = {}
    ledger_path,gateway_path = HERE/"source-edits.json",HERE/"gateways.hepta"
    ledger_raw,gateway_raw = ledger_path.read_bytes(),gateway_path.read_bytes()
    same(ledger_raw,LEDGER)
    same(gateway_raw,GATEWAYS)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-legacy-session.source-edits.v1"
         and ledger["functions"] == 2444 and ledger["parent_functions"] == 2440
         and ledger["transaction_family_word_offset"] == 4088
         and ledger["legacy_families"] == [217,220] and ledger["scoped_family"] == 223
         and ledger["explicit_scoped_opcode"] == 2300 and ledger["version"] == 1,
         "fixed complete scoped/legacy transaction source contract")
    same(base_parent,ledger["profiles"]["parent"]["original"])
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "scope2440_complete_legacy_source_validator",inputs)
    prior = load("tools/current_runtime/scoped_view_positive_depth64_v1/compose.py",
                 "scope2440_complete_original_depth_constructor",inputs)
    for relative,pin in SUPPORT.items():
        path = ROOT/relative
        raw = path.read_bytes()
        same(raw,pin)
        need(path not in inputs or inputs[path] == raw,"complete shared source agrees")
        inputs[path] = raw
    historical = inputs[ROOT/"tools/current_runtime/unified_autograd_v1/gateways.hepta"]
    old_gateways = b"".join(legacy.derive_gateways(historical).values())
    need(old_gateways == inputs[ROOT/"tools/current_runtime/legacy_autograd_session_v1/gateways.hepta"],
         "all four executed legacy2487 gateway bodies independently reconstructed from their entire historical source")
    reconstructed_gateways = rewrite(old_gateways,ledger["gateway_source"])
    need(reconstructed_gateways == gateway_raw,"five explicit full gateway edits and both complete inverses")
    gateway_map = legacy.units(gateway_raw,b"",4)
    need(tuple(gateway_map) == (*CHANGED,"scope2440_frame_family"),"exact complete wrapper source order")
    base_candidate,prior_proof = prior.compose(base_parent,"2440")
    same(base_candidate,ledger["profiles"]["candidate"]["original"])
    parent,parent_proof = wrap(base_parent,"parent",ledger,legacy,gateway_map)
    candidate,candidate_proof = wrap(base_candidate,"candidate",ledger,legacy,gateway_map)
    left,right = legacy.units(parent,HEADER,2444),legacy.units(candidate,HEADER,2444)
    differences = [name for name in left if left[name] != right[name]]
    need(differences == prior.TARGETS and all(left[name] == right[name] for name in left if name not in differences),
         "both guarded sources differ only in the same five complete depth/count boundary functions")
    need(all(inputs[path] == path.read_bytes() for path in inputs)
         and ledger_path.read_bytes() == ledger_raw and gateway_path.read_bytes() == gateway_raw,
         "every complete original source and ledger unchanged")
    proof = dict(schema="heptatorch.scoped-legacy-session.paired-source.v1",
        status="SOURCE_ONLY_SCOPED_SESSION_FAMILIES_DERIVED",profile="scoped_legacy_session_2444",
        functions=2444,original_parent_functions=2440,
        original_source=identity(parent),source=identity(candidate),
        base_parent=identity(base_parent),base_candidate=identity(base_candidate),
        complete_prior_scope_proof=prior_proof,complete_wrap_profiles=dict(parent=parent_proof,candidate=candidate_proof),
        complete_source_ledger=identity(ledger_raw),complete_replacement=identity(gateway_raw),
        complete_support={path.relative_to(ROOT).as_posix():identity(raw) for path,raw in inputs.items()},
        complete_gateway_source_inverse=True,complete_historical_gateway_derivation=True,
        changed_scope_functions=differences,unchanged_function_count=2439,
        complete_unchanged_functions={name:identity(left[name]) for name in left if name not in differences},
        transaction_family_word_offset=4088,allowed_committed_families=list(FAMILIES),
        legacy_version1_only=True,explicit_v2_v3_routes_unchanged=True,
        scoped2300_family=223,all_original_numerical_and_owner_inputs_unchanged=True,
        transaction_preflight_restored=True,successful_effect_commit_and_failure_rollback_preserved=True,
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        Owner_layout_changed=False,Owner_header_fields_added=False,
        function_arity_changed=False,command_format_or_version_changed=False,
        expected_status_or_raw_response_rewritten=False,
        source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    return parent,candidate,proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",choices=("2444",),required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    base = source_path.read_bytes()
    sources = {path:path.read_bytes() for path in
               (Path(__file__).resolve(),HERE/"source-edits.json",HERE/"gateways.hepta")}
    parent,candidate,proof = compose(base,args.parent)
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"producer").mkdir()
    for name,raw in (("base.hepta",base),("parent.hepta",parent),("aggregate.hepta",candidate)):
        (output/name).write_bytes(raw)
        need((output/name).read_bytes() == raw,"entire independently reproduced aggregate source")
    for path,raw in sources.items():
        (output/"producer"/path.name).write_bytes(raw)
    proof.update(parent_path=str(source_path),complete_base_copy="base.hepta",
        complete_parent_copy="parent.hepta",complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in sources.items()})
    need(source_path.read_bytes() == base and all(path.read_bytes() == raw ==
         (output/"producer"/path.name).read_bytes() for path,raw in sources.items()),
         "every actual constructor source and all retained copies remain unchanged")
    (output/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in
        ("status","profile","functions","original_source","source","runtime_qualified","public_qualification")},
        sort_keys=True))


if __name__ == "__main__":
    main()
