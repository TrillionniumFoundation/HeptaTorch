"""Five complete source inverses; the four original numerical gates keep every predicate."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "0c8fa51a67718b402558afdf50424d764a87ed06b3c2e6349dbf9a02e5b9bf8a"
PARENTS = {
    "native.py": {
        "path": "tests/rankn_triangle_v1/native.py",
        "sha256": "3db1d92d00fc5717ee439b19b284fec2d345b6cd63dd1ae984ec3fbc7015e227",
        "bytes": 14564,
        "derived_sha256": "5a7ca720a7e0c06111df8c6c12257c9c889bcebd53c6de4da8e0a9bcaefffc76",
        "derived_bytes": 14398
    },
    "replay.py": {
        "path": "tests/rankn_triangle_v1/replay.py",
        "sha256": "a1c017aae95c2a0459f1ef702047e58168e63e85ba80c5d917cbae05dc987d83",
        "bytes": 12125,
        "derived_sha256": "a1c017aae95c2a0459f1ef702047e58168e63e85ba80c5d917cbae05dc987d83",
        "derived_bytes": 12125
    },
    "verify.py": {
        "path": "tests/rankn_triangle_resources_v1/verify.py",
        "sha256": "214ee39ba539772789a6ea4326b408d9bb6f8a4fcdcc7a1041ef1a369a7652b6",
        "bytes": 13786,
        "derived_sha256": "3e06447f812a600e957988db78f6b4507bd70a5bd60de4d780b3837a983438c7",
        "derived_bytes": 13761
    },
    "counts_control.py": {
        "path": "tests/rankn_triangle_resources_v1/counts_control.py",
        "sha256": "531ec6572727e6ca7fe0984a4fd5f47093450463ee267b93d1e66e7c44018346",
        "bytes": 3182,
        "derived_sha256": "85b5dbc834ba7d2b0de91f7fad22ec80586d62cb34f7e9788a059a38a17a5a27",
        "derived_bytes": 3183
    },
    "reference_custody.py": {
        "path": "tests/triangle_owned_training_v1/reference_custody.py",
        "sha256": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
        "bytes": 8251,
        "derived_sha256": "48727b7e920e86f181605797aeceb32c73e23806c3ecab3c6c5a0bd63c340dd9",
        "derived_bytes": 9819
    }
}
ALLOWED_CHANGED_FUNCTIONS = {
    "native.py": {"bind", "producer_paths"},
    "replay.py": set(),
    "verify.py": set(),
    "counts_control.py": {"main"},
    "reference_custody.py": {"main"},
}
CUSTODY_SPAN_SHA = "9efd25e71ba8325bb38324d8aced099bd1b6da215cb69bd4a50964cd77206913"


def need(ok, message):
    if not ok:
        raise ValueError("triangle2409 whole-source derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(raw):
    text = raw.decode()
    tree = ast.parse(text)
    compile(tree, "<triangle2409-complete-source>", "exec", dont_inherit=True, optimize=0)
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
    if name == "counts_control.py":
        old_call = "process = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)"
        new_call = "process = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=1200)"
        need(specification["edits"] == [dict(
                 label="complete-pure-reader-host-budget-after-actual271-second-replay",
                 before="    " + old_call + "\n", after="    " + new_call + "\n", count=1)]
             and after["main"].count(new_call) == 1
             and after["main"].replace(new_call, old_call, 1) == before["main"],
             "only the pure reader host deadline changes; the entire original count-error main is restored")
    elif name != "reference_custody.py":
        need(before["main"] == after["main"], "entire original CLI, loops, totals and output behavior")
    else:
        start = b'    before = read(evidence / "private-environment-before.json")'
        end = b'    bind(HERE / "reference_custody.py"'
        old_span = original[original.index(start):original.index(end)]
        new_span = source[source.index(start):source.index(end)]
        need(old_span == new_span and sha(old_span) == CUSTODY_SPAN_SHA,
             "entire original private-installation, dependency, executable and wheel custody predicates")
    return source, dict(
        schema="heptatorch.nested-triangle.complete-original-gate-derivation.v1",
        name=name, parent_path=parent["path"], parent_bytes=len(original),
        parent_sha256=sha(original), derived_bytes=len(source), derived_sha256=sha(source),
        edits=len(specification["edits"]), complete_original_source_inverse=True,
        actual_wrapper_execution_context="current wrapper __file__; no original file is rewritten",
        unchanged_complete_definitions=sorted(set(before) - allowed),
        changed_complete_definitions=changed,
        complete_original_numeric_gate=name != "reference_custody.py",
        complete_original_main_unchanged=name not in ("reference_custody.py", "counts_control.py"),
        complete_count_main_preserved_except_host_timeout=name == "counts_control.py",
        numerical_expectation_changes=False if name != "reference_custody.py" else None,
        custody_population_adaptation_only=name == "reference_custody.py",
        complete_private_custody_span_sha256=CUSTODY_SPAN_SHA if name == "reference_custody.py" else None,
        original_negative_count_reader_timeout_seconds=120 if name == "counts_control.py" else None,
        receiving_negative_count_reader_timeout_seconds=1200 if name == "counts_control.py" else None,
        negative_count_reader_timeout_is_host_only=True if name == "counts_control.py" else None,
        native_executed=False, torch_executed=False)


def derive(name):
    need(name in PARENTS, "one fixed current entry")
    path = ROOT / PARENTS[name]["path"]
    original = path.read_bytes()
    ledger_path = HERE / "edits.json"
    raw = ledger_path.read_bytes()
    need(sha(raw) == LEDGER_SHA, "complete independently pinned edit ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.nested-triangle.complete-original-gate-edits.v1"
         and set(ledger["entries"]) == set(PARENTS), "entire fixed five-file source census")
    source, proof = apply(name, original, ledger["entries"][name])
    need(path.read_bytes() == original and ledger_path.read_bytes() == raw,
         "every complete original and ledger remains unchanged")
    proof["ledger_sha256"] = sha(raw)
    return source, proof
