"""Five complete source inverses; the four original numerical gates keep every predicate."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "4a1026d2964712e9b73e6044be05d44e602fb42a8155d3832f9f3a7b43f28d67"
PARENTS = {
    "native.py": {
        "path": "tests/rankn_triangle_autograd_v1/native.py",
        "sha256": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
        "bytes": 17520,
        "derived_sha256": "411364fb8d736ab1102c3b59feaafb1a2bd332133bd9d9032f2a80b7359651eb",
        "derived_bytes": 17331
    },
    "replay.py": {
        "path": "tests/rankn_triangle_autograd_v1/replay.py",
        "sha256": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
        "bytes": 12558,
        "derived_sha256": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
        "derived_bytes": 12558
    },
    "resources.py": {
        "path": "tests/rankn_triangle_autograd_v1/resources.py",
        "sha256": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
        "bytes": 15158,
        "derived_sha256": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
        "derived_bytes": 15158
    },
    "negative.py": {
        "path": "tests/rankn_triangle_autograd_v1/negative.py",
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
        "bytes": 4520,
        "derived_sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
        "derived_bytes": 4520
    },
    "reference_custody.py": {
        "path": "tests/triangle_owned_training_v1/reference_custody.py",
        "sha256": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
        "bytes": 8251,
        "derived_sha256": "3315bebf69b806b7ecf82274261b4f24345a67cbb4c81d8bba4929becc951f73",
        "derived_bytes": 10051
    }
}
ALLOWED_CHANGED_FUNCTIONS = {
    "native.py": {"bind", "producer_paths"},
    "replay.py": set(),
    "resources.py": set(),
    "negative.py": set(),
    "reference_custody.py": {"main"},
}
CUSTODY_SPAN_SHA = "9efd25e71ba8325bb38324d8aced099bd1b6da215cb69bd4a50964cd77206913"


def need(ok, message):
    if not ok:
        raise ValueError("trianglecapacity2409 whole-source derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(raw):
    text = raw.decode()
    tree = ast.parse(text)
    compile(tree, "<trianglecapacity2409-complete-source>", "exec", dont_inherit=True, optimize=0)
    rows = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in rows, "unique full definition " + node.name)
            rows[node.name] = ast.get_source_segment(text, node)
    return rows


def apply(name, original, specification):
    need(name in PARENTS, "one enumerated complete predecessor")
    parent = PARENTS[name]
    need(type(original) is bytes and len(original) == parent["bytes"]
         and sha(original) == parent["sha256"], "entire frozen original file")
    need(set(specification) == {"parent_path", "parent_sha256", "parent_bytes",
         "derived_sha256", "derived_bytes", "edits"}
         and specification["parent_path"] == parent["path"]
         and specification["parent_sha256"] == parent["sha256"]
         and specification["parent_bytes"] == parent["bytes"]
         and specification["derived_sha256"] == parent["derived_sha256"]
         and specification["derived_bytes"] == parent["derived_bytes"],
         "separately pinned entire source and target identities")
    source = original
    for edit in specification["edits"]:
        need(set(edit) == {"label", "before", "after", "count"}
             and type(edit["count"]) is int and edit["count"] > 0,
             "explicit reversible source edit")
        before, after = edit["before"].encode(), edit["after"].encode()
        need(before and after and before != after
             and source.count(before) == edit["count"] and after not in source,
             "entire unique source-edit preimage: " + edit["label"])
        source = source.replace(before, after)
    need(len(source) == parent["derived_bytes"] and sha(source) == parent["derived_sha256"],
         "complete independently pinned derived source")
    inverse = source
    for edit in reversed(specification["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == edit["count"], "exact full inverse edit")
        inverse = inverse.replace(after, before)
    need(inverse == original, "every original byte restored after the complete inverse")
    before, after = definitions(original), definitions(source)
    allowed = ALLOWED_CHANGED_FUNCTIONS[name]
    need(set(before) == set(after)
         and all(before[key] == after[key] for key in before if key not in allowed),
         "all unmodified complete functions/classes and main bodies")
    changed = sorted(key for key in before if before[key] != after[key])
    need(set(changed) == allowed, "only the explicitly enumerated full functions change")
    if name != "reference_custody.py":
        need(before["main"] == after["main"], "entire original CLI, loops, totals and output behavior")
    else:
        start = b'    before = read(evidence / "private-environment-before.json")'
        end = b'    bind(HERE / "reference_custody.py"'
        old_span = original[original.index(start):original.index(end)]
        new_span = source[source.index(start):source.index(end)]
        need(old_span == new_span and sha(old_span) == CUSTODY_SPAN_SHA,
             "entire original private-installation, dependency, executable and wheel custody predicates")
    return source, dict(
        schema="heptatorch.nested-triangle-autograd.complete-original-gate-derivation.v1",
        name=name, parent_path=parent["path"], parent_bytes=len(original),
        parent_sha256=sha(original), derived_bytes=len(source), derived_sha256=sha(source),
        edits=len(specification["edits"]), complete_original_source_inverse=True,
        actual_wrapper_execution_context="current wrapper __file__; no original file is rewritten",
        unchanged_complete_definitions=sorted(set(before) - allowed),
        changed_complete_definitions=changed,
        complete_original_numeric_gate=name != "reference_custody.py",
        complete_original_main_unchanged=name != "reference_custody.py",
        numerical_expectation_changes=False if name != "reference_custody.py" else None,
        custody_population_adaptation_only=name == "reference_custody.py",
        complete_private_custody_span_sha256=CUSTODY_SPAN_SHA if name == "reference_custody.py" else None,
        original_negative_gradient_reader_timeout_seconds=180 if name == "negative.py" else None,
        native_executed=False, torch_executed=False)


def derive(name):
    need(name in PARENTS, "one fixed current entry")
    path = ROOT / PARENTS[name]["path"]
    original = path.read_bytes()
    ledger_path = HERE / "edits.json"
    raw = ledger_path.read_bytes()
    need(sha(raw) == LEDGER_SHA, "complete independently pinned edit ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.nested-triangle-autograd.complete-original-gate-edits.v1"
         and set(ledger["entries"]) == set(PARENTS), "entire fixed five-file source census")
    source, proof = apply(name, original, ledger["entries"][name])
    need(path.read_bytes() == original and ledger_path.read_bytes() == raw,
         "every complete original and ledger remains unchanged")
    proof["ledger_sha256"] = sha(raw)
    return source, proof
