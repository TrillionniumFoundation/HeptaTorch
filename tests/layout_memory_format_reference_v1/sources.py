"""Complete source-only checks for the independent actual-device reference."""
import ast
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")
LEDGER = dict(bytes=489681, sha256="da754203c6ca4fd7de3597a95f742d45c0a0deef786785aa1a371a392899a28e")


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
    need(ledger["schema"] == "heptatorch.layout-memory-format.reference-source-edits.v1"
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
    requests, cpp_requests = cases.requests(), cases.cpp_requests()
    need(cases.census() == contract["request_census"] and len(requests) == 7043
         and len(cpp_requests) == 24
         and len(cases.BINDINGS) == 13 and len(cases.FOREIGN) == 32,
         "all result-free actual Python and named C++ observation requests")
    need({row["index"] for row in requests} == set(range(7043))
         and all(set(row) == {"index", "group", "operation", "args", "kwargs", "details"}
                 for row in requests)
         and all(not ({"expected", "answer", "status"} & set(row)) for row in cpp_requests),
         "request recipes contain no observed outcome or native answer")
    cpp_source = sources["tools/layout_memory_format_reference_v1/reference.cpp"]
    compiled_requests = re.findall(r'observe\(rows, (\d+), R"lmf\((\{[^\n]+\})\)lmf", ', cpp_source)
    need(len(compiled_requests) == 24
         and all(int(index) == position and common.canonical(json.loads(raw)) == common.canonical(request)
                 for position, ((index, raw), request) in enumerate(zip(compiled_requests, cpp_requests))),
         "every complete compiled enum request equals the independently serialized input recipe")
    agreement = captured.json(HERE / "upstream-source-agreement.json")
    need(agreement["source_registration_order"] == contract["source_registration_order"]
         and contract["source_profile"] == dict(complete_preserved_source_pairs=45,
             additional_layout_memory_format_source_pairs=14, complete_source_pairs=59,
             complete_source_files=118, unique_source_paths=55, release_NDEBUG=True, locale="C.UTF-8"),
         "complete original-source scope and declared registration inputs, without forcing actual order")
    need(len(inverse_rows) == 11 and len(protected) == 38,
         "all eleven full migrations and all38 complete original protected blocks")
    return dict(schema="heptatorch.layout-memory-format.reference-source-proof.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_SOURCES_ONLY",
        whole_source_inverses=inverse_rows, complete_original_blocks=protected,
        complete_current_sources=ledger["complete_current_sources"],
        result_free_request_census=cases.census(),
        complete_compiled_result_free_requests=len(compiled_requests),
        registration_source_orders=agreement["source_registration_order"],
        complete_inputs=captured.recheck(), native_executed=False, Torch_executed=False,
        reference_observations_qualified=False, public_acceptance_promoted=False)
