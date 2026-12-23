#!/usr/bin/env python3
"""Exercise the original unary12 recipe guards; no native or Torch execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback

Q_SHA = "e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1"
B_SHA = "90d01d2794232d19fd95dceb1e9b1123c1202804b404887443f359f2642516e8"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("consumer", "products", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    assert all(p.is_absolute() and p.resolve() == p for p in (args.consumer, args.products, args.output))
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    qp = here.parent / "source_parameter125127/qualify.py"
    import hashlib
    assert hashlib.sha256(qp.read_bytes()).hexdigest() == Q_SHA
    spec = importlib.util.spec_from_file_location("_unary12_control_Q", qp)
    Q = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(Q)
    inputs = Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(qp, Q_SHA)
    B = Q.module(here / "bind.py", inputs.bind(here / "bind.py", B_SHA), "_unary12_control_binding")
    # This read-only object tests inverse predicates on the already emitted
    # products. It is not a substitute for Products' actual source-policy run.
    p = B.Products.__new__(B.Products)
    p.consumer, p.output, p.Q = args.consumer, args.products, Q
    p.here = args.consumer / "tools/current_runtime/successor_admission"
    rows, T, S = p.load(inputs)
    proof = json.loads(inputs.bind(args.products / "derivation-report.json"))
    assert proof["status"] == "PASS_SOURCE_DERIVATION_ONLY"
    assert proof["native_execution_performed"] is False
    originals, derived, positive = {}, {}, []
    for relative in B.ORIGINAL:
        originals[relative] = B.checked(inputs, args.consumer / relative, B.ORIGINAL[relative])
        derived[relative] = p.read(relative, inputs)
        restored, inverse = p.restore_original(relative, derived[relative], inputs)
        assert restored == originals[relative] and inverse["whole_file_inverse_exact"] is True
        positive.append(dict(path=relative, status="PASS_COMPLETE_ORIGINAL_BYTE_INVERSE",
                             original=B.pin(restored), derived=B.pin(derived[relative])))
    typed = "tests/typed_relu/run.py"
    wide = "tests/wide_neg/run.py"
    typed_prior = B.transform(originals[typed], rows[typed]["stages"][0])
    wide_prior = B.transform(originals[wide], rows[wide]["stages"][0])
    prefix = b"def main():\n"
    assert typed_prior.count(prefix) == wide_prior.count(prefix) == 1
    duplicate_typed = typed_prior.replace(prefix, prefix + b"    controls=0\n    if spec.get('controls'):\n        pass\n", 1)
    duplicate_sqrt = wide_prior.replace(prefix, prefix + S.sites(wide)[0]["before"].encode(), 1)

    def changed(raw, before, after):
        before, after = before.encode(), after.encode()
        assert raw.count(before) == 1
        return raw.replace(before, after, 1)

    numeric = changed(derived[typed], "n.check('actual Torch ReLU acceptance',status,0)",
                      "n.check('actual Torch ReLU acceptance',status,1)")
    wire = changed(derived[typed], "command=(3,5,source)", "command=(3,7,source)")
    release = changed(derived[typed], "and item['explicit_successor'] is True and item['result_released'] is True",
                      "and item['explicit_successor'] is True and item['result_released'] is False")
    credit = changed(derived[typed], "and item['old_refusal_credited'] is False",
                     "and item['old_refusal_credited'] is True")

    def typed_reverse(raw):
        predecessor, _ = S.restore(typed, raw)
        return T.restore(typed, predecessor)

    tests = [
        ("duplicate-original-unary-anchor", duplicate_typed, lambda raw: T.apply(typed, raw),
         "unique original control/reference fragment"),
        ("duplicate-original-sqrt-anchor", duplicate_sqrt, lambda raw: S.apply(wide, raw),
         "one exact F64 sqrt successor anchor"),
        ("change-original-numeric-assertion", numeric, typed_reverse,
         "entire prior control comparator remains exact"),
        ("change-original-wire-opcode", wire, typed_reverse,
         "entire prior control comparator remains exact"),
        ("weaken-required-result-release", release, lambda raw: S.restore(typed, raw),
         "one reverse successor site"),
        ("credit-old-refusal-as-passed", credit, lambda raw: S.restore(typed, raw),
         "one reverse successor site"),
    ]
    controls = []
    for name, raw, action, expected in tests:
        compile(raw, name + ".py", "exec", dont_inherit=True, optimize=0)
        path = args.output / (name + ".py")
        with path.open("xb") as stream:
            stream.write(raw)
        rejected = False
        try:
            action(raw)
        except ValueError as error:
            assert expected in str(error), (name, str(error), expected)
            rejected = True
            controls.append(dict(name=name, status="PASS_EXPECTED_REJECTION",
                                 expected_error=expected, actual_error=str(error),
                                 mutated_observer=B.pin(raw),
                                 traceback=traceback.format_exc()))
        assert rejected, "source mutation unexpectedly accepted: " + name
    inputs.recheck()
    Q.save(args.output / "inputs-after.json", inputs.records)
    report = dict(
        schema="heptatorch.root64.unary12.source-controls.v1",
        status="PASS_SOURCE_CONTROLS", original_complete_observer_roundtrips=positive,
        mutation_controls=controls, mutation_control_count=6,
        no_frozen_source_file_modified=True, all_inputs_unchanged=True,
        source_policy_requalification_performed_by_this_test=False,
        native_execution_performed=False, Torch_execution_performed=False,
        numerical_qualification_transferred=False)
    Q.save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], positive_whole_file_inverses=2,
                          mutation_controls=6, native_execution_performed=False)), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
