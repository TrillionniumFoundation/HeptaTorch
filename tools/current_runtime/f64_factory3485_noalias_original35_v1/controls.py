#!/usr/bin/env python3
"""Exercise the production full-source callback and its physical input admission."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import types
import traceback

PACKAGE = Path("tools/current_runtime/f64_factory3485_noalias_original35_v1")
CORE_FILES = [
    "basis-inputs.json", "basis-source_inverse.py", "source-inverse-edits.json",
    "source_inverse.py", "check_source.py",
]
DEPENDENCIES = [
    "tests/common2019_sum_f32_v1/source_binding.py",
    "tests/common2019_sum_f32_v1/source-delta.json",
    "tools/current_runtime/source/runtime.hepta",
]
def need(ok, message):
    if not ok:
        raise ValueError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
def load(path, name):
    raw = path.read_bytes()
    mod = types.ModuleType(name); mod.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), mod.__dict__)
    return mod
def copy_sources(repository, root):
    rows = {}
    for relative in [*[str(PACKAGE/name) for name in CORE_FILES], *DEPENDENCIES]:
        old = repository / relative
        new = root / relative
        new.parent.mkdir(parents=True, exist_ok=True)
        with new.open("xb") as stream:
            stream.write(old.read_bytes())
        new.chmod(0o644)
        need(new.read_bytes() == old.read_bytes() and new.stat().st_ino != old.stat().st_ino,
             "complete independent source copies")
        rows[relative] = dict(bytes=new.stat().st_size, sha256=sha(new.read_bytes()))
    return rows
def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "-I -S -B")
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new controls root")
    output.mkdir(parents=True)
    source = args.source.read_bytes()
    source_before = dict(bytes=len(source), sha256=sha(source))
    original = {str(PACKAGE/name):(repository/PACKAGE/name).read_bytes() for name in CORE_FILES}
    original.update({name:(repository/name).read_bytes() for name in DEPENDENCIES})
    rows = []
    def prepare(name):
        directory = output / name
        directory.mkdir()
        inventory = copy_sources(repository, directory / "repository")
        reader = load(directory / "repository" / PACKAGE / "check_source.py", "source_controls_"+name.replace("-", "_"))
        return directory, reader, inventory
    directory, reader, inventory = prepare("positive-complete-private-copy")
    bound = reader.Inputs()
    callback, derivation = reader.checked_callback(bound)
    canonical, proof = callback.verify(source, bound.bind)
    need(proof["functions"] == 3485 and proof["canonical_functions"] == 800
         and proof["all_68_original_numerical_bodies_byte_identical"] is True
         and sha(canonical) == reader.CANONICAL, "entire production callback on independent files")
    bound.recheck()
    (directory/"complete-proof.json").write_bytes(encoded(proof))
    rows.append(dict(name=directory.name, expected="ACCEPT_COMPLETE_TEXTUAL_SOURCE_ONLY", accepted=True,
        source_files=inventory, inputs=bound.records, complete_proof_sha256=sha(encoded(proof))))
    mutations = [
        "changed-candidate-byte", "truncated-candidate", "changed-canonical-byte",
        "changed-parser-byte", "changed-core-manifest", "changed-callback-byte",
        "changed-inverse-offset", "hardlinked-original", "symlinked-original",
        "same-bytes-new-inode-after-binding",
    ]
    for name in mutations:
        directory, reader, inventory = prepare(name)
        local = directory / "repository"
        request = source
        expected_rejection = None
        bound = reader.Inputs()
        mutation = dict(name=name)
        if name == "changed-candidate-byte":
            request = source[:-1] + b" "
            mutation.update(before=source_before, after=dict(bytes=len(request), sha256=sha(request)))
        elif name == "truncated-candidate":
            request = source[:-1]
            mutation.update(before=source_before, after=dict(bytes=len(request), sha256=sha(request)))
        else:
            relative = {
                "changed-canonical-byte":"tools/current_runtime/source/runtime.hepta",
                "changed-parser-byte":"tests/common2019_sum_f32_v1/source_binding.py",
                "changed-core-manifest":"tests/common2019_sum_f32_v1/source-delta.json",
                "changed-callback-byte":str(PACKAGE/"source_inverse.py"),
                "changed-inverse-offset":str(PACKAGE/"source-inverse-edits.json"),
                "hardlinked-original":"tools/current_runtime/source/runtime.hepta",
                "symlinked-original":"tools/current_runtime/source/runtime.hepta",
                "same-bytes-new-inode-after-binding":"tools/current_runtime/source/runtime.hepta",
            }[name]
            target = local / relative
            before = target.read_bytes()
            mutation.update(path=relative, before=dict(bytes=len(before), sha256=sha(before)))
            if name == "changed-core-manifest":
                value = json.loads(before)
                key = next(iter(value["unchanged_numerical_core"]))
                value["unchanged_numerical_core"][key] = "0"*64
                target.write_bytes(encoded(value))
            elif name == "changed-inverse-offset":
                value = json.loads(before);value["edits"][0]["offset"] += 1
                target.write_bytes(encoded(value))
            elif name == "hardlinked-original":
                os.link(target, directory/"additional-link")
            elif name == "symlinked-original":
                stored = directory/"original-canonical.hepta"
                target.rename(stored); target.symlink_to(stored)
            elif name == "same-bytes-new-inode-after-binding":
                bound.bind(target, sha(before))
                temp = target.with_name("replacement.hepta")
                temp.write_bytes(before);temp.chmod(0o644);temp.replace(target)
            else:
                target.write_bytes(before + b"\n")
            after = target.read_bytes()
            mutation["after"] = dict(bytes=len(after), sha256=sha(after),
                mode=target.lstat().st_mode, links=target.lstat().st_nlink)
        try:
            callback, derivation = reader.checked_callback(bound)
            callback.verify(request, bound.bind)
            bound.recheck()
        except ValueError as error:
            expected_rejection = str(error)
        need(expected_rejection is not None, "production rejects entire mutated source/custody: "+name)
        result = dict(name=name, expected="REJECT", rejected=True, reason=expected_rejection,
            mutation=mutation, original_source_files=inventory, inputs=bound.records)
        (directory/"result.json").write_bytes(encoded(result))
        rows.append(result)
    need(args.source.read_bytes() == source
         and all((repository/name).read_bytes() == raw for name,raw in original.items()), "all shared original source files unchanged")
    report = dict(schema="heptatorch.f64-factory3485.source-inverse-controls.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE_ADMISSION_CONTROLS_ONLY", accepted=1, rejected=10,
        source=source_before, controls=rows, shared_sources_unchanged=True,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original33_source_gates_passed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    (output/"report.json").write_bytes(encoded(report))
    print(json.dumps({key:report[key] for key in ("status","accepted","rejected","native_executed")}, sort_keys=True), flush=True)
if __name__ == "__main__":
    main()
