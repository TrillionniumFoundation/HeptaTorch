"""Complete source-only checks for the independent actual-device reference."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")
LEDGER = dict(bytes=212116, sha256="769329dedaa5b6193cf364a66c5c4faecdcbe9a420516fbf310478c9254725ff")


def need(ok, reason):
    if not ok:
        raise ValueError("device reference source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


class Capture:
    """Keep a bounded two-field source table while preserving caller mode checks."""
    def __init__(self, parent):
        self.parent = parent
        self.files = {}
    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = self.parent.read(path, expected)
        fact = identity(raw)
        need(str(path) not in self.files or self.files[str(path)] == fact,
             "repeated complete source remains unchanged")
        self.files[str(path)] = fact
        return raw
    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))
    def recheck(self):
        for path, fact in list(self.files.items()):
            self.read(path, fact)
        return dict(self.files)


def common_module():
    path = HERE / "common.py"
    raw = path.read_bytes()
    need(identity(raw) == COMMON, "whole original private-reference common module")
    spec = importlib.util.spec_from_file_location("device_reference_original_common", path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "whole common module stable during load")
    return result


def check(inputs=None):
    common = common_module()
    captured = Capture(common.Inputs() if inputs is None else inputs)
    captured.read(Path(__file__))
    captured.read(HERE / "common.py", COMMON)
    ledger_raw = captured.read(HERE / "source-edits.json", LEDGER)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.device-value.reference-source-edits.v1"
         and ledger["status"] == "SOURCE_ONLY_COMPLETE_REFERENCE_DERIVATIONS"
         and ledger["no_native_or_Torch_execution"] is True,
         "entire fixed reference migration ledger")
    sources = {}
    for path, expected in ledger["complete_current_sources"].items():
        raw = captured.read(ROOT / path, expected)
        sources[path] = raw.decode("utf-8")
        if path.endswith(".py"):
            ast.parse(raw, filename=str(ROOT / path))
            compile(raw, str(ROOT / path), "exec", dont_inherit=True, optimize=0)
    inverse_rows = []
    for row in ledger["files"]:
        original_raw = captured.read(ROOT / row["original_path"], row["original"])
        need(original_raw == row["original_text"].encode("utf-8")
             and identity(sources[row["path"]].encode("utf-8")) == row["current"],
             "both entire original and current source identities")
        text = row["original_text"]
        for edit in row["edits"]:
            before, after = edit["before"], edit["after"]
            need(before and after and type(edit["count"]) is int and edit["count"] > 0,
                 "every whole-source edit has exact nonempty context and positive count")
            positions, position = [], 0
            while True:
                position = text.find(before, position)
                if position < 0:
                    break
                positions.append(position)
                position += len(before)
            need(positions == edit["positions"] and len(positions) == edit["count"],
                 "all actual full-context source edit positions")
            text = text.replace(before, after)
        need(text == sources[row["path"]], "entire forward-derived source equals current physical file")
        positioned, global_text = text, text
        for edit in reversed(row["edits"]):
            before, after = edit["before"], edit["after"]
            for index in reversed(range(len(edit["positions"]))):
                position = edit["positions"][index] + index*(len(after)-len(before))
                need(positioned[position:position+len(after)] == after,
                     "every full positioned inverse context")
                positioned = positioned[:position] + before + positioned[position+len(after):]
            need(global_text.count(after) == edit["count"], "every complete global inverse count")
            global_text = global_text.replace(after, before)
        need(positioned == global_text == row["original_text"],
             "all bytes of each complete original source recovered twice")
        inverse_rows.append(dict(path=row["path"], original_path=row["original_path"],
            original=row["original"], current=row["current"], edits=len(row["edits"]),
            complete_forward=True, complete_positioned_inverse=True, complete_global_inverse=True))
    protected = []
    for row in ledger["protected_complete_definitions"]:
        text = sources[row["path"]]
        if row["kind"] == "complete-file":
            body = text
        elif row["kind"] == "whole-text-block":
            need(text.count(row["body"]) == 1, "one complete unchanged original text block")
            body = row["body"]
        else:
            need(row["kind"] == "python-complete-definition", "declared full definition kind")
            nodes = [node for node in ast.parse(text).body
                     if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == row["name"]]
            need(len(nodes) == 1, "one actual complete original definition")
            node = nodes[0]
            body = "".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
        need(body == row["body"] and identity(body.encode("utf-8")) ==
             {key:row[key] for key in ("bytes", "sha256")},
             "every complete original helper definition and common module retained byte-for-byte")
        protected.append(dict(path=row["path"], name=row["name"], kind=row["kind"],
                              bytes=row["bytes"], sha256=row["sha256"]))
    contract = captured.json(HERE / "reference-contract.json")
    for group in ("support_sources", "reference_sources"):
        for path, expected in contract[group].items():
            captured.read(ROOT / path, expected)
    cases_path = HERE / "cases.py"
    cases = common.module(cases_path, contract["reference_sources"][cases_path.relative_to(ROOT).as_posix()],
                          captured, "device_reference_result_free_cases")
    subset_path = HERE / "subset.py"
    subset = common.module(subset_path, contract["reference_sources"][subset_path.relative_to(ROOT).as_posix()],
                           captured, "device_reference_static_input_scope")
    requests = cases.requests()
    need(cases.census() == contract["request_census"] and len(requests) == 43688
         and len(cases.cpp_parser_inputs()) == 1784,
         "all result-free requested cases and operation groups")
    classification = subset.partition(requests)
    need(set(classification) == set(range(len(requests)))
         and set(classification.values()) <= {"parser", "explicit_index", "value_comparison",
                                             "frontend_observation_only"},
         "complete static recipe-only scope without observed-result filtering")
    scope = subset.declare(requests)
    need(scope["rows"] == [dict(index=index, route=classification[index]) for index in range(len(requests))],
         "both complete static input scope interfaces agree")
    need(len(inverse_rows) == 7 and len(protected) == 23,
         "all seven full migrations and all23 original complete protected blocks")
    return dict(schema="heptatorch.device-value.reference-source-proof.v1",
        status="PASS_COMPLETE_DEVICE_REFERENCE_SOURCES_ONLY",
        whole_source_inverses=inverse_rows, complete_original_blocks=protected,
        complete_current_sources=ledger["complete_current_sources"],
        result_free_request_census=cases.census(),
        static_python_scope=dict(schema=scope["schema"], requests=scope["requests"],
            counts=scope["counts"], groups=scope["groups"],
            complete_classification=identity((common.canonical(scope["rows"])+"\n").encode("ascii"))),
        complete_inputs=captured.recheck(), native_executed=False, Torch_executed=False,
        reference_observations_qualified=False, public_acceptance_promoted=False)
