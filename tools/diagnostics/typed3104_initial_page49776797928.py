#!/usr/bin/env python3
"""Replay the exact saved typed3104 initial Owner through the complete old and corrected pure readers."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import types
import zipfile

ARTIFACT = dict(id=16987184230, run_id=49776797928,
    head_sha="cc354ba8214478d4925fe34edc7e60f62e03fb49", bytes=397663416,
    sha256="83ea830d938ec20b5b76608064dbfcd21cf17d3305abc631e730ea18156eb085")
OWNER = dict(bytes=305808, sha256="78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a")
BLOCK_BYTES = 65536
FAILURE = "live descriptor page is an Owner-relative address"
SOURCE_PINS = {
    "tests/rankn_views/observer.py": dict(bytes=13429, sha256="8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"),
    "tests/rankn_tensor/observer.py": dict(bytes=6156, sha256="59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"),
}
CORRECTED = dict(bytes=13535, sha256="012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17")
BEFORE = '            need(page & base.TAG, "live descriptor page is an Owner-relative address")\n'
AFTER = ('            if next_node == 1 and page_index == 0 and page == 0 and buffer == 0:\n'
         '                continue\n' + BEFORE)

def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def retained_owner(selected, batch, witness):
    key, length = witness["sha256"], witness["length"]
    need(re.fullmatch("[0-9a-f]{64}", key) and type(length) is int and 0 < length <= 64 << 20,
         "whole original nonempty Owner witness")
    prefix = batch + "owner-cas/"
    manifest = json.loads(selected[prefix + "owners/" + key + ".json"])
    need(manifest["schema"] == "heptatorch.whole-owner-cas.v1"
         and manifest["sha256"] == key and manifest["bytes"] == length
         and manifest["block_bytes"] == BLOCK_BYTES
         and len(manifest["blocks"]) == (length + BLOCK_BYTES - 1) // BLOCK_BYTES,
         "complete physical Owner manifest")
    chunks = []
    for number, digest in enumerate(manifest["blocks"]):
        need(re.fullmatch("[0-9a-f]{64}", digest), "original raw block key")
        raw = gzip.decompress(selected[prefix + "blocks/" + digest + ".gz"])
        need(identity(raw) == dict(bytes=min(BLOCK_BYTES, length - number * BLOCK_BYTES), sha256=digest),
             "complete decompressed Owner block identity")
        chunks.append(raw)
    raw = b"".join(chunks)
    need(identity(raw) == dict(bytes=length, sha256=key), "complete reconstructed Owner identity")
    return raw



def file_identity(path):
    digest, length = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while True:
            raw = stream.read(1 << 20)
            if not raw:
                break
            digest.update(raw)
            length += len(raw)
    return dict(bytes=length, sha256=digest.hexdigest())


def sources(root):
    result = {}
    for name, expected in SOURCE_PINS.items():
        raw = (root / name).read_bytes()
        need(identity(raw) == expected, "whole frozen current reader identity: " + name)
        ast.parse(raw, filename=name)
        result[name] = raw
    return result


def module(raw, path, label):
    value = types.ModuleType(label)
    value.__file__ = str(path)
    exec(compile(raw, str(path) + ":" + label, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


class Selected:
    def __init__(self, archive, prefix, facts):
        self.archive, self.prefix, self.facts = archive, prefix, facts
        self.reads = {}

    def __getitem__(self, name):
        need(name in self.facts, "selected original payload has retained identity")
        path = PurePosixPath(name)
        need(name == str(path) and not path.is_absolute()
             and all(part not in (".", "..") for part in path.parts), "normalized original payload")
        fact = self.facts[name]
        need(type(fact) is dict and set(fact) == {"bytes", "sha256"}
             and type(fact["bytes"]) is int and 0 <= fact["bytes"] <= 1 << 20,
             "bounded complete Owner manifest or block")
        entry = self.archive.getinfo(self.prefix + "selected/" + name)
        need(not entry.is_dir() and entry.file_size == fact["bytes"],
             "entire retained selected member length")
        raw = self.archive.read(entry)
        need(identity(raw) == fact, "entire selected original member identity")
        self.reads[name] = dict(fact)
        return raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh saved-data replay output")
    root = Path(__file__).resolve().parents[2]
    before_sources = sources(root)
    metadata_raw = args.metadata.read_bytes()
    metadata = json.loads(metadata_raw)
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and metadata["expired"] is False
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact official diagnostic artifact identity and producer")
    expected_zip = dict(bytes=ARTIFACT["bytes"], sha256=ARTIFACT["sha256"])
    need(file_identity(args.zip) == expected_zip, "every original diagnostic ZIP byte through EOF")
    with zipfile.ZipFile(args.zip) as archive:
        names = archive.namelist()
        need(len(names) == len(set(names)), "unique complete diagnostic ZIP member names")
        candidates = [name for name in names if name == "diagnosis.json" or name.endswith("/diagnosis.json")]
        need(len(candidates) == 1, "one exact prior complete diagnostic report")
        diagnosis_name = candidates[0]
        prefix = diagnosis_name[:-len("diagnosis.json")]
        diagnosis_raw = archive.read(diagnosis_name)
        diagnosis = json.loads(diagnosis_raw)
        need(diagnosis["schema"] == "heptatorch.typed3104.descriptor-page-original-diagnostic.v1"
             and diagnosis["status"] == "PASS_COMPLETE_ORIGINAL_TYPED3104_PAGE_FAILURE_READBACK"
             and diagnosis["original_artifact"]["run_id"] == 49744537836
             and diagnosis["original_status"] == "FAIL_NATIVE_ACQUIRE2440_TYPED_TRIANGLE3104"
             and diagnosis["original_FAILURE_preserved"] is True
             and diagnosis["original_failure_relabelled"] is False
             and diagnosis["numerical_qualification_granted"] is False,
             "unchanged original failed numerical qualification and prior pure diagnosis")
        need(diagnosis["completed_native_cases"] == diagnosis["completed_native_sessions"] == 0
             and diagnosis["all3104_actual_reference_rows_read"] is True
             and diagnosis["actual_reference_backwards"] == 24832
             and diagnosis["actual_reference_phases"] == 49664
             and diagnosis["full_original_members"] == 67012,
             "exact original full reference census and zero completed native cases")
        failure = json.loads(archive.read(prefix + "failed-capture-full-directory.json"))
        need(failure == diagnosis["original_failure_capture"], "same complete original failure capture")
        witness = failure["witness"]
        need(witness["label"] == "typed-triangle-0000-rank-5-r5-leaf-1:input-allocation:before-late"
             and witness["frame"] == 1 and witness["length"] == OWNER["bytes"]
             and witness["sha256"] == OWNER["sha256"]
             and failure["directory"]["owner"] == OWNER
             and failure["directory"]["next_descriptor"] == 1
             and failure["directory"]["invalid_required_pages"] == [0],
             "one exact actual unused initial descriptor directory")
        facts = json.loads(archive.read(prefix + "selected-member-identities.json"))
        selected = Selected(archive, prefix, facts)
        raw_owner = retained_owner(selected, diagnosis["failure_batch"], witness)
        need(identity(raw_owner) == OWNER, "whole actual failed Owner, without edited input bytes")
        used_payloads = dict(selected.reads)
        for name in used_payloads:
            selected[name]
        need(selected.reads == used_payloads, "every used original CAS member rehashed after reconstruction")

    old = before_sources["tests/rankn_views/observer.py"].decode("utf-8")
    need(old.count(BEFORE) == 1, "one complete old failed predicate")
    corrected = old.replace(BEFORE, AFTER)
    need(corrected.count(AFTER) == 1 and corrected.replace(AFTER, BEFORE) == old,
         "whole reader forward and complete inverse with one exact empty-directory exception")
    need(identity(corrected.encode()) == CORRECTED, "whole corrected reader identity")
    ast.parse(corrected)
    reader_path = root / "tests/rankn_views/observer.py"
    original = module(old, reader_path, "complete_original_saved_owner_replay")
    current = module(corrected, reader_path, "exact_unused_first_page_correction")
    original_error = None
    try:
        original.Memory(raw_owner).population([], [])
    except AssertionError as error:
        original_error = str(error)
    need(original_error == FAILURE, "whole original reader reproduces exact original first-page assertion")
    memory = current.Memory(raw_owner)
    need(memory.q(8) == 1 and memory.q(4096) == memory.q(6144) == 0,
         "exact unused first descriptor page and hold are both absent")
    need(memory.descriptor_pages() == (set(), set()), "zero allocated permanent page pairs")
    need(memory.population([], []) == {},
         "whole corrected empty population, every original row/ownership/resource assertion retained")
    need(identity(raw_owner) == OWNER, "complete physical Owner unmodified by both pure readers")
    need(sources(root) == before_sources, "entire local frozen reader files unchanged after both executions")
    need(args.metadata.read_bytes() == metadata_raw and file_identity(args.zip) == expected_zip,
         "whole official metadata and entire diagnostic archive unchanged after replay")
    result = dict(schema="heptatorch.typed3104.initial-page.actual-owner-replay.v1",
        status="PASS_EXACT_ORIGINAL_INITIAL_OWNER_WITH_FULL_CORRECTED_EMPTY_POPULATION",
        diagnostic_artifact=ARTIFACT, complete_diagnostic_zip=expected_zip,
        original_failed_run=49744537836, original_failed_head="ff8f4c50b3cf43f26aa97c04b1625ac349ba41f7",
        original_status=diagnosis["original_status"], original_failure_reclassified=False,
        actual_owner=OWNER, capture_label=witness["label"], frame=witness["frame"],
        selected_original_payloads=used_payloads, old_reader=SOURCE_PINS["tests/rankn_views/observer.py"],
        unchanged_row_reader=SOURCE_PINS["tests/rankn_tensor/observer.py"], corrected_reader=CORRECTED,
        complete_source_edit=dict(before=BEFORE, after=AFTER, count=1),
        complete_source_forward_and_inverse=True, complete_original_reader_error=original_error,
        complete_corrected_empty_population_passed=True, all_original_population_checks_retained=True,
        whole_owner_unchanged=True, whole_archive_rehashed_before_and_after=True,
        diagnostic_report=identity(diagnosis_raw), official_metadata=identity(metadata_raw),
        current_replay_source=identity(Path(__file__).read_bytes()),
        native_executed=False, Torch_imported=False, archived_code_imported=False,
        new_native_cases=0, new_complete3104_qualification=False,
        numerical_qualification_granted=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "original-failed-owner.bin").write_bytes(raw_owner)
    (args.output / "original-diagnosis.json").write_bytes(diagnosis_raw)
    (args.output / "result.json").write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
