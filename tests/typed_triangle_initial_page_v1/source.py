#!/usr/bin/env python3
"""Bind the complete unused-first-page source correction without executing native or Torch."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD_NATIVE = ROOT / "tests/typed_triangle60011_native_v1"
OLD_LAUNCH = ROOT / "tests/typed_triangle_launch_v2"
FILES = {
    "native_admission.py", "base_observer.py", "observer.py", "predicates.py",
    "program.py", "native.py", "replay.py", "negative.py", "resources.py",
    "qualify.py", "launch.py", "source.py", "native-source-edits.json",
    "workflow-edits.json", "README.md",
}
ORIGINAL = {
    "base_observer.py": {
        "path": "tests/rankn_views/observer.py",
        "bytes": 13429,
        "sha256": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
    },
    "observer.py": {
        "path": "tests/typed_triangle60011_native_v1/observer.py",
        "bytes": 24117,
        "sha256": "25c5f88ace762a5ca4611cfea6efc31c7ff7415d494fa86b1f47aa75556043fd"
    },
    "native_admission.py": {
        "path": "tests/typed_triangle60011_native_v1/native_admission.py",
        "bytes": 18240,
        "sha256": "abc83bf3eb4c31de5432dc8ac73ab6c7dafa1049139f668caf6857e3b6ee9672"
    },
    "program.py": {
        "path": "tests/typed_triangle60011_native_v1/program.py",
        "bytes": 35912,
        "sha256": "cf3601601e2438ee79cf6887e94b1ffa02545ff5829d2cf7c16f98148caf23a3"
    },
    "native.py": {
        "path": "tests/typed_triangle60011_native_v1/native.py",
        "bytes": 11399,
        "sha256": "6b55cc40109fa5f0c2247f48a1826cd9a14484791e09d9113bb7f05a8c0c8eb4"
    },
    "replay.py": {
        "path": "tests/typed_triangle60011_native_v1/replay.py",
        "bytes": 11360,
        "sha256": "54cf8e6e669a3930e11df02976f52962c68f909c0bb77cba5cfe923a1e336113"
    },
    "negative.py": {
        "path": "tests/typed_triangle60011_native_v1/negative.py",
        "bytes": 19182,
        "sha256": "4cd96b30192861bc7f2e9a5c93abdc9a32db83cc2462d3d2091a69c78ea056ad"
    },
    "resources.py": {
        "path": "tests/typed_triangle60011_native_v1/resources.py",
        "bytes": 21917,
        "sha256": "cb24e8ee8217440b2fc705233ee071ff36fb54f9d08a03194028d5be8e04df4d"
    },
    "launch.py": {
        "path": "tests/typed_triangle_launch_v2/launch.py",
        "bytes": 6833,
        "sha256": "b3c3870029dd1f2ddbbe2ea52a2ac4b75f4db1a26b91db9c1143a613127c3ea3"
    },
    "qualify.py": {
        "path": "tests/typed_triangle_launch_v2/qualify.py",
        "bytes": 20754,
        "sha256": "299abcb3a3daab3c2a23512961176c7b81a19ea5b08979c0dcf031ff46e600ba"
    }
}
CURRENT_FIXED = {
    "base_observer.py": {
        "bytes": 13535,
        "sha256": "012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17"
    },
    "observer.py": {
        "bytes": 24104,
        "sha256": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13"
    },
    "native_admission.py": {
        "bytes": 18922,
        "sha256": "a34380d820e4dfe72783bc89aafc9db4d9a820a58d1b3a14e03245dd37d5e56d"
    },
    "program.py": {
        "bytes": 35912,
        "sha256": "3e95215ece434328934d840359f3326f03ce1e7a7f83f2cf8c4eeeee0db2f3c5"
    },
    "native.py": {
        "bytes": 11399,
        "sha256": "ae27451387ec7c0cb5741a83e06b787ca57e1381fdeba3ce3a59dc1fe7bbda54"
    },
    "replay.py": {
        "bytes": 11360,
        "sha256": "bb6acf4717bb576f697afa098f0f540b5e854999a543a4c5ab3eff99a4b6e48f"
    },
    "negative.py": {
        "bytes": 19182,
        "sha256": "d4c62b5ccc8ec90aa165c6f76319a9017a7aaf0a0dd2325476b56c5e05305cf4"
    },
    "resources.py": {
        "bytes": 21917,
        "sha256": "ebe461d886040369d7ed2e0df4d02924d58de351b237f34acf12e00487b48845"
    },
    "predicates.py": {
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    }
}
CHANGED_FUNCTIONS = {
    "base_observer.py": {"Memory.descriptor_pages"},
    "native_admission.py": {"producer_paths"},
    "launch.py": {"main"},
    "qualify.py": {"main"},
}
OLD_CHECK = {"bytes": 20561, "sha256": "082ff6d1c9292a85b9c4ff9c1d5f1770edad537959ea960091664d4660a93e0a"}
OLD_SOURCE = {"bytes": 11008, "sha256": "db4468abaa33084d191220a2a81fcdc1ce4cad64735de061765402e533923ffc"}
OLD_WORKFLOW = {
    "path": ".github/workflows/hia-typed-triangle-native-launch-v2.yml",
    "bytes": 227469,
    "sha256": "32620a6f934be7268c4329dd82d2426ab92a1b25819e7fd93ffd3cd121f2eda5",
}
CURRENT_WORKFLOW = ".github/workflows/hia-typed-triangle-initial-page.yml"
CHANGED_WORKFLOW_STEPS = {
    "Execute all194 native sessions and complete raw Owner replay plus explicit refusal and original-limit resource gates",
    "Rebind the full source and both cold products after native execution and qualify every numerical physical process and private-reference obligation",
}
STAGE_NAMES = ["native", "replay", "negative-native", "negative-replay", "resources-native", "resources-replay"]
STAGE_DEADLINES = [7200, 7200, 600, 600, 1800, 1800]
PAGE_EDIT = {
    "before": '            buffer = self.q(6144 + page_index * 8)\n'
              '            need(page & base.TAG, "live descriptor page is an Owner-relative address")\n',
    "after": '            buffer = self.q(6144 + page_index * 8)\n'
             '            if next_node == 1 and page_index == 0 and page == 0 and buffer == 0:\n'
             '                continue\n'
             '            need(page & base.TAG, "live descriptor page is an Owner-relative address")\n',
    "count": 1,
}


def need(ok, reason):
    if not ok:
        raise ValueError("typed3104 unused-first-page source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path):
    path = Path(path).absolute()
    need(path == path.resolve(strict=True), "canonical complete ordinary source path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary source file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "all complete source bytes unchanged during read")
    return raw


class Inputs:
    def __init__(self, parent=None):
        self.parent = parent
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        raw = read(path) if self.parent is None else self.parent.read(path, expected)
        fact = identity(raw)
        need(expected is None or all(fact.get(key) == value for key, value in expected.items()),
             "whole pinned source identity: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == fact,
             "all repeated complete source identities agree")
        self.rows[str(path)] = fact
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        for path, fact in self.rows.items():
            need(identity(read(path)) == fact, "all bound whole inputs remain unchanged")
        return dict(sorted(self.rows.items()))


def module(path, name, inputs, expected=None):
    path = Path(path).resolve(strict=True)
    raw = inputs.read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.read(path, expected) == raw, "entire loaded source unchanged")
    return value


def definitions(raw):
    """Traverse every AST container; keep whole class and function identities separate."""
    lines = raw.splitlines(keepends=True)
    functions, classes = {}, {}

    def visit(node, prefix=()):
        is_function = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        is_class = isinstance(node, ast.ClassDef)
        if is_function or is_class:
            qualified = prefix + (node.name,)
            name = ".".join(qualified)
            first = min([node.lineno, *(value.lineno for value in node.decorator_list)])
            whole = b"".join(lines[first - 1:node.end_lineno])
            target = functions if is_function else classes
            need(name not in target, "one complete declared definition per qualified name")
            target[name] = whole
            prefix = qualified
        for child in ast.iter_child_nodes(node):
            visit(child, prefix)

    visit(ast.parse(raw))
    return functions, classes


def transform(original, edits):
    """Keep complete forward text and independently prove both complete inverse forms."""
    raw, history = original, []
    need(type(edits) is list and edits, "nonempty explicit complete source edits")
    for item in edits:
        before, after = item["before"].encode(), item["after"].encode()
        need(before and after and before != after and type(item["count"]) is int and item["count"] > 0,
             "literal complete nonempty edit")
        positions, start = [], 0
        while True:
            position = raw.find(before, start)
            if position < 0:
                break
            positions.append(position)
            start = position + len(before)
        need(len(positions) == item["count"], "entire forward literal multiplicity")
        output, inverse, end = bytearray(), [], 0
        for position in positions:
            output.extend(raw[end:position])
            inverse.append(len(output))
            output.extend(after)
            end = position + len(before)
        output.extend(raw[end:])
        history.append((before, after, inverse, raw))
        raw = bytes(output)
    final, positioned, global_inverse = raw, raw, raw
    for before, after, positions, expected in reversed(history):
        for position in reversed(positions):
            need(positioned[position:position + len(after)] == after, "exact recorded inverse location")
            positioned = positioned[:position] + before + positioned[position + len(after):]
        need(positioned == expected, "complete recorded-position inverse intermediate")
        need(global_inverse.count(after) == len(positions), "entire global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
        need(global_inverse == expected, "complete global literal inverse intermediate")
    need(positioned == global_inverse == original, "every original source byte recovered independently")
    return final


def whole_source(name, record, inputs):
    original = ORIGINAL[name]
    expected = {key: original[key] for key in ("bytes", "sha256")}
    need(record["original_path"] == original["path"] and record["original"] == expected
         and record["current_path"] == (HERE / name).relative_to(ROOT).as_posix(),
         "fixed complete original and current source paths: " + name)
    before = inputs.read(ROOT / original["path"], expected)
    after = inputs.read(HERE / name, record["current"])
    need(record["original_text"].encode() == before and transform(before, record["edits"]) == after,
         "complete recorded original, full forward and both inverses: " + name)
    old_functions, old_classes = definitions(before)
    new_functions, new_classes = definitions(after)
    need(set(old_functions) == set(new_functions) and set(old_classes) == set(new_classes),
         "all original complete definitions retained without omission or extra replacements")
    changed = {key for key in old_functions if old_functions[key] != new_functions[key]}
    need(changed == CHANGED_FUNCTIONS.get(name, set()), "only declared complete definition changes: " + name)
    preserved = {key: identity(value) for key, value in old_functions.items() if key not in changed}
    classes = {key: identity(value) for key, value in old_classes.items() if value == new_classes[key]}
    need(record["preserved_complete_definitions"] == preserved
         and record["preserved_complete_classes"] == classes,
         "complete protected function and class populations, with every byte checked")
    changed_classes = {key for key in old_classes if old_classes[key] != new_classes[key]}
    need(changed_classes == ({"Memory"} if name == "base_observer.py" else set()),
         "only the class containing the one corrected method changes")
    if name == "base_observer.py":
        need(record["edits"] == [PAGE_EDIT], "one exact four-part unused-first-page condition")
    if name in CURRENT_FIXED:
        need(identity(after) == CURRENT_FIXED[name], "complete independently fixed current producer")
    compile(after, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    return dict(original=dict(path=original["path"], **expected),
        current=dict(path=record["current_path"], **identity(after)),
        explicit_edits=len(record["edits"]), whole_forward=True,
        whole_positioned_inverse=True, whole_global_literal_inverse=True,
        preserved_complete_definitions=preserved, preserved_complete_classes=classes,
        changed_complete_definitions=sorted(changed))


def workflow_steps(raw):
    matches = list(re.finditer(rb"^      - name: ([^\n]+)\n", raw, re.M))
    result = {}
    for index, match in enumerate(matches):
        name = match[1].decode()
        need(name not in result, "every complete workflow step name is unique")
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        result[name] = raw[match.start():end]
    need(result, "complete workflow step population")
    return result


def whole_workflow(inputs):
    ledger = inputs.json(HERE / "workflow-edits.json")
    need(ledger["schema"] == "heptatorch.typed3104.initial-page.workflow-edits.v1"
         and ledger["original"] == OLD_WORKFLOW and ledger["current"]["path"] == CURRENT_WORKFLOW
         and ledger["original_failed_run"] == 49744537836
         and ledger["original_diagnostic_run"] == 49776797928
         and ledger["original_failure_reclassified"] is False
         and ledger["whole_original_workflow_inverse"] is True
         and ledger["original_native_and_resource_budgets_unchanged"] is True
         and ledger["old_case_and_session_populations_unchanged"] is True
         and ledger["native_HIA_changed"] is False and ledger["full_pytorch_rewrite_complete"] is False
         and ledger["job_timeout_minutes"] == 360 and ledger["original_stage_deadlines"] == STAGE_DEADLINES,
         "complete independent workflow and unchanged original scope")
    before = inputs.read(ROOT / OLD_WORKFLOW["path"], {key: OLD_WORKFLOW[key] for key in ("bytes", "sha256")})
    after = inputs.read(ROOT / CURRENT_WORKFLOW, {key: ledger["current"][key] for key in ("bytes", "sha256")})
    need(transform(before, ledger["edits"]) == after, "entire workflow forward and both complete inverses")
    old_steps, new_steps = workflow_steps(before), workflow_steps(after)
    preserved = ledger["complete_preserved_steps"]
    need(type(preserved) is list and len(preserved) == len(set(preserved)) == 18
         and len(old_steps) == 20 and len(new_steps) == 21
         and set(old_steps) <= set(new_steps)
         and set(preserved) == set(old_steps) - CHANGED_WORKFLOW_STEPS,
         "all eighteen unchanged whole steps and both explicit execution-entry changes")
    identities = {}
    for name in preserved:
        need(old_steps[name] == new_steps[name], "complete original workflow gate unchanged: " + name)
        identities[name] = identity(old_steps[name])
    pins = {(HERE / name).relative_to(ROOT).as_posix(): identity(inputs.read(HERE / name))["sha256"]
            for name in sorted(FILES - {"workflow-edits.json"})}
    found = re.findall(rb"([0-9a-f]{64})[ \t]+(tests/typed_triangle_initial_page_v1/[A-Za-z0-9_.-]+)", after)
    actual = {path.decode(): digest.decode() for digest, path in found}
    need(len(found) == len(actual) == len(pins) == 14 and actual == pins == ledger["new_complete_source_pins"],
         "every complete new Python, source-ledger and README pin occurs once in the real workflow")
    added = next(iter(set(new_steps) - set(old_steps)))
    need(b"typed_triangle_initial_page_v1/source.py" in new_steps[added] and b"--output" in new_steps[added],
         "the one added source-admission step invokes the complete current guard")
    return dict(original=ledger["original"], current=ledger["current"],
        explicit_edits=len(ledger["edits"]), whole_forward=True,
        whole_positioned_inverse=True, whole_global_literal_inverse=True,
        complete_preserved_steps=identities, complete_source_pins=pins,
        original_steps=20, current_steps=21, added_source_admission_step=added,
        original_stage_deadlines=STAGE_DEADLINES, job_timeout_minutes=360)


class MethodInput:
    """Ordinary q/row/storage return values for a direct Python method call."""
    def __init__(self, next_node, records):
        self.locations = {8: next_node}
        self.buffers, self.storages = {}, {}
        self.calls = dict(q=[], row=[], storage=[])
        self.physical = bytes(172032)
        for index, record in enumerate(records):
            self.locations[4096 + 8 * index] = record["page"]
            self.locations[6144 + 8 * index] = record["buffer"]
            if record["buffer"]:
                row = tuple(record["buffer_row"])
                need(record["buffer"] not in self.buffers or self.buffers[record["buffer"]] == row,
                     "ordinary method input has one complete Buffer return per token")
                self.buffers[record["buffer"]] = row
            value = (tuple(record["storage_row"]), record["physical_bytes"])
            need(record["storage"] not in self.storages or self.storages[record["storage"]] == value,
                 "ordinary method input has one complete Storage return per token")
            self.storages[record["storage"]] = value

    def q(self, offset):
        self.calls["q"].append(offset)
        return self.locations.get(offset, 0)

    def row(self, kind, token):
        self.calls["row"].append([kind, token])
        need(kind == 6 and token in self.buffers, "ordinary method input names an available Buffer return")
        return self.buffers[token]

    def storage(self, token):
        self.calls["storage"].append(token)
        need(token in self.storages, "ordinary method input names an available Storage return")
        row, count = self.storages[token]
        physical = self.physical if count == len(self.physical) else bytes(count)
        return row, physical


def method_controls(original, current, predicates):
    """Compare the actual old/new methods on declared ordinary inputs, never native observations."""
    old_method = original.Memory.descriptor_pages
    new_method = current.Memory.descriptor_pages
    tag = original.base.TAG
    need(current.base.TAG == tag, "unchanged original Owner-relative tag")
    expected_physical = identity(bytes(172032))

    def pages(count):
        records = []
        for index in range(count):
            offset = 172032 * (index + 1)
            storage = (1 << 32) | (2 << 24) | (index + 1)
            buffer = (1 << 32) | (6 << 24) | (index + 1)
            records.append(dict(page=tag | offset, buffer=buffer, storage=storage,
                buffer_row=[1, 1, storage, 1, 0, 0, 0, 0],
                storage_row=[1, 1, offset, 172032, 172032, 1, 1, 0],
                physical_bytes=172032))
        return records

    cases = []
    def add(name, next_node, records, accepted, count=0):
        cases.append(dict(name=name, next_node=next_node, records=records,
                          accepted=accepted, expected_pairs=count))

    def changed(field, value, index=None):
        records = pages(1)
        if index is None:
            records[0][field] = value
        else:
            records[0][field][index] = value
        return records

    add("next0-boundary", 0, [], True)
    add("next1-absent-pair", 1, [], True)
    add("next1-valid-retained-page", 1, pages(1), True, 1)
    add("next1-pointer-only", 1, changed("buffer", 0), False)
    add("next1-hold-only", 1, changed("page", 0), False)
    add("next1-bad-tag", 1, changed("page", 172032), False)
    add("next1-bad-Buffer-owner", 1, changed("buffer_row", 4, 4), False)
    add("next1-bad-Storage-extent", 1, changed("storage_row", 172031, 3), False)
    add("next1-bad-Storage-capacity", 1, changed("storage_row", 172031, 4), False)
    add("next1-bad-strong-reference-count", 1, changed("storage_row", 2, 5), False)
    add("next1-bad-weak-reference-count", 1, changed("storage_row", 2, 6), False)
    add("next1-expired-Storage", 1, changed("storage_row", 1, 7), False)
    add("next1-short-physical-page", 1, changed("physical_bytes", 172031), False)
    for next_node in (2, 255, 256):
        add("next" + str(next_node) + "-missing-page", next_node, [], False)
    for next_node in (2, 255, 256):
        add("next" + str(next_node) + "-valid-page", next_node, pages(1), True, 1)
    add("next257-missing-second-page", 257, pages(1), False)
    add("next257-two-valid-pages", 257, pages(2), True, 2)
    duplicated = pages(1)
    add("next257-duplicate-page-owners", 257, [duplicated[0], copy.deepcopy(duplicated[0])], False)
    add("next65536-boundary", 65536, pages(256), True, 256)
    add("negative-next-node", -1, [], False)
    add("next65537-over-capacity", 65537, [], False)
    need(len(cases) == len({row["name"] for row in cases}) == 25,
         "all declared ordinary method-input controls are distinct")

    def call(method, row):
        value = MethodInput(row["next_node"], row["records"])
        try:
            result = method(value)
        except (ValueError, AssertionError) as exc:
            outcome = dict(accepted=False, exception_type=type(exc).__name__, message=str(exc))
        else:
            need(type(result) is tuple and len(result) == 2
                 and all(type(item) is set for item in result), "exact original method return interface")
            outcome = dict(accepted=True, storages=sorted(result[0]), buffers=sorted(result[1]))
        return dict(outcome=outcome, ordinary_method_calls=value.calls)

    rows, changed_outcomes = [], []
    for row in cases:
        before, after = call(old_method, row), call(new_method, row)
        need(after["outcome"]["accepted"] is row["accepted"], "declared method outcome: " + row["name"])
        if row["accepted"]:
            need(len(after["outcome"]["storages"]) == len(after["outcome"]["buffers"]) == row["expected_pairs"],
                 "complete ordinary method result population")
        if before != after:
            changed_outcomes.append(row["name"])
        if row["name"] == "next1-valid-retained-page":
            record = row["records"][0]
            need(after["ordinary_method_calls"] == dict(q=[8, 4096, 6144],
                 row=[[6, record["buffer"]]], storage=[record["storage"]]),
                 "a retained first page executes every original Buffer and Storage lookup")
        if row["name"] == "next65536-boundary":
            calls = after["ordinary_method_calls"]
            need(len(calls["q"]) == 513 and len(calls["row"]) == len(calls["storage"]) == 256,
                 "all256 directory entries are validated at the original upper boundary")
        rows.append(dict(name=row["name"], input_kind="ordinary-method-input",
            next_node=row["next_node"], complete_page_returns=row["records"],
            expected_acceptance=row["accepted"], expected_pairs=row["expected_pairs"],
            original=before, current=after, native_observation=False))
    need(changed_outcomes == ["next1-absent-pair"]
         and rows[1]["original"]["outcome"]["accepted"] is False
         and rows[1]["current"]["outcome"] == dict(accepted=True, storages=[], buffers=[]),
         "the absent unused first pair is the only changed outcome")
    return dict(schema="heptatorch.typed3104.initial-page.ordinary-method-input-controls.v1",
        controls=len(rows), accepted=sum(row["current"]["outcome"]["accepted"] for row in rows),
        rejected=sum(not row["current"]["outcome"]["accepted"] for row in rows),
        only_changed_outcomes=changed_outcomes,
        ordinary_physical_return_bytes=expected_physical,
        original_method_CodeType=predicates.code_identity(old_method.__code__),
        current_method_CodeType=predicates.code_identity(new_method.__code__),
        all_original_capacity_tag_owner_extent_reference_and_uniqueness_checks_retained=True,
        complete_rows=rows, native_observations_supplied=False,
        native_executed=False, Torch_executed=False)


def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated stdlib source reader")
    audit = Inputs(inputs)
    need({path.name for path in HERE.iterdir() if path.is_file()} == FILES,
         "all fifteen complete current source-package files")
    ledger = audit.json(HERE / "native-source-edits.json")
    need(ledger["schema"] == "heptatorch.typed3104.initial-page.source-edits.v1"
         and set(ledger["sources"]) == set(ORIGINAL)
         and ledger["original_failed_run"] == 49744537836
         and ledger["original_diagnostic_run"] == 49776797928
         and ledger["native_HIA_changed"] is False and ledger["failure_reclassified"] is False
         and ledger["old_sources_modified"] is False,
         "all ten complete source inverses and the unchanged original failed executions")
    sources = {name: whole_source(name, ledger["sources"][name], audit) for name in ORIGINAL}
    unchanged = ledger["unchanged_predicates"]
    expected_predicates = CURRENT_FIXED["predicates.py"]
    need(unchanged["original_path"] == "tests/typed_triangle60011_native_v1/predicates.py"
         and unchanged["current_path"] == "tests/typed_triangle_initial_page_v1/predicates.py"
         and {key: unchanged[key] for key in ("bytes", "sha256")} == expected_predicates
         and unchanged["all19CodeTypeFieldsUnchanged"] is True,
         "the unchanged whole nineteen-field CodeType implementation")
    old_predicates = audit.read(ROOT / unchanged["original_path"], expected_predicates)
    new_predicates = audit.read(HERE / "predicates.py", expected_predicates)
    need(old_predicates == new_predicates, "every original predicate byte is retained")
    need(set(ledger["support"]) == {"source.py", "README.md"},
         "both complete supporting source and explanation files are bound")
    for name, fact in ledger["support"].items():
        audit.read(HERE / name, fact)
    for name in FILES:
        audit.read(HERE / name)
    workflow = whole_workflow(audit)

    original_check = module(OLD_NATIVE / "native_check.py",
                            "typed3104_initial_page_whole_original_native_check", audit, OLD_CHECK)
    original_native_preflight = original_check.check()
    need(original_native_preflight["status"] == "PASS_COMPLETE_ACQUIRE2440_TYPED3104_NATIVE_SOURCE_CONTROLS"
         and original_native_preflight["cases"] == 3104
         and original_native_preflight["native_sessions"] == 194
         and original_native_preflight["committed_backwards"] == 24832
         and original_native_preflight["lifetime_phases"] == 49664
         and original_native_preflight["unsupported_direct_sessions"] == 4
         and original_native_preflight["unsupported_direct_refusals"] == 24
         and original_native_preflight["resource_sessions"] == 12
         and original_native_preflight["resource_allocation_failures"] == 96
         and original_native_preflight["resource_committed_backwards"] == 96
         and original_native_preflight["native_executed"] is False
         and original_native_preflight["Torch_executed"] is False,
         "the entire original native source check is invoked, with all original obligations")
    for relative, fact in original_native_preflight["complete_producers"].items():
        audit.read(ROOT / relative, fact)
    original_source = module(OLD_LAUNCH / "source.py",
                             "typed3104_initial_page_whole_original_launch_source", audit, OLD_SOURCE)
    original_launch_preflight = original_source.bind(audit)
    need(original_launch_preflight["status"] == "PASS_WHOLE_TYPED3104_RECEIPT_DIRECTORY_SOURCE"
         and original_launch_preflight["six_original_stage_deadlines"] == STAGE_DEADLINES
         and original_launch_preflight["original_failure_reclassified"] is False
         and original_launch_preflight["native_executed_by_guard"] is False,
         "the entire original receipt-directory source guard remains a required gate")

    entries = {name: module(HERE / (name + ".py"), "typed3104_initial_page_actual_" + name,
                            audit, ledger["sources"][name + ".py"]["current"])
               for name in ("native", "replay", "negative", "resources", "launch", "qualify")}
    program = entries["native"].program
    predicates = program.predicates
    need(len(predicates.CODE_FIELDS) == 19 and predicates.CODE_FIELDS == {
        "co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
        "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
        "co_exceptiontable", "co_freevars", "co_cellvars", "co_lnotab"},
        "all nineteen actual immutable CodeType fields without filename, line or constant normalization")
    census = program.predicate_census(program)
    entry_census = {name: predicates.assert_actual_module(value) for name, value in entries.items()}
    for name in ("replay", "negative", "resources", "qualify"):
        other = entries[name].program
        need(other.predicate_census(other) == census, "each actual entry retains the whole current program graph")
    original_guard_census = dict(native_check=predicates.assert_actual_module(original_check),
                                 launch_source=predicates.assert_actual_module(original_source))
    source_code_controls = original_check.changed_code_controls(program)
    constant_controls = predicates.code_constant_controls()
    reference_stability = predicates.code_reference_stability()
    need(constant_controls == original_native_preflight["complete_CodeType_constant_controls"]
         and reference_stability == original_native_preflight["complete_CodeType_reference_stability"],
         "all original typed-constant and immutable-reference controls also pass on the current implementation")

    original_owner = module(ROOT / ORIGINAL["base_observer.py"]["path"],
                            "typed3104_initial_page_complete_original_owner", audit,
                            {key: ORIGINAL["base_observer.py"][key] for key in ("bytes", "sha256")})
    current_owner = program.observer.old
    need(Path(current_owner.__file__).resolve(strict=True) == HERE / "base_observer.py"
         and program.observer.Memory.descriptor_pages is current_owner.Memory.descriptor_pages
         and Path(current_owner.base.__file__).resolve(strict=True) ==
             (ROOT / "tests/rankn_tensor/observer.py").resolve(strict=True),
         "the real typed reader inherits exactly the corrected complete method and unchanged physical base")
    controls = method_controls(original_owner, current_owner, predicates)
    original_owner_census = predicates.assert_actual_module(original_owner)

    plan_paths = [Path("/ordinary-source-plan") / name for name in ("binary", "candidate", "reference", "output")]
    plan = entries["launch"].stages(*plan_paths)
    need(len(plan) == 6 and [row[0] for row in plan] == STAGE_NAMES
         and [row[3] for row in plan] == STAGE_DEADLINES
         and [row[1] for row in plan] ==
             ["native.py", "replay.py", "negative.py", "negative.py", "resources.py", "resources.py"],
         "all original actual stage-function results and unchanged native/resource deadlines")
    original_source.directory_contract(audit.read(HERE / "launch.py"))

    recipes = program.fixtures.cases()
    need(len(recipes) == 3104, "all current original numerical recipes")
    negative, resources = entries["negative"], entries["resources"]
    refusals, limited = negative.population(), resources.resource_population()
    resource_execute, resource_derivation = resources.execution_derivation()
    refusal_memory, refusal_derivation = negative.refusal_memory()
    need(len(refusals) == 4 and len(limited) == 12
         and resources.LOW == 20 << 20 and resources.HIGH == 128 << 20
         and resource_derivation["explicit_call_replacements"] == 4
         and resource_derivation["complete_original_function_inverse"] is True
         and refusal_derivation["explicit_domain_replacements"] == 1
         and refusal_derivation["complete_original_inverse"] is True,
         "every original auxiliary recipe, complete derived function and unchanged limit")
    need(predicates.code_identity(resource_execute.__code__) == resource_derivation["entire_actual_CodeType"]
         and predicates.code_identity(refusal_memory.validate_descriptor.__code__) == refusal_derivation["actual_CodeType"],
         "all19 fields of both actual auxiliary derived CodeTypes")
    giant = resources.giant_operand()
    need(giant == dict(dtype=4, shape=[1] * 62 + [4096, 4096], strides=[0] * 64,
                      offset=0, storage_elements=1, width=8, physical_hex="000000000000f03f"),
         "the entire original bounded allocation-failure operand remains unchanged")
    source_wire = program.admission.leaf_wire_abi(audit)
    current_wire = original_check.wire_abi(program, source_wire)
    need(current_wire == original_native_preflight["actual_wire"],
         "all3104 complete current request packets retain the original shared serializer and raw wire ABI")
    producers = program.admission.source_inventory(audit)
    need(set(original_native_preflight["complete_producers"]) <= set(producers)
         and {(HERE / name).relative_to(ROOT).as_posix() for name in FILES} <= set(producers)
         and {(OLD_LAUNCH / name).relative_to(ROOT).as_posix()
              for name in ("source.py", "launch.py", "qualify.py", "source-edits.json", "workflow-edits.json", "README.md")}
              <= set(producers),
         "admission expands the complete original producer population with every new source")
    need(program.predicate_census(program) == census
         and {name: predicates.assert_actual_module(value) for name, value in entries.items()} == entry_census
         and predicates.assert_actual_module(original_owner) == original_owner_census
         and program.admission.source_inventory(audit) == producers,
         "every original/current complete input and actual live CodeType remains unchanged")
    complete = audit.recheck()
    result = dict(schema="heptatorch.typed3104.initial-page.source.v1",
        status="PASS_COMPLETE_TYPED3104_INITIAL_PAGE_SOURCE_CONTROLS",
        original_failed_run=49744537836, original_diagnostic_run=49776797928,
        failure_reclassified=False, original_failure_reclassified=False,
        native_HIA_changed=False, entire_old_sources_unchanged=True,
        source_inverses=sources, unchanged_predicates=unchanged,
        entire_original_native_preflight=original_native_preflight,
        entire_original_launch_source_preflight=original_launch_preflight,
        original_guard_actual_CodeTypes=original_guard_census,
        actual_predicates=census, actual_entry_predicates=entry_census,
        complete_CodeType_fields=sorted(predicates.CODE_FIELDS),
        complete_line_and_position_tables=True, CodeType_fields_normalized=False,
        real_actual_CodeType_replacement_controls=source_code_controls,
        complete_CodeType_constant_controls=constant_controls,
        complete_CodeType_reference_stability=reference_stability,
        original_owner_actual_CodeTypes=original_owner_census,
        ordinary_method_input_controls=controls,
        whole_workflow_inverse=workflow,
        whole_original_stage_function_unchanged=True,
        stage_plan_input_kind="ordinary-source-plan-arguments",
        whole_stage_plan=plan, six_original_stage_deadlines=STAGE_DEADLINES,
        cases=len(recipes), population_sha256=program.fixtures.digest(recipes),
        coverage=program.fixtures.coverage(recipes),
        native_sessions_required=194, committed_backwards_required=24832,
        lifetime_phases_required=49664,
        complete_refusal_population=refusals, unsupported_direct_sessions_required=4,
        unsupported_direct_refusals_required=24,
        complete_resource_population=limited, resource_sessions_required=12,
        original_resource_limits=[resources.LOW, resources.HIGH],
        resource_allocation_failures_required=96, resource_backward_recoveries_required=96,
        complete_resource_execute_derivation=resource_derivation,
        complete_unsupported_refusal_decoder=refusal_derivation,
        original_allocation_failure_operand=giant,
        actual_wire=current_wire, actual_leaf_wire_source=source_wire,
        complete_producers=producers, complete_inputs=complete,
        all_input_bytes_unchanged=True, native_executed=False, Torch_executed=False,
        native_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    # Preserve the complete report through its JSON ABI; no field or CodeType value is projected.
    return json.loads(canonical(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(canonical({key: report[key] for key in
        ("status", "original_failed_run", "original_diagnostic_run", "failure_reclassified",
         "native_HIA_changed", "cases", "native_executed", "Torch_executed")}))


if __name__ == "__main__":
    main()
