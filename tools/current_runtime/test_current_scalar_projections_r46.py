"""Regression checks for the current warning and truth compatibility projections."""
import hashlib
import json
import tempfile
from pathlib import Path

def load(path):
    raw = path.read_bytes()
    namespace = {}
    exec(compile(raw, str(path), "exec"), namespace)
    return namespace

def main():
    if not __debug__:
        raise RuntimeError("projection checks require enabled assertions")
    root = Path.cwd()
    common = root / "tools/current_runtime"
    warning_package = common / "ordinary_tensor_warn_always_control_static_r46_v1"
    scalar_package = common / "ordinary_tensor_complex_scalar_static_r46_v1"
    warning = load(common / "current_warning_projection_r46_v2.py")
    scalar = load(common / "current_float_projection_r46_v2.py")
    tensor = (root / "bindings/python/heptatorch/_tensor.py").read_bytes()
    init = (root / "bindings/python/heptatorch/__init__.py").read_bytes()
    results = []

    def reject(name, operation):
        try:
            operation()
        except ValueError as error:
            results.append({"name": name, "status": "PASS_REJECTED", "error": str(error)})
        else:
            raise AssertionError("invalid projection accepted: " + name)

    before, facts = warning["prior_warning_source"](tensor, init, warning_package)
    assert facts["whole_current_init_roundtrip"]
    assert facts["trailing_export_projection"]["names"] == ["is_nonzero"]
    tail = warning["IS_NONZERO_EXPORTS"]
    exports = warning["WARNING_EXPORTS"]
    old_init = init[:-len(tail)]
    old_before, old_facts = warning["prior_warning_source"](tensor, old_init, warning_package)
    assert old_before == before and old_facts["trailing_export_projection"]["names"] == []
    results.append({"name": "current_and_historical_initializer", "status": "PASS"})
    reject("unknown_initializer_tail", lambda: warning["prior_warning_source"](
        tensor, init + b"# unknown tail\n", warning_package))
    reject("duplicate_warning_exports", lambda: warning["prior_warning_source"](
        tensor, exports + init, warning_package))
    reject("missing_warning_exports", lambda: warning["prior_warning_source"](
        tensor, init.replace(exports, b"", 1), warning_package))
    reject("changed_nonzero_exports", lambda: warning["prior_warning_source"](
        tensor, init[:-len(tail)] + tail.replace(b"is_nonzero", b"is_zero"), warning_package))
    reject("duplicate_nonzero_exports", lambda: warning["prior_warning_source"](
        tensor, init + tail, warning_package))
    reject("changed_warning_control", lambda: warning["prior_warning_source"](
        tensor.replace(b"_WARN_ALWAYS = False", b"_WARN_ALWAYS = True", 1), init, warning_package))

    projected, scalar_facts = scalar["legacy_float_source"](before, scalar_package)
    assert scalar_facts["scalar_stages"]["all_other_current_methods_retained"]
    assert scalar_facts["only_current_truth_anchor_projected"]
    assert scalar_facts["whole_current_truth_roundtrip"]
    assert scalar_facts["all_bytes_outside_truth_anchor_retained"]
    current_truth, prior_truth = scalar["CURRENT_TRUTH"], scalar["LEGACY_TRUTH"]
    assert projected.count(prior_truth) == 1 and current_truth not in projected
    results.append({"name": "current_truth_anchor", "status": "PASS"})
    reject("changed_truth_delegation", lambda: scalar["legacy_float_source"](
        before.replace(current_truth, current_truth.replace(b"return self.is_nonzero()", b"return False"), 1),
        scalar_package))
    reject("duplicate_truth_method", lambda: scalar["legacy_float_source"](
        before.replace(current_truth, current_truth + "\n".encode() + current_truth, 1), scalar_package))
    reject("unreviewed_legacy_truth_anchor", lambda: scalar["legacy_float_source"](
        before.replace(current_truth, prior_truth, 1), scalar_package))

    suffix = b"\n_PROJECTION_UNRELATED_BYTES = 12345\n"
    extra_before, _ = warning["prior_warning_source"](tensor + suffix, init, warning_package)
    extra_projected, _ = scalar["legacy_float_source"](extra_before, scalar_package)
    assert extra_before == before + suffix and extra_projected == projected + suffix
    results.append({"name": "unrelated_current_bytes_preserved", "status": "PASS"})

    with tempfile.TemporaryDirectory(prefix="heptatorch-projection-") as temporary:
        base = Path(temporary)
        for name, package, module, entry, source in (
            ("warning", warning_package, warning, "prior_warning_source", tensor),
            ("scalar", scalar_package, scalar, "legacy_float_source", before),
        ):
            target = base / name
            (target / "code").mkdir(parents=True)
            filename = "CURRENT_WARNING_PROJECTION.py" if name == "warning" else "CURRENT_FLOAT_PROJECTION.py"
            original = (package / "code" / filename).read_bytes()
            (target / "code" / filename).write_bytes(original + b"\n")
            if name == "warning":
                operation = lambda: module[entry](source, init, target)
            else:
                operation = lambda: module[entry](source, target)
            reject("tampered_original_" + name + "_projection", operation)
    assert len(results) == 14 and sum(row["status"] == "PASS_REJECTED" for row in results) == 11
    print(json.dumps({"status": "PASS_CURRENT_SCALAR_PROJECTION_REGRESSIONS",
                      "checks": results, "native_execution": False}, sort_keys=True))

if __name__ == "__main__":
    main()
