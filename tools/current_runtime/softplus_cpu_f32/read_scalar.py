#!/usr/bin/env python3
"""Pure complete Softplus scalar192 replay through the original native predicates.

Only the fixture's Torch observation statements are replaced with the actual
live-sealed saved fixture snapshots. Every original native command, comparison,
rollback, token, metadata, release and recovery statement remains in place.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LIBRARY="deb1579674d861719d7f0e6e2e6420817b612386b2d3f2306c5d1ca7483b2073"
QUALIFIER="318346a580baf29c92cfab88c7c85872c43ac5f25c1ca2bfca1e15e5a59274c7"
MAIN_ROLE=dict(path="tools/current_runtime/softplus_cpu_f32/qualify_main.py",
               sha256="9575403eca19d13f0459731ffb9200da9ec8ec6c5291b9a33f80746f648ac26a")

OBSERVATION_BLOCK="    tr = strict.tensor(torch, raw).requires_grad_()\n    tv = torch.as_strided(tr, (2,), (1,), 0)\n    tv.retain_grad()\n    ty = torch.nn.functional.softplus(tv, beta=VALID_BETA, threshold=VALID_THRESHOLD)\n    ts = strict.tensor(torch, seed_raw)\n    ty.backward(ts)\n"


def need(value,message):
    if not value:raise AssertionError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def fixture_adapter(source,module):
    need(sha(source)==QUALIFIER,"entire original scalar producer before reference adaptation")
    text=source.decode()
    tree=ast.parse(text)
    matches=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="fixture"]
    need(len(matches)==1,"one complete original fixture definition")
    original=ast.get_source_segment(text,matches[0])
    replacements=(
        ("def fixture(torch, state, native):","def saved_fixture(torch, state, native):"),
        (OBSERVATION_BLOCK,'    reference = state["saved_fixture_reference"]\n'),
        ("strict.logical_raw(tr.grad)",'bytes.fromhex(reference["root"]["logical_hex"])'),
        ("strict.snapshot(tr.grad), strict.snapshot(tv.grad)",
         'reference["root"], reference["retained"]'),
    )
    derived=original
    for before,after in replacements:
        need(derived.count(before)==1,"one complete declared reference-observation substitution")
        derived=derived.replace(before,after)
    recovered=derived
    for before,after in reversed(replacements):
        need(recovered.count(after)==1,"unambiguous complete saved-reference inverse")
        recovered=recovered.replace(after,before)
    need(recovered==original,"entire original fixture recovered without changing native predicates")
    derived_tree=ast.parse(derived)
    need(not any(isinstance(node,ast.Name) and node.id in ("torch","tr","tv","ty","ts")
                 for node in ast.walk(derived_tree)),
         "the adapter contains no remaining live Torch or fabricated Torch object")
    namespace=dict(module.__dict__)
    exec(compile(derived,"<frozen-saved-reference-fixture>","exec",dont_inherit=True,optimize=0),namespace)
    adapter=namespace["saved_fixture"]
    proof=dict(schema="heptatorch.softplus-scalar.saved-fixture-adapter.v1",
        original_qualifier_sha256=QUALIFIER,
        original_fixture_sha256=sha(original.encode()),saved_fixture_sha256=sha(derived.encode()),
        exact_replacements=[list(pair) for pair in replacements],
        complete_original_fixture_definition=original,
        complete_saved_fixture_definition=derived,
        complete_original_fixture_inverse_verified=True,
        every_original_native_statement_and_predicate_preserved=True,
        only_live_Torch_observation_statements_replaced=True,
        no_Torch_object_emulated=True,fresh_oracle_execution_claimed=False)
    return adapter,proof


def replay_scalar(record,library):
    common,lib,strict,qualifier,main=(record[key] for key in ("common","lib","strict","qualifier","main"))
    target,report,spec=record["target"],record["report"],record["spec"]
    need(spec["kind"]=="scalar-refusal" and spec["qualifier"]==
         dict(path="tools/current_runtime/softplus_cpu_f32/qualify_scalar_refusal.py",sha256=QUALIFIER)
         and qualifier.MAIN==MAIN_ROLE["sha256"] and qualifier.SOFTPLUS==65549 and qualifier.BATCH==16,
         "exact frozen scalar producer, main observer and bounded case batching")
    expected_report=dict(schema="heptatorch.softplus-cpu-f32.scalar-refusal192.v1",
        status="PASS_ACTUAL_SCALAR_REFUSAL192",functions=1020,cases=192,scalar_groups=12,
        single_call_refusals=96,atomic_refusals=96,recovery_first_backwards=96,
        actual_Torch_RuntimeErrors=192,native_scalar_conversion_status=1,
        every_complete_owner_transaction_rollback=True,
        every_prior_root_and_retained_gradient_token_preserved=True,
        borrowed_getter_aliases_released=False,all_terminal_resource_counts_restored=True)
    need(all(report.get(key)==value for key,value in expected_report.items()),
         "every original scalar/refusal/recovery report predicate")
    cases=lib.jsonfile(target/"scalar-cases-input.json")
    actual_rows=lib.jsonlines(target/"scalar-actual-cases.jsonl")
    need(cases==qualifier.cases() and len(cases)==len(actual_rows)==192
         and [row["index"] for row in cases]==[row["index"] for row in actual_rows]==list(range(192)),
         "all original192 input and actual result rows in order")
    need({path.name for path in (target/"expected-scalar").iterdir()}==
         {"case-%03d.json"%index for index in range(192)},
         "all and only the original actual Torch expected snapshots")
    need(lib.jsonfile(target/"owners.json")==report["owner_files"],"complete original final Owner manifest")
    source=lib.read(record["qualifier_path"],QUALIFIER)
    adapter,proof=fixture_adapter(source,qualifier)
    common.dump(record["output"]/"fixture-source-inverse.json",proof)
    family,counters=common.matrix_contract(source)
    need(family=="softplus-scalar-refusal192" and len(record["processes"])==12,
         "all original twelve native sessions and the full numerical counter initialization")
    state=record["state"];state["main_gate"]=main
    original_fixture=qualifier.fixture
    seen=0
    try:
        qualifier.fixture=adapter
        for ordinal,process in enumerate(record["processes"]):
            need(process["family"]==family and process["first_case"]==seen
                 and process["cases"]==16 and process["path"]=="native-scalar-%03d"%ordinal,
                 "exact original process order, path and sixteen-case scope")
            replay=library.session(record,ordinal)
            for index in range(seen,seen+16):
                expected=lib.jsonfile(target/"expected-scalar"/("case-%03d.json"%index))
                need(expected["index"]==index,"same complete original observed reference row")
                actual_row=actual_rows[index]
                state["saved_fixture_reference"]=dict(root=actual_row["prior_root_reference"],
                    retained=actual_row["prior_retained_reference"])
                need(all(reference["logical_hex"]=="0000003f0000003f"
                     for reference in state["saved_fixture_reference"].values()),
                     "saved x0/beta2 fixture gradients have the exact original half derivative")
                actual=qualifier.execute(None,state,replay,cases[index],expected,counters)
                need(actual==actual_row,"all original rollback, metadata, token and recovery predicates replayed")
            library.close_session(record,replay,details=dict(cases=16,first_case=seen,
                all_original_execute_predicates_replayed=True,saved_fixture_adapter_used=True))
            seen+=16
        need(seen==192 and counters==report["numerical_checks"]
             and sum(row["refusal_frames"] for row in record["closed"])==192
             and sum(row["frames"] for row in record["closed"])==report["frames"],
             "every original case, numeric counter, refusal and physical frame accounted for")
    finally:
        qualifier.fixture=original_fixture
    scope=dict(saved_reference_only=True,all_original_numerical_predicates_replayed=True,
        cases=192,actual_reference_refusals_retained=192,atomic_rollbacks=96,
        recovery_first_backwards=96,all_prior_root_and_retained_tokens_replayed=True,
        all_original_execute_definition_bytes_unchanged=True,
        saved_fixture_adapter=proof,fixture_source_inverse_sha256=sha(
            (record["output"]/"fixture-source-inverse.json").read_bytes()),
        numerical_checks=counters,no_Torch_object_emulated=True)
    return library.finish_record(record,scope)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","spec","outer-terminal-status","outer-stdout","outer-stderr","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-seal-sha256","expected-reader-sha256","expected-outer-job-id",
                 "expected-outer-terminal-sha256","expected-outer-stdout-sha256","expected-outer-stderr-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"complete scalar physical reader")
    path=ROOT/"tools/current_runtime/activation_matrix_execution/resource_record.py"
    raw=path.read_bytes();need(sha(raw)==LIBRARY,"complete original shared resource admission and finalizer")
    spec=importlib.util.spec_from_file_location("softplus_scalar_resource_physical_record",path)
    library=importlib.util.module_from_spec(spec);sys.modules[spec.name]=library
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),library.__dict__)
    record=None
    try:
        record=library.open_record(args,Path(__file__).resolve(),args.expected_reader_sha256,
            MAIN_ROLE,expected_library_sha256=LIBRARY)
        replay_scalar(record,library)
    except BaseException:
        if record is not None:library.failure(record)
        raise


if __name__=="__main__":main()
