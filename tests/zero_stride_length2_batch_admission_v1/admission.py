"""Read-only admission of complete native batches left by failed original workers.

This module never executes native code, Torch, a pure numerical replay, or a seal.
An admitted batch still requires the unchanged gate and ReplaySession under the
new recovery coordinator's complete before/after build and reference custody.
The old worker's failure and missing post-binding remain failures.
"""
import collections
import hashlib
import io
import math
from pathlib import Path
import sys
import tarfile

SUPPORT_SHA = "068b5f842b2294710b7728db23fcb1e6999c5681f9dc302d65bb1262a4367397"
REPLAY_SHA = "c505636e26328c1adcfe24b5932560101ab82b7fe00a7cf5bd295ce8f8fbe1b2"
EVIDENCE_SHA = "3d9e0048dc0c5416efa9882a83d5c6a8e2898d43b43391ce807d02307af3087a"
SOURCE_SHA = "59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE_SHA = "8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
OBSERVATIONS_SHA = "208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff"
OLD_WORKERS = 8
BATCH_FIELDS = {
    "schema", "status", "batch", "child", "files", "actual_reference_lines",
    "native_seconds", "pure_replay_seconds",
    "original_capture_and_ReplaySession_unmodified",
    "all_original_Owner_release_predicates_used", "all_raw_files_consumed",
    "actual_gradient_words_compared", "native_input_storage_bytes_and_versions_unchanged",
    "native_noAD_seed_and_export_metadata_checked_separately",
    "native_batch_executed", "pure_replay_spawned_children",
}
PREDICATES = (
    "original_capture_and_ReplaySession_unmodified",
    "all_original_Owner_release_predicates_used", "all_raw_files_consumed",
    "actual_gradient_words_compared", "native_input_storage_bytes_and_versions_unchanged",
    "native_noAD_seed_and_export_metadata_checked_separately", "native_batch_executed",
)
FINAL_FIELDS = {
    "batch_index", "case_indices", "cases", "actual_counts", "frames",
    "owner_observations", "ordered_events", "all_cases_passed",
}


def _context(B, R, producer_files, parallel_admission):
    B.need(__debug__ and sys.flags.isolated and sys.flags.no_site
           and sys.dont_write_bytecode and not sys.flags.optimize,
           "isolated unchanged recovery admission")
    B.need(B.identity(Path(B.__file__))["sha256"] == SUPPORT_SHA
           and B.identity(Path(R.__file__))["sha256"] == REPLAY_SHA
           and B.identity(Path(R.E.__file__))["sha256"] == EVIDENCE_SHA,
           "whole original boundary, ReplaySession and evidence modules")
    B.need(B.SOURCE_SHA == SOURCE_SHA and B.NATIVE_SHA == NATIVE_SHA
           and B.OBSERVATIONS_SHA == OBSERVATIONS_SHA, "fixed actual image and fresh reference")
    producer = Path(B.__file__).resolve(strict=True).parent.parent
    B.need(type(producer_files) is dict and producer_files, "complete original producer inventory")
    for name, pin in producer_files.items():
        path = R.E.inside(producer, name)
        B.need(B.identity(path) == pin, "complete unchanged staged source: " + name)
    B.need(R.E.file_census(producer) == set(producer_files),
           "all original staged producer files without omissions or extras")
    own = B.own_inventory()
    B.need({name: producer_files["boundary/" + name] for name in own} == own,
           "all five original f735 boundary files")
    B.need(type(parallel_admission) is dict
           and parallel_admission["original_live_sha256"]
               == parallel_admission["inverse_live_sha256"] == own["live.py"]["sha256"]
           and parallel_admission["frozen_boundary_files"] == own
           and parallel_admission["exact_reversible_substitutions"] == 10
           and all(parallel_admission[name] is True for name in (
               "only_main_scheduling_and_provenance_changed",
               "original_gate_and_all_numerical_Owner_replay_predicates_unmodified",
               "original_full_before_and_after_build_and_reference_binding_unmodified")),
           "original complete scheduling admission supplied by pinned W.adapt")
    B.need("torch" not in sys.modules, "admission imports no Torch")
    return producer


