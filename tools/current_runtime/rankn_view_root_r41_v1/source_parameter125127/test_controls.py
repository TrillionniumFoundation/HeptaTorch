#!/usr/bin/env python3
"""Mutation controls for the new source proof, never native numerical cases."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and not sys.flags.optimize
    assert all(p.is_absolute() for p in (args.consumer, args.native, args.output))
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    path = here / "qualify.py"
    spec = importlib.util.spec_from_file_location("_root64_parameter_qualification_controls", path)
    Q = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = Q
    spec.loader.exec_module(Q)
    inputs = Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(path)
    raw = inputs.bind(here / "BINDING.json", Q.BINDING_SHA256)
    binding = json.loads(raw)
    H, API, F, PF, source, canonical, physical, logical = Q.prepare(
        args.consumer, args.native, args.output, binding, inputs)
    _, C, G, _ = API.load(inputs.bind)
    a, h = C.functions(source), C.functions(canonical)
    assert len(a) == 3965 and len(h) == 800
    baseline = {}
    for name, function in (("entry", H.prove), ("initializer", H.prove_initializer),
                           ("unary57", H.prove_unary57)):
        result = function(a, h, G, C)
        assert result["status"].startswith("PASS")
        dest = args.output / ("baseline-" + name + ".json")
        Q.save(dest, result)
        b = dest.read_bytes()
        baseline[name] = dict(bytes=len(b), sha256=Q.sha(b), status=result["status"])
    rows = []

    def reject(name, function, target, before, after, extra=None, contains=None):
        assert a[target].count(before) == 1 and before != after
        candidate = dict(a)
        candidate[target] = a[target].replace(before, after, 1)
        assert candidate[target].replace(after, before, 1) == a[target]
        if extra:
            assert not set(extra) & set(candidate)
            candidate.update(extra)
        try:
            function(candidate, h, G, C)
        except (AssertionError, ValueError, RuntimeError) as error:
            if contains is not None:
                assert contains in str(error), (name, str(error))
            row = dict(name=name, rejected=True, exception=type(error).__name__,
                       message=str(error), target=target,
                       original_body_sha256=Q.sha(a[target]),
                       mutated_body_sha256=Q.sha(candidate[target]),
                       before=before.decode(), after=after.decode(),
                       whole_body_inverse_exact=True,
                       additional_bodies={key:value.decode() for key,value in (extra or {}).items()})
        else:
            raise AssertionError("source mutation was incorrectly admitted: " + name)
        rows.append(row)
        print(json.dumps(dict(name=name, rejected=True, exception=row["exception"])), flush=True)

    complex_name = "complex_command_refusal_v1"
    reject("complex-refusal-zero-becomes-one", H.prove, complex_name,
           b'block zero()\n  v139:u64 = const() {"value":0}\n',
           b'block zero()\n  v139:u64 = const() {"value":1}\n')
    head = a[complex_name].splitlines(True)[1]
    assert head.startswith(b"block loadstate_refusal_opcode(")
    reject("new-state-write-before-complex-check", H.prove, complex_name, head,
           head + b'  proof_bad_zero:u64 = const() {"value":0}\n'
                  b'  proof_bad_write:u64 = call(lcs,proof_bad_zero,proof_bad_zero) {"function":"putw"}\n',
           contains="unadmitted call: putw")
    reject("new-index-write-changes-original-value", H.prove, "ua2019_entry",
           b'call(v121,complex_index_at,v126)', b'call(v121,complex_index_at,v125)')
    reject("new-entry-changes-command-arguments", H.prove, "ua2019_entry",
           b'complex_original_dispatch(v119,v120,v121,v122,v124,v125,v126,v127,v128)\n',
           b'complex_original_dispatch(v119,v120,v121,v122,v124,v125,v126,v128,v127)\n')
    reject("initializer-overwrites-original-family", H.prove_initializer, "init_state",
           b'session_mode_at:u64 = const() {"value":4064}',
           b'session_mode_at:u64 = const() {"value":4088}')
    reject("initializer-adds-unproved-owner-write", H.prove_initializer, "init_state",
           b'  ret(v24)\n',
           b'  proof_owner_at:u64 = const() {"value":139264}\n'
           b'  proof_owner_zero:u64 = const() {"value":0}\n'
           b'  proof_owner_write:u64 = call(v12,proof_owner_at,proof_owner_zero) {"function":"putw"}\n'
           b'  ret(v24)\n')
    reject("unary-fastpath-selects-parameter-opcode", H.prove_unary57,
           "unary57_error_single_request_v1",
           b'v22:u64 = const() {"value":57}', b'v22:u64 = const() {"value":125}')
    reject("unary-fastpath-forces-positive-result", H.prove_unary57,
           "unary57_error_single_request_v1", b'  ret(v55)\n', b'  ret(v53)\n')
    reject("unary-address-miss-returns-positive", H.prove_unary57,
           "unary57_try_command_v1",
           b'block no()\n  v13:u64 = const() {"value":0}\n',
           b'block no()\n  v13:u64 = const() {"value":1}\n')
    unknown = (b'fn unproved_parameter_prefix(s:mutbuf) -> (u64) effects(read,write,trap) entry(start)\n'
               b'block start(s:mutbuf)\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n')
    reject("unknown-actual-callee-not-discarded", H.prove, complex_name, head,
           head + b'  proof_unknown:u64 = call(lcs) {"function":"unproved_parameter_prefix"}\n',
           extra={"unproved_parameter_prefix": unknown},
           contains="unadmitted call: unproved_parameter_prefix")
    assert len(rows) == 10 and all(row["rejected"] for row in rows)
    inputs.recheck()
    Q.save(args.output / "inputs-after.json", inputs.records)
    result = dict(schema="heptatorch.root64.original125127.source-controls.v1",
                  status="PASS_ALL10_SOURCE_MUTATIONS_REJECTED", controls=10,
                  baseline_source_domains=baseline, outcomes=rows,
                  all_inputs_unchanged=True, actual_source_sha256=Q.sha(source),
                  actual_native_sha256=binding["native"]["sha256"],
                  production_source_modified=False, native_or_reference_executed=False,
                  original33_population_changed=False, numerical_qualification=False,
                  default_promotion_qualified=False)
    Q.save(args.output / "report.json", result)
    print(json.dumps(dict(status=result["status"], controls=10,
                          report_sha256=Q.sha((args.output / "report.json").read_bytes()))), flush=True)


if __name__ == "__main__":
    main()
