#!/usr/bin/env python3
"""Actual pure-source controls for unbound original35 dtype templates.

The internal transformation fixture deliberately uses historical1009 identities;
it is never written as a candidate module and never admitted as actual1173.
"""
import argparse
import copy
import hashlib
import json
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def need(value, message):
    if not value:
        raise ValueError("dtype1173 source controls: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-template-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and "torch" not in sys.modules, "isolated unoptimized3.12, pure source only")
    own_raw = (HERE / "template-contract.json").read_bytes()
    need(sha(own_raw) == args.expected_template_contract_sha256, "complete externally pinned template contract")
    own = json.loads(own_raw)
    bind_raw = (HERE / "bind.py").read_bytes()
    need(sha(bind_raw) == own["inputs"]["bind.py"], "whole source binder")
    binder = types.ModuleType("dtype1173_controls_binder")
    binder.__file__ = str(HERE / "bind.py")
    exec(compile(bind_raw, binder.__file__, "exec", dont_inherit=True, optimize=0), binder.__dict__)
    template, _, _, _ = binder.source_contract(args.expected_template_contract_sha256)
    originals = {name: binder.read(ROOT / "tools/current_runtime/successor_dtype_observers" / name, pin)
                 for name, pin in template.ORIGINALS.items()}
    fixture = dict(native_sha256=template.OLD_NATIVE,
        observer_sha256=dict(template.OLD_OBSERVERS),
        module_name=template.MODULE_PREFIX + "controls_only")
    rendered, proofs = template.render(originals, fixture)
    positive = template.verify_render(originals, fixture, rendered, proofs)
    rows = []
    def refuses(label, call):
        failed = False
        try:
            call()
        except (ValueError, AssertionError, KeyError, TypeError):
            failed = True
        need(failed, "production predicate did not refuse: " + label)
        rows.append(dict(label=label, refused=True))
    def damaged(raw):
        return (("truncated", raw[:-1]), ("appended", raw + b"\n"),
                ("changed-first-byte", bytes([raw[0] ^ 1]) + raw[1:]))
    for name, raw in originals.items():
        for label, bad in damaged(raw):
            value = dict(originals, **{name: bad})
            refuses("original/" + name + "/" + label, lambda value=value: template.render(value, fixture))
    for name, raw in rendered.items():
        for label, bad in damaged(raw):
            value = dict(rendered, **{name: bad})
            refuses("derived/" + name + "/" + label,
                    lambda value=value: template.verify_render(originals, fixture, value, proofs))
        bad_proofs = copy.deepcopy(proofs)
        bad_proofs[name]["original_sha256"] = "0" * 64
        refuses("whole-inverse/" + name,
                lambda value=bad_proofs: template.verify_render(originals, fixture, rendered, value))
    for key in fixture:
        value = copy.deepcopy(fixture)
        del value[key]
        refuses("binding/missing-" + key, lambda value=value: template.validate_config(value))
    value = dict(fixture, unexpected=True)
    refuses("binding/unknown-field", lambda: template.validate_config(value))
    for bad in (None, "", "0" * 63, "0" * 65, "G" * 64, 7):
        value = dict(fixture, native_sha256=bad)
        refuses("binding/malformed-native-" + repr(bad), lambda value=value: template.validate_config(value))
    value = copy.deepcopy(fixture)
    del value["observer_sha256"]["tests/current_runtime_f64_readback.py"]
    refuses("binding/missing-physical-observer", lambda value=value: template.validate_config(value))
    value = copy.deepcopy(fixture)
    value["observer_sha256"]["unknown.py"] = "0" * 64
    refuses("binding/unknown-physical-observer", lambda value=value: template.validate_config(value))
    for bad in ("successor_dtype_observers", "../escape", template.MODULE_PREFIX + "../x"):
        value = dict(fixture, module_name=bad)
        refuses("binding/unsafe-namespace-" + bad, lambda value=value: template.validate_config(value))
    # Explicit synthetic protocol shape; never serialized as an actual terminal.
    terminal = dict(job_id=binder.COLD_JOB, state="succeeded", exit_code=0,
        audit_recorded=True, output_complete=True, output_durable=True,
        terminal_publication_confirmed=True, timed_out=False, cancelled=False,
        automatic_retry=False, log_bytes={"stdout":{"seen":1,"stored":1},"stderr":{"seen":0,"stored":0}},
        log_synced={"stdout":True,"stderr":True}, log_truncated={"stdout":False,"stderr":False},
        log_errors={"stdout":None,"stderr":None})
    binder.require_terminal(terminal)
    for key, replacement in (
        ("job_id","old-cold"),("state","running"),("exit_code",True),("exit_code",1),
        ("audit_recorded",False),("output_complete",False),("output_durable",False),
        ("terminal_publication_confirmed",False),("timed_out",True),("cancelled",True),
        ("automatic_retry",True)):
        value = copy.deepcopy(terminal)
        value[key] = replacement
        refuses("cold-terminal/" + key + "/" + repr(replacement),
                lambda value=value: binder.require_terminal(value))
    for channel in ("stdout","stderr"):
        for key, replacement in (("log_synced",False),("log_truncated",True),("log_errors","lost")):
            value = copy.deepcopy(terminal)
            value[key][channel] = replacement
            refuses("cold-terminal/" + channel + "/" + key,
                    lambda value=value: binder.require_terminal(value))
        value = copy.deepcopy(terminal)
        value["log_bytes"][channel]["stored"] += 1
        refuses("cold-terminal/" + channel + "/incomplete",
                lambda value=value: binder.require_terminal(value))
    value = copy.deepcopy(terminal)
    value["log_bytes"]["stderr"] = {"seen":1,"stored":1}
    refuses("cold-terminal/nonempty-stderr", lambda: binder.require_terminal(value))
    # Only shape-check the preparation predicate, not an actual baseline report.
    baseline = dict(status="PREPARED_ALL206_SOURCE_INVERSES_ONLY",
        source_sha256=template.SOURCE, native_sha256=template.OLD_NATIVE,
        functions=1247, units=25, original_files=206, whole_file_inverse_files=206,
        original_groups=35, original_cases=16365, additional_f64_cases=1124,
        additional_f64_sessions=1175, native_execution_performed=False,
        reference_execution_performed=False, numerical_qualification_transferred=False,
        physical_profile_replayed=True)
    binder.require_preparation(baseline, template.OLD_NATIVE, template.SOURCE)
    for key, replacement in (
        ("status","PASS"),("source_sha256",template.OLD_SOURCE),("native_sha256","0"*64),
        ("functions",1154),("units",23),("original_files",205),("whole_file_inverse_files",205),
        ("original_groups",34),("original_cases",16364),("additional_f64_cases",1123),
        ("additional_f64_sessions",1174),("native_execution_performed",True),
        ("reference_execution_performed",True),("numerical_qualification_transferred",True),
        ("physical_profile_replayed",False)):
        value = dict(baseline, **{key:replacement})
        refuses("baseline/" + key, lambda value=value:
                binder.require_preparation(value, template.OLD_NATIVE, template.SOURCE))
    need(rendered["f64_sqrt_successor.py"] == originals["f64_sqrt_successor.py"]
         and rendered["run_original35.py"] == originals["run_original35.py"]
         and rendered["f64-overlay-contract.json"] == originals["f64-overlay-contract.json"],
         "entire numerical, physical-copy coordinator and overlay assertions retained")
    need(not any(k == "torch" or k.startswith("torch.") for k in sys.modules), "no Torch import")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(ROOT),
         "separate fresh source-only evidence")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.original35.activation1173.dtype-source-controls.v1",
        status="PASS_UNBOUND_TEMPLATE_AND_BINDING_REFUSAL_CONTROLS_ONLY",
        template_contract_sha256=args.expected_template_contract_sha256,
        original_inputs=template.ORIGINALS, whole_source_inverses=proofs,
        positive=positive, controls=rows, refused=len(rows),
        actual1173_native_sha256=None, actual1173_preparation_sha256=None,
        synthetic_protocol_fixtures_used_only_in_memory=True,
        historical1009_transform_fixture_is_not1173_admission=True,
        output_candidate_module_written=False, native_executed=False, Torch_executed=False,
        compiler_executed=False, numerical_qualification_transferred=False)
    (output / "report.json").write_bytes(template.encoded(report))
    print(json.dumps({key:report[key] for key in ("status","refused","actual1173_native_sha256",
        "output_candidate_module_written")}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
