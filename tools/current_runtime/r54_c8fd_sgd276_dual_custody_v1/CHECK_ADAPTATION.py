#!/usr/bin/env python3
"""Read-only structural, full-source inverse and exact-plan controls; no native execution."""
import argparse
import ast
from collections import Counter
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

FIXED = json.loads(r'''{"tests/f32_multiaxis_sum_r53_v1/run.py":{"bytes":14283,"sha256":"fb3e3f9124eef048730542e6f5d5998dc1dae3a9e236431f56bed374e90f92a7"},"tests/integrated_compat_r53_v1/FIXED_PLANS.json":{"bytes":52729,"sha256":"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c"},"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json":{"bytes":4465,"sha256":"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e"},"tests/integrated_compat_r53_v1/common.py":{"bytes":7829,"sha256":"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392"},"tests/integrated_compat_r53_v1/verify.py":{"bytes":15075,"sha256":"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f"},"tests/integrated_sgd_names_r54_v1/EXPECTED.json":{"bytes":66197,"sha256":"0300d063db4d4288b3b32238ec4256d2da1669e8e331e06f8484ba98e2754630"},"tests/integrated_sgd_names_r54_v1/cases.py":{"bytes":7869,"sha256":"bd7b7d865a1cabbe7040f18c5bb52467235d99c95fabb9ff23f25eb6d78f0ad2"},"tests/integrated_sgd_names_r54_v1/oracle.py":{"bytes":2572,"sha256":"ae442ae215e38f0a608ed8eed7a1d2ca27fe15588f5c98704fc4e8b8f315c5be"},"tests/page_cursor_native_r53_v1/run.py":{"bytes":18870,"sha256":"a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d"},"tests/python_adam_gradient_lifecycle_r53_v1/run.py":{"bytes":17619,"sha256":"3a444924f59e17e6bab830917736d7fc4b3b1f5eff256dd0e73eeea80da306b6"},"tests/python_adam_gradient_lifecycle_r53_v1/truthiness.py":{"bytes":7973,"sha256":"acd7e8c426492fe7c7c88f2d6ea5895161dc990a615dd1312017f36c51a56bc5"},"tests/python_requires_grad_attribute_r53_v2/run.py":{"bytes":13442,"sha256":"838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813"},"tests/python_sgd_lifecycle_r52_v1/run.py":{"bytes":15035,"sha256":"ce6602739995aa0b6bacfc411d6eb0a71523b8e1c5fba1ddfb1991ed98cbbcae"},"tools/current_runtime/integrated_sgd_names_r54_v1/upstream/LICENSE":{"bytes":3464,"sha256":"bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43"},"tools/current_runtime/integrated_sgd_names_r54_v1/upstream/optimizer.py":{"bytes":52695,"sha256":"4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b"},"tools/current_runtime/integrated_sgd_names_r54_v1/upstream/sgd.py":{"bytes":20307,"sha256":"a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08"},"tests/integrated_sgd_names_r54_v1/qualify.py":{"bytes":8126,"sha256":"14d60e57bda8935fe03dc33132847bfd0e4fc14e9900c51b28c4bbc319a7d97f"},"tests/integrated_sgd_names_r54_v1/run.py":{"bytes":8362,"sha256":"f08d5f81c6ef57686ba82b4ec5dbf23fd12f96c4b1e14be29b11d847b33a2f64"},"tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json":{"bytes":4204,"sha256":"e6e19ad9e7aba9761ef589e71d105fd62c91dd4a801e0fd6b0cd94d6733ccc49"},"tools/current_runtime/integrated_sgd_names_r54_v1/ci.py":{"bytes":4729,"sha256":"1642e5215dbfab6ce6547497e6c5d1feed1643acafde729aeff71bc86284898e"}}''')
DERIVED = {"bytes":9669,"sha256":"88e70ff46067aa064a7a18ed347d79a15df5bcc6f17dfc8a0a379f67891850fe"}
INVERSE = {"bytes":29117,"sha256":"79bc0523b09f2b04fb2696c67c610a8b11a15b7d121769db11c9a6b838cb11fa"}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path, expected):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary unique input")
        chunks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            chunks.append(block)
        raw = b"".join(chunks)
        after = os.fstat(fd)
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, k) == getattr(after, k) for k in fields), "stable whole input")
        need(pin(raw) == expected, "complete expected input: " + str(path))
        need(raw.decode("utf-8").encode("utf-8") == raw, "whole UTF8 roundtrip")
        return raw
    finally:
        os.close(fd)


