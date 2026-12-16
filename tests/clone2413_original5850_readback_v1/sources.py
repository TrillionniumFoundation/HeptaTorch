#!/usr/bin/env python3
"""Complete frozen source inverses and actual external consumer CodeType binding."""
import ast
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_ROOT = Path("/home/runner/work/HeptaTorch/HeptaTorch")
ORIGINAL_TEMP = Path("/home/runner/work/_temp/hia-clone2413-triangle-resources")
LEDGER_SHA = "114dc2a6468ce2fda9379a3a1922a0da91d198fd56c8d463c8e59931ff92dc3d"
PREDICATES_SHA = "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
ORIGINAL_PINS = {
    "tests/current_runtime_process.py": {
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    "tests/clone2413_triangle_v1/admission.py": {
        "bytes": 7584,
        "sha256": "67be9b7ecfbe069b57a240e808904cefc85c78aa0f6e58745ee1ff2d37c98125"
    },
    "tests/clone2413_triangle_v1/derive.py": {
        "bytes": 8783,
        "sha256": "29888d0de2bb9ab86d13d4eba0a1d42c07791cfc9f34ba82057d3b60097759c0"
    },
    "tests/clone2413_triangle_v1/qualify.py": {
        "bytes": 17065,
        "sha256": "3fd72b08cf6134ed3a1c4dcc37f5b525b30a3bc9bcddb2b9dbe48c8dee29d93c"
    },
    "tests/clone2413_triangle_v1/reference_custody.py": {
        "bytes": 920,
        "sha256": "8aa45aa380cd5b79190120da52eabe030ba3b12a6d22d71ab770b2f06a850101"
    },
    "tests/clone2413_triangle_v1/edits.json": {
        "bytes": 11388,
        "sha256": "0c8fa51a67718b402558afdf50424d764a87ed06b3c2e6349dbf9a02e5b9bf8a"
    },
    "tests/clone2413_triangle_autograd_v1/admission.py": {
        "bytes": 8002,
        "sha256": "c46203e65972aea28cdad7dfe2441f3c8c97518f603cbd7e52daffd15d263ffa"
    },
    "tests/clone2413_triangle_autograd_v1/derive.py": {
        "bytes": 7766,
        "sha256": "120035247fca8ab59c0960a59c9329019518959ab9ae7d3bd523b6a0ac1e5f25"
    },
    "tests/clone2413_triangle_autograd_v1/qualify.py": {
        "bytes": 18301,
        "sha256": "22d264ee4b3396776a594a6ab5d20dfffc83bc22cfc15d5d8fe53caff62537a7"
    },
    "tests/clone2413_triangle_autograd_v1/launch.py": {
        "bytes": 5946,
        "sha256": "4859c9a001a8e5330f3c9ff3d97862a91585e9d4aef7ef5dcd7ababfd973ebb6"
    },
    "tests/clone2413_triangle_autograd_v1/native.py": {
        "bytes": 884,
        "sha256": "01218f4aa8c44b553775428b1a613b42011190b874443164694ddddb29b4e7ef"
    },
    "tests/clone2413_triangle_autograd_v1/replay.py": {
        "bytes": 884,
        "sha256": "a786fc59135b26aaae7ee94e04ca48128fdc381a32de6a1b6eb2c0c24710b460"
    },
    "tests/clone2413_triangle_autograd_v1/resources.py": {
        "bytes": 896,
        "sha256": "785024c039dc57b3c7ff5e93061bf53e32d3bbb2d643f1799e9d00aae42547dd"
    },
    "tests/clone2413_triangle_autograd_v1/negative.py": {
        "bytes": 892,
        "sha256": "67033b84984c0d1a21faae5969d6ef917a5b4da554e2f0aa827d9bb26038bbc5"
    },
    "tests/clone2413_triangle_autograd_v1/reference_custody.py": {
        "bytes": 928,
        "sha256": "b493c0f86bc22a4b77919e08eff6977bff542fae2979f1ad7cb70ba0d8f87b1d"
    },
    "tests/clone2413_triangle_autograd_v1/edits.json": {
        "bytes": 11294,
        "sha256": "4a1026d2964712e9b73e6044be05d44e602fb42a8155d3832f9f3a7b43f28d67"
    },
    "tests/rankn_triangle_autograd_v1/negative.py": {
        "bytes": 4520,
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4"
    },
    "tests/rankn_triangle_autograd_v1/replay.py": {
        "bytes": 12558,
        "sha256": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
    },
    "tests/nested_options_int32_public_ad_clone_v1/binding.py": {
        "bytes": 13376,
        "sha256": "1aed765acdf2806aeb95a170ad20a4b6746c3dc3499234b06e8e41fdfbc4b150"
    },
    "tests/triangle_owned_training_v1/reference_custody.py": {
        "bytes": 8251,
        "sha256": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04"
    },
    ".github/workflows/hia-clone2413-triangle-resources.yml": {
        "bytes": 184810,
        "sha256": "90c78c44961a246ecd2ee9f007d6fe1f37f0249d274e0222c6d2294651ab1956"
    },
    "tools/archive_evidence.py": {
        "bytes": 10190,
        "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
    }
}
NAMES = ("negative", "forward", "autograd", "join")


def need(ok, reason):
    if not ok:
        raise ValueError("clone5850 retained readback: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def pinned(path, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(identity(raw) == expected, "entire fixed input: " + str(path))
    need(path.read_bytes() == raw, "stable complete input")
    return raw


def load(path, name, expected):
    path = Path(path).resolve(strict=True)
    raw = pinned(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "whole actual imported source remains unchanged")
    return result


def predicates():
    return load(HERE / "predicates.py", "clone5850_complete_typed_CodeType_values",
                dict(bytes=10041, sha256=PREDICATES_SHA))


def external(path, *, exists=True):
    path = Path(path).absolute()
    need(path == path.resolve(strict=exists)
         and not path.is_relative_to(ORIGINAL_ROOT)
         and not path.is_relative_to(ORIGINAL_TEMP),
         "canonical consumer path outside both complete original trees")
    return path


def dump(path, value):
    path = external(path, exists=False)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def definitions(raw):
    text = raw.decode()
    tree = ast.parse(text)
    return {node.name: ast.get_source_segment(text, node)
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def join_fragment(raw):
    marker = b"      - name: Re-read both complete original qualifications and bind their shared clone2413 image\n"
    need(raw.count(marker) == 1, "one complete original join step")
    tail = raw.split(marker, 1)[1]
    start = tail.index(b"          import hashlib\n")
    end = tail.index(b"          PY\n", start)
    lines = tail[start:end].splitlines(keepends=True)
    need(lines and all(line.startswith(b"          ") for line in lines),
         "complete original Python here-document framing")
    return b"".join(line[10:] for line in lines)


def derive(name):
    need(name in NAMES, "one enumerated complete consumer")
    ledger_path = HERE / "source-edits.json"
    raw_ledger = pinned(ledger_path, dict(bytes=9703, sha256=LEDGER_SHA))
    ledger = json.loads(raw_ledger)
    need(ledger["schema"] == "heptatorch.clone5850.retained-readback-source-edits.v1"
         and ledger["original_producer_head"] == "3dea3b6685d8b2f0cb7af0806266e84fc163eedf"
         and set(ledger["entries"]) == set(NAMES), "whole four-source edit census")
    item = ledger["entries"][name]
    path = ORIGINAL_ROOT / item["source_path"]
    need(item["whole_file"] == ORIGINAL_PINS[item["source_path"]],
         "whole original source identity agrees with independent fixed source census")
    whole = pinned(path, item["whole_file"])
    original = join_fragment(whole) if name == "join" else whole
    need(identity(original) == item["original"], "complete original function-independent source")
    result = original
    for edit in item["edits"]:
        need(set(edit) == {"label", "before", "after", "count"}
             and type(edit["count"]) is int and edit["count"] > 0,
             "explicit reversible whole-source edit")
        before, after = edit["before"].encode(), edit["after"].encode()
        need(before and after and before != after and after not in result
             and result.count(before) == edit["count"], "exact source-edit preimage")
        result = result.replace(before, after)
    need(identity(result) == item["derived"], "entire independently pinned current consumer")
    restored = result
    for edit in reversed(item["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(restored.count(after) == edit["count"], "exact inverse edit cardinality")
        restored = restored.replace(after, before)
    need(restored == original, "entire source is exactly recoverable without omitted predicates")
    old_defs, new_defs = definitions(original), definitions(result)
    need(set(old_defs) == set(new_defs), "complete original definition population")
    changed = sorted(key for key in old_defs if old_defs[key] != new_defs[key])
    need(changed == ([] if name == "join" else ["main"]),
         "only the declared complete main changes; both original join helpers remain exact")
    if name == "negative":
        need(len(item["edits"]) == 1
             and result.replace(b"timeout=1800, check=False)", b"timeout=180, check=False)") == original,
             "only the complete pure-reader host deadline changes")
    compile(result, str(external(HERE / ("source-check-" + name + ".py"), exists=False)),
            "exec", dont_inherit=True, optimize=0)
    need(path.read_bytes() == whole and ledger_path.read_bytes() == raw_ledger,
         "whole original and ledger remain unchanged")
    proof = dict(schema="heptatorch.clone5850.complete-consumer-source-inverse.v1",
        name=name, original_file=str(path), original_whole_file=identity(whole),
        original=identity(original), derived=identity(result), complete_inverse=identity(restored),
        exact_literal_edits=len(item["edits"]), complete_original_source_inverse=True,
        unchanged_complete_definitions=sorted(set(old_defs) - set(changed)),
        changed_complete_definitions=changed, logical_file=str(ORIGINAL_ROOT / item["logical_file"]),
        source_ledger=identity(raw_ledger), native_executed=False, Torch_executed=False)
    return result, proof


def original_admission():
    rows = {}
    for path, expected in ORIGINAL_PINS.items():
        rows[str(ORIGINAL_ROOT / path)] = identity(pinned(ORIGINAL_ROOT / path, expected))
    inherited = {}
    for family in ("clone2413_triangle_v1", "clone2413_triangle_autograd_v1"):
        path = "tests/" + family + "/derive.py"
        module = load(ORIGINAL_ROOT / path, "clone5850_full_original_" + family,
                      ORIGINAL_PINS[path])
        inherited[family] = {name: module.derive(name)[1] for name in module.PARENTS}
    original_negative = load(ORIGINAL_ROOT / "tests/clone2413_triangle_autograd_v1/derive.py",
        "clone5850_original_negative_parent", ORIGINAL_PINS[
            "tests/clone2413_triangle_autograd_v1/derive.py"]).derive("negative.py")[0]
    need(identity(original_negative) == ORIGINAL_PINS["tests/rankn_triangle_autograd_v1/negative.py"],
         "old clone negative is the complete original4520-byte reader")
    for path, expected in rows.items():
        pinned(path, expected)
    return dict(complete_original_sources=rows, complete_original_gate_inverses=inherited,
                original_negative_was_unchanged=True, original_sources_unchanged=True)


def materialize(directory):
    directory = external(directory, exists=False)
    directory.mkdir(parents=True, exist_ok=False)
    proofs = {}
    for name in NAMES:
        raw, proof = derive(name)
        target = directory / (name + ".py")
        with target.open("xb") as stream:
            stream.write(raw)
        proofs[name] = dict(**proof, actual_compiled_filename=str(target))
    dump(directory / "source-inverses.json", proofs)
    return proofs


def compiled(name, directory, extras=None):
    directory = external(directory)
    raw, proof = derive(name)
    path = directory / (name + ".py")
    need(pinned(path, proof["derived"]) == raw, "actual persisted derived source equals complete inverse")
    code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    result = types.ModuleType("clone5850_actual_" + name)
    result.__file__ = proof["logical_file"]
    result.__package__ = None
    if extras:
        need(not any(key.startswith("__") for key in extras), "explicit consumer interface only")
        result.__dict__.update(extras)
    return result, code, raw, dict(**proof, actual_compiled_filename=str(path))


def actual_census(module, code, raw):
    values = predicates()
    expected = {value.co_name: value for value in code.co_consts if type(value) is types.CodeType}
    checked = {}
    nodes = ast.parse(raw).body
    for node in nodes:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function = getattr(module, node.name)
            need(inspect.isfunction(function)
                 and values.code_value(function.__code__) == values.code_value(expected[node.name]),
                 "actual complete derived CodeType: " + node.name)
            checked[node.name] = values.code_identity(function.__code__)
        elif isinstance(node, ast.ClassDef):
            raise ValueError("unexpected new class in a frozen four-source consumer")
    need(checked, "all original declared callables are actually present")
    return checked


def execute(name, directory, extras=None):
    module, code, raw, proof = compiled(name, directory, extras)
    values = predicates()
    actual_argv = list(sys.orig_argv)
    actual_script_argv = list(sys.argv)
    actual_pid = os.getpid()
    compiled_identity = values.code_identity(code)
    exec(code, module.__dict__)
    # The original join is a complete top-level program. The other three
    # complete modules have an unchanged explicit main invocation boundary.
    before = actual_census(module, code, raw)
    objects = {key: getattr(module, key).__code__ for key in before}
    if name != "join":
        module.main()
    after = actual_census(module, code, raw)
    need(after == before and all(getattr(module, key).__code__ is value for key, value in objects.items()),
         "same complete actual CodeType objects and all recursive fields after execution")
    need(sys.orig_argv == actual_argv and sys.argv == actual_script_argv and os.getpid() == actual_pid
         and identity(Path(proof["actual_compiled_filename"]).read_bytes()) == proof["derived"],
         "actual invocation and entire external source remain unchanged")
    return dict(schema="heptatorch.clone5850.actual-consumer-source-execution.v1",
        status="PASS_COMPLETE_ACTUAL_DERIVED_CONSUMER_EXECUTION", name=name,
        pid=actual_pid, argv=actual_argv, script_argv=actual_script_argv,
        python=str(Path(sys.executable).resolve(strict=True)),
        actual_compiled_filename=proof["actual_compiled_filename"],
        logical_original_file=module.__file__, complete_source_inverse=proof,
        compiled_module_CodeType=compiled_identity, complete_callable_CodeTypes=after,
        same_actual_CodeType_objects_after_execution=True,
        all19_public_CodeType_fields_bound=True, complete_nested_constants_and_tables_bound=True,
        original_source_rewritten=False, native_executed=False, Torch_executed=False)


def check(directory):
    original = original_admission()
    proofs = materialize(directory)
    values = predicates()
    controls = dict(reference_stability=values.code_reference_stability(),
                    constant_controls=values.code_constant_controls())
    censuses, rejected = {}, []
    for name in ("negative", "forward", "autograd"):
        module, code, raw, proof = compiled(name, directory)
        exec(code, module.__dict__)
        before = actual_census(module, code, raw)
        old = module.main.__code__
        try:
            module.main.__code__ = (lambda: None).__code__
            try:
                actual_census(module, code, raw)
            except ValueError:
                rejected.append(name)
            else:
                raise AssertionError("changed actual main CodeType was accepted")
        finally:
            module.main.__code__ = old
        need(actual_census(module, code, raw) == before and module.main.__code__ is old,
             "actual complete function and source restored after negative control")
        censuses[name] = before
    need(rejected == ["negative", "forward", "autograd"], "all three actual code replacements rejected")
    for path, expected in original["complete_original_sources"].items():
        pinned(path, expected)
    return dict(schema="heptatorch.clone5850.retained-readback-preflight.v1",
        status="PASS_COMPLETE_CLONE5850_RETAINED_SOURCE_INVERSES",
        original=original, complete_current_inverses=proofs, actual_callable_censuses=censuses,
        rejected_actual_CodeType_replacements=rejected, complete_typed_CodeType_controls=controls,
        old_qualifier_numeric_resource_and_Owner_predicates_preserved=True,
        complete_original_join_predicates_preserved=True,
        original_host_timeout_seconds=180, current_host_timeout_seconds=1800,
        current_outer_supervisor_timeout_seconds=2400,
        original_native_limits_unchanged=[20 << 20, 128 << 20],
        native_executed=False, Torch_executed=False, original_reports_rewritten=False)