def _batch(B, batch, lines):
    B.need(type(batch) is dict
           and set(batch) == {"index", "name", "dtype", "layout", "indices"}
           and type(batch["index"]) is int and 0 <= batch["index"] < 484
           and type(lines) is list and len(lines) == 29920, "complete original plan and reference")
    index = batch["index"]
    start = (index // 22) * 1360 + (index % 22) * 64
    count = min(64, 1360 - (index % 22) * 64)
    B.need(batch["name"] == "batch-" + str(index).zfill(6)
           and batch["indices"] == list(range(start, start + count)),
           "exact unmodified 22-batch-per1360 original partition")
    result = {}
    for i in batch["indices"]:
        raw = lines[i]
        B.need(type(raw) is bytes and raw.endswith(b"\n") and raw != b"\n",
               "one complete unchanged original reference row")
        row = B.document(raw)
        B.need(row["index"] == i and row["dtype"] == batch["dtype"]
               and row["layout"]["id"] == batch["layout"], "original dtype/layout/case identity")
        result[i] = row
    return result


def _assignment(index):
    return dict(worker_id=(index - 1) % OLD_WORKERS, workers=OLD_WORKERS,
                formula="batch.index > 0 and (batch.index - 1) % workers == worker_id",
                first_batch_excluded=True, total_cases=29920, total_batches=484)


def _optional_seal(B, R, record, batch, report_path, files, input_path,
                   producer_files, parallel_admission, child):
    """Missing or partial redundant seals do not replace complete raw admission."""
    name = batch["name"]
    cp_path = record / "checkpoints" / (name + ".json")
    archive_path = record / "sealed" / (name + ".tar.gz")
    manifest_path = record / "manifests" / (name + ".json")
    result = dict(checkpoint_present=cp_path.exists(), archive_present=archive_path.exists(),
                  manifest_present=manifest_path.exists(), original_worker_requalified=False,
                  complete_original_seal_verified=False, needs_new_seal=True)
    try:
        B.need(cp_path.is_file() and archive_path.is_file() and manifest_path.is_file(),
               "original checkpoint/seal incomplete; new seal required")
        cp = B.document(B.read(cp_path))
        B.need(cp["status"] == "PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
               and cp["batch"] == batch and cp["producer_files"] == producer_files
               and cp["source_sha256"] == SOURCE_SHA and cp["native_sha256"] == NATIVE_SHA
               and cp["reference_observations"] == dict(bytes=182408746, sha256=OBSERVATIONS_SHA)
               and cp["batch_report"] == "reports/" + name + ".json"
               and cp["batch_report_identity"] == B.identity(report_path)
               and cp["actual_counts"] == child["final"]["actual_counts"]
               and cp["frames"] == child["frames"]
               and cp["owner_observations"] == child["owner_observations"]
               and cp["owner_objects"] == child["owner_objects"],
               "complete exact old checkpoint fields")
        if batch["index"] > 0:
            B.need(cp["parallel_assignment"] == _assignment(batch["index"])
                   and cp["parallel_adapter"] == parallel_admission,
                   "original checkpoint worker and complete scheduling derivation")
        archive = cp["archive"]
        B.need(archive["file"] == "sealed/" + name + ".tar.gz"
               and archive["manifest"] == "manifests/" + name + ".json"
               and archive["manifest_identity"] == B.identity(manifest_path),
               "fixed old checkpoint/seal paths")
        raw = B.read(archive_path)
        B.need(dict(bytes=len(raw), sha256=B.sha(raw))
               == {key: archive[key] for key in ("bytes", "sha256")}
               and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                   == archive["git_blob_sha1"], "entire original sealed bytes and Git object")
        expected = dict(files)
        for path in (input_path, report_path):
            expected[str(path.relative_to(record))] = B.file_record(path)
        members = B.document(B.read(manifest_path))
        B.need(members == expected and archive["files"] == len(members)
               and archive["uncompressed_bytes"] == sum(pin["bytes"] for pin in members.values()),
               "complete original seal member census")
        expected[str(manifest_path.relative_to(record))] = B.file_record(manifest_path)
        seen = set()
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
            for member in tar:
                B.need(member.isfile() and member.name in expected and member.name not in seen,
                       "all and only unique regular original sealed members")
                pin = expected[member.name]
                stream = tar.extractfile(member)
                digest = hashlib.sha256(); count = 0
                for block in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(block); count += len(block)
                B.need(count == member.size == pin["bytes"] and digest.hexdigest() == pin["sha256"]
                       and member.mode == pin["mode"], "entire decompressed original seal member")
                seen.add(member.name)
        B.need(seen == set(expected), "complete exact original sealed member population")
        result.update(complete_original_seal_verified=True, needs_new_seal=True,
                      checkpoint=B.identity(cp_path), archive=B.identity(archive_path),
                      manifest=B.identity(manifest_path))
    except Exception as error:
        result.update(reason_type=type(error).__name__, reason=str(error))
        for key, path in (("checkpoint", cp_path), ("archive", archive_path), ("manifest", manifest_path)):
            if path.is_file():
                try: result[key] = B.identity(path)
                except Exception as failed:
                    result[key + "_read_error"] = dict(type=type(failed).__name__, message=str(failed))
    return result


def admit(record, batch, *, boundary, replay, producer_files,
          parallel_admission, reference_lines):
    """Return a complete native candidate or an explicit fresh-run requirement.

    The coordinator supplies freshly bound complete reference_lines, the exact
    unchanged inner producer inventory, and the original pinned W.adapt admission.
    It retains the failed old worker authority separately and must freshly execute
    the unchanged gate through ReplaySession even when an old checkpoint exists.
    """
    B, R = boundary, replay
    producer = _context(B, R, producer_files, parallel_admission)
    expected_rows = _batch(B, batch, reference_lines)
    root = Path(record).absolute()
    result = dict(schema="heptatorch.boundary215.recovery-admission.v1",
                  batch=batch, original_record=str(root), native_executed=False,
                  pure_numerical_replay_executed=False, original_worker_requalified=False,
                  new_complete_build_reference_custody_required=True)
    remembered = dict(R.E.FILES); R.E.FILES.clear()
    try:
        B.need(root.resolve(strict=True) == root and root.is_dir(), "ordinary original record root")
        name = batch["name"]; report_path = root / "reports" / (name + ".json")
        input_path = root / "inputs" / (name + ".jsonl")
        report_identity = B.identity(report_path)
        report = B.document(B.read(report_path))
        keys = BATCH_FIELDS | ({"parallel_assignment", "parallel_adapter"} if batch["index"] else set())
        B.need(type(report) is dict and set(report) == keys
               and report["schema"] == "heptatorch.length2-boundary215.complete-batch.v1"
               and report["status"] == "PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
               and report["batch"] == batch and all(report[key] is True for key in PREDICATES)
               and type(report["pure_replay_spawned_children"]) is int
               and report["pure_replay_spawned_children"] == 0,
               "whole successful original batch report and every frozen predicate")
        for key in ("native_seconds", "pure_replay_seconds"):
            B.need(type(report[key]) in (int, float) and math.isfinite(report[key]) and report[key] >= 0,
                   "finite original measured duration")
        if batch["index"]:
            assignment = _assignment(batch["index"])
            B.need(root.parent.name == "worker-" + str(assignment["worker_id"])
                   and report["parallel_assignment"] == assignment
                   and report["parallel_adapter"] == parallel_admission,
                   "exact original worker partition and complete frozen adapter")
        raw = B.read(input_path)
        B.need(raw == b"".join(reference_lines[i] for i in batch["indices"])
               and report["actual_reference_lines"] == B.identity(input_path),
               "complete original unchanged reference rows actually supplied to native")
        child, files = report["child"], report["files"]
        B.need(type(files) is dict and files, "complete original raw file census")
        B.need(child["name"] == child["path"] == name and child["geometry_index"] == batch["index"],
               "one complete child at the exact original batch index")
        session = R.ReplaySession(root, child, files, NATIVE_SHA)
        expected_files = {name + "/" + p for p in R.PRINCIPAL}
        expected_files.update(name + "/" + item["file"] for item in session.objects.values())
        B.need(set(files) == expected_files, "all six principals and all unique Owner CAS objects only")
        for relative, pin in files.items():
            R.E.validate_file_record(pin)
            path = R.E.inside(root, relative)
            B.need(B.file_record(path) == pin, "entire unchanged original physical file record")
            actual = R.E.file_digest(path, pin["sha256"])
            R.E.compare_file_record(actual, pin)
        for key, item in session.objects.items():
            path = R.E.inside(root / name, item["file"])
            R.E.decode_gzip(path, item["bytes"], key, item["compressed_bytes"],
                            item["compressed_sha256"], 64 << 20)
        final = child["final"]; count = len(batch["indices"])
        B.need(type(final) is dict and set(final) == FINAL_FIELDS
               and final["all_cases_passed"] is True and final["batch_index"] == batch["index"]
               and final["case_indices"] == batch["indices"]
               and [item["index"] for item in final["cases"]] == batch["indices"]
               and final["frames"] == child["frames"] == 15 * count
               and final["owner_observations"] == child["owner_observations"] == 52 * count
               and final["ordered_events"] == 67 * count, "whole original batch terminal and exact case denominators")
        totals = collections.Counter()
        for item in final["cases"]:
            i = item["index"]; line = reference_lines[i]; ref = expected_rows[i]
            B.need(item["reference_raw_identity"] == dict(bytes=len(line), sha256=B.sha(line))
                   and item["actual_gradient_sha256"]
                       == B.sha(bytes.fromhex(ref["outputs"]["gradient"]["logical_raw"]))
                   and item["frames"] == 15 and item["owners"] == 52 and item["events"] == 67
                   and item["full_reference_words_and_input_preservation"] is True
                   and item["complete_Owner_rollback_and_reclamation"] is True,
                   "each actual case retains full reference bytes and successful Owner/release predicates")
            totals.update(item["counts"])
        B.need(dict(totals) == final["actual_counts"], "all original per-case counters")
        optional = _optional_seal(B, R, root, batch, report_path, files, input_path,
                                  producer_files, parallel_admission, child)
        B.need(B.identity(report_path) == report_identity
               and B.read(input_path) == raw
               and all(B.file_record(R.E.inside(root, name)) == pin for name, pin in files.items()),
               "all original complete report, input and raw files unchanged during admission")
        B.need(all(B.identity(R.E.inside(producer, name)) == pin for name, pin in producer_files.items())
               and "torch" not in sys.modules, "all admitted source bytes unchanged")
        result.update(kind="REPLAY_EXISTING_COMPLETE_NATIVE_BATCH",
                      reason="Whole original batch report, actual exit/EOF transport, six principals, every Owner CAS and reference row are complete; new full pure replay is still required.",
                      original_batch_report=report, child=child, files=files,
                      input_path=str(input_path), input_identity=B.identity(input_path),
                      original_batch_report_path=str(report_path),
                      original_batch_report_identity=report_identity, optional_checkpoint_seal=optional,
                      original_native_transport=session.transport,
                      all_complete_raw_files_verified=len(files))
    except Exception as error:
        result.update(kind="FRESH_NATIVE_REQUIRED", reason_type=type(error).__name__, reason=str(error),
                      partial_native_session_reused=False, old_evidence_mutated=False)
    finally:
        R.E.FILES.clear(); R.E.FILES.update(remembered)
    return result