def dump(node):
    return ast.dump(node, include_attributes=False)


def calls(tree, owner, name):
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
            and n.func.value.id == owner and n.func.attr == name]


def assigned(tree, name):
    return [n for n in ast.walk(tree) if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]


def replace_image(tree):
    class Rename(ast.NodeTransformer):
        def visit_Name(self, node):
            if node.id == "IMAGE_SHA":
                return ast.copy_location(ast.Name(id="image_sha", ctx=node.ctx), node)
            return node
    return Rename().visit(copy.deepcopy(tree))


def structural(original, derived):
    old, new = ast.parse(original), ast.parse(derived)
    compile(old, "<original-qualifier>", "exec")
    compile(new, "<derived-qualifier>", "exec")
    need([dump(n) for n in old.body if isinstance(n, (ast.Import, ast.ImportFrom))]
         == [dump(n) for n in new.body if isinstance(n, (ast.Import, ast.ImportFrom))],
         "all original imports unchanged")
    need([n.name for n in old.body if isinstance(n, ast.FunctionDef)]
         == [n.name for n in new.body if isinstance(n, ast.FunctionDef)] == ["main"],
         "original complete entry")
    original_predicates = Counter(dump(n) for n in calls(old, "C", "need"))
    new_predicates = Counter(dump(n) for n in calls(new, "C", "need"))
    need(all(new_predicates[k] >= v for k, v in original_predicates.items()),
         "every original acceptance predicate retained")
    for owner, name, count in (("C", "child", 2), ("C", "trace_record", 1),
                               ("V", "suite", 1), ("C", "unchanged", 1)):
        left, right = calls(old, owner, name), calls(new, owner, name)
        need(len(left) == len(right) == count and list(map(dump, left)) == list(map(dump, right)),
             "original full call unchanged: " + owner + "." + name)
    need([dump(n) for n in assigned(old, "success")] == [dump(n) for n in assigned(new, "success")],
         "all original final success predicates unchanged")
    old_build, new_build = calls(old, "V", "build"), calls(new, "V", "build")
    need(len(old_build) == len(new_build) == 1
         and dump(replace_image(old_build[0])) == dump(new_build[0]),
         "exact original V.build with per-endpoint image identity")
    need([dump(replace_image(n)) for n in assigned(old, "command")]
         == [dump(n) for n in assigned(new, "command")], "all complete original child argv")
    constants = {}
    for n in new.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            if n.targets[0].id in ("BASE_SHA", "CANDIDATE_SHA", "BASE_IMAGE_SHA", "CANDIDATE_IMAGE_SHA"):
                constants[n.targets[0].id] = ast.literal_eval(n.value)
    need(constants == {
        "BASE_SHA": "6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5",
        "CANDIDATE_SHA": "c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a",
        "BASE_IMAGE_SHA": "b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6",
        "CANDIDATE_IMAGE_SHA": "a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},
         "all four exact endpoint identities")
    snippets = (
        "native_builds = {'baseline': args.base_native_build.resolve(), 'candidate': args.native_build.resolve()}",
        "selected[label] = (root, sha, binary, build, image_sha, custody)",
        "root, sha, binary, build, image_sha, custody = selected['candidate']",
    )
    full_nodes = {dump(n) for n in ast.walk(new)}
    for snippet in snippets:
        need(dump(ast.parse(snippet).body[0]) in full_nodes, "explicit complete endpoint data flow")
    loops = [n for n in ast.walk(new) if isinstance(n, ast.For)]
    named = [n for n in loops if dump(n.target) == dump(ast.parse(
        "label, (root, sha, binary, build, image_sha, custody) = x").body[0].targets[0])]
    need(len(named) == 1 and dump(named[0].iter) == dump(ast.parse("selected.items()", mode="eval").body),
         "both named labels retain their own complete custody")
    select = [n for n in loops if dump(n.target) == dump(ast.parse(
        "label, root, sha, image_sha = x").body[0].targets[0])]
    expected_select = ast.parse(
        "(('baseline', args.base.resolve(), BASE_SHA, BASE_IMAGE_SHA), "
        "('candidate', args.candidate.resolve(), CANDIDATE_SHA, CANDIDATE_IMAGE_SHA))", mode="eval").body
    need(len(select) == 1 and dump(select[0].iter) == dump(expected_select), "two exact source/image routes")
    count_fields = {"named_cases_per_client": 56, "original_sgd_cases_per_client": 26, "planned_native_processes": 276}
    for name, expected in count_fields.items():
        found = [v for n in ast.walk(new) if isinstance(n, ast.Dict) for k, v in zip(n.keys, n.values)
                 if isinstance(k, ast.Constant) and k.value == name]
        need(len(found) == 1 and ast.literal_eval(found[0]) == expected, "complete population " + name)
    return dict(original_acceptance_predicates=sum(original_predicates.values()),
                original_child_call_sites=2, unchanged_complete_transport_call_sites=1,
                unchanged_original_suite_call_sites=1, both_complete_V_builds_selected=True,
                case_population=276)


def verify_inverse(raw, original, derived):
    record = json.loads(raw)
    need(record["original"]["whole_utf8"].encode() == original
         and record["derived"]["whole_utf8"].encode() == derived, "actual whole source identities")
    need(pin(original) == {k: record["original"][k] for k in ("bytes", "sha256")}
         and pin(derived) == {k: record["derived"][k] for k in ("bytes", "sha256")},
         "whole source endpoints")
    need(len(record["edits"]) == 14, "complete fourteen edits")
    current = original
    for edit in record["edits"]:
        need(pin(current) == edit["before"], "forward intermediate before")
        old, new, at = edit["old"].encode(), edit["new"].encode(), edit["offset_utf8"]
        need(current.count(old) == 1 and current[at:at+len(old)] == old, "exact forward edit position")
        current = current[:at] + new + current[at+len(old):]
        need(pin(current) == edit["after"], "forward intermediate after")
    need(current == derived, "whole forward equality")
    for edit in reversed(record["edits"]):
        need(pin(current) == edit["after"], "reverse intermediate after")
        old, new, at = edit["old"].encode(), edit["new"].encode(), edit["offset_utf8"]
        need(current.count(new) == 1 and current[at:at+len(new)] == new, "exact reverse edit position")
        current = current[:at] + old + current[at+len(new):]
        need(pin(current) == edit["before"], "reverse intermediate before")
    need(current == original, "whole reverse equality")
    return dict(edits=14, forward_whole_equal=True, reverse_whole_equal=True)


def controls(original, derived):
    changes = (
        ("baseline uses current image", "args.base.resolve(), BASE_SHA, BASE_IMAGE_SHA", "args.base.resolve(), BASE_SHA, CANDIDATE_IMAGE_SHA"),
        ("current uses old image", "args.candidate.resolve(), CANDIDATE_SHA, CANDIDATE_IMAGE_SHA", "args.candidate.resolve(), CANDIDATE_SHA, BASE_IMAGE_SHA"),
        ("build uses old image", "sha, binary, image_sha, build, frozen)", "sha, binary, BASE_IMAGE_SHA, build, frozen)"),
        ("named argv uses old image", "'--binary', str(binary), '--expected-sha256', image_sha,", "'--binary', str(binary), '--expected-sha256', BASE_IMAGE_SHA,"),
        ("regression uses baseline", "custody = selected['candidate']", "custody = selected['baseline']"),
        ("child budget expanded", "C.child(command, output, name, 600)", "C.child(command, output, name, 601)"),
        ("named population reduced", "'named_cases_per_client': 56", "'named_cases_per_client': 55"),
        ("regression population reduced", "'original_sgd_cases_per_client': 26", "'original_sgd_cases_per_client': 25"),
        ("total population reduced", "'planned_native_processes': 276", "'planned_native_processes': 275"),
        ("capture check removed", "C.need(trace == case['transport'], 'entire raw native transport readback')", "C.need(True, 'entire raw native transport readback')"),
        ("candidate acceptance weakened", "row['label'] != 'baseline'", "row['label'] == 'regression'"),
        ("last read removed", "changed = C.unchanged(bound)", "changed = []"),
    )
    rows = []
    for name, old, new in changes:
        need(old in derived, "negative preimage")
        changed = derived.replace(old, new, 1)
        try:
            structural(original, changed)
        except (AssertionError, SyntaxError, ValueError) as error:
            rows.append(dict(name=name, rejected=True, changed_complete_source=pin(changed.encode()),
                             error=dict(type=type(error).__name__, message=str(error))))
        else:
            raise AssertionError("negative accepted: " + name)
    need(len(rows) == 12 and all(r["rejected"] for r in rows), "all structural negative controls")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "derived", "inverse", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    args = ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "unoptimized isolated Python -I -S -B")
    repo = args.repository.resolve()
    raw = {name: read(repo / name, identity) for name, identity in FIXED.items()}
    original = raw["tests/integrated_sgd_names_r54_v1/qualify.py"]
    derived, inverse = read(args.derived, DERIVED), read(args.inverse, INVERSE)
    exact_inverse = verify_inverse(inverse, original, derived)
    static = structural(original.decode(), derived.decode())
    negatives = controls(original.decode(), derived.decode())
    frozen = json.loads(raw["tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json"])
    expected = json.loads(raw["tests/integrated_sgd_names_r54_v1/EXPECTED.json"])
    case_tree = ast.parse(raw["tests/integrated_sgd_names_r54_v1/cases.py"])
    kinds = ast.literal_eval(assigned(case_tree, "KINDS")[0].value)
    plan = [dict(name=dtype+"_"+kind, dtype=dtype, kind=kind)
            for dtype in ("float32", "float64") for kind in kinds]
    need(len(kinds) == 28 and len(plan) == 56 and len({r["name"] for r in plan}) == 56,
         "all named cases and order")
    need(expected["plan"] == plan and expected["total"] == 56 and expected["status"] == "PASS"
         and [r["case"] for r in expected["cases"]] == plan and pin(enc(plan)) == frozen["plan"],
         "every complete frozen expectation and plan")
    compatibility = json.loads(raw["tests/integrated_compat_r53_v1/FROZEN_INPUTS.json"])
    plans = json.loads(raw["tests/integrated_compat_r53_v1/FIXED_PLANS.json"])
    regression = plans["suites"]["sgd26"]
    spec = next(s for s in compatibility["suites"] if s["name"] == "sgd26")
    need(len(regression) == spec["cases"] == 26 and pin(enc(regression)) == spec["plan"],
         "all original regression case objects")
    need(frozen["roles"] == compatibility["roles"] == ["client14", "canonical-client14"],
         "both exact client roles")
    ci = ast.parse(raw["tools/current_runtime/integrated_sgd_names_r54_v1/ci.py"])
    need(any(isinstance(n.args[-1], ast.Constant) and n.args[-1].value == 900 for n in calls(ci, "C", "child")),
         "original qualifier supervisor 900 seconds")
    for filename in ("tests/integrated_sgd_names_r54_v1/run.py", "tests/python_sgd_lifecycle_r52_v1/run.py"):
        tree = ast.parse(raw[filename])
        sessions = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute) and n.func.attr == "TensorSession"]
        need(len(sessions) == 1 and any(k.arg == "timeout" and ast.literal_eval(k.value) == 120
                                      for k in sessions[0].keywords), "original native session 120 seconds")
    for name, identity in FIXED.items():
        need(read(repo / name, identity) == raw[name], "full final original input reread")
    need(read(args.derived, DERIVED) == derived and read(args.inverse, INVERSE) == inverse,
         "full final derived control reread")
    output = args.output.resolve()
    need(not output.exists(), "fresh isolated report output")
    output.mkdir(parents=True)
    report = dict(schema="r54.c8fd.sgd276.dual-custody.static-control.v1",
                  status="PASS_COMPLETE_DUAL_CUSTODY_ADAPTATION_ONLY", inverse=exact_inverse,
                  structural=static, negatives=negatives, original_inputs=FIXED, derived=DERIVED,
                  complete_named_plan=plan, complete_original_regression_plan=regression,
                  native_processes_planned=276, qualifier_supervisor_seconds=900,
                  group_child_timeout_seconds=600, native_session_timeout_seconds=120,
                  Python_AST_and_compile=True, native_executed=False, HIA_executed=False,
                  full_optimizer_contract_qualified=False, full_SOURCE_admission=False,
                  all_original_and_derived_inputs_reread=True)
    with (output / "REPORT.json").open("xb") as stream:
        stream.write(enc(report))
    print(enc(dict(status=report["status"], negatives=len(negatives), planned_native_processes=276)).decode(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
