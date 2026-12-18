"""Append a complete source-domain certificate after each old Owner verifier.

Only the two outer successful returns are wrapped. All original equations run
first and their exact original return object is preserved. Nested helper returns
are untouched. This module never reads a native process or modifies an Owner.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
OWNER_SHA = "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4"


def need(value, message):
    if not value:
        raise ValueError("complete resource Owner certificate: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def return_edits(raw):
    text = raw.decode()
    tree = ast.parse(raw)
    roots = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "verify_snapshot"]
    need(len(roots) == 1, "one original complete Owner verifier")
    returns = []
    def visit(node, root=False):
        if not root and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            return
        if isinstance(node, ast.Return):
            returns.append(node)
        for child in ast.iter_child_nodes(node):
            visit(child)
    visit(roots[0], True)
    need(len(returns) == 2 and all(node.value is not None for node in returns),
         "both original complete-success returns, including empty Owner")
    edits = []
    for node in returns:
        before = ast.get_source_segment(text, node)
        expression = ast.get_source_segment(text, node.value)
        after = "return _resource7_source_domain(snapshot, (" + expression + "))"
        need(text.count(before) == 1 and after not in text, "one exact outer successful return")
        edits.append(("complete original Owner domain after success", before, after, 1))
    current = text
    for _, before, after, count in edits:
        current = current.replace(before, after, count)
    inverse = current
    for _, before, after, count in reversed(edits):
        need(inverse.count(after) == count, "unique complete verifier inverse")
        inverse = inverse.replace(after, before, count)
    need(inverse.encode() == raw, "entire original Owner file remains recoverable")
    return edits


class Recorder:
    def __init__(self, output, bind, source, native):
        self.path = Path(output) / "complete-owner-domain.jsonl"
        need(not self.path.exists(), "new full per-success Owner journal")
        self.path.write_bytes(b"")
        self.count = 0
        self.source, self.native = source, native
        self.digest = hashlib.sha256()
        path = HERE / "resource/resource_owner_domain.py"
        raw = bind(path, OWNER_SHA)
        need(sha(raw) == OWNER_SHA, "entire independent original domain predicate")
        module = types.ModuleType("_I64_resource_owner_domain_certificate")
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        self.module = module
        self.bind = bind
        self.module_path = path

    def check(self, snapshot, original_result):
        need(snapshot["source_sha256"] == self.source and snapshot["native_sha256"] == self.native,
             "certificate for this actual complete source and native image")
        proof = self.module.certify_owner_domain(snapshot)
        need(proof["original_complete_owner_verification_separately_required"] is True,
             "the certificate does not replace the old verifier")
        row = dict(sequence=self.count + 1, certificate=proof,
                   original_complete_verifier_result_sha256=sha(encoded(original_result)),
                   original_return_object_preserved=True)
        raw = encoded(row)
        with self.path.open("ab") as stream:
            written = stream.write(raw)
            stream.flush()
        need(written == len(raw), "entire per-success certificate appended")
        self.digest.update(raw)
        self.count += 1
        return original_result

    def finish(self):
        raw = self.bind(self.path)
        need(sha(raw) == self.digest.hexdigest() and len(raw.splitlines()) == self.count,
             "all successful Owner certificates, without a missing final row")
        need(sha(self.bind(self.module_path, OWNER_SHA)) == OWNER_SHA,
             "complete domain predicate unchanged after every state")
        return dict(schema="heptatorch.resource7.complete-observed-domain-journal.v1",
            path=str(self.path), bytes=len(raw), sha256=sha(raw), certificates=self.count,
            original_verify_snapshot_returns_wrapped=2, nested_returns_modified=False,
            original_equations_modified=False, original_return_objects_preserved=True,
            domain_predicate=dict(path=str(self.module_path), bytes=6005, sha256=OWNER_SHA),
            source_sha256=self.source, native_sha256=self.native)


def validate_journal(report, bind, source, native, prepare_only, output):
    need(report["schema"] == "heptatorch.resource7.complete-observed-domain-journal.v1"
         and report["source_sha256"] == source and report["native_sha256"] == native
         and report["original_verify_snapshot_returns_wrapped"] == 2
         and report["nested_returns_modified"] is False
         and report["original_equations_modified"] is False
         and report["original_return_objects_preserved"] is True,
         "whole original verifier and this actual image")
    predicate = report["domain_predicate"]
    need(predicate["sha256"] == OWNER_SHA and predicate["bytes"] == 6005
         and Path(predicate["path"]) == HERE / "resource/resource_owner_domain.py",
         "actual fixed complete domain predicate")
    need(len(bind(Path(predicate["path"]), OWNER_SHA)) == 6005, "whole domain predicate read back")
    path = Path(report["path"])
    need(path == Path(output) / "complete-owner-domain.jsonl", "the exact original worker output journal")
    raw = bind(path, report["sha256"])
    need(len(raw) == report["bytes"] and (not raw or raw.endswith(b"\n")),
         "entire physical per-success journal including final newline")
    rows = raw.splitlines()
    need(len(rows) == report["certificates"] and (len(rows) == 0 if prepare_only else len(rows) > 0),
         "actual preparation or complete numerical Owner journal")
    all_raw_hashes = []
    for index, line in enumerate(rows, 1):
        row = json.loads(line)
        need(row["sequence"] == index and row["original_return_object_preserved"] is True,
             "every successful original verifier invocation in order")
        proof = row["certificate"]
        need(proof["status"] == "PASS_COMPLETE_OBSERVED_ORIGINAL_RESOURCE_AUDIT_DOMAIN"
             and proof["source_sha256"] == source and proof["native_sha256"] == native
             and proof["original_complete_owner_verification_separately_required"] is True
             and proof["original_owner_assertions_modified"] is False
             and proof["native_qualification_transferred"] is False
             and proof["observed_graph81"] is False
             and set(proof["observed_dtype_domain"]) <= {0,1,2,3}
             and set(proof["observed_rank_domain"]) <= set(range(5))
             and set(proof["observed_public_domain"]) <= {0,1}
             and proof["maximum_relative_byte_offset"] <= 1 << 30,
             "every complete original observed domain certificate")
        if proof["empty"]:
            need(proof["original_owner_bytes"] == 0 and proof["tables_examined"] == 0
                 and proof["rows_examined"] == 0 and proof["descriptors_examined"] == 0
                 and proof["original_owner_full_sha256"] == sha(b""), "entire empty Owner certificate")
        else:
            need(proof["tables_examined"] == 8 and proof["rows_examined"] > 0
                 and set(proof["all_complete_table_sha256"]) == {str(k) for k in range(1,9)}
                 and set(proof["tensor_saved_census"]) == {"1", "5"}
                 and proof["empty_offsets_checked_explicitly"] is True,
                 "all original table slots and both ordinary-offset domains")
            for census in proof["tensor_saved_census"].values():
                need(census["rows_examined"] * 8 == proof["rows_examined"]
                     and census["live_count"] + census["dead_count"] == census["rows_examined"]
                     and len(census["live_rows"]) == census["live_count"]
                     and census["maximum_offset"] <= 1 << 30
                     and census["large_or_high_bit_encoded_offset_count"] == 0,
                     "all live and dead Tensor/Saved slots")
        all_raw_hashes.append(proof["original_owner_full_sha256"])
    return dict(status="PASS_COMPLETE_ORIGINAL_OWNER_DOMAIN_JOURNAL",
                certificates=len(rows), journal_sha256=sha(raw),
                complete_original_raw_owner_hash_sequence_sha256=sha(encoded(all_raw_hashes)),
                original_verifier_and_raw_transport_checks_still_required=True)
