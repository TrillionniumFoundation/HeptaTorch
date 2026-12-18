"""Run the complete original37 conditional source join on the frozen 8773 subject.

This is a source compatibility proof. All execution, frame-family, numeric and
complete observed Owner premises remain required by the original consumers.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
REPO = HERE / "repository"
DOMAIN = "tools/current_runtime/original35_a38_dispatch_r151_v1"
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def need(value, message):
    if not value:
        raise ValueError("complete original37 source join: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "the frozen isolated Python policy")
    request_raw = (HERE / "request.json").read_bytes()
    request = json.loads(request_raw)
    need(request["schema"] == "heptatorch.original37-3398-source-join-request.r153.v1"
         and request["source_sha256"] == SOURCE and request["canonical_source_sha256"] == CANONICAL,
         "fixed complete actual3398 source proof request")
    before = {name: pin((HERE / name).read_bytes()) for name in request["inputs"]}
    need(before == request["inputs"], "all whole frozen inputs before execution")
    observed = {}

    def bind(path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
             "original canonical regular-file binding")
        name = str(path.relative_to(HERE))
        need(name in request["inputs"], "every source read is a frozen whole input: " + name)
        raw = path.read_bytes()
        need(pin(raw) == request["inputs"][name], "whole bound source identity: " + name)
        need(expected is None or pin(raw)["sha256"] == expected,
             "every original explicit source identity remains enforced: " + name)
        observed[name] = pin(raw)
        return raw

    def load(path, name):
        raw = bind(path)
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        need(bind(path) == raw, "complete module bytes unchanged during import")
        return module

    historical = HERE / "historical-domain"
    d = historical
    route_raw = bind(d / "command_route_domain.py")
    route_basis = bind(d / "basis-command-route-before-r152.py")
    route_inverse = json.loads(bind(d / "command-route-record-r152-inverse.json"))
    need(pin(route_raw) == route_inverse["derived"] and pin(route_basis) == route_inverse["original"]
         and len(route_inverse["replacements"]) == 1, "one exact caller dependency-pin derivation")
    restored = route_raw
    for row in reversed(route_inverse["replacements"]):
        before_text, after_text = row["before"].encode(), row["after"].encode()
        need(row["count"] == 1 and restored.count(after_text) == 1,
             "one complete dependency-pin inverse")
        restored = restored.replace(after_text, before_text, 1)
    need(restored == route_basis and
         route_inverse["replacements"][0]["before"] ==
         "33f239359175cc0d501fe4c7dd7c7ac4060dc466ebec67efb51a696adb6e9594" and
         route_inverse["replacements"][0]["after"] ==
         "1e9ea72b7100d9de83161c047375d03fe6085bedb7176fe0735d5e411e0d9272",
         "all original resource route predicates retained byte for byte")
    record = bind(d / "resource_record_domain.py")
    record_basis = bind(d / "basis-record-before-r152.py")
    append = bind(d / "record-append-r152.py")
    record_inverse = json.loads(bind(d / "record-r152-inverse.json"))
    need(record == record_basis + append and pin(record_basis) == record_inverse["original"]
         and pin(record) == record_inverse["derived"] and pin(append) == record_inverse["append"],
         "complete original record proof prefix and exact successor append")
    inventory_raw = bind(d / "runtime-inputs.json")
    inventory = json.loads(inventory_raw)
    inventory_inverse = json.loads(bind(HERE / "runtime-inputs-inverse.json"))
    inventory_basis = bind(HERE / "basis-v2-runtime-inputs.json")
    need(pin(inventory_raw) == inventory_inverse["derived"] and
         pin(inventory_basis) == inventory_inverse["original"], "complete live helper inventory identities")
    for name, expected in inventory["files"].items():
        need(pin(bind(d / name)) == expected, "entire declared helper inventory")
    recovered_inventory = json.loads(inventory_raw)
    for name, change in inventory_inverse["changes"].items():
        need(recovered_inventory["files"][name] == change["after"], "exact current helper inventory entry")
        if change["before"] is None:
            del recovered_inventory["files"][name]
        else:
            recovered_inventory["files"][name] = change["before"]
    need(encoded(recovered_inventory) == inventory_basis, "whole original helper inventory restored")

    d = REPO / DOMAIN
    derivation_reader = load(HERE / "source_join_derivations.py", "original37_complete_helper_derivations")
    helper_derivations = derivation_reader.prove(HERE, d, historical, bind)
    source = bind(HERE / "actual3398.hepta", SOURCE)
    canonical = bind(HERE / "canonical800.hepta", CANONICAL)
    inverse_raw = bind(HERE / "actual3398-canonical800-source-inverse.json",
                       request["canonical_inverse"]["sha256"])
    need(pin(inverse_raw) == request["canonical_inverse"], "whole independently executed current source inverse")
    inverse = json.loads(inverse_raw)
    need(inverse["source_sha256"] == SOURCE and inverse["canonical_source_sha256"] == CANONICAL
         and inverse["functions"] == 3398 and inverse["canonical_functions"] == 800
         and inverse["whole_source_inverse_exact"] is True and inverse["whole_round_trip_exact"] is True
         and inverse["all_definitions_and_order_accounted_for"] is True,
         "reuse only the bound independently executed complete actual3398 source inverse")
    runtime = load(REPO / "tools/current_runtime/successor_admission/runtime.py",
                   "original37_frozen_original_read_runtime")
    route = load(d / "command_route_domain.py", "original37_actual3398_typed_source_join")
    proof = route.prove_resource_sources(source, canonical, runtime, bind, inverse)
    full = proof["complete_actual_original37_obligations"]
    need(proof["source_sha256"] == SOURCE and proof["functions"] == 3398 and
         full["original_obligations"] == 37 and full["explicitly_admitted_changed_bodies"] == 10 and
         full["unchanged_complete_original_bodies"] == 27 and
         len(full["every_original_obligation"]) == 37 and len(proof["obligations"]) == 10,
         "all original37: ten complete explicit relations and27 whole original bodies")
    need(proof["conditional_source_verified"] is True and proof["family_trace_required"] is True and
         proof["family_trace_status"] == "PENDING_FULL_EXECUTION_TRACE" and
         proof["universal_family_word_noninterference_proved"] is False and
         proof["every_complete_actual_owner_requires_independent_domain_readback"] is True and
         full["complete_observed_lookup_and_Hold_certificates_required"] is True and
         full["intermediate_unobserved_Hold_tag4_absence_claimed"] is False and
         proof["original_dtype_domain"] == [0, 1, 2, 3],
         "all original conditional input and observed Owner premises remain open requirements")
    need(proof["original_numeric_or_resource_assertions_modified"] is False and
         proof["historical_bodies_substituted_for_actual_bodies"] is False and
         proof["native_executed"] is False and proof["Torch_executed"] is False and
         proof["runtime_qualification_transferred"] is False and
         proof["full_resource7_qualification_complete"] is False and
         proof["full_original35_qualified"] is False,
         "no numerical or native qualification transfer")
    after = {name: pin((HERE / name).read_bytes()) for name in request["inputs"]}
    need(after == before and (HERE / "request.json").read_bytes() == request_raw,
         "every complete frozen input unchanged after the complete original join")
    proof_raw = encoded(proof)
    compressed = gzip.compress(proof_raw, mtime=0)
    out = HERE / "actual"
    out.mkdir(exist_ok=False)
    (out / "complete-proof.json.gz").write_bytes(compressed)
    (out / "complete-proof.json.gz.base64").write_bytes(base64.b64encode(compressed) + b"\n")
    report = dict(schema="heptatorch.original37-3398-complete-source-join.r153.v1",
                  status="PASS_COMPLETE_ORIGINAL37_CONDITIONAL_SOURCE_JOIN",
                  source_sha256=SOURCE, canonical_source_sha256=CANONICAL, functions=3398,
                  original_obligations=37, explicitly_admitted_changed_bodies=10,
                  unchanged_complete_original_bodies=27, changed_relations=sorted(proof["obligations"]),
                  complete_proof=pin(proof_raw), gzip=pin(compressed),
                  actual3398_source_inverse=pin(inverse_raw),
                  actual3398_source_inverse_execution_commit=request["original_inverse_execution_commit"],
                  complete_current_helper_derivations=helper_derivations,
                  caller_whole_source_inverse=route_inverse, record_whole_source_inverse=record_inverse,
                  live_helper_inventory_inverse=inventory_inverse, whole_inputs_before=before,
                  whole_inputs_after=after, actual_bound_input_reads=observed,
                  all_inputs_unchanged=True, original_dtype_domain=[0, 1, 2, 3],
                  complete_observed_Owner_and_lookup_Hold_certificates_still_required=True,
                  family_source_and_complete_runtime_trace_still_required=True,
                  universal_family_word_noninterference_proved=False,
                  original7_numeric_cases_still_required=True,
                  original37_numeric_or_Owner_assertions_modified=False,
                  native_executed=False, Torch_executed=False, original33_executed=False,
                  original35_qualified=False, full_pytorch_rewrite_complete=False)
    report_raw = encoded(report)
    (out / "report.json").write_bytes(report_raw)
    print(json.dumps({key: report[key] for key in (
        "status", "original_obligations", "explicitly_admitted_changed_bodies",
        "unchanged_complete_original_bodies", "complete_proof", "gzip")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        out = HERE / "actual"
        out.mkdir(exist_ok=True)
        failure = dict(status="FAIL_COMPLETE_ORIGINAL37_SOURCE_JOIN_RETAINED",
                       source_sha256=SOURCE, traceback=traceback.format_exc(),
                       native_executed=False, Torch_executed=False,
                       original33_qualified=False, original35_qualified=False,
                       family_unconditional_source_gate_closed=False)
        (out / "failure.json").write_bytes(encoded(failure))
        raise
