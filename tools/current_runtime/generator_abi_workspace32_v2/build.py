#!/usr/bin/env python3
"""Cold-build two original ABI linkers with a disjoint image16 relocation bitmap."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
IMAGE16 = HERE / "basis/generator_abi_image16_v1/build.py"
INPUT32 = HERE / "basis/generator_abi_linkers32_v1/build.py"
IMAGE16_SHA = "de253db2b7f9676f4ec6015e33b8c354d64544414b4da65bb3f9e854d83991b4"
INPUT32_SHA = "cc4e34db74d13d45fcfd2c9979de8cd53817943c3649a766cf55613d0da14ec9"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_module(path, name, expected):
    raw = path.read_bytes()
    need(sha(raw) == expected, "whole fixed source " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, raw


def derive():
    need(sha(INPUT32.read_bytes()) == INPUT32_SHA, "whole original ten-process producer")
    previous, previous_raw = load_module(IMAGE16, "original_abi_image16_producer", IMAGE16_SHA)
    original, original_proof = previous.derive()
    edits = [
        ("complete tool workspace", "INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 16 << 20, 8 << 20",
         "INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 32 << 20, 8 << 20"),
        ("retain exact original bootstrap prefix", "startup.filter_prefix(filter_generator,STACK_BYTES,WORK_BYTES,8<<20)",
         "startup.filter_prefix(filter_generator,STACK_BYTES,16<<20,8<<20)"),
        ("exact source derivation", "wide,image16_scope=_IMAGE16_WIDEN(old_source,label)",
         "wide,workspace32_scope=_WORKSPACE32_WIDEN(old_source,label,_IMAGE16_WIDEN)"),
        ("complete source proof", "**image16_scope)", "**workspace32_scope)"),
        ("strict equal duplicate proof fields", '            report["source_proofs"][label]=dict(original_source_sha256=source_pin,\n                original_native_sha256=image_pin,derived_source_sha256=sha(wide),\n                exported_original_source_sha256=sha(old_exported),exported_derived_source_sha256=sha(new_exported),\n                complete_source_inverse_exact=True,whole_original_authoring_roundtrip_exact=True,\n                **workspace32_scope)',
         '            base_source_proof=dict(original_source_sha256=source_pin,\n                original_native_sha256=image_pin,derived_source_sha256=sha(wide),\n                exported_original_source_sha256=sha(old_exported),exported_derived_source_sha256=sha(new_exported),\n                complete_source_inverse_exact=True,whole_original_authoring_roundtrip_exact=True)\n            overlapping_proof_keys=set(base_source_proof) & set(workspace32_scope)\n            need(overlapping_proof_keys=={"original_source_sha256","derived_source_sha256"}\n                 and all(base_source_proof[key]==workspace32_scope[key] for key in overlapping_proof_keys),\n                 "both independent complete-source pins agree before proof merge")\n            report["source_proofs"][label]={**base_source_proof,**workspace32_scope}'),
        ("explicit schema", "heptatorch.generator131.abi-linkers-input32-image16.build.v1",
         "heptatorch.generator131.abi-linkers-input32-image16-workspace32.build.v2"),
        ("unqualified discovery result", "PASS_TWO_NATIVE_ABI_INPUT32_IMAGE16_TOOL_BUILDS",
         "PASS_TWO_UNPINNED_NATIVE_ABI_IMAGE16_WORKSPACE32_DISCOVERY_BUILDS"),
        ("bind complete new sources", "        bind(_IMAGE16_WRAPPER,_IMAGE16_WRAPPER_SHA)\n",
         "        bind(_IMAGE16_WRAPPER,_IMAGE16_WRAPPER_SHA)\n"
         "        bind(_WORKSPACE32_WRAPPER,_WORKSPACE32_WRAPPER_SHA)\n"
         "        bind(_WORKSPACE32_SOURCE,_WORKSPACE32_SOURCE_SHA)\n"),
        ("record exact source-only boundary", "full_pytorch_rewrite_complete=False,image16_derivation=_IMAGE16_DERIVATION)",
         "full_pytorch_rewrite_complete=False,image16_derivation=_IMAGE16_DERIVATION,\n"
         "        workspace32_derivation=_WORKSPACE32_DERIVATION,\n"
         "        native_tool_identity_locked=False,previous_failed_link_reclassified=False)"),
    ]
    derived = original
    for purpose, before, after in edits:
        left, right = before.encode(), after.encode()
        need(derived.count(left) == 1 and right not in derived, "one complete producer edit: " + purpose)
        derived = derived.replace(left, right, 1)
    inverse = derived
    for purpose, before, after in reversed(edits):
        left, right = before.encode(), after.encode()
        need(inverse.count(right) == 1, "one complete producer inverse: " + purpose)
        inverse = inverse.replace(right, left, 1)
    need(inverse == original and IMAGE16.read_bytes() == previous_raw,
         "whole previous producer preserved and recovered")
    def definitions(raw):
        return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    a, b = definitions(original), definitions(derived)
    need(a.keys() == b.keys() and [n for n in a if a[n] != b[n]] == ["main"],
         "all process, request, EOF, executable and input helpers remain original")
    proof = dict(schema="heptatorch.generator131.abi-workspace32.complete-producer-inverse.v2",
        original_input32_source_sha256=INPUT32_SHA, original_image16_wrapper_sha256=IMAGE16_SHA,
        original_image16_derived_sha256=sha(original), derived_sha256=sha(derived),
        complete_previous_producer_inverse=True, previous_image16_producer_inverse=original_proof,
        changes=[dict(purpose=p, before=a, after=b) for p, a, b in edits],
        changed_functions=["main"], original_ten_native_compiler_linker_processes_preserved=True,
        both_original_native_ABI_tools_must_be_reproduced_before_success=True,
        original_actual_tool_executable_EOF_stderr_timeout_and_stable_inputs_checks_preserved=True,
        original_input_census_preserved=True, original_bootstrap_workspace_bytes=16 << 20,
        new_tool_workspace_bytes=32 << 20, input_bytes=32 << 20, image_bytes=16 << 20,
        application_stack_bytes=8 << 20, ABI59_qualified=False, Generator131_qualified=False,
        prior_native_link_failure_reclassified=False, full_pytorch_rewrite_complete=False)
    return previous, derived, proof


def main():
    previous, derived, proof = derive()
    source_path = HERE / "source.py"
    source_raw = source_path.read_bytes()
    source = types.ModuleType("abi_workspace32_source")
    source.__file__ = str(source_path)
    exec(compile(source_raw, str(source_path), "exec", dont_inherit=True, optimize=0), source.__dict__)
    scope = dict(__name__="abi_workspace32_original_cold_producer", __file__=str(INPUT32),
        _IMAGE16_WRAPPER=IMAGE16, _IMAGE16_WRAPPER_SHA=IMAGE16_SHA,
        _IMAGE16_WIDEN=previous.widen, _IMAGE16_DERIVATION=previous._proof,
        _WORKSPACE32_WRAPPER=Path(__file__).resolve(),
        _WORKSPACE32_WRAPPER_SHA=sha(Path(__file__).read_bytes()),
        _WORKSPACE32_SOURCE=source_path, _WORKSPACE32_SOURCE_SHA=sha(source_raw),
        _WORKSPACE32_WIDEN=source.widen, _WORKSPACE32_DERIVATION=proof)
    exec(compile(derived, str(HERE / "derived-original-build.py"), "exec", dont_inherit=True, optimize=0), scope)
    return scope["main"]()


if __name__ == "__main__":
    raise SystemExit(main())
