"""Closed metadata-only fresh-custody adaptations of the unchanged Half readers."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
spec = importlib.util.spec_from_file_location("half_extended_base_support", BASE / "support.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

MANIFEST_OLD = '''    manifest_path = HERE / "reference-manifest.json"
    manifest = json.loads(manifest_path.read_text())
'''
MANIFEST_NEW = '''    manifest = _actual_fresh_reference_manifest(path)
'''
COMPARE_COUNTS_OLD = '''           and whole["copied_dependency_and_python_files"] == 8399
           and whole["installation_files"] == 20967 and whole["public_installation_not_reused"] is True
'''
COMPARE_COUNTS_NEW = '''           and _actual_complete_private_inventory(path, report)
           and whole["public_installation_not_reused"] is True
'''
UNARY_COUNT_OLD = '''           and env["copied_dependency_and_python_files"] == 8399
'''
UNARY_COUNT_NEW = '''           and _actual_complete_private_inventory(path, report)
'''


def reference_context(family, root):
    reader = q.load(BASE / "reference.py", "half_extended_complete_actual_custody")
    return reader.verify_retained(root, family)


def selected_native(family, reference_root):
    q.need(family in ("half_compare", "half_classify", "half_unary"), "one complete original Half family")
    fixed = q.frozen()
    relative = fixed["families"][family]["directory"] + "/native.py"
    path = q.ROOT / relative
    original = q.read(path, fixed["original_sources"][relative]["sha256"]).decode()
    edits = []
    if family == "half_compare":
        edits = [(MANIFEST_OLD, MANIFEST_NEW, "explicit fresh two-file manifest"),
                 (COMPARE_COUNTS_OLD, COMPARE_COUNTS_NEW, "independently derived complete private member counts")]
    if family == "half_unary":
        edits = [(UNARY_COUNT_OLD, UNARY_COUNT_NEW, "independently derived complete private support count")]
    changed = original
    for old, new, reason in edits:
        q.need(changed.count(old) == 1 and new not in changed, "one exact closed historical metadata span: " + reason)
        changed = changed.replace(old, new)
    inverse = changed
    for old, new, reason in reversed(edits):
        q.need(inverse.count(new) == 1, "one inverse metadata span: " + reason)
        inverse = inverse.replace(new, old)
    q.need(inverse == original, "entire original reader bytes restored by metadata inverse")

    def actual(path_arg):
        custody, directory = reference_context(family, reference_root)
        q.need(Path(path_arg).resolve(strict=True) == directory, "exact freshly collected reference directory")
        return custody, directory, q.document(q.read(directory / "report.json"))

    def manifest(path_arg):
        custody, directory, report = actual(path_arg)
        q.need(set(custody["original_reference_files"]) == {"report.json", "observations.jsonl.gz"}, "complete two-file fresh reference")
        return dict(schema="heptatorch.rankn-half-compare.reference-manifest.v1",
                    files=custody["original_reference_files"], population_sha256=report["population_sha256"])

    def complete_inventory(path_arg, report):
        custody, directory, original_report = actual(path_arg)
        q.need(report == original_report, "complete actual original report is neither replaced nor edited")
        before = report["environment_before"] if family == "half_compare" else report["private_environment_before"]
        q.need(before == custody["private_environment_before"] == custody["private_environment_after"],
               "original collector and independently retained complete private installation agree")
        if family == "half_compare":
            q.need(report["environment_after"] == before, "original full after-inventory summary preserved")
        q.need(custody["complete_before_after_private_inventory_identical"] is True,
               "all private files, bytes, modes, inodes and independently derived counts verified")
        return True

    value = types.ModuleType("half_extended_" + family + "_native")
    value.__file__ = str(path)
    value.__dict__.update(_actual_fresh_reference_manifest=manifest,
                          _actual_complete_private_inventory=complete_inventory)
    exec(compile(changed, str(path), "exec"), value.__dict__)
    original_reference_rows = value.reference_rows

    def reference_rows(directory):
        before = reference_context(family, reference_root)
        result = original_reference_rows(directory)
        q.need(reference_context(family, reference_root) == before, "all full custody evidence unchanged through original numerical reader")
        return result

    value.reference_rows = reference_rows
    proof = dict(schema="heptatorch.clone-half-extended.reference-metadata.v1", family=family,
        original_source=relative, original_source_sha256=q.sha(original.encode()),
        actual_derived_source_sha256=q.sha(changed.encode()), complete_source_inverse=True,
        replacements=[dict(reason=reason, original_span_sha256=q.sha(old.encode()), actual_span_sha256=q.sha(new.encode())) for old,new,reason in edits],
        historical_source_file_modified=False, historical_report_rewritten=False,
        historical_installation_counts_or_inodes_fabricated=False,
        original_immutable_wheel_member_population_and_modes_unchanged=True,
        original_numeric_layout_ownership_lifetime_predicates_unchanged=True,
        original_current_producer_identity_checks_unchanged=True,
        complete_independent_private_inventory_required=True,
        numerical_qualification_completed=False, full_pytorch_rewrite_complete=False)
    return value, proof, changed
