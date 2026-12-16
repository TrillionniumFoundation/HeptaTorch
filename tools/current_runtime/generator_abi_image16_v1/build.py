#!/usr/bin/env python3
"""Cold-build the original two Generator ABI linkers with input32 and image16."""
import ast
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "generator_abi_linkers32_v1/build.py"
ORIGINAL_SHA = "cc4e34db74d13d45fcfd2c9979de8cd53817943c3649a766cf55613d0da14ec9"
INPUT_BYTES, IMAGE_BYTES = 32 << 20, 16 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(re.finditer(rb"(?m)^fn (f[0-9]+)\(", raw))
    need(len(matches) == 44, "all44 original ABI linker functions")
    header = raw[:matches[0].start()]
    bodies = {m[1].decode(): raw[m.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw)]
              for i, m in enumerate(matches)}
    need(len(bodies) == 44 and header + b"".join(bodies.values()) == raw
         and all(body.endswith(b"end\n") for body in bodies.values()),
         "unique whole linker functions cover all source bytes")
    return header, bodies


def widen(old_source, label):
    need(label in ("runtime", "session"), "only the two original ABI linkers")
    variables = ("v174", "v192") if label == "runtime" else ("v205", "v223")
    instructions = [("f0", "v29", 8 << 20, INPUT_BYTES),
                    ("f0", variables[0], 8 << 20, IMAGE_BYTES),
                    ("f0", variables[1], 8 << 20, IMAGE_BYTES),
                    ("f1", "v938", 8 << 20, IMAGE_BYTES)]
    header, before = functions(old_source)
    source, edits = old_source, []
    for function, variable, old, new in instructions:
        prior = ('  ' + variable + ':u64 = const() {"value":' + str(old) + '}\n').encode()
        after = ('  ' + variable + ':u64 = const() {"value":' + str(new) + '}\n').encode()
        need(before[function].count(prior) == 1 and source.count(prior) == 1 and after not in source,
             "one source-bound input or image capacity instruction")
        source = source.replace(prior, after, 1)
        edits.append(dict(function=function, variable=variable, before=prior.decode(), after=after.decode()))
    restored = source
    for edit in reversed(edits):
        prior, after = edit["before"].encode(), edit["after"].encode()
        need(restored.count(after) == 1, "one complete capacity instruction inverse")
        restored = restored.replace(after, prior, 1)
    need(restored == old_source, "entire original ABI linker source recovered")
    new_header, after = functions(source)
    changed = [name for name in before if before[name] != after[name]]
    need(new_header == header and list(before) == list(after) and changed == ["f0", "f1"],
         "only input length and application section/image bounds change")
    same = [name for name in before if name not in changed]
    need(len(same) == 42 and all(before[name] == after[name] for name in same),
         "all42 other complete functions, including application startup and ABI checks, remain exact")
    proof = dict(changed_instructions=edits, changed_functions=changed,
        unchanged_complete_functions={name: sha(before[name]) for name in same},
        all_other_42_function_bytes_unchanged=True,
        output_application_startup_unchanged=True, ABI_signatures_and_noncapacity_refusal_rules_unchanged=True,
        old_input_bytes=8 << 20, new_input_bytes=INPUT_BYTES,
        old_application_image_limit=8 << 20, application_image_limit=IMAGE_BYTES,
        image_bound_increases_only_for_otherwise_valid_objects=True,
        original_workspace_layout_and_relocation_bitmap_unchanged=True)
    return source, proof


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "whole frozen input32 ABI tool producer")
    old_start = """            old_instruction=b'  v29:u64 = const() {"value":8388608}\\n'
            new_instruction=b'  v29:u64 = const() {"value":33554432}\\n'
            need(old_source.count(old_instruction)==1 and new_instruction not in old_source,
                 "one precise original input bound")
            wide=old_source.replace(old_instruction,new_instruction,1)
            need(wide.replace(new_instruction,old_instruction,1)==old_source,
                 "entire original ABI linker source inverse")
            need(len(re.findall(rb"^fn ",old_source,re.M))==44,"all44 original ABI linker functions")
"""
    new_start = """            wide,image16_scope=_IMAGE16_WIDEN(old_source,label)
"""
    old_scope = """                changed_instruction="f0.v29 input length only",all_other_44_function_bytes_unchanged=True,
                output_application_startup_unchanged=True,ABI_signatures_and_refusal_rules_unchanged=True,
                old_input_bytes=8<<20,new_input_bytes=INPUT_BYTES,application_image_limit=IMAGE_BYTES)"""
    new_scope = """                **image16_scope)"""
    edits = [
        ("INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 8 << 20, 16 << 20, 8 << 20",
         "INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 16 << 20, 8 << 20", 1),
        ("heptatorch.generator131.abi-linkers-input32.build.v1",
         "heptatorch.generator131.abi-linkers-input32-image16.build.v1", 1),
        ("PASS_TWO_NATIVE_ABI_INPUT32_TOOL_BUILDS", "PASS_TWO_NATIVE_ABI_INPUT32_IMAGE16_TOOL_BUILDS", 1),
        ("        full_pytorch_rewrite_complete=False)\n",
         "        full_pytorch_rewrite_complete=False,image16_derivation=_IMAGE16_DERIVATION)\n", 1),
        ("        bind(Path(__file__).resolve())\n",
         "        bind(Path(__file__).resolve())\n        bind(_IMAGE16_WRAPPER,_IMAGE16_WRAPPER_SHA)\n", 1),
        (old_start, new_start, 1), (old_scope, new_scope, 1),
    ]
    derived = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(derived.count(a) == count and b not in derived, "exact complete producer derivation")
        derived = derived.replace(a, b)
    inverse = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "exact entire producer inverse count")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original, "whole original producer unchanged and recovered")
    definitions = lambda raw: {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                               if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    before, after = definitions(original), definitions(derived)
    need(before.keys() == after.keys() and [n for n in before if before[n] != after[n]] == ["main"],
         "all original process, export and link-request helpers unchanged")
    proof = dict(schema="heptatorch.generator131.abi-image16.producer-inverse.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived),
        complete_original_source_inverse=True, changed_functions=["main"],
        original_ten_native_compile_link_processes_preserved=True,
        original_runtime_and_session_native_reproduction_required=True,
        original_source_input_census_retained=True, added_input="complete image16 producer wrapper",
        all_original_process_EOF_error_tool_and_unchanged_input_predicates_retained=True,
        input_bytes=INPUT_BYTES, image_bytes=IMAGE_BYTES,
        stack_bytes=8 << 20, workspace_bytes=16 << 20,
        application_executed=False, ABI59_qualified=False)
    return derived, proof


_source, _proof = derive()
_namespace = dict(__name__="generator131_abi_image16_original_producer", __file__=str(ORIGINAL),
    _IMAGE16_WRAPPER=Path(__file__).resolve(), _IMAGE16_WRAPPER_SHA=sha(Path(__file__).read_bytes()),
    _IMAGE16_WIDEN=widen, _IMAGE16_DERIVATION=_proof)
exec(compile(_source, str(HERE / "derived-original-build.py"), "exec", dont_inherit=True, optimize=0), _namespace)
for _key in ("UPSTREAM", "CONTRACT", "PROFILE", "STARTUP", "COMPILER", "TOOL_LINKER", "OLD",
             "BOOT_SOURCE", "BOOT_AUTHORING", "INPUT_BYTES", "IMAGE_BYTES", "WORK_BYTES", "STACK_BYTES",
             "exported", "link_request", "main"):
    globals()[_key] = _namespace[_key]

if __name__ == "__main__":
    raise SystemExit(main())
