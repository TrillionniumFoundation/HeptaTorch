"""Rebind only the frozen60021 gate's build dependency to exact composed2506."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_layout_protocol_v2/adapter.py"
ORIGINAL_SHA256 = "673a54506a5403111d941f215ea736704f734bcbf149ba77c926cdeaf2ce1c87"
LOCK_SHA256 = "f700ad168142bc90535f63224b43227cfd335f70537c439fa6fd9db380f1bfb2"
OLD_BINDING = b'    binding = load(HERE / "binding.py", "layout60021_build_binding")'
NEW_BINDING = b'    binding = _layout_successor_binding'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_inputs():
    raw = (HERE / "inputs-lock.json").read_bytes()
    need(sha(raw) == LOCK_SHA256, "complete frozen successor input lock")
    lock = json.loads(raw)
    for name, expected in lock["original_sources"].items():
        value = (ROOT / name).read_bytes()
        need(len(value) == expected["bytes"] and sha(value) == expected["sha256"],
             "complete unchanged original producer: " + name)
    return lock


def source_paths():
    paths = {ROOT / name for name in verify_inputs()["original_sources"]}
    paths.update(HERE / name for name in ("adapter.py", "binding.py", "run.py", "replay.py",
                                        "check_admission.py", "inputs-lock.json"))
    return sorted(paths)


def definitions(raw):
    source = raw.decode()
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def module(source_admission):
    lock = verify_inputs()
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256 and raw.count(OLD_BINDING) == 1 and NEW_BINDING not in raw,
         "entire fixed60021 adapter and exactly one binding selection")
    adapted = raw.replace(OLD_BINDING, NEW_BINDING, 1)
    need(adapted.count(NEW_BINDING) == 1 and adapted.replace(NEW_BINDING, OLD_BINDING, 1) == raw,
         "complete frozen60021 adapter byte inverse")
    old, new = definitions(raw), definitions(adapted)
    need(set(old) == set(new) and {name for name in old if old[name] != new[name]} == {"native_module"},
         "only the binding assignment in the adapter factory changes")
    need(new["native_module"].replace(NEW_BINDING.decode(), OLD_BINDING.decode(), 1) == old["native_module"],
         "every remaining native factory byte preserved")
    proof = dict(schema="heptatorch.rankn-layout-protocol-successor.adapter.v1",
        original=str(ORIGINAL.relative_to(ROOT)), original_sha256=ORIGINAL_SHA256,
        adapted_sha256=sha(adapted), complete_original_inverse=True,
        changed_adapter_definitions=["native_module"], changed_adapter_assignments=["binding"],
        changed_native_predicate_definitions=[], changed_replay_predicate_definitions=[],
        unchanged_complete_adapter_definitions={name:sha(body.encode()) for name, body in old.items()
                                                 if name != "native_module"},
        complete_native_derivation=lock["native_derivation"],
        complete_replay_derivation=lock["replay_derivation"],
        numerical_owner_identity_mutation_lifetime_rollback_error_predicates_unchanged=True,
        all_reference_and_raw_replay_predicates_unchanged=True,
        original_files_modified=False, qualification_transferred=False)
    path = HERE / "binding.py"
    binding_raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location("layout_successor_exact2506_binding", path)
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    need(path.read_bytes() == binding_raw, "entire new binding unchanged during import")
    result = types.ModuleType("layout_successor_original60021_adapter")
    result.__file__ = str(ORIGINAL)
    result.__dict__["_layout_successor_binding"] = binding.Binding(
        Path(source_admission).resolve(strict=True), proof, source_paths, verify_inputs)
    exec(compile(adapted, str(ORIGINAL) + ":successor2506", "exec", dont_inherit=True, optimize=0),
         result.__dict__)
    need(ORIGINAL.read_bytes() == raw, "complete original60021 adapter remains unchanged")
    verify_inputs()
    result.SUCCESSOR_DERIVATION = proof
    return result


def native_module(source_admission):
    original = module(source_admission)
    result = original.native_module()
    need(result.DERIVATION == verify_inputs()["native_derivation"],
         "complete expanded60021 native module remains byte-identical")
    result.SUCCESSOR_DERIVATION = original.SUCCESSOR_DERIVATION
    return result


def replay_module(source_admission):
    original = module(source_admission)
    result = original.replay_module()
    lock = verify_inputs()
    need(result.DERIVATION == lock["replay_derivation"]
         and result.native.DERIVATION == lock["native_derivation"],
         "complete expanded60021 native and replay modules remain byte-identical")
    result.SUCCESSOR_DERIVATION = original.SUCCESSOR_DERIVATION
    return result
