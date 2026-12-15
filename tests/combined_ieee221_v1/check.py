#!/usr/bin/env python3
"""Source controls for the exact four IEEE admission successors; no native or Torch execution."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    "support.py": "dc49dcdd092f1a749c9f7a31ebb3bd6fd5f58295415432df792b220210d567c0",
    "source-edits.json": "26d91edbaa7f3fa64116785685656854b64279ce57b2b47bec2aed11162eba88",
    "derive.py": "dce4fec6ec86ec4f2da4e73717e1e31945f1caa3eeccfc0e3768bf7c07b236ec",
    "prepare.py": "bb29bac53dfa5f52bad62374cd3226a6038b2dee8314eb207a643882a275c4d5",
    "run.py": "63c1aa53847b2f0fde417e8d515c8dd0d3fea802d81809b5061412f55aa5faed"
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    for name,pin in PINS.items():
        raw = (HERE/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin, "whole current-domain adapter source"
        if name.endswith(".py"):
            compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
    spec = importlib.util.spec_from_file_location("ieee221_source_check_deriver",HERE/"derive.py")
    derive = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(derive)
    h = derive.helper()
    lock,originals = h.original_sources()
    staged,admission = derive.derive_sources()
    current = {name:staged[name] for name in originals}
    ledger = json.loads((HERE/"source-edits.json").read_bytes())
    ieee = h.read(h.ROOT/ledger["historical_ieee_scenarios"]["path"])
    controls = []
    def reject(label,producer,check):
        try:
            check(producer)
        except (AssertionError,ValueError):
            controls.append(label)
        else:
            raise AssertionError("source control was accepted: "+label)
    for index in h.MIGRATIONS:
        changed = dict(current)
        lines = changed["recipes.jsonl"].splitlines(keepends=True)
        need = b'"implementation_domain":"supported"'
        assert lines[index].count(need) == 1
        lines[index] = lines[index].replace(need,b'"implementation_domain":"unsupported"',1)
        changed["recipes.jsonl"] = b"".join(lines)
        reject("omitted-explicit-successor-"+str(index),changed,
               lambda candidate:derive.inspect_population(originals,candidate,ieee))
    changed = dict(current)
    needle = b"for index in (135,136,143,144):"
    assert changed["cases.py"].count(needle) == 1
    changed["cases.py"] = changed["cases.py"].replace(needle,b"for index in (132,136,143,144):",1)
    reject("wrong-original-refusal-promoted",changed,
           lambda candidate:derive.inspect_population(originals,candidate,ieee))
    for label,function,before,after in (
        ("changed-half-NaN-payload-rule","ieee221_add",b"|0x200",b"|0x201"),
        ("changed-bfloat16-NaN-rule","ieee221_add",b"0x7fc0",b"0x7fc1"),
        ("out-of-range-raw16-admission","ieee221_scatter",b"<=65535",b"<=65536"),
        ("changed-full-gradient-Version-predicate","ieee221_validate_record",
         b"versions[active]+=1",b"versions[active]+=0"),
        ("changed-original132-integer-predicate","legacy_validate_record",
         b"versions[active]+=1",b"versions[active]+=0"),
    ):
        changed = dict(current)
        body = derive.function(changed["model.py"],function)
        assert before in body
        damaged = body.replace(before,after,1)
        assert changed["model.py"].count(body) == 1
        changed["model.py"] = changed["model.py"].replace(body,damaged,1)
        reject(label,changed,lambda candidate:derive.inspect_model(originals,candidate,ieee))
    h.need(len(controls) == 10, "all ten actual current-domain source corruption controls")
    again,proof = derive.derive_sources()
    h.need(again == staged and proof == admission and h.original_sources() == (lock,originals),
           "complete current and historical source inputs remain unchanged")
    report = dict(schema="heptatorch.current-ieee221.source-preflight.v1",
        status="PASS_CURRENT_IEEE221_FULL148_SOURCE_CONTROLS_ONLY",
        current_cases=148,current_admitted=136,current_refusals=12,
        explicit_ieee_successor_indices=list(h.MIGRATIONS),unchanged_recipe_and_plan_population=144,
        original_sources=19,current_sources=19,retained_source_population_before_context=38,
        complete_source_admission=admission,source_controls=controls,
        source_control_count=10,source_profiles_bound=2345,native_executed=False,
        actual_Torch_executed=False,numerical_qualification_transferred=False,
        original_all148_failures_preserved=True,full_pytorch_rewrite_complete=False)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        h.dump(args.output,report)
    print(json.dumps({key:report[key] for key in ("status","current_cases","current_admitted",
          "current_refusals","source_control_count","native_executed")},sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
