#!/usr/bin/env python3
"""Preserve the complete original cold artifact reader through explicit full inverses."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ORIGINAL_SHA = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def derive(original, wrapper_sha, lock_sha):
    need(hashlib.sha256(original).hexdigest() == ORIGINAL_SHA, "complete original reader")
    text = original.decode(); edits = []
    def replace(before, after):
        nonlocal text
        need(text.count(before) == 1 and before != after, "one complete reader derivation context")
        text = text.replace(before, after, 1); edits.append(dict(before=before, after=after))
    replace('PRODUCTION = ROOT / "tools/current_runtime/rankn_float_arithmetic_v1"',
            'PRODUCTION = Path(__file__).resolve().parent\nACTIVE_NATIVE = None')
    replace('PROFILE_SHA256 = "b45f1a6450906aad56fea540fed4116369df2d4ccd37cb2e15b0a76dae0fad87"',
            'PROFILE_SHA256 = None  # Bound in activate() from the separately frozen whole contract.')
    replace('BUILDER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"',
            'BUILDER = "tools/current_runtime/linker_input32_v1/portable.py"')
    replace('BUILDER_SHA256 = "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"',
            'BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"')
    replace('761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e',
            '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
    replace('"objects": 64, "link_bytes": 8388608, "stack_path_bytes": 8384512,',
            '"objects": 64, "link_bytes": 33554432, "image_bytes": 16777216, "stack_path_bytes": 8384512,')
    start = text.index('def profile(inputs):\n'); end = text.index('\n\ndef functions(', start)
    before = text[start:end]
    after = '''def activate(repository, expected_native, expected_profile_sha256):
    global ROOT, ACTIVE_NATIVE, PROFILE_SHA256
    need(set(expected_native) == {"bytes", "sha256"} and type(expected_native["bytes"]) is int
         and 0 < expected_native["bytes"] <= LIMITS["image_bytes"]
         and re.fullmatch(r"[0-9a-f]{64}", expected_native["sha256"]) is not None,
         "explicit actual own-cold ELF identity; no inherited image pin")
    need(re.fullmatch(r"[0-9a-f]{64}", expected_profile_sha256) is not None, "explicit frozen whole profile pin")
    ROOT = Path(repository).resolve(strict=True)
    ACTIVE_NATIVE = dict(expected_native)
    PROFILE_SHA256 = expected_profile_sha256


def profile(inputs):
    need(ACTIVE_NATIVE is not None and PROFILE_SHA256 is not None, "activate exact own-cold binding first")
    value = document(inputs.bind(PRODUCTION / "profile.json", PROFILE_SHA256))
    need(value["schema"] == "heptatorch.narrow-copy60002.profile.v1"
         and value["functions"] == 2276 and value["units"] == 41
         and value["source_sha256"] == "bac325283d202f6c1f65a5fdcce14d8ee56ba09c630028fcb9e5215dca0d8125"
         and value["source_bytes"] == 7105735
         and value["manifest_sha256"] == "26c2f59f3e0726231d75e69afe2981026cdb337ccdc7ac1821b3373f90bd7aea"
         and value["complete_parent_inverse"] is True and value["native"] is None
         and value["runtime_qualified"] is False,
         "complete source-owned profile with no prefilled native qualification")
    for relative, fact in value["package"].items():
        raw = inputs.bind(PRODUCTION / relative, fact["sha256"])
        need(len(raw) == fact["bytes"], "whole source profile extent")
    for relative, fact in value["repository"].items():
        raw = inputs.bind(ROOT / relative, fact["sha256"])
        need(len(raw) == fact["bytes"], "whole original helper extent")
    value = dict(value, native_sha256=ACTIVE_NATIVE["sha256"], native_bytes=ACTIVE_NATIVE["bytes"])
    return value'''
    replace(before, after)
    replace('    stack = report["stack"]\n', '''    derivation = report["linker_image16_derivation"]
    need(derivation["complete_original_source_inverse"] is True
         and derivation["selected_linker_sha256"] == TOOLS["linker"][1]
         and derivation["selected_image_bytes"] == LIMITS["image_bytes"]
         and derivation["unchanged_input_bytes"] == LIMITS["link_bytes"]
         and derivation["unchanged_stack_bytes"] == LIMITS["stack_bytes"], "original image16 complete derivation")
    stack = report["stack"]
''')
    replace('len(recorded) == fixed["units"] + 6', 'len(recorded) == fixed["units"] + 8')
    replace('required_other = {BUILDER_SHA256, INSPECTOR_SHA256, *(row[1] for row in TOOLS.values())}',
            'required_other = {BUILDER_SHA256, INSPECTOR_SHA256, *(row[1] for row in TOOLS.values()),\n'
            '                      "' + wrapper_sha + '", "' + lock_sha + '"}')
    replace('len(remaining) == 4 and', 'len(remaining) == 6 and')
    replace('complete original builder, inspector and two native tool inputs',
            'complete original builder, image16 wrapper/lock, inspector and two native tool inputs')
    restored = text
    for edit in reversed(edits):
        need(restored.count(edit["after"]) == 1, "entire inverse context")
        restored = restored.replace(edit["after"], edit["before"], 1)
    need(restored.encode() == original, "complete original reader byte inverse")
    ast.parse(text)
    return text.encode(), dict(schema="heptatorch.narrow-copy60002.reader-derivation.v1", edits=edits,
        original_bytes=len(original), original_sha256=ORIGINAL_SHA,
        derived_bytes=len(text.encode()), derived_sha256=hashlib.sha256(text.encode()).hexdigest(),
        complete_original_inverse=True, original_full_process_object_source_stack_abi_predicates_preserved=True,
        new_cold_executed=False, new_native_executed=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("repository", "output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();root=a.repository.resolve(strict=True)
    original=(root/"tests/rankn_float_arithmetic_v1/check_build.py").read_bytes()
    raw,proof=derive(original,hashlib.sha256((root/"tools/current_runtime/linker_image16_v1/portable.py").read_bytes()).hexdigest(),
                     hashlib.sha256((root/"tools/current_runtime/linker_image16_v1/native-lock.json").read_bytes()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"artifacts41.py").write_bytes(raw)
    (a.output/"whole-inverse.json").write_text(json.dumps(dict(proof=proof,before=original.decode(),after=raw.decode()),sort_keys=True,indent=2)+"\n")
    print(json.dumps(proof,sort_keys=True))

if __name__ == "__main__":main()
