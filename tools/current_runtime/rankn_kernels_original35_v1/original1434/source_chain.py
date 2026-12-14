#!/usr/bin/env python3
"""Execute and bind the entire fixed 1434 -> 1317 composition graph."""
import hashlib
from pathlib import Path
import re
import sys
import types

SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
COMPOSER = "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f"
RANKN_COMPOSER = "10903050b5c228244319eed40349651a05814736e574b259ae4d0ffc74ddf1f9"
PARENT1317 = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
STAGES = {
    1434: SOURCE,
    1421: "62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4",
    1409: "5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c",
    1407: "3982f4113f63d8cec14c528a7de49788885bb3a0fbf02824e02aa2034c6b405a",
    1396: "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8",
    1394: "1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90",
    1383: "d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf",
    1365: "2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4",
    1353: "ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899",
    1347: "085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e",
}
PARENTS = {1434: 1421, 1421: 1409, 1407: 1394, 1396: 1394,
           1394: 1383, 1383: 1365, 1365: 1353, 1353: 1347}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("rankn1434 complete composition: " + message)


def loaded(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    rows = {m[1].decode(): m[0] for m in matches}
    need(len(rows) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function bodies")
    return rows


def compose(repository, bind):
    repository = Path(repository).resolve(strict=True)
    captured = {}

    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = bind(path, expected)
        record = dict(bytes=len(raw), sha256=sha(raw))
        previous = captured.setdefault(str(path), record)
        need(previous == record, "one stable complete identity for each composition input")
        return raw

    path = repository / "tools/current_runtime/rankn_index_select_v1/compose.py"
    current = loaded(path, read(path, COMPOSER), "original35_final1434_composer")
    source, construction = current.compose()
    need(sha(source) == SOURCE and construction["functions"] == 1434
         and construction["complete_parent_inverse"] is True,
         "complete final1434 aggregate and byte inverse actually reconstructed")
    counts, nodes = {}, []

    def visit(row, label):
        count = row["functions"]
        need(count in STAGES and row["source_sha256"] == STAGES[count], "fixed source graph node: " + label)
        counts[count] = counts.get(count, 0) + 1
        nodes.append(dict(path=label, functions=count, source_sha256=row["source_sha256"]))
        if count == 1347:
            need(row["whole_1317_inverse"] is True and row["whole_draft_inverse"] is True
                 and row["parent_source_sha256"] == PARENT1317, "complete draft and1317 inverse leaf")
        elif count == 1409:
            need(all(row[key] is True for key in ("complete_1394_inverse", "complete_1396_inverse", "complete_1407_inverse")),
                 "complete disjoint-component source inverses")
            need(set(row["components"]) == {"multi_axis", "empty_layout"}, "both complete integration branches")
            visit(row["components"]["multi_axis"], label + "/multi_axis")
            visit(row["components"]["empty_layout"], label + "/empty_layout")
        else:
            parent = PARENTS[count]
            need(row["complete_parent_inverse"] is True and row["parent_source_sha256"] == STAGES[parent]
                 and row["parent_construction"]["functions"] == parent, "complete fixed parent edge")
            visit(row["parent_construction"], label + "/parent")

    visit(construction, "1434")
    expected_counts = {count: (2 if count in (1394, 1383, 1365, 1353, 1347) else 1) for count in STAGES}
    need(counts == expected_counts, "every complete fixed source graph branch is present")
    for group in ("inputs", "parent_inputs"):
        for spelling, row in construction[group].items():
            need(len(read(Path(spelling), row["sha256"])) == row["bytes"], "complete transitive composition input")
    rank_path = repository / "tools/current_runtime/rankn_tensor_v1/compose.py"
    rank = loaded(rank_path, read(rank_path, RANKN_COMPOSER), "original35_exact1347_retained_bodies")
    parent_path = repository / "tools/current_runtime/integrated_is_set_to1317_v1/aggregate.hepta"
    read(parent_path, PARENT1317)
    parent, initial = rank.compose(parent_path)
    need(sha(parent) == STAGES[1347] and initial["whole_1317_inverse"] is True
         and initial["whole_draft_inverse"] is True, "fresh initial rank-N reconstruction")
    for spelling, row in initial["inputs"].items():
        need(len(read(Path(spelling), row["sha256"])) == row["bytes"], "complete initial rank-N source input")
    old, new = functions(parent), functions(source)
    need(len(old) == 1347 and len(new) == 1434 and set(old) <= set(new), "all original rank-N functions retained")
    need([name for name in old if old[name] != new[name]] == ["command"],
         "all1346 non-dispatch original rank-N function bodies remain byte identical")
    for spelling, row in captured.items():
        need(len(bind(Path(spelling), row["sha256"])) == row["bytes"], "all composition input bytes unchanged")
    proof = dict(schema="heptatorch.rankn1434-original35.complete-composition-graph.v1",
        source_sha256=SOURCE, functions=1434, parent1317_source_sha256=PARENT1317,
        complete_1434_to_1317_source_graph_reexecuted=True, verified_nodes=nodes,
        initial1347_composer_reexecuted=True, unchanged1347_noncommand_bodies=1346,
        changed1347_bodies=["command"], construction=construction, inputs=captured,
        native_executed=False, original800_admission_granted=False,
        numerical_qualification_transferred=False)
    return source, proof
