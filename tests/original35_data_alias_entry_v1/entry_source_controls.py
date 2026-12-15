#!/usr/bin/env python3
"""Exercise complete entry source inverses and synthetic terminal refusal controls."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path.resolve(strict=True))
    exec(compile(path.read_bytes(), module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run asserted Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new source-control output")
    integration = load(HERE / "entry_integration.py", "data_alias_entry_integration_controls")
    admission, parents, emitted = integration.verify_sources()
    ledger = json.loads((HERE / "entry_edits.json").read_bytes())
    controls = []

    def refuses(label, action):
        try:
            action()
        except (ValueError, AssertionError, KeyError) as error:
            controls.append(dict(label=label, refused=True, error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("negative control was accepted: " + label)

    for kind in ("f64", "half"):
        fragment = integration.definition(parents[kind], "wrap_entry", integration.SUBJECTS[kind][2])
        need(integration.derive(fragment, ledger["functions"][kind]) == emitted[kind], "full forward source")
        refuses(kind + "/truncated-parent", lambda fragment=fragment, kind=kind:
                integration.derive(fragment[:-1], ledger["functions"][kind]))
        altered = copy.deepcopy(ledger["functions"][kind])
        altered["edits"][0]["after"] += " "
        refuses(kind + "/unrecorded-change", lambda fragment=fragment, altered=altered:
                integration.derive(fragment, altered))

    original_path = integration.ROOT / integration.INTEGRATION
    original_raw = original_path.read_bytes()
    root = compile(original_raw, str(original_path), "exec", dont_inherit=True, optimize=0)
    terminal_code = next(c for c in root.co_consts if isinstance(c, types.CodeType) and c.co_name == "half_terminal")
    original_callable = types.FunctionType(terminal_code, {})
    integration.exact_callable(original_callable, original_raw, original_path)
    forged = types.FunctionType(terminal_code.replace(co_consts=terminal_code.co_consts + ("unrecorded",)), {})
    refuses("forged-callable-with-original-filename",
            lambda: integration.exact_callable(forged, original_raw, original_path))

    namespace = dict(require=need)
    exec(compile(emitted["half_terminal"], str(HERE / "half_terminal.py"), "exec",
                 dont_inherit=True, optimize=0), namespace)
    terminal = namespace["half_terminal"]

    def synthetic(mutation=None):
        """Synthetic label rows test admission only; no tensor/reference values exist."""
        NS = types.SimpleNamespace
        labels = [
            ["mul-" + str(i) for i in range(22)],
            ["neg-" + str(i) for i in range(2)],
            ["addsub-" + str(i) for i in range(40)],
            ["fe-" + str(i) for i in range(2)],
            ["div-" + str(i) for i in range(22)],
            ["semantic-" + str(i) for i in range(6)],
            ["unsupported-half5-detach", "unsupported-half6-detach"],
            ["unsupported-half5-data-alias", "unsupported-half6-data-alias"],
        ]
        maps = [{label: {} for label in group} for group in labels]
        bool_errors = ["bool-error-" + str(i) for i in range(4)]
        private_add = ["private-add-" + str(i) for i in range(8)]
        private_div = [f"half-binary-{side}-{half}-3-4" for half in (5, 6) for side in ("left", "right")]
        arithmetic = NS(
            multiplication=NS(rows=maps[0], proof=dict(labels=labels[0])),
            negation=NS(rows=maps[1], proof=dict(labels=labels[1])),
            addsub=NS(rows=maps[2], fe_rows=maps[3],
                operations={label: 1 if i < 22 else 2 for i, label in enumerate(labels[2])},
                proof=dict(single_command_labels=labels[2], same_frame_FE_labels=labels[3],
                    labels=labels[2] + labels[3], retained_actual_Bool_error_labels=bool_errors,
                    retained_private3_protocol_refusal_labels=private_add)),
            rows=maps[4], proof=dict(labels=labels[4]))
        semantic = NS(rows=maps[5], labels=labels[5], proof=dict(scope="synthetic-source-control"))
        typed = NS(rows=maps[6], proof=dict(scope="synthetic-source-control"))
        alias = NS(rows=maps[7], proof=dict(scope="synthetic-source-control"))
        driver = NS(operations=[])
        accepted = [[] for _ in labels]
        context = dict(driver=driver, accepted=accepted, details=dict(actual_refusals=239),
                       bool_errors=bool_errors, private_div=private_div)

        def original_recipe(actual_driver):
            need(actual_driver is driver, "same synthetic driver")
            for target, group in zip(accepted, labels):
                target.extend(group)
            driver.operations.extend(dict(label=label, expected_status=0, actual_status=0, record_count=1)
                                     for group in labels for label in group)
            refusals = bool_errors + private_add + private_div + ["retained-" + str(i) for i in range(125)]
            driver.operations.extend(dict(label=label, expected_status=7, actual_status=7, record_count=0)
                                     for label in refusals)
            if mutation is not None:
                mutation(context)
            return context["details"]

        return terminal(driver, original_recipe, arithmetic, semantic, *accepted[:6],
                        typed, accepted[6], alias, accepted[7])

    result = synthetic()
    need(result["original_entry_requests"] == 239 and result["actual_refusals"] == 141
         and result["actual_successful_data_aliases"] == result["actual_successful_detaches"] == 2
         and result["actual_successful_multiplications"] == 22
         and result["actual_successful_single_command_addsub"] == 40,
         "complete valid synthetic terminal retains all prior domains")

    def row(context, label):
        return next(item for item in context["driver"].operations if item["label"] == label)

    mutations = {
        "missing-alias-success": lambda c: c["accepted"][7].pop(),
        "reordered-alias-successes": lambda c: c["accepted"][7].reverse(),
        "duplicate-alias-operation": lambda c: row(c, "unsupported-half6-data-alias").update(label="unsupported-half5-data-alias"),
        "missing-old-detach-success": lambda c: c["accepted"][6].pop(),
        "old-Bool-error-lost": lambda c: row(c, c["bool_errors"][0]).update(actual_status=0),
        "old-private-division-label-lost": lambda c: row(c, c["private_div"][0]).update(label="wrong-private-label"),
        "old-arithmetic-order-changed": lambda c: c["driver"].operations.__setitem__(slice(0, 2), list(reversed(c["driver"].operations[:2]))),
        "wrong-original-request-count": lambda c: c["details"].update(actual_refusals=238),
        "alias-status-mismatch": lambda c: row(c, "unsupported-half5-data-alias").update(actual_status=7),
        "alias-relabeled-as-old-refusal": lambda c: row(c, "unsupported-half5-data-alias").update(expected_status=7, actual_status=7, record_count=0),
        "original-request-removed": lambda c: c["driver"].operations.pop(),
        "extra-original-request": lambda c: c["driver"].operations.append(dict(label="extra", expected_status=7, actual_status=7, record_count=0)),
    }
    for label, mutation in mutations.items():
        refuses("terminal/" + label, lambda mutation=mutation: synthetic(mutation))
    need(len(controls) == 17 and all(row["refused"] for row in controls), "all source and terminal negative controls")
    need(integration.verify_sources()[0] == admission, "original and derived complete files remain unchanged")
    args.output.mkdir(parents=True)
    report = dict(status="PASS_ENTRY_SOURCE_AND_SYNTHETIC_TERMINAL_CONTROLS_ONLY",
        complete_source_admission=admission, negative_controls=controls,
        complete_predicates_derived=3, positive_synthetic_terminal_controls=1,
        negative_control_count=len(controls), source_only=True,
        synthetic_labels_are_not_native_cases=True, native_executed=False, Torch_executed=False,
        complete_original47_48_entrances_executed=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False,
        producer=dict(bytes=len(Path(__file__).read_bytes()), sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "complete_predicates_derived",
        "positive_synthetic_terminal_controls", "negative_control_count", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
