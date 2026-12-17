#!/usr/bin/env python3
"""Full source-only admission for the independent layout/memory-format object route."""
import argparse
import ast
import builtins
import contextlib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PINS = {
  "tools/public_layout_memory_format_v1/object_adapter.c": {
    "bytes": 17779,
    "sha256": "b5d9e0e4d58c1c357e3cd09872f3f771c0958c18cd061f9d3e191c200e8feb34"
  },
  "tools/public_layout_memory_format_v1/bridge.py": {
    "bytes": 9865,
    "sha256": "42f2e8f773ee6d204fad640d6b8d88e95ffb54ab0159969aa3b957c04274631f"
  },
  "tools/public_layout_memory_format_v1/serialization.py": {
    "bytes": 14037,
    "sha256": "d86e7d9221d659a53d484b28b03210bc46239e6a425fc5a8c8623a3f9c35b609"
  },
  "tools/public_layout_memory_format_v1/contract.json": {
    "bytes": 9334,
    "sha256": "024eff7f037e9da94cd29994658241637ed4b990d0563a192aeebea384314b9c"
  },
  "tools/public_layout_memory_format_v1/source-edits.json": {
    "bytes": 488853,
    "sha256": "73e3a3a121365cebc3b98fb97c2622c069a8de7bbe785681e3a115d654a65a38"
  },
  "tests/public_layout_memory_format_v1/host_adapter.py": {
    "bytes": 8153,
    "sha256": "d6d5df460fb86bd49dd46bcbc9b6764c8f0df8cbb1ee9805194f28263bea101a"
  },
  "tests/public_layout_memory_format_v1/cases.py": {
    "bytes": 2825,
    "sha256": "6dee7c11662344739f474b2ef2eaa87f16caf8f12ac2c506c9c00230735d30fd"
  },
  "tests/public_layout_memory_format_v1/observer.py": {
    "bytes": 5321,
    "sha256": "8f9164d0e5aace1966f7e8489f7a76cb95bc6843447e01aab7b69dea725459cb"
  },
  "tests/public_layout_memory_format_v1/ownership.py": {
    "bytes": 22073,
    "sha256": "99fe4f2b966bfe1e0415c97d4dfa5921a0596ae1739ec3b05d5f1d7c32b15400"
  },
  "tests/public_layout_memory_format_v1/capture.py": {
    "bytes": 21307,
    "sha256": "02840442c21aa53fdc3c13b121020473006c2a0f5e1fa3c160dd87247cdcd415"
  },
  "tests/public_layout_memory_format_v1/rows.py": {
    "bytes": 29005,
    "sha256": "3b1ebc7ff97709257d2d6f19b3e5a7b536c60bc4292c849c0352f846e44c5866"
  },
  "tests/public_layout_memory_format_v1/compare.py": {
    "bytes": 16282,
    "sha256": "9e950dbd4f6faae848b7f8ab59b7e94c824255512d05bcf7e0c07040f1b60756"
  },
  "tests/public_layout_memory_format_v1/traces.py": {
    "bytes": 21110,
    "sha256": "1e2876bda6faa0569c01ffa8021a38eec303a31d19e72320c9c083c6d5e53639"
  },
  "tests/public_layout_memory_format_v1/readback.py": {
    "bytes": 23371,
    "sha256": "c869febc8eca7fe4fc7e795c4feaeaf4d0aba36deb9b48d5f5c7ab4256e52631"
  },
  "tests/public_layout_memory_format_v1/run.py": {
    "bytes": 26913,
    "sha256": "a9b0fe6dc7a7e19e39cafdaf0a8d2bbff6d04fdd98ec20f8894d542c04508221"
  },
  "tests/layout_memory_format_qualification_v1/check.py": {
    "bytes": 20086,
    "sha256": "0177188fee9b28bd0745fbb16a84e812fbbda1aa094eee7b200cbfbdab989121"
  },
  "tests/layout_memory_format_qualification_v1/readback.py": {
    "bytes": 45249,
    "sha256": "4f8025c35f3e57f182af0cc636816d384ca03cc3123166fde7d4116a133774ce"
  },
  "tests/layout_memory_format_qualification_v1/actual.py": {
    "bytes": 11034,
    "sha256": "a058d8e9ff122607f1c04a1a74ef9fd6225c1eecaf423c6620eda4d068cdae5a"
  },
  "tests/layout_memory_format_qualification_v1/loader.py": {
    "bytes": 6608,
    "sha256": "6be8b5f80618146460af9226bb8f42c248e5f28a015702529c8c4051fc7c8191"
  },
  "tests/public_dtype_object_v1/traces.py": {
    "bytes": 9965,
    "sha256": "318e8ede80acd4f0b21f59363df354d283b464d917c4032c70bb5eb036bf74e4"
  },
  "tools/public_layout_memory_format_v1/README.md": {
    "bytes": 16491,
    "sha256": "b12d7a25604b693576e7b39e42893f1937323cd257091b5d2448a33f7e2e8482"
  },
  "tests/public_layout_memory_format_v1/parent_readback.py": {
    "bytes": 20734,
    "sha256": "338b790034c41823c1e5fae4f8318f6ff2ce595cafda8e60ece6a069f289cb4a"
  },
  "tests/public_layout_memory_format_v1/parent-source-edits.json": {
    "bytes": 105459,
    "sha256": "9992e8e3bc6a29eabed2e25f84005254a9ec87fad73c86cf527a5b781faa3642"
  },
  "tests/public_layout_memory_format_v1/fresh-parent-driver-edits.json": {
    "bytes": 32630,
    "sha256": "a7dd32b51168cfb92e9314e9e73b357a94b438f4f89cca243f2281b377512047"
  },
  "tools/public_layout_memory_format_v1/pickle-global-source.json": {
    "bytes": 419523,
    "sha256": "2902fa8fc0e8c10af50f4b9614ec34629977e9be94ec91d5b751a7b346778e25"
  }
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def python_definitions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            result[node.name] = "".join(lines[node.lineno-1:node.end_lineno]).encode("utf-8")
    return result


def inverse(original, current, row):
    need(identity(original) == row["original"] and identity(current) == row["current"],
         "both complete source identities match the full inverse ledger")
    text = original.decode("utf-8")
    source = row.get("original_text", row.get("complete_original_source"))
    need(type(source) is str and source.encode("utf-8") == original,
         "the actual unchanged parent file equals every byte of the stored original body")
    positions = []
    for edit in row["edits"]:
        before, after, count = edit["before"], edit["after"], edit["count"]
        need(type(count) is int and count > 0 and text.count(before) == count,
             "every complete forward edit has exactly its declared occurrences")
        locations = [match.start() for match in re.finditer(re.escape(before), text)]
        for position in reversed(locations):
            positions.append((position, before, after))
            text = text[:position] + after + text[position+len(before):]
    need(text.encode("utf-8") == current, "all forward edits reconstruct the whole current source")
    for position, before, after in reversed(positions):
        need(text[position:position+len(after)] == after,
             "every exact recorded-position replacement is still present")
        text = text[:position] + before + text[position+len(after):]
    need(text.encode("utf-8") == original, "complete positioned inverse reconstructs every parent byte")
    text = current.decode("utf-8")
    for edit in reversed(row["edits"]):
        need(text.count(edit["after"]) == edit["count"],
             "every complete global inverse has its exact declared count")
        text = text.replace(edit["after"], edit["before"])
    need(text.encode("utf-8") == original, "complete global inverse reconstructs every parent byte")
    preserved = {}
    if row["current_path"].endswith(".py"):
        original_definitions, current_definitions = python_definitions(original), python_definitions(current)
        names = row.get("preserved_complete_functions", row.get("complete_original_helpers_preserved", []))
        for name in names:
            need(name in original_definitions and name in current_definitions
                 and original_definitions[name] == current_definitions[name],
                 "one entire original Python definition remains byte-identical: "+name)
            preserved[name] = identity(original_definitions[name])
    else:
        for name, expected in row.get("complete_preserved_definitions", {}).items():
            pattern = re.compile(r"static [^;{}]*\b"+re.escape(name)+r"\([^;{}]*\)\n\{")
            found = []
            for raw in (original, current):
                value = raw.decode("utf-8")
                hits = list(pattern.finditer(value))
                need(len(hits) == 1, "one complete actual C helper declaration")
                start, cursor, depth = hits[0].start(), hits[0].end(), 1
                while depth:
                    need(cursor < len(value), "complete C helper extent")
                    depth += (value[cursor] == "{") - (value[cursor] == "}")
                    cursor += 1
                # The exact ledger preserves one trailing newline.
                found.append(value[start:cursor+1].encode("utf-8"))
            need(found[0] == found[1] and identity(found[0]) == expected,
                 "entire original native-word/cleanup helper is byte-identical")
            preserved[name] = identity(found[0])
    return dict(original=identity(original), current=identity(current),
        edits=len(row["edits"]), positioned_occurrences=len(positions),
        whole_forward_equal=True, whole_positioned_inverse_equal=True,
        whole_global_inverse_equal=True, complete_preserved_definitions=preserved)


def live_census(path, raw, module, serialization):
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {}
    def visit(code):
        for child in code.co_consts:
            if isinstance(child, types.CodeType):
                key = child.co_qualname, child.co_firstlineno, child.co_name
                expected.setdefault(key, []).append(serialization.code_record(child))
                visit(child)
    visit(compiled)
    actual = {}
    def check(nodes, owner, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                value = getattr(owner, node.name)
                wrapper = None
                if node.decorator_list:
                    need(len(node.decorator_list) == 1
                         and isinstance(node.decorator_list[0], ast.Attribute)
                         and isinstance(node.decorator_list[0].value, ast.Name)
                         and node.decorator_list[0].value.id == "contextlib"
                         and node.decorator_list[0].attr == "contextmanager"
                         and isinstance(value, types.FunctionType)
                         and value.__globals__ is contextlib.__dict__
                         and isinstance(getattr(value, "__wrapped__", None), types.FunctionType),
                         "only the actual declared public contextmanager wrapper is admitted")
                    wrapped = value.__wrapped__
                    complete = contextlib.contextmanager(wrapped)
                    need(serialization.code_record(value.__code__) ==
                         serialization.code_record(complete.__code__)
                         and value.__defaults__ == complete.__defaults__
                         and value.__kwdefaults__ == complete.__kwdefaults__
                         and value.__closure__ is not None and complete.__closure__ is not None
                         and len(value.__closure__) == len(complete.__closure__)
                         and all(left.cell_contents is right.cell_contents
                                 for left, right in zip(value.__closure__, complete.__closure__)),
                         "whole standard wrapper CodeType and exact closure preserve the actual declared generator")
                    wrapper = serialization.code_record(value.__code__)
                    value = wrapped
                need(isinstance(value, types.FunctionType) and value.__globals__ is module.__dict__,
                     "each actual current declared callable belongs to its exact source module")
                key = value.__code__.co_qualname, value.__code__.co_firstlineno, value.__code__.co_name
                record = serialization.code_record(value.__code__)
                need(key in expected and record in expected[key],
                     "all19 actual CodeType fields and every nested constant/code bit agree")
                actual[prefix+node.name] = dict(declared=record, public_contextmanager_wrapper=wrapper)
            elif isinstance(node, ast.ClassDef):
                check(node.body, getattr(owner, node.name), prefix+node.name+".")
    check(ast.parse(raw).body, module)
    return dict(complete_source=identity(raw), complete_declared_live_callables=actual,
                complete_nested_code_count=sum(map(len, expected.values())),
                duplicate_same_line_code_keys_retained=True, all19_fields_compared=True)


def case_labels(capture_raw, bridge_raw, request_indices):
    need(request_indices == list(range(7043)),
         "all7043 original reference request labels remain their complete contiguous indices")
    capture_tree = ast.parse(capture_raw)
    producers = [node for node in capture_tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "object_rows"]
    need(len(producers) == 1, "one complete actual object-row producer")
    calls = sorted((node for node in ast.walk(producers[0])
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "case"), key=lambda node: (node.lineno, node.col_offset))
    expected_calls = (
        'namespace._native.case(100000)',
        'foreign._native.case(7043)',
        'namespace._native.case(request["index"])',
        'foreign._native.case(request["index"])')
    need([ast.dump(node, include_attributes=False) for node in calls] ==
         [ast.dump(ast.parse(text, mode="eval").body, include_attributes=False)
          for text in expected_calls],
         "the two metadata channels and both whole original request-label paths are exact")
    original_tree = ast.parse(bridge_raw)
    classes = [node for node in original_tree.body
               if isinstance(node, ast.ClassDef) and node.name == "_Native"]
    need(len(classes) == 1, "one complete unchanged original foreign bridge class")
    methods = [node for node in classes[0].body
               if isinstance(node, ast.FunctionDef) and node.name == "case"]
    need(len(methods) == 1 and not methods[0].decorator_list,
         "the actual original case method has no wrapper or substituted implementation")
    method = methods[0]
    lines = bridge_raw.decode("utf-8").splitlines(keepends=True)
    method_raw = "".join(lines[method.lineno-1:method.end_lineno]).encode("utf-8")
    scope = {"_b": builtins, "__builtins__": builtins.__dict__}
    executable = ast.Module(body=[method], type_ignores=[])
    exec(compile(executable, str(ROOT / "tools/public_dtype_bridge_v1/bridge.py"),
                 "exec", dont_inherit=True, optimize=0), scope)
    actual_case = scope["case"]
    target = types.SimpleNamespace(_case="unchanged-before-case")
    accepted = request_indices + [7043, 30185]
    for value in accepted:
        need(actual_case(target, value) is None and target._case == value,
             "the whole original case method accepts every original label and the reserved metadata label")
    refused = (-1, 30186, 100000, 1 << 64, True, 0.0, "7043", None)
    for value in refused:
        target._case = "unchanged-before-refusal"
        try:
            actual_case(target, value)
        except ValueError as error:
            need(type(error) is ValueError and str(error) == "exact frozen public-call case index"
                 and target._case == "unchanged-before-refusal",
                 "the complete original invalid-type/range predicate preserves state and exact error")
        else:
            need(False, "the unchanged original case method must refuse every invalid label")
    return dict(complete_original_method=identity(method_raw),
        complete_original_bridge=identity(bridge_raw),
        original_request_labels=len(request_indices), accepted_controls=len(accepted),
        refused_controls=len(refused), foreign_metadata_label=7043,
        value_metadata_label=100000, original_bridge_modified=False,
        capture_executed=False, extension_or_native_or_Torch_executed=False)


def json_object_key_controls(driver_raw, partition):
    """Check complete saved/live equality using the actual driver's pure helper."""
    need(type(partition) is dict and list(partition) == list(range(7043))
         and set(partition.values()) == {"object", "factory-open"},
         "the whole unchanged7043 input-only partition is used for persistence controls")
    tree = ast.parse(driver_raw)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name in ("need", "same")]
    need(len(selected) == 2 and {node.name for node in selected} == {"need", "same"},
         "exactly the actual current complete equality helper and its original failure helper")
    namespace = {"json": json}
    exec(compile(ast.Module(body=selected, type_ignores=[]),
                 str(HERE / "run.py"), "exec", dont_inherit=True, optimize=0), namespace)
    same = namespace["same"]
    saved = json.loads(json.dumps(partition, sort_keys=True, separators=(",", ":"), allow_nan=False))
    need(json.dumps(partition, sort_keys=True) != json.dumps(saved, sort_keys=True),
         "the complete real numeric-key population exposes the original saved/live sort mismatch")
    before = json.dumps(partition, sort_keys=True, separators=(",", ":"), allow_nan=False)
    whole = {"partition": partition, "nested": [{"value": 18446744073709551615,
              "order": [False, 1, "1", None]}, {"01": "ordinary-text", 1: "integer-key"}]}
    # The nested mixed-key dictionary is serialized only after independent
    # ordinary JSON conversion; sort_keys cannot order str and int together.
    need(same(partition, saved), "all7043 saved keys compare without changing a single value")
    need(same(whole, json.loads(json.dumps(whole, separators=(",", ":"), allow_nan=False))),
         "complete nested values retain exact u64, Boolean, text, null and array order")
    changed = dict(saved)
    changed["7042"] = "factory-open" if saved["7042"] == "object" else "object"
    negative_pairs = (
        (partition, changed),
        ({"items": [1, 2]}, {"items": [2, 1]}),
        ({"01": "ordinary-text"}, {1: "ordinary-text"}),
        ({"value": True}, {"value": 1}),
        ({"value": 1}, {"value": "1"}),
        ({"value": 1}, {"value": 1.0}),
        ({"value": None}, {}),
    )
    need(all(not same(left, right) for left, right in negative_pairs),
         "every complete value/type/key-presence/order difference remains a refusal")
    refused = 0
    for value in ({1: "x", "1": "x"}, {True: "x"}, {1.5: "x"}):
        try:
            same(value, value)
        except ValueError:
            refused += 1
        else:
            need(False, "ambiguous or noninteger JSON keys must be refused")
    need(refused == 3 and before == json.dumps(partition, sort_keys=True,
         separators=(",", ":"), allow_nan=False),
         "all collision/noninteger controls refuse and the complete original partition is unchanged")
    return dict(complete_driver_source=identity(driver_raw),
        complete_partition_entries=7043, complete_roundtrip_controls=2,
        full_value_difference_controls=len(negative_pairs), refused_key_controls=refused,
        original_complete_partition_unchanged=True, array_order_preserved=True,
        original_comparator_changed=False, actual_object_or_reference_executed=False)


def self_binding_source(raw, contract):
    """Admit the actual producer's whole initializer identity before expensive native work."""
    tree = ast.parse(raw)
    owners = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "attach"]
    need(len(owners) == 1, "one complete actual serialization attach implementation")
    matches = [node for node in ast.walk(owners[0]) if isinstance(node, ast.keyword)
               and node.arg == "upstream_self_binding_source"]
    need(len(matches) == 1 and isinstance(matches[0].value, ast.Call)
         and isinstance(matches[0].value.func, ast.Name) and matches[0].value.func.id == "dict"
         and not matches[0].value.args,
         "one complete literal producer source identity inside the actual attach function")
    keywords = matches[0].value.keywords
    need(len(keywords) == 5 and {node.arg for node in keywords} ==
         {"repository", "commit", "path", "bytes", "sha256"}
         and all(isinstance(node.value, ast.Constant) for node in keywords),
         "all five producer identity fields are ordinary complete literals")
    declared = {node.arg: ast.literal_eval(node.value) for node in keywords}
    expected = dict(repository="pytorch/pytorch", commit=contract["wheel_git_commit"],
                    path="torch/__init__.py",
                    **{key: contract["required_official_members"]["torch/__init__.py"][key]
                       for key in ("bytes", "sha256")})
    need(declared == expected,
         "the producer initializer commit and full byte identity match the actual admitted official wheel")
    return dict(complete_producer_source=identity(raw), declared=declared,
                complete_reference_contract_sha256=hashlib.sha256(
                    canonical(contract).encode("utf-8")).hexdigest(),
                runtime_reader_changed=False, native_or_Torch_executed=False)


