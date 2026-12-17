#!/usr/bin/env python3
"""Read the complete original ABI pair against the executed workspace32 producer."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "basis/original-pair.py"
ORIGINAL_SHA = "1ed39e618b2cfeb1e263416a72792c503c3d1431973de857266cef590a24cd15"
EDITS = HERE / "pair-edits.json"
EDITS_SHA = "be8fbce69224c643c43e202fbad6d7976298cdf7c44b667a925a6c73b54c496b"


def forbid_execution(event, args):
    if event in {"subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp",
                 "os.fork", "os.forkpty", "os.exec", "pty.spawn"}:
        raise RuntimeError("pure original pair reader forbids process execution: " + event)
    if event == "import" and args and isinstance(args[0], str):
        if args[0] == "torch" or args[0].startswith("torch."):
            raise RuntimeError("pure original pair reader forbids Torch")


if __name__ == "__main__":
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError("real isolated assertion-enabled zero-process pair reader")
    sys.addaudithook(forbid_execution)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original, specification = ORIGINAL.read_bytes(), EDITS.read_bytes()
    if identity(original)["sha256"] != ORIGINAL_SHA or identity(specification)["sha256"] != EDITS_SHA:
        raise ValueError("complete frozen original reader and exact source adaptation")
    table = json.loads(specification)
    if identity(original) != table["original"]:
        raise ValueError("entire original reader identity")
    source = original
    for edit in table["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        if not before or not after or source.count(before) != edit["count"] or after in source:
            raise ValueError("exact counted complete reader derivation: " + edit["purpose"])
        source = source.replace(before, after)
    inverse = source
    for edit in reversed(table["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        if inverse.count(after) != edit["count"]:
            raise ValueError("exact counted complete reader inverse: " + edit["purpose"])
        inverse = inverse.replace(after, before)
    if inverse != original or identity(source) != table["derived"]:
        raise ValueError("whole original pure reader recovered byte for byte")
    definitions = lambda raw: {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                              if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    before, after = definitions(original), definitions(source)
    if before.keys() != after.keys() or [n for n in before if before[n] != after[n]] != ["bind_pair"]:
        raise ValueError("all complete original process, file, ELF, argument and stream helpers unchanged")
    if ORIGINAL.read_bytes() != original or EDITS.read_bytes() != specification:
        raise ValueError("all complete derivation inputs unchanged")
    return source, dict(schema="heptatorch.generator131.workspace32.pair-source-inverse.v1",
        original=identity(original), derived=identity(source), edits=identity(specification),
        complete_original_source_inverse=True, changed_functions=["bind_pair"],
        all_original_complete_process_and_stream_predicates_retained=True,
        original_ten_processes_per_build=True, original54_files_per_build=True,
        all53_nonreport_artifact_pairs_required=True,
        original_inputs=422, added_build_inputs=3, total_build_input_files=425,
        original_application_startup_and_ABI_signatures_unchanged=True,
        original_bootstrap_workspace_bytes=16777216, tool_workspace_bytes=33554432,
        input_bytes=33554432, application_image_limit=16777216,
        native_executed_by_reader=False, ABI59_qualification_transferred=False,
        previous_failed_link_reclassified=False, full_pytorch_rewrite_complete=False)


_source, _proof = derive()
_namespace = dict(__name__="generator131_workspace32_complete_original_pair_reader",
    __file__=str(ORIGINAL), _PAIR_ORIGINAL=ORIGINAL,
    _PAIR_ORIGINAL_SHA=ORIGINAL_SHA, _PAIR_WRAPPER=Path(__file__).resolve(),
    _PAIR_WRAPPER_SHA=identity(Path(__file__).read_bytes())["sha256"],
    _PAIR_EDITS=EDITS, _PAIR_EDITS_SHA=EDITS_SHA, _PAIR_DERIVATION=_proof)
exec(compile(_source, str(HERE / "derived-original-pair.py"), "exec",
             dont_inherit=True, optimize=0), _namespace)
for _key, _value in _namespace.items():
    if not _key.startswith("_"):
        globals()[_key] = _value

if __name__ == "__main__":
    raise SystemExit(main())
