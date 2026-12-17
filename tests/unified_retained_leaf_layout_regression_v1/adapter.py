"""Complete common2671 gate inverses for the actual repaired2699 image."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREDECESSOR = ROOT / "tests/unified_isfinite_logical_not_v1"
SUCCESSOR = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"
LOCK = json.loads((HERE / "adapter-lock.json").read_bytes())
SOURCE = LOCK["successor_source_sha256"]
NATIVE = LOCK["successor_native_sha256"]
PARENT = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def fixed():
    for relative, pin in LOCK["fixed_predecessor_producers"].items():
        raw = (ROOT / relative).read_bytes()
        need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "whole frozen predecessor: " + relative)


def predecessor(name):
    fixed()
    return load(PREDECESSOR / (name + ".py"), "common2699_entire_predecessor_" + name)


def rewrite(name, body, edits, inherited):
    pin = LOCK["complete_predecessor_effective_sources"][name]
    need(len(body.encode()) == pin["bytes"] and sha(body.encode()) == pin["sha256"],
         "entire fixed predecessor effective source: " + name)
    derived = body
    for before, after, count in edits:
        need(derived.count(before) == count and after not in derived,
             (name, "exact complete-source replacement", before, derived.count(before), count))
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, (name, "complete-source inverse site", after))
        inverse = inverse.replace(after, before)
    need(inverse == body, "every predecessor source byte restores: " + name)
    proof = dict(schema="heptatorch.common2699.complete-regression-source-inverse.v1",
                 component=name, original_effective=pin, derived_effective_sha256=sha(derived.encode()),
                 complete_original_source_inverse=True, all_original_numerical_and_Owner_predicates_unchanged=True,
                 original_workspace_memory_output_and_actual_OOM_limits_unchanged=True,
                 previous_numerical_qualification_transferred=False,
                 edits=[dict(before=a, after=b, occurrences=c) for a, b, c in edits], inherited=inherited)
    return derived, proof


def binding_source():
    old = predecessor("binding")
    edits = [
        (old.SOURCE_SHA256, SOURCE, 1),
        (old.PARENT_SHA256, PARENT, 1),
        ("def bind(report_path, binary, source_sha256, parent_source, donor_parent_source):",
         "def bind(report_path, binary, source_sha256, parent_source, donor_parent_source, base_build_report, common_build_report):", 1),
        ("result = original.bind(report_path, binary, source_sha256)",
         "result = _successor.bind(report_path, binary, source_sha256, parent_source, donor_parent_source, base_build_report, common_build_report)", 1),
        ('"tools/current_runtime/unified_isfinite_logical_not_v1/compose.py"',
         '"tools/current_runtime/rankn_retained_leaf_layout_v1/compose.py"', 1),
        ("composer.compose(parent_source, donor_parent_source)", "composer.compose(parent_source, PARENT_SHA256)", 1),
        ("_inverse_common(actual, composer)", "composer.inverse(actual)", 1),
        ("every original common2662 byte", "every original common2678 byte", 1),
        ('domain = admission["original_donor_report"]',
         'domain = result["complete_original_common2678_admission"]["complete_original_common2671_admission"]["source_admission"]["original_donor_report"]', 1),
    ]
    source, proof = rewrite("binding", old.derived, edits, old.DERIVATION)
    return old, source, proof


def finite_binding_source():
    old = predecessor("finite_binding")
    edits = [
        (old.SOURCE, SOURCE, 1), (old.PARENT, PARENT, 1), (old.NATIVE, NATIVE, 1),
        ("def bind(binary,build_report,parent_source,donor_parent_source):",
         "def bind(binary,build_report,parent_source,donor_parent_source,base_build_report,common_build_report):", 1),
        ("_common.bind(build_report,binary,SOURCE,parent_source,donor_parent_source)",
         "_common.bind(build_report,binary,SOURCE,parent_source,donor_parent_source,base_build_report,common_build_report)", 1),
        ("proof['objects']==51 and proof['functions']==2671", "proof['objects']==52 and proof['functions']==2699", 1),
        ("ROOT/'tools/current_runtime/unified_isfinite_logical_not_v1/compose.py'",
         "ROOT/'tools/current_runtime/rankn_retained_leaf_layout_v1/compose.py'", 1),
        ("composer.compose(parent_source,donor_parent_source)", "composer.compose(parent_source,PARENT)", 1),
        ("_common._inverse_common(actual,composer)", "composer.inverse(actual)", 1),
        ("finite = admission['original_isfinite_report']",
         "finite = proof['complete_original_common2678_admission']['complete_original_common2671_admission']['source_admission']['original_isfinite_report']", 1),
    ]
    source, proof = rewrite("finite_binding", old.derived, edits, old.DERIVATION)
    return old, source, proof


def native_source():
    old = predecessor("run")
    edits = [
        ('"donor-parent-source", "temporary-root"):',
         '"donor-parent-source", "temporary-root", "base-build-report", "common-build-report"):', 1),
        ("args.parent_source, args.donor_parent_source)",
         "args.parent_source, args.donor_parent_source, args.base_build_report, args.common_build_report)", 2),
    ]
    source, proof = rewrite("run", old.derived, edits, old.DERIVATION)
    return old, source, proof


def replay_source():
    old = predecessor("replay")
    body, inherited = old.derive()
    edits = [
        ("'donor-parent-source', 'temporary-root'):",
         "'donor-parent-source', 'temporary-root', 'base-build-report', 'common-build-report'):", 1),
        ("DONOR_PARENT = args.donor_parent_source.absolute()\n",
         "DONOR_PARENT = args.donor_parent_source.absolute()\nBASE_BUILD_REPORT = args.base_build_report.absolute()\nCOMMON_BUILD_REPORT = args.common_build_report.absolute()\n", 1),
        ("86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8", SOURCE, 1),
        ("94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8", NATIVE, 1),
        ("ADAPTER / 'replay-lock.json'", "PREDECESSOR / 'replay-lock.json'", 2),
        ("tests/unified_isfinite_logical_not_v1/binding.py", "tests/unified_retained_leaf_layout_regression_v1/binding.py", 1),
        ("SOURCE, PARENT, DONOR_PARENT)", "SOURCE, PARENT, DONOR_PARENT, BASE_BUILD_REPORT, COMMON_BUILD_REPORT)", 2),
        ("bound['functions'] == 2671 and bound['objects'] == 51", "bound['functions'] == 2699 and bound['objects'] == 52", 1),
        ("schema='heptatorch.common2671.logical-not731.complete-independent-pure-review.v1'",
         "schema='heptatorch.common2699.logical-not731.complete-independent-pure-review.v1'", 1),
    ]
    source, proof = rewrite("replay", body, edits, inherited)
    return old, source, proof


def finite_native_source():
    old = predecessor("finite_run")
    edits = [
        ("'donor-parent-source','temporary-root']", "'donor-parent-source','temporary-root','base-build-report','common-build-report']", 1),
        ("a.parent_source,a.donor_parent_source)", "a.parent_source,a.donor_parent_source,a.base_build_report,a.common_build_report)", 2),
        ("schema='heptatorch.common2671.isfinite.full-noAD-native.v1'", "schema='heptatorch.common2699.isfinite.full-noAD-native.v1'", 1),
    ]
    source, proof = rewrite("finite_run", old.derived, edits, old.DERIVATION)
    return old, source, proof


def finite_gradient_source():
    old = predecessor("finite_gradient")
    edits = [
        ("'donor-parent-source','temporary-root']", "'donor-parent-source','temporary-root','base-build-report','common-build-report']", 1),
        ("a.parent_source,a.donor_parent_source)", "a.parent_source,a.donor_parent_source,a.base_build_report,a.common_build_report)", 2),
        ("ADAPTER/'finite-lock.json'", "PREDECESSOR/'finite-lock.json'", 1),
        ("[('common2671',a.common_build)]", "[('common2699',a.common_build)]", 1),
        ("schema='heptatorch.common2671.isfinite.single-image-gradient-refusals.v1'",
         "schema='heptatorch.common2699.isfinite.single-image-gradient-refusals.v1'", 1),
    ]
    source, proof = rewrite("finite_gradient", old.derived, edits, old.DERIVATION)
    return old, source, proof


def finite_replay_source():
    old = predecessor("finite_replay")
    edits = [
        ("'donor-parent-source','temporary-root']", "'donor-parent-source','temporary-root','base-build-report','common-build-report']", 1),
        ("args.parent_source,args.donor_parent_source)", "args.parent_source,args.donor_parent_source,args.base_build_report,args.common_build_report)", 3),
        ("ADAPTER/'finite-lock.json'", "PREDECESSOR/'finite-lock.json'", 1),
        ("[('common2671',args.common_build)]", "[('common2699',args.common_build)]", 1),
        ("['results']['common2671']['binding']", "['results']['common2699']['binding']", 1),
        ("schema='heptatorch.common2671.isfinite.complete-native-and-gradient-replay.v1'",
         "schema='heptatorch.common2699.isfinite.complete-native-and-gradient-replay.v1'", 1),
    ]
    source, proof = rewrite("finite_replay", old.derived, edits, old.DERIVATION)
    return old, source, proof


def native_module():
    old, source, proof = native_source()
    scope = dict(__name__="common2699_complete731", __file__=str(old.ORIGINAL), ADAPTER=HERE,
                 configure_workspace=old.configure_workspace, DERIVATION=proof,
                 resource_snapshot=old.resource_scope["resource_snapshot"], RESOURCE_BUDGET_PROFILE=old.profile)
    exec(compile(source, str(HERE / "derived-complete731.py"), "exec"), scope)
    return dict(scope=scope, read_reference=scope["read_reference"], main=scope["main"],
                configure_workspace=old.configure_workspace, DERIVATION=proof)


def replay_main():
    old, source, proof = replay_source()
    scope = dict(__name__="__main__", __file__=str(old.ORIGINAL), ADAPTER=HERE,
                 PREDECESSOR=PREDECESSOR, WORKSPACE=old.workspace, COMMON_REPLAY_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete731-pure.py"), "exec"), scope)


def finite_native_module():
    old, source, proof = finite_native_source()
    scope = dict(__name__="common2699_complete786", __file__=str(old.ORIGINAL), ADAPTER=HERE,
                 os=old.os, configure_workspace=old.configure_workspace, COMMON_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete786.py"), "exec"), scope)
    names = ("module", "source_paths", "allocation", "check_resources", "command", "execute", "main", "s", "binding", "reference")
    return dict({name: scope[name] for name in names}, scope=scope, DERIVATION=proof,
                configure_workspace=old.configure_workspace)


def finite_gradient_module():
    old, source, proof = finite_gradient_source()
    scope = dict(__name__="common2699_complete30", __file__=str(old.ORIGINAL), ADAPTER=HERE,
                 PREDECESSOR=PREDECESSOR, workspace_start=old.workspace_start,
                 resource_check=old.resource_check, COMMON_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete30.py"), "exec"), scope)
    names = ("execute", "lowrank_state", "snapshot_recipe", "main", "old_binding", "legacy", "union", "s", "reference", "binding")
    return dict({name: scope[name] for name in names}, scope=scope, DERIVATION=proof)


def finite_replay_module():
    old, source, proof = finite_replay_source()
    scope = dict(__name__="common2699_complete786_plus30_pure", __file__=str(old.ORIGINAL), ADAPTER=HERE,
                 PREDECESSOR=PREDECESSOR, prepare_workspace=old.prepare_workspace,
                 no_execution=old.no_execution, sys=old.sys, shutil=old.shutil, COMMON_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete-finite-pure.py"), "exec"), scope)
    return dict(main=scope["main"], DERIVATION=proof, scope=scope)
