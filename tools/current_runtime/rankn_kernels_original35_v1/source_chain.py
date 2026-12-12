#!/usr/bin/env python3
"""Execute the complete fixed1466 component and1434-to1317 source inverses."""
import hashlib
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
COMPOSER = "b9c5f07d669a08a235337ec1b7b2db3910fcff35658058a11c5f12ea844d7221"
PARENT = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
PARENT_CHAIN = "1d316700e55966ddbdd34d4532cec40da9175fe88cf1d3ffad64775d455737d8"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("rankn1466 complete composition: " + message)


def loaded(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    rows = {match[1].decode(): match[0] for match in matches}
    need(len(rows) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA body population")
    return rows


def compose(repository, bind):
    repository = Path(repository).resolve(strict=True)
    captured = {}

    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = bind(path, expected)
        row = dict(bytes=len(raw), sha256=sha(raw))
        need(captured.setdefault(str(path), row) == row, "one complete stable physical source identity")
        return raw

    prior_path = HERE / "original1434/source_chain.py"
    prior = loaded(prior_path, read(prior_path, PARENT_CHAIN), "kernels_original35_fixed1434_chain")
    parent, parent_proof = prior.compose(repository, read)
    need(sha(parent) == PARENT and parent_proof["functions"] == 1434
         and parent_proof["complete_1434_to_1317_source_graph_reexecuted"] is True
         and parent_proof["unchanged1347_noncommand_bodies"] == 1346,
         "complete fixed parent graph and retained1347 operation bodies reconstructed")
    path = repository / "tools/current_runtime/rankn_kernels_v1/compose.py"
    current = loaded(path, read(path, COMPOSER), "kernels_original35_frozen1466_composer")
    source, construction = current.compose()
    need(sha(source) == SOURCE and construction["source_sha256"] == SOURCE
         and construction["status"] == "PASS_COMPLETE_COMPONENT_INVERSES"
         and construction["functions"] == 1466 and construction["parent_functions"] == 1434
         and construction["parent_source_sha256"] == PARENT
         and construction["complete_parent_inverse"] is True,
         "actual complete combined source reconstructed by frozen composer")
    need(construction["opcodes"] == list(range(147, 155)) + [156, 157, 158]
         and construction["reserved_unimplemented_opcodes"] == [155], "exact implemented opcode set and reserved gap")
    layers = construction["layers"]
    need([row["opcode"] for row in layers] == [156, 157, 158]
         and [len(row["added_functions"]) for row in layers] == [20, 6, 6]
         and all(row["complete_inverse"] is True for row in layers), "all three actual complete component inverses")
    predecessor = PARENT
    for row in layers:
        need(row["preceding_source_sha256"] == predecessor, "continuous exact layer source identity")
        predecessor = row["combined_source_sha256"]
    need(predecessor == SOURCE, "last integration layer is the actual compiled source")
    old, new = functions(parent), functions(source)
    need(len(old) == 1434 and len(new) == 1466 and set(old) <= set(new)
         and [name for name in old if old[name] != new[name]] == ["command"],
         "every1433 inherited non-dispatch function remains byte identical")
    for group in ("inputs", "parent_inputs"):
        for spelling, row in construction[group].items():
            need(len(read(Path(spelling), row["sha256"])) == row["bytes"], "every transitive component source input")
    for spelling, row in captured.items():
        need(len(bind(Path(spelling), row["sha256"])) == row["bytes"], "all complete composition inputs unchanged")
    proof = dict(schema="heptatorch.rankn1466-original35.complete-composition-graph.v1",
        source_sha256=SOURCE, functions=1466, parent1434_source_sha256=PARENT,
        complete_1466_to_1317_source_graph_reexecuted=True,
        combined_component_byte_inverses_reexecuted=True, unchanged1434_noncommand_bodies=1433,
        changed1434_bodies=["command"], complete_parent_source_graph=parent_proof,
        construction=construction, inputs=captured, native_executed=False,
        original800_admission_granted=False, numerical_qualification_transferred=False)
    return source, proof
