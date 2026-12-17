"""Capture and independently replay the original R3 ten-body OOM source join.

Every original allocation bound remains in the unchanged recipe. This reader
adds the actual typed-wrapper proof and the complete observed marker graph;
neither proves the OOM numerical recipe by itself. Both original parent readers
must call readback on the complete original case and its physical observations.
"""
import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CASE = "preserve_capacity_oom_recovery"
LABEL = "bounded preserve-OOM setup"
NAMES = {"gradient_workspace_size", "history_prepare_leaf", "gradient_new", "descriptor",
         "typed_descriptor", "descriptor_page", "alloc", "storage_capacity",
         "dview_previous_mark_preserve_targets", "incoming_mark_preserve_targets"}
PINS = {
    "resource_allocation_domain.py": "914a16a9ba75165705b722d691992b0791c20ad93ab34ef32f87f905a5b07af0",
    "resource_mark_owner_binding.py": "b6a0c2bd469cb4de10fd2a83435ad6241b35df02be601cfe103a810dc4284a1f",
}


def need(ok, message):
    if not ok:
        raise ValueError("original R3 complete allocation source binding: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def norm(value):
    return json.loads(json.dumps(value, allow_nan=False))


def encoded(value):
    return (json.dumps(norm(value), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(name, bind):
    path = HERE / name
    raw = bind(path)
    need(sha(raw) == PINS[name], "whole frozen allocation reader: " + name)
    module = types.ModuleType("actual_r3_allocation_" + name.replace(".", "_"))
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(bind(path) == raw, "whole frozen allocation reader unchanged")
    return module


def source_paths():
    return [Path(__file__).resolve()] + [HERE / name for name in (
        "resource_allocation_domain.py", "resource_mark_owner_binding.py", "resource_mark_domain.py",
        "resource_audit_domain.py", "resource-audit-pins.json.gz", "bounded_guard.py", "fe_partition.py")]


def source_census(bind):
    return {str(path): dict(bytes=len(raw), sha256=sha(raw))
            for path in source_paths() for raw in (bind(path),)}


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {row[1].decode(): row[0] for row in rows}
    need(result and len(result) == len(rows), "complete unique actual HIA function population")
    return result


def read(path, bind):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "whole ordinary source or observation file")
    raw = bind(path)
    after = path.stat()
    need(type(raw) is bytes and len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "complete source or evidence unchanged during read")
    return raw


def gzip_read(path, bind, limit):
    raw = read(path, bind)
    with gzip.GzipFile(fileobj=io.BytesIO(raw), mode="rb") as stream:
        data = stream.read(limit + 1)
        need(len(data) <= limit and stream.read(1) == b"", "complete original gzip CRC and EOF")
    return data


def original_mark(case_directory, case_row, raw_owner, snapshot, bind):
    need(case_row["name"] == CASE, "only the original preserve-capacity OOM recipe")
    matches = [row for row in case_row["snapshots"] if row["label"] == LABEL]
    need(len(matches) == 1, "one unchanged original bounded OOM setup observation")
    row = matches[0]
    case_directory = Path(case_directory).resolve(strict=True)
    need(all(type(name) is str and Path(name).name == name and name not in ("", ".", "..")
             for name in (row["snapshot_file"], row["owner"]["path"])),
         "both complete original observations are direct case members")
    snap_raw = gzip_read(case_directory / row["snapshot_file"], bind, 128 << 20)
    observed = json.loads(snap_raw)
    need(sha(snap_raw) == row["snapshot_sha256"] and observed == norm(snapshot),
         "every original marked snapshot field equals the source-loop snapshot")
    need(observed["full_sha256"] == sha(raw_owner) == row["owner"]["sha256"]
         and observed["length"] == len(raw_owner) == row["owner"]["bytes"],
         "original mark, source-loop state and full preserved Owner are identical")
    archive = read(case_directory / row["owner"]["path"], bind)
    need(sha(archive) == row["owner"]["archive_sha256"], "complete original raw Owner archive")
    decoder = lzma.LZMADecompressor()
    value = decoder.decompress(archive, max_length=len(raw_owner) + 1)
    need(value == raw_owner and decoder.eof and decoder.unused_data == b"",
         "every original marked Owner byte and the entire xz CRC/EOF")
    return norm(dict(original_mark=row, whole_marked_snapshot=observed,
                     complete_marked_snapshot_bytes=len(snap_raw), source_state_sha256=sha(raw_owner),
                     whole_mark_and_source_state_equal=True))


def budget_proof(actual, canonical, budget_raw, typed, bind):
    budget = json.loads(budget_raw)
    need(set(budget["source_sha256"]) == NAMES, "all ten unchanged original allocation source obligations")
    for path in typed.source_paths():
        bind(path)
    typed_proof = typed.typed_descriptor(actual, canonical, budget["source_sha256"]["typed_descriptor"])
    rows = []
    for name, pin in budget["source_sha256"].items():
        row = dict(name=name, actual_sha256=sha(actual[name]), original_sha256=pin,
                   actual_bytes=len(actual[name]))
        if name not in ("typed_descriptor", "incoming_mark_preserve_targets"):
            need(row["actual_sha256"] == pin, "whole unchanged original allocation body: " + name)
            row["relation"] = "byte-identical"
        elif name == "typed_descriptor":
            row["relation"] = "complete actual F32 wrapper and entire retained original allocator inverse"
            row["complete_typed_descriptor_proof"] = typed_proof
        else:
            row["relation"] = "complete original marker inverse and every-word observed-graph replay"
            row["complete_observed_marker_readback_required"] = True
        rows.append(row)
    return norm(dict(original_budget_sha256=sha(budget_raw), function_count=10, functions=rows,
                     original_numeric_budget_unchanged=True, no_old_function_bytes_substituted=True))


def match_complete_original_mark(marked, graph):
    original = dict(marked["whole_marked_snapshot"])
    decoded = dict(graph["complete_recomputed_result"]["decoded_snapshot"])
    pointer = original.pop("pointer")
    placeholder = decoded.pop("pointer")
    need(type(pointer) is int and 0 <= pointer < 1 << 64 and placeholder == 0,
         "the original observed host pointer is distinct from the raw-only decoder placeholder")
    need(original == decoded, "every other original marked snapshot field equals fresh complete raw decoding")
    need(marked["original_mark"]["result"] == graph["complete_recomputed_result"]["complete_original_verification"],
         "every field of the original marked verifier result independently reproduces")


def capture(repository, target, actual_source, canonical_source, budget_raw, fixture_raw,
            raw_owner, nodes, snapshot, case_directory, case_row, bind, *,
            original_owner_derivation, owner_directory):
    before = source_census(bind)
    need(sha(actual_source) == SOURCE and sha(canonical_source) == CANONICAL,
         "complete actual2831 and canonical800 source inputs")
    need(sha(raw_owner) == snapshot["full_sha256"] and len(raw_owner) == snapshot["length"],
         "the exact original state.raw and original bounded-setup snapshot")
    original = original_mark(case_directory, case_row, raw_owner, snapshot, bind)
    target = Path(target)
    need(not target.exists(), "new independent complete original allocation observation")
    target.mkdir(parents=True, exist_ok=False)
    actual, canonical = functions(actual_source), functions(canonical_source)
    typed = load("resource_allocation_domain.py", bind)
    budget = budget_proof(actual, canonical, budget_raw, typed, bind)
    marker = load("resource_mark_owner_binding.py", bind)
    for path in marker.source_paths():
        bind(path)
    graph = marker.capture(repository, target / "observed-mark-domain", actual_source, canonical_source,
        budget_raw, fixture_raw, raw_owner, nodes, bind,
        original_owner_derivation=original_owner_derivation, owner_directory=owner_directory)
    need(graph["full_raw_Owner_sha256"] == sha(raw_owner), "the same complete original marked Owner enters graph replay")
    match_complete_original_mark(original, graph)
    bodies = target / "actual-allocation-bodies"
    bodies.mkdir()
    for name in sorted(NAMES):
        (bodies / (name + ".hepta")).write_bytes(actual[name])
    after = source_census(bind)
    need(before == after, "all complete source-loop readers unchanged through capture")
    proof = norm(dict(schema="heptatorch.actual2831.original-r3-complete-allocation-source-join.v1",
        actual_source_sha256=SOURCE, actual_native_sha256=IMAGE, canonical_source_sha256=CANONICAL,
        **budget, original_mark_and_state=original, complete_marker_owner_readback=graph,
        actual_reachable_nodes=sorted(nodes), source_inputs_before=before, source_inputs_after=after,
        actual_original7_numerical_predicates_still_required=True,
        family_trace_required=True, native_executed_by_source_reader=False,
        runtime_qualification_transferred=False, full_original35_qualified=False))
    (target / "proof.json").write_bytes(encoded(proof))
    need(readback(target, bind, case_directory=case_directory, case_row=case_row) == proof,
         "capture and independent source-loop readback agree on every complete field")
    return proof


def readback(directory, bind, *, case_directory, case_row):
    directory = Path(directory).resolve(strict=True)
    expected = {"proof.json", "actual-allocation-bodies", "observed-mark-domain"}
    need({path.name for path in directory.iterdir()} == expected
         and all(not path.is_symlink() for path in directory.iterdir()),
         "complete allocation proof root population")
    proof_raw = read(directory / "proof.json", bind)
    proof = json.loads(proof_raw)
    need(proof["schema"] == "heptatorch.actual2831.original-r3-complete-allocation-source-join.v1"
         and proof["actual_source_sha256"] == SOURCE and proof["actual_native_sha256"] == IMAGE
         and proof["canonical_source_sha256"] == CANONICAL
         and proof["actual_original7_numerical_predicates_still_required"] is True
         and proof["family_trace_required"] is True and proof["native_executed_by_source_reader"] is False
         and proof["runtime_qualification_transferred"] is False and proof["full_original35_qualified"] is False,
         "complete original finite source-only boundary")
    before = source_census(bind)
    need(proof["source_inputs_before"] == proof["source_inputs_after"] == before,
         "the actual complete source-loop producers remain unchanged")
    marker = load("resource_mark_owner_binding.py", bind)
    graph = marker.readback(directory / "observed-mark-domain", bind)
    need(graph == proof["complete_marker_owner_readback"], "every marker and original Owner field is independently recomputed")
    saved = directory / "observed-mark-domain"
    actual_raw = gzip_read(saved / "sources/actual.hepta.gz", bind, 9255978)
    canonical_raw = gzip_read(saved / "sources/canonical.hepta.gz", bind, 2664217)
    need(sha(actual_raw) == SOURCE and sha(canonical_raw) == CANONICAL, "whole captured source subjects")
    actual, canonical = functions(actual_raw), functions(canonical_raw)
    budget_raw = read(saved / "sources/original-r3-budget.json", bind)
    typed = load("resource_allocation_domain.py", bind)
    budget = budget_proof(actual, canonical, budget_raw, typed, bind)
    need(all(proof[key] == value for key,value in budget.items()), "every original ten-body obligation and full typed proof recomputes")
    bodies = directory / "actual-allocation-bodies"
    need({path.name for path in bodies.iterdir()} == {name + ".hepta" for name in NAMES},
         "all ten complete actual allocation bodies, no extras")
    for name in NAMES:
        need(read(bodies / (name + ".hepta"), bind) == actual[name], "whole actual source-bound body: " + name)
    raw = gzip_read(saved / "owner/raw.owner.gz", bind, graph["full_raw_Owner_bytes"])
    marked = original_mark(case_directory, case_row, raw, proof["original_mark_and_state"]["whole_marked_snapshot"], bind)
    match_complete_original_mark(marked, graph)
    need(marked == proof["original_mark_and_state"]
         and proof["actual_reachable_nodes"] == graph["complete_recomputed_result"]["reachable_nodes"],
         "original case observation and exact full graph population are mandatory")
    need(source_census(bind) == before and read(directory / "proof.json", bind) == proof_raw,
         "complete inputs and proof unchanged after independent replay")
    return proof
