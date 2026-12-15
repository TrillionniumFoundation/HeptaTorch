#!/usr/bin/env python3
"""Repeat original F32 qualification and every saved complete Owner frame check."""
import argparse
from collections import OrderedDict
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission
import f32

ORIGINAL = "fbf7fb0eef2d0436cce8a0ba01113b8ae5bede307c2c059dbf6ef722c6514b61"


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = admission.read(path, expected)
        row = admission.identity(raw)
        admission.need(self.rows.setdefault(str(path), row) == row, "bound original input remains unchanged")
        return raw


def qualifier(profile):
    path = profile.repository / "tests/current_runtime_admission.py"
    raw = admission.read(path, ORIGINAL)
    before = b'''_profile_path = Path(__file__).resolve().parents[1] / "tools/current_runtime/qualification.py"
_profile_spec = importlib.util.spec_from_file_location("current_runtime_report_profile", _profile_path)
current_profile = importlib.util.module_from_spec(_profile_spec)
_profile_spec.loader.exec_module(current_profile)'''
    after = b"current_profile = INTEGRATED_PROFILE"
    edits = [(before, after, 1, "bind the exact2322 report identity without changing numerical assertions")]
    before = b"    profile = load('current_runtime_historical_profile', directory / 'profile.py')"
    after = (b"    inputs.bind(directory / 'profile.py', INTEGRATED_PROFILE.config['original_profiles']['historical'])\n"
             b"    profile = INTEGRATED_HISTORICAL_PROFILE")
    edits.append((before, after, 1, "use the same completely inverted source-only raw-frame identity profile"))
    before = b"    cat_transition = report['source_transition']"
    after = (b"    source800, integrated_inverse = INTEGRATED_PROFILE.restore_800(\n"
             b"        inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)\n"
             b"    transition2322 = report['source_transition']\n"
             b"    require(transition2322['schema'] == 'heptatorch.integrated2322.original-f32-source-proof.v1'\n"
             b"            and transition2322['whole_inverse_exact'] is True\n"
             b"            and transition2322['source_sha256'] == SOURCE\n"
             b"            and transition2322['runtime_qualification_transferred'] is False\n"
             b"            and transition2322['integrated_to_original800'] == integrated_inverse,\n"
             b"            'repeat the entire new2322-to-original800 source inverse')\n"
             b"    cat_transition = transition2322['original800_source_transition']")
    edits.append((before, after, 1, "prepend a freshly recomputed source inverse and retain every original proof below"))
    edits.append((b"outer.restore_source(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)",
                  b"outer.restore_source(source800, inputs.bind)", 1,
                  "feed the actual reconstructed800 bytes into the unchanged original inverse"))
    edits.append((b"require(FUNCTIONS == 800 and UNITS == 15 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,",
                  b"require(FUNCTIONS == 2322 and UNITS == 42 and sha(source800) == ORIGINAL800_SOURCE\n"
                  b"            and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,", 1,
                  "separate new build count from the complete historical source subject"))
    edits.append((b"and cat_transition['source_sha256'] == SOURCE",
                  b"and cat_transition['source_sha256'] == ORIGINAL800_SOURCE", 1,
                  "keep historical proof tied to original800 instead of mislabelling the2322 source"))
    derived, proof = admission.edited(raw, edits, allowed_functions={"historical_reader", "qualify_f32"})
    profile.retain("f32-final-qualifier.py", derived)
    profile.retain("f32-final-qualifier-inverse.json", (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode())
    sys.path.insert(0, str(profile.repository / "tests"))
    result = admission.module(derived, path, "integrated2322_original_f32_final_qualifier",
        dict(INTEGRATED_PROFILE=profile, INTEGRATED_HISTORICAL_PROFILE=sys.modules["profile"],
             ORIGINAL800_SOURCE=admission.ANCESTOR))
    return result, proof


def complete_owner_replay(directory, reader, profile, inputs):
    support = sys.modules["fusion_support"]
    native, native_support, adapter = support.load_reader(reader)
    observer, owner, owner_proof = adapter.make_observer(profile.repository, inputs, admission.SOURCE, admission.IMAGE)
    history = support.load(profile.repository / "tests/current_runtime_historical/run.py", "f32_complete_owner_raw_reader")
    transport_paths = sorted(directory.rglob("transport.json"))
    admission.need(len(transport_paths) == 33, "every original native child, including the two preserved refusal failures")
    rows, totals = [], dict(sessions=0, frames=0, complete_owner_files=0, owner_logical_bytes=0,
                           endpoint_checks=0, ordinary_error_rollbacks=0)
    for transport_path in transport_paths:
        folder = transport_path.parent.parent
        transport = json.loads(inputs.bind(transport_path))
        requests_path, responses_path = folder / "raw/requests.frames.bin", folder / "raw/responses.frames.bin"
        inputs.bind(requests_path)
        inputs.bind(responses_path)
        requests = history.frames(requests_path, b"HTOWNR01")
        responses = history.frames(responses_path, b"HTOWNS01")
        journal = [json.loads(line) for line in inputs.bind(folder / "owner-frames.jsonl").splitlines()]
        admission.need(len(requests) == len(responses) == len(journal) == transport["frames"], "every complete frame row")
        blobs = transport["owner_blobs"]
        expected_paths = set()
        for digest, row in blobs.items():
            expected = "complete-owner/" + digest + ".bin.xz"
            admission.need(row["sha256"] == digest and row["path"] == expected,
                           "exact content-addressed complete Owner member")
            expected_paths.add(expected)
        observed_paths = {str(p.relative_to(folder)) for p in (folder / "complete-owner").iterdir()}
        admission.need(observed_paths == expected_paths, "all complete Owner files, no missing or extra originals")
        seen, cache = set(), OrderedDict()

        def endpoint(ref):
            digest = ref["sha256"]
            admission.need(digest in blobs and "error" not in ref, "complete successfully observed Owner endpoint")
            key = (digest, ref["pointer"])
            if key in cache:
                cache.move_to_end(key)
                raw, snapshot, summary = cache[key]
            else:
                entry = blobs[digest]
                path = folder / entry["path"]
                packed = inputs.bind(path, entry["compressed_sha256"])
                admission.need(len(packed) == entry["compressed_bytes"]
                               and stat.S_IMODE(path.stat().st_mode) == entry["mode"], "complete original compressed bytes/mode")
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                raw = decoder.decompress(packed)
                admission.need(decoder.eof and not decoder.unused_data and len(raw) == entry["bytes"]
                               and admission.sha(raw) == digest, "whole Owner payload, XZ EOF and checksum")
                snapshot = owner.decode_owner(raw, ref["pointer"])
                summary = owner.verify_snapshot(snapshot)
                cache[key] = (raw, snapshot, summary)
                if len(cache) > 8:
                    cache.popitem(last=False)
            admission.need(ref["length"] == len(raw) and ref["verified_summary"] == summary,
                           "repeat every original84-word Owner snapshot assertion")
            seen.add(digest)
            totals["endpoint_checks"] += 1
            return raw, snapshot

        for index, (request, response, row) in enumerate(zip(requests, responses, journal), 1):
            admission.need(request[:8] == b"HTORCH03", "original exact request magic")
            count, declared, reserved = struct.unpack_from("<3Q", request, 8)
            admission.need(declared == len(request) and reserved == 0 and 32 + count * 64 <= len(request),
                           "complete original request structure")
            commands = [list(struct.unpack_from("<8Q", request, 32 + i * 64)) for i in range(count)]
            status, records = history.parse_response(response)
            admission.need(row["frame"] == index and row["commands"] == commands
                           and row["request_sha256"] == admission.sha(request)
                           and row["response_sha256"] == admission.sha(response)
                           and row["frame_status"] == status and row["record_count"] == len(records),
                           "independent raw request/response/journal join")
            before_raw, before = endpoint(row["before"])
            after_raw, after = endpoint(row["after"])
            checked = owner.verify_frame_boundary(before, after, commands, status, records, request,
                                                 before_raw=before_raw, after_raw=after_raw)
            admission.need(checked == row["checks"] and "observer_error" not in row,
                           "repeat the entire original frame Owner predicate exactly")
            totals["ordinary_error_rollbacks"] += int(checked["ordinary_error_rollback"])
        admission.need(seen == set(blobs), "every saved complete Owner payload was actually decoded and checked")
        facts = dict(path=str(folder.relative_to(directory)), frames=len(journal), owner_files=len(blobs),
                     owner_logical_bytes=sum(x["bytes"] for x in blobs.values()))
        rows.append(facts)
        totals["sessions"] += 1
        totals["frames"] += facts["frames"]
        totals["complete_owner_files"] += facts["owner_files"]
        totals["owner_logical_bytes"] += facts["owner_logical_bytes"]
    return dict(counts=totals, sessions=rows, original_owner_predicates_modified=False,
                all_original_numeric_case_execution_results_qualified_separately=True,
                new_tensor_arithmetic_or_expected_values_calculated=False,
                original_full_transition_recomputed_flag_preserved=True, observer_source_proof=owner_proof)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "native-directory", "reader-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    inputs, result = Inputs(), dict(status="RUNNING", native_executed=False, torch_executed=False)
    code = 1
    try:
        directory = args.native_directory.resolve(strict=True)
        census = {str(p.relative_to(directory)): admission.identity(inputs.bind(p))
                  for p in sorted(directory.rglob("*")) if p.is_file()}
        inputs.bind(__file__)
        driver, profile = f32.setup(args.admission_config)
        final, derivation = qualifier(profile)
        built = profile.admit_build(profile.build_directory, inputs.bind)
        report = json.loads(inputs.bind(directory / "report.json"))
        for path, pin in report["inputs"].items():
            raw = inputs.bind(Path(path), pin["sha256"])
            admission.need(len(raw) == pin["bytes"], "all original report inputs remain complete")
        build_sha = admission.sha(inputs.bind(profile.build_directory / "build.json"))
        counts = final.qualify_f32(report, profile.repository, profile.build_directory, build_sha, directory, inputs)
        owner = complete_owner_replay(directory, args.reader_directory.resolve(strict=True), profile, inputs)
        admission.need(owner["counts"]["frames"] == report["frames"] == 8194,
                       "complete original frame population in both qualification and Owner replay")
        for path, expected in list(inputs.rows.items()):
            admission.need(admission.identity(inputs.bind(Path(path), expected["sha256"])) == expected,
                           "every full input remains unchanged after replay")
        after = {str(p.relative_to(directory)): admission.identity(admission.read(p))
                 for p in sorted(directory.rglob("*")) if p.is_file()}
        admission.need(after == census, "complete original evidence census and bytes unchanged")
        result.update(status="PASS_COMPLETE_ORIGINAL_F32_17_2322_QUALIFICATION_AND_OWNER_REPLAY",
                      qualification=counts, complete_owner_replay=owner, complete_native_files=len(census),
                      complete_native_bytes=sum(x["bytes"] for x in census.values()),
                      original_census_sha256=admission.sha((json.dumps(census, sort_keys=True, separators=(",", ":")) + "\n").encode()),
                      source_sha256=admission.SOURCE, native_sha256=admission.IMAGE,
                      inputs_unchanged=True, source_derivation=derivation, original_reports_modified=False,
                      previous_PASS_transferred=False, default_runtime_promotion_qualified=False,
                      all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
        code = 0
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["inputs"] = inputs.rows
    (args.output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k in ("status", "qualification", "complete_native_files", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