def pickle_global_source(raw, document, serialization, readback, get):
    """Admit complete upstream global-resolution sources and the real scope implementation."""
    need(document["schema"] == "heptatorch.public-layout-memory-format.pickle-global-source.v1"
         and document["source_only"] is True
         and document["explanation_CPython_tag_is_not_claimed_to_be_the_live_host_source_identity"] is True
         and document["comparator_unchanged"] is True
         and document["observed_bytes_or_error_literals_used_as_candidate_results"] is False,
         "complete source rationale cannot substitute expected pickle data or live host qualification")
    sources = document["fixed_upstream"]
    required = [
        ("pytorch/pytorch", "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457", "torch/_utils.py"),
        ("pytorch/pytorch", "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "torch/_utils.py"),
        ("python/cpython", "v3.12.3", "Modules/_pickle.c"),
        ("python/cpython", "v3.12.3", "Lib/importlib/_bootstrap.py")]
    need([(row["repository"], row["ref"], row["path"]) for row in sources] == required
         and all(identity(row["complete_source"].encode("utf-8")) == row["source"] for row in sources)
         and sources[0]["complete_source"] == sources[1]["complete_source"],
         "all four complete independently retrieved primary files and both frozen Torch commits")
    wheel_row, bundle_row = document["official_wheel_manifest"], document["complete_initializer_source"]
    wheel = json.loads(get(ROOT / wheel_row["path"],
                           {key: wheel_row[key] for key in ("bytes", "sha256")}))
    bundle = json.loads(get(ROOT / bundle_row["path"],
                            {key: bundle_row[key] for key in ("bytes", "sha256")}))
    init = bundle["whole_source_texts"]["torch/__init__.py"]
    utils = sources[1]["complete_source"]
    expected = document["actual_private_torch_sources"]
    need(set(expected) == {"torch/__init__.py", "torch/_utils.py"}
         and expected["torch/__init__.py"] == identity(init.encode("utf-8"))
         and expected["torch/_utils.py"] == identity(utils.encode("utf-8"))
         and all(wheel["members"][path]["kind"] == "file"
                 and {key: wheel["members"][path][key] for key in ("bytes", "sha256")} == fact
                 for path, fact in expected.items()),
         "complete fixed source bodies equal each complete installed official wheel member")
    tree = ast.parse(raw)
    declarations = {node.targets[0].id: ast.literal_eval(node.value)
        for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in ("_GLOBAL_SOURCE_PINS", "_MODULE_SCOPE_ORDER")}
    order = ["torch._utils", "torch.serialization", "torch"]
    need(declarations == {
             "_GLOBAL_SOURCE_PINS": {Path(path).name: fact for path, fact in expected.items()},
             "_MODULE_SCOPE_ORDER": tuple(order)}
         and serialization._GLOBAL_SOURCE_PINS == declarations["_GLOBAL_SOURCE_PINS"]
         and serialization._MODULE_SCOPE_ORDER == tuple(order)
         and document["bounded_import_completion_order"] == order,
         "the actual loaded producer reads exactly the declared full private sources and lookup order")
    initial = ast.parse(init).body
    locations = {}
    for name in ("torch._utils", "torch.serialization"):
        found = [node for node in initial if isinstance(node, ast.ImportFrom) and node.module == name]
        need(len(found) == 1, "one complete actual top-level import of "+name)
        locations[name] = found[0].lineno
    def root_import(body):
        found = [node for node in body if isinstance(node, ast.Import)
                 and any(alias.name == "torch" and alias.asname is None for alias in node.names)]
        need(len(found) == 1, "one complete real top-level import torch binding")
        return found[0].lineno
    locations["torch"] = root_import(initial)
    utils_line = root_import(ast.parse(utils).body)
    need(locations["torch._utils"] < locations["torch.serialization"] < locations["torch"],
         "the original initializer imports both support modules before its own final completion")
    bootstrap = sources[3]["complete_source"].encode("utf-8")
    load_body = python_definitions(bootstrap)["_load_unlocked"]
    need(load_body.count(b"module = sys.modules.pop(spec.name)\n        sys.modules[spec.name] = module") == 1
         and sources[2]["complete_source"].count(
             "while (PyDict_Next(modules, &i, &module_name, &module))") == 1,
         "complete official explanatory loader moves the root to the end and pickle searches insertion order")
    before = tuple(sys.modules.items())
    need(not any(name == "torch" or name.startswith("torch.") for name, _ in before),
         "ordinary source-scope controls start without a loaded Torch module")
    # These are ordinary ModuleType association controls. No C adapter, native
    # value object, pickle operation, upstream module or reference is executed.
    class SourceScopeLayout:
        pass
    def context():
        namespace = types.ModuleType("torch")
        namespace.layout = SourceScopeLayout
        namespace.torch = namespace
        namespace._utils = types.ModuleType("torch._utils")
        namespace._utils.torch = namespace
        namespace.serialization = types.ModuleType("torch.serialization")
        namespace.serialization.__dict__["torch"] = namespace
        code = compile("def _get_layout(name):\n    return torch\n",
                       "<source-scope-association>", "exec", dont_inherit=True, optimize=0)
        selected = [value for value in code.co_consts if isinstance(value, types.CodeType)]
        need(len(selected) == 1, "one dummy association control callable, never an original getter substitute")
        namespace.serialization._get_layout = types.FunctionType(selected[0],
            namespace.serialization.__dict__, "_get_layout")
        namespace._layout_reduce = lambda value: value
        namespace._value_adapter = types.SimpleNamespace(values=lambda owner: ())
        namespace._serialization_scope_custody = []
        return namespace
    first, second = context(), context()
    with serialization.installed(first):
        need(sys.modules["torch"] is first and sys.modules["torch._utils"].torch is first,
             "the actual whole scope installs the first ordinary module graph")
        with serialization.installed(second):
            need(sys.modules["torch"] is second and sys.modules["torch._utils"].torch is second,
                 "the actual whole nested scope installs the second ordinary graph")
        need(sys.modules["torch"] is first and sys.modules["torch._utils"].torch is first,
             "the actual whole nested finally restores the first complete graph")
    marker = RuntimeError("original module-scope source-control exception")
    try:
        with serialization.installed(first):
            raise marker
    except RuntimeError as error:
        need(error is marker, "the actual finally preserves the exact original exception")
    else:
        need(False, "the original exception must propagate through the actual contextmanager")
    after = tuple(sys.modules.items())
    need(len(after) == len(before) and all(a == b and x is y
             for (a, x), (b, y) in zip(before, after)),
         "source controls restore every original sys.modules key, value and position")
    first_proof = readback.module_scope_custody(first._serialization_scope_custody, [False, True])
    second_proof = readback.module_scope_custody(second._serialization_scope_custody, [False])
    # Independent corruptions of complete saved ordinary association data must
    # fail the actual full pure helper; no callback address is dereferenced.
    original = first._serialization_scope_custody[0]
    mutations = []
    def damaged():
        return json.loads(json.dumps(original, sort_keys=True, separators=(",", ":"), allow_nan=False))
    row = damaged()
    row["complete_installed"][-1], row["complete_installed"][-2] = (
        row["complete_installed"][-2], row["complete_installed"][-1])
    mutations.append(row)
    row = damaged()
    row["scope_module_identities"]["torch._utils"] = row["scope_module_identities"]["torch"]
    mutations.append(row)
    row = damaged()
    row["complete_after"][0]["object_identity"] += 1
    mutations.append(row)
    row = damaged()
    row["complete_after"].append(row["complete_installed"][-1])
    row["ordinary_modules_added_during_body"].append("torch")
    mutations.append(row)
    row = damaged()
    row["restored_reducer_identity"] = row["scope_reducer_identity"]
    mutations.append(row)
    row = damaged()
    row["complete_before"].append(row["complete_before"][0])
    mutations.append(row)
    refused = 0
    for row in mutations:
        try:
            readback.module_scope_custody([row], [False])
        except ValueError:
            refused += 1
        else:
            need(False, "every complete order/identity/escape/reducer/duplicate corruption must be refused")
    need(refused == 6, "all six independent module-custody negative controls refused")
    return dict(complete_current_serialization_source=identity(raw),
        whole_upstream_sources=[{key: row[key] for key in ("repository", "ref", "path", "blob", "source")}
                                for row in sources],
        complete_official_wheel_sources=expected, actual_top_level_import_lines=locations,
        actual_utils_torch_import_line=utils_line, source_scope_contexts=2,
        nested_and_exceptional_scopes=first_proof["actual_scope_count"]+second_proof["actual_scope_count"],
        complete_module_custody_controls=6, all_before_after_module_entries_restored=True,
        complete_original_pickle_implementation_replaced=False,
        candidate_extension_or_native_or_Torch_executed=False,
        source_association_controls_do_not_claim_actual_object_qualification=True)


def workflow(get):
    original_path = ROOT / ".github/workflows/hia-layout-memory-format-value.yml"
    current_path = ROOT / ".github/workflows/hia-public-layout-memory-format.yml"
    ledger_path = HERE / "workflow-edits.json"
    original = get(original_path, dict(bytes=107632,
        sha256="281a73d97d6751ac97dbc61c1d0c8e1d8497bf49a742c940ce29e9e0c729fa80"))
    current = get(current_path)
    ledger = json.loads(get(ledger_path))
    need(ledger["schema"] == "heptatorch.public-layout-memory-format.workflow-inverse.v1"
         and ledger["original_path"] == original_path.relative_to(ROOT).as_posix()
         and ledger["current_path"] == current_path.relative_to(ROOT).as_posix(),
         "complete fixed original and current workflow paths")
    result = inverse(original, current, ledger)
    def steps(value):
        text = value.decode("utf-8")
        hits = list(re.finditer(r"^      - name: (.+)$", text, re.M))
        return {hit.group(1): text[hit.start():hits[index+1].start() if index+1 < len(hits) else len(text)]
                for index, hit in enumerate(hits)}
    before, after = steps(original), steps(current)
    new_names = (
        "Bind the whole object transport and original source gates before execution",
        "Execute all6773 real layout memory-format object requests on each original cold image",
        "Independently reread both complete object captures and every inherited native gate")
    need(len(before) == 32 and len(after) == 35
         and list(after) == ledger["current_step_names"]
         and [name for name in after if name not in new_names] == list(before)
         and set(after) - set(before) == set(new_names),
         "all32 original steps retain their order and exactly three explicit object steps are added")
    augmented = {
        "Archive every source, original ZIP and actual cold stream with mode-preserving complete readback",
        "Require a finalized artifact identity without upgrading failed computation"}
    preserved = {name: identity(body.encode("utf-8")) for name, body in before.items()
                 if name not in augmented}
    need(len(preserved) == 30 and preserved == ledger["preserved_complete_steps"]
         and all(before[name] == after[name] for name in preserved),
         "all30 unaugmented original execution/receipt/upload steps remain complete and byte-identical")
    hits = re.findall(r"^          object_runtime_pins = (.+)$", after[new_names[0]], re.M)
    need(len(hits) == 1, "one complete actual object workflow pin dictionary")
    pins = json.loads(hits[0])
    expected = {path: fact for path, fact in PINS.items()}
    expected[Path(__file__).relative_to(ROOT).as_posix()] = identity(get(Path(__file__)))
    expected[original_path.relative_to(ROOT).as_posix()] = identity(original)
    need(pins == expected and ledger["complete_source_pins"] == expected,
         "every complete actual source bytes/SHA pair matches the entire pinned workflow dictionary")
    for path, fact in pins.items():
        get(ROOT / path, fact)
    need("timeout-minutes: 360" in current.decode()
         and original.count(b"qualification_seconds") == current.count(b"qualification_seconds"),
         "the original full job and inline native supervision budgets are unchanged")
    return dict(**result, original_steps=32, current_steps=35,
        byte_identical_original_steps=preserved, complete_source_pins=pins,
        augmented_original_steps=sorted(augmented), added_steps=list(new_names),
        original_reference_or_native_deadlines_changed=False)


def check(upstream):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "ordinary isolated source admission without Torch or candidate extension execution")
    inputs = {}
    def get(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        need(path.is_file() and len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in keys),
             "whole actual source remains unchanged through its complete read")
        fact = dict(**identity(raw), mode=before.st_mode & 0o777)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "every complete source byte/hash/mode identity is exact")
        need(str(path) not in inputs or inputs[str(path)] == fact, "repeated full source read remains identical")
        inputs[str(path)] = fact
        return raw
    def load(path, name):
        raw = get(path, PINS.get(Path(path).relative_to(ROOT).as_posix()))
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        need(get(path) == raw, "whole admitted module unchanged after declaration load")
        return value
    get(Path(__file__))
    get(Path(contextlib.__file__))
    raws = {path: get(ROOT / path, pin) for path, pin in PINS.items()}
    original = load(ROOT / "tests/layout_memory_format_qualification_v1/check.py", "public_layout_original_source_guard")
    original_proof = original.check(Path(upstream).resolve(strict=True))
    need(original_proof["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_RUNTIME_SOURCE_ONLY"
         and original_proof["actual_export_arities"] == [2,2,7,2,3,2,2,3,3,3,3]
         and original_proof["HIA_executed"] is False and original_proof["Torch_executed"] is False,
         "the complete original37-function/native/dtype/reference source gate remains required")
    for path, fact in original_proof["inputs"].items():
        get(path, fact)
    ledger = json.loads(raws["tools/public_layout_memory_format_v1/source-edits.json"])
    need(ledger["original_namespaces_modified"] is False and ledger["native_HIA_modified"] is False
         and len(ledger["files"]) == ledger["counts"]["whole_receiving_files"] == 5,
         "five complete source derivations never replace the old namespace or HIA body")
    inverses = {}
    for path, row in ledger["files"].items():
        old_path = row.get("original_path", row.get("path"))
        need(type(old_path) is str and row["current_path"] == path, "explicit whole parent/current source paths")
        inverses[path] = inverse(get(ROOT / old_path), raws[path], row)
    need(sum(row["edits"] for row in inverses.values()) == ledger["counts"]["literal_edits"] == 31,
         "all31 declared full-source inverse edits, including complete actual module-scope capture")
    for path, expected in ledger["additive_sources"].items():
        get(ROOT / path, expected)
    repair = ledger["complete_global_lookup_repair"]
    need(repair["schema"] == "heptatorch.public-layout-memory-format.pickle-global-source-inverse.v1"
         and repair["failed_run"] == "49963279322"
         and repair["failed_head"] == "74cfa606959432d57a17d043f591bc7103b6ea4f"
         and repair["actual_complete_recovery_run"] == "49971943363"
         and repair["source_only"] is True and repair["original_comparator_modified"] is False
         and repair["original_reference_modified"] is False
         and repair["original_C_API_or_HIA_modified"] is False
         and repair["actual_native_or_Torch_executed_here"] is False
         and repair["counts"] == dict(whole_files=3, literal_edits=22, preserved_complete_definitions=18),
         "complete historical failure and exact three-source inverse without qualification transfer")
    originals = {
        "tools/public_layout_memory_format_v1/serialization.py": dict(bytes=8583,
            sha256="dbcb510896e335efd8a64db15ccce9030481122011b4194732d3ff1f7dedf06b"),
        "tests/public_layout_memory_format_v1/ownership.py": dict(bytes=21701,
            sha256="5b73ad5c1863fca925af593d845b1c6aced6bd70a83a8ce208457adc0c783a24"),
        "tests/public_layout_memory_format_v1/readback.py": dict(bytes=16517,
            sha256="4013b66b4cb5d7b7e0a44d29aa50229db00bb2da8e4dd562fbdf1f866a45e956")}
    need(set(repair["files"]) == set(originals), "all and only the three original module-lookup sources")
    global_inverses = {}
    for path, row in repair["files"].items():
        need(row["original_path"] == row["current_path"] == path and row["original"] == originals[path],
             "one exact complete historical failed source for each current receiver")
        global_inverses[path] = inverse(row["original_text"].encode("utf-8"), raws[path], row)
    need(sum(row["edits"] for row in global_inverses.values()) == 22
         and sum(len(row["complete_preserved_definitions"]) for row in global_inverses.values()) == 18,
         "all three whole forward/position/global inverses and eighteen complete definitions")
    need(identity(raws["tools/public_layout_memory_format_v1/serialization.py"]) ==
         ledger["standalone_serialization_source"], "entire independent serialization adapter pin")
    serialization = load(ROOT / "tools/public_layout_memory_format_v1/serialization.py", "public_layout_serialization_source")
    loaded, censuses = {}, {}
    for path, raw in raws.items():
        if path.endswith(".py") and (path.startswith("tests/public_layout_memory_format_v1/") or
                                     path.startswith("tools/public_layout_memory_format_v1/")):
            current = serialization if path.endswith("/serialization.py") else load(ROOT / path, "public_layout_source_"+Path(path).stem)
            loaded[Path(path).stem] = current
            censuses[path] = live_census(ROOT / path, raw, current, serialization)
    fresh_parent = loaded["parent_readback"].source_check()
    need(fresh_parent["full_original_files"] == 3 and fresh_parent["full_receiving_sources"] == 9
         and fresh_parent["literal_edits"] == 18
         and fresh_parent["unchanged_helpers_per_source"] == dict(scalar=8, shared=8, layout=7)
         and fresh_parent["original_reference_guard_unchanged"] is True
         and fresh_parent["parent_gate_executed"] is False and fresh_parent["Torch_or_native_executed"] is False,
         "all nine whole parent derivations preserve every original fresh output and numeric predicate")
    for path, expected in fresh_parent["complete_fixed_sources"].items():
        get(ROOT / path, expected)
    fresh_ledger = json.loads(raws["tests/public_layout_memory_format_v1/fresh-parent-driver-edits.json"])
    need(fresh_ledger["schema"] == "heptatorch.public-layout-memory-format.fresh-parent-driver-inverse.v1"
         and fresh_ledger["original_commit"] == "170e6c87c4a6e6a32c0b054d68966985c3faf255"
         and set(fresh_ledger["files"]) == {"tests/public_layout_memory_format_v1/run.py"}
         and fresh_ledger["counts"] == dict(whole_files=1, literal_edits=10)
         and fresh_ledger["original_native_or_reference_sources_modified"] is False
         and fresh_ledger["original_fresh_output_guards_unchanged"] is True
         and fresh_ledger["original_object_population"] == 6773
         and fresh_ledger["original_reference_population"] == 7043
         and fresh_ledger["original_factory_rows_retained_without_credit"] == 270,
         "the failed physical driver has one complete ten-edit receiving inverse with all populations retained")
    fresh_row = fresh_ledger["files"]["tests/public_layout_memory_format_v1/run.py"]
    need(fresh_row["original"] == dict(bytes=23154,
             sha256="b401c7575e13927fbe8f70bfe53801cf6bfc15ff55917a158cea8e8c66368cd2")
         and fresh_row["original_path"] == fresh_row["current_path"] ==
             "tests/public_layout_memory_format_v1/run.py",
         "the complete exact failed driver body remains the immutable inverse parent")
    fresh_driver_inverse = inverse(fresh_row["original_text"].encode("utf-8"),
        raws[fresh_row["current_path"]], fresh_row)
    need(fresh_driver_inverse["edits"] == 10
         and len(fresh_driver_inverse["complete_preserved_definitions"]) == 9,
         "all nine unaffected driver definitions remain whole and byte-identical")
    actual_observer, observer_proof = loaded["observer"].load(serialization)
    need(observer_proof["all19_original_function_fields_and_nested_constant_bits_unchanged"] is True
         and observer_proof["original_reference_main_executed"] is False,
         "the whole actual observer keeps every original code field and never executes reference main")
    get(loaded["observer"].PARENT, loaded["observer"].PARENT_IDENTITY)
    del actual_observer
    population = loaded["cases"].census()
    need(population["complete_original_requests"] == 7043 and population["selected_object_requests"] == 6773
         and population["retained_factory_requests"] == 270
         and population["factory_candidate_credit"] == 0,
         "all7043 inputs retained with the complete static6773/270 partition")
    json_key_proof = json_object_key_controls(raws["tests/public_layout_memory_format_v1/run.py"],
        population["complete_input_partition"])
    capture = loaded["capture"]
    for path, expected in capture.SOURCE_PINS.items():
        get(ROOT / path, expected)
    contract = json.loads(get(ROOT / "tests/layout_memory_format_reference_v1/reference-contract.json",
        capture.SOURCE_PINS["tests/layout_memory_format_reference_v1/reference-contract.json"]))
    binding_raw = raws["tools/public_layout_memory_format_v1/serialization.py"]
    binding_proof = self_binding_source(binding_raw, contract)
    binding_tree = ast.parse(binding_raw)
    binding_owners = [node for node in binding_tree.body
                      if isinstance(node, ast.FunctionDef) and node.name == "attach"]
    need(len(binding_owners) == 1, "one complete actual attach owner for refusal controls")
    binding_nodes = [node for node in ast.walk(binding_owners[0])
                     if isinstance(node, ast.keyword) and node.arg == "upstream_self_binding_source"]
    need(len(binding_nodes) == 1, "one complete declared identity dict for refusal controls")
    binding_identity_text = ast.get_source_segment(binding_raw.decode("utf-8"), binding_nodes[0].value)
    need(type(binding_identity_text) is str and binding_identity_text,
         "the complete actual identity dict has an exact source extent")
    binding_identity = binding_identity_text.encode("utf-8")
    need(binding_raw.count(binding_identity) == 1,
         "one exact complete producer identity dict, independent of unrelated metadata literals")
    refused_binding_fields = []
    for field, wrong in (("repository", "unrelated/repository"),
                         ("commit", "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"),
                         ("path", "torch/serialization.py"), ("bytes", 133485),
                         ("sha256", "0"*64)):
        value = binding_proof["declared"][field]
        before = (field+"="+repr(value)).replace("'", '"').encode("ascii")
        after = (field+"="+repr(wrong)).replace("'", '"').encode("ascii")
        need(binding_identity.count(before) == 1, "one exact actual identity field for each refusal control")
        try:
            self_binding_source(binding_raw.replace(
                binding_identity, binding_identity.replace(before, after)), contract)
        except ValueError:
            refused_binding_fields.append(field)
        else:
            need(False, "every mismatched initializer identity field must be refused")
    need(len(refused_binding_fields) == 5, "all actual wheel identity fields have independent refusal controls")
    binding_proof["refused_fields"] = refused_binding_fields
    global_lookup_proof = pickle_global_source(binding_raw,
        json.loads(raws["tools/public_layout_memory_format_v1/pickle-global-source.json"]),
        serialization, loaded["readback"], get)
    case_label_proof = case_labels(raws["tests/public_layout_memory_format_v1/capture.py"],
        get(ROOT / "tools/public_dtype_bridge_v1/bridge.py",
            capture.SOURCE_PINS["tools/public_dtype_bridge_v1/bridge.py"]),
        [row["index"] for row in loaded["cases"].original().requests()])
    for key in ("actual_Torch_executed", "expected_values_loaded_by_candidate",
                "Tensor_or_factory_qualified", "public_acceptance_promoted"):
        need(key in raws["tests/public_layout_memory_format_v1/capture.py"].decode(),
             "explicit bounded candidate scope remains present")
    need(loaded["host_adapter"].FLAGS == ("-std=c11","-O2","-fPIC","-shared","-fvisibility=hidden","-Wl,--build-id=none"),
         "the independently compiled public CPython transport uses the complete original host flags")
    need("qualification_seconds=120" in raws["tests/public_layout_memory_format_v1/host_adapter.py"].decode()
         and "qualification_seconds=180" in raws["tests/public_layout_memory_format_v1/run.py"].decode(),
         "original host compile and observation deadlines remain explicit and unchanged")
    workflow_proof = workflow(get)
    for path, fact in list(inputs.items()):
        get(path, fact)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the complete source gate executed no Torch or actual candidate extension")
    return dict(schema="heptatorch.public-layout-memory-format.source.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_OBJECT_SOURCE_ONLY",
        complete_original_native_source_gate=original_proof, complete_source_inverses=inverses,
        complete_current_workflow=workflow_proof,
        complete_live_code_census=censuses, complete_original_observer_source=observer_proof,
        complete_fresh_parent_source=fresh_parent, complete_fresh_parent_driver_inverse=fresh_driver_inverse,
        original_reference_fresh_output_guard_unchanged=True,
        complete_case_label_controls=case_label_proof, complete_initializer_binding=binding_proof,
        complete_pickle_global_lookup=global_lookup_proof, complete_global_lookup_inverses=global_inverses,
        complete_input_only_population=population, complete_driver_JSON_key_controls=json_key_proof,
        current_pinned_files=len(PINS),
        current_live_Python_modules=len(censuses), literal_inverse_edits=31,
        original_dtype_gates_replaced=False, HIA_or_Torch_executed=False,
        actual_C_extension_compiled_or_loaded=False, metadata_qualification_transferred=False,
        factory_candidate_credit=0, public_acceptance_promoted=False, inputs=inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in ("status", "current_pinned_files",
        "current_live_Python_modules", "literal_inverse_edits", "factory_candidate_credit")}), flush=True)


if __name__ == "__main__":
    main()
