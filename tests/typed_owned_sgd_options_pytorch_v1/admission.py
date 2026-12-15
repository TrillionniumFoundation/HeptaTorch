#!/usr/bin/env python3
"""Admit the complete public options source inverses and bounded protocol controls."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST_SHA = "712cfd909450017e3d4e425bad71715dfdf16d3522c526e9ddcee3b415672bc7"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "stable complete source")
    return raw

def definitions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique complete top-level definition")
            result[node.name] = b"".join(lines[node.lineno-1:node.end_lineno])
    return result

def invert(original, actual, row):
    need(sha(original) == row["parent_sha256"] and sha(actual) == row["derived_sha256"],
         "complete independently pinned predecessor and current subject")
    derived = original
    for edit in row["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(before != after and derived.count(before) == 1, "unique explicit source change")
        derived = derived.replace(before, after, 1)
    need(derived == actual, "entire actual source equals its declared derivation")
    inverse = actual
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == 1, "unique complete inverse source change")
        inverse = inverse.replace(after, before, 1)
    need(inverse == original, "complete original source recovered byte for byte")
    old, new = definitions(original), definitions(actual)
    for name in row["unchanged_whole_definitions"]:
        need(old[name] == new[name], "unchanged complete original callable: " + name)
    return dict(parent=row["parent"], derived=row["derived"], parent_sha256=sha(original),
                derived_sha256=sha(actual), complete_original_inverse=True,
                unchanged_whole_definitions=row["unchanged_whole_definitions"],
                explicit_edits=len(row["edits"]))

def verify(repository=ROOT):
    repository = Path(repository).resolve(strict=True)
    path = repository / "tests/typed_owned_sgd_options_pytorch_v1/source-edits.json"
    manifest_raw = read(path)
    need(sha(manifest_raw) == MANIFEST_SHA, "complete fixed source adaptation ledger")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.public-options320.complete-source-inverses.v1"
         and len(manifest["subjects"]) == 2, "both whole predecessor inverses")
    pins = {str(path): dict(bytes=len(manifest_raw), sha256=sha(manifest_raw))}
    inverses = []
    for row in manifest["subjects"]:
        files = []
        for relative in (row["parent"], row["derived"]):
            subject = repository / relative
            raw = read(subject)
            compile(raw, str(subject), "exec", dont_inherit=True, optimize=0)
            pins[str(subject)] = dict(bytes=len(raw), sha256=sha(raw))
            files.append(raw)
        inverses.append(invert(*files, row))
    for relative, expected in manifest["inputs"].items():
        subject = repository / relative
        raw = read(subject)
        need(sha(raw) == expected, "complete unchanged original or new input: " + relative)
        compile(raw, str(subject), "exec", dont_inherit=True, optimize=0)
        pins[str(subject)] = dict(bytes=len(raw), sha256=sha(raw))
    for name, expected in pins.items():
        raw = read(Path(name))
        need(dict(bytes=len(raw), sha256=sha(raw)) == expected, "all complete input sources rechecked")
    return dict(status="PASS_COMPLETE_PUBLIC_OPTIONS_SOURCE_INVERSES", inverses=inverses,
                files=pins, source_only=True, native_executed=False, torch_executed=False,
                original_numeric_and_owner_predicates_unchanged=True,
                full_pytorch_rewrite_complete=False)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def response(words, value=0, opcode=72, error=0):
    payload = struct.pack("<8Q", *words)
    return b"HTORSP03" + struct.pack("<3Q", 3, 1, 0) + struct.pack("<4Q", opcode, error, value, len(payload)) + payload

def controls(repository):
    frontend = load(repository / "tools/current_runtime/typed_owned_sgd_options_pytorch_v1/client.py",
                    "public_options_actual_control_frontend")
    rows = []
    handle = (1 << 32) | (4 << 24) | 1
    exact = b"HTORCH03" + struct.pack("<3Q", 1, 96, 0) + struct.pack("<8Q", 72, handle, 1, 0, 0, 0, 0, 0)
    successes = [("success", [1,0,0,0,0,0,0,0], 1)]
    for dtype, maximum, damp in ((5, 0x477fe000, (0xc77fdf01, 0x477fe101)),
                                (6, 0x7f7f0000, (0xff7f0001, 0x7f7f0001))):
        for code in (1, 2, 4):
            successes.append(("dtype%d-code%d" % (dtype, code), [1,1,1,code,2,3,dtype,maximum+1], 0))
        for index, coefficient in enumerate(damp):
            successes.append(("dtype%d-damp-sign%d" % (dtype, index), [1,1,1,3,2,3,dtype,coefficient], 0))
    for name, words, value in successes:
        sent = []
        def exchange(raw):
            need(raw == exact and not sent, "actual one-call public request bytes")
            sent.append(raw)
            return response(words, value)
        error = None
        try:
            result = frontend.OwnedSGDStep(exchange, handle).step()
            need(result is None and value == 1, "only exact success returns None")
        except frontend.OptimizerTransportError:
            raise
        except RuntimeError as caught:
            error = caught
            outcome = getattr(caught, "optimizer_result", None)
            need(value == 0 and outcome is not None and not outcome.success
                 and (outcome.error_code, outcome.group_index, outcome.occurrence_index,
                      outcome.dtype, outcome.coefficient_bits) == tuple(words[3:]),
                 "entire original exception metadata retained")
            need(str(caught) == "value cannot be converted to type " +
                 {5:"c10::Half",6:"c10::BFloat16"}[words[6]] + " without overflow",
                 "exact supported public RuntimeError")
        need(len(sent) == 1 and (error is None) == bool(value), "one actual synthetic transport call")
        rows.append(dict(name=name, positive=True, passed=True))
    def refused(name, action, expected=ValueError):
        caught = None
        try:
            action()
        except expected as error:
            caught = error
        need(caught is not None, "declared malformed input refused: " + name)
        rows.append(dict(name=name, negative=True, passed=True,
                         exception=type(caught).__name__, message=str(caught)))
    for value in (0, -1, 1 << 64, True, "1"):
        refused("invalid-handle-" + repr(value),
                lambda value=value: frontend.OwnedSGDStep(lambda raw: b"", value))
    refused("noncallable-transport", lambda: frontend.OwnedSGDStep(None, handle), TypeError)
    valid_words = [1,1,1,3,2,3,5,0xc77fdf01]
    for name, index, value in (("payload-version",0,2), ("exception-outcome",1,0),
        ("exception-kind",2,2), ("unknown-code",3,9), ("group-bound",4,1024),
        ("occurrence-bound",5,4096), ("unsupported-dtype",6,3),
        ("coefficient-upper-word",7,1<<32), ("coefficient-nan",7,0x7fc00000),
        ("nonoverflow-dampening",7,0)):
        changed = list(valid_words)
        changed[index] = value
        raw = response(changed)
        refused(name, lambda raw=raw: frontend.decode(raw))
    valid = response(valid_words)
    malformed = (
        ("short-frame", valid[:31]), ("truncated-outcome", valid[:-1]),
        ("trailing-frame-byte", valid+b"\x00"),
        ("bad-magic", b"BADMAGIC"+valid[8:]),
        ("wrong-opcode", response(valid_words, opcode=73)),
        ("record-error", response(valid_words, error=7)),
        ("wrong-header-value", response(valid_words, value=1)),
        ("error-frame-with-record", b"HTORSP03"+struct.pack("<3Q",3,1,7)+valid[32:]),
    )
    for name, raw in malformed:
        refused(name, lambda raw=raw: frontend.decode(raw))
    failed = b"HTORSP03" + struct.pack("<3Q", 3, 0, 7)
    refused("actual-frame-transport-failure", lambda: frontend.OwnedSGDStep(lambda raw: failed, handle).step(),
            frontend.OptimizerTransportError)
    need(len(rows) == 36 and sum(row.get("negative",False) for row in rows) == 25,
         "complete fixed public protocol control census")
    return dict(controls=rows, controls_executed=36, negative_controls=25,
                synthetic_transport_only=True, native_executed=False, torch_executed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    need(not args.output.exists(), "fresh source and protocol controls")
    proof = verify(ROOT)
    result = controls(ROOT)
    need(verify(ROOT) == proof, "complete original and current source identities unchanged")
    result.update(source=proof, status="PASS_PUBLIC_OPTIONS_SOURCE_AND_PROTOCOL_CONTROLS",
                  full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("status","controls_executed","negative_controls")}, sort_keys=True))

if __name__ == "__main__":
    main()
