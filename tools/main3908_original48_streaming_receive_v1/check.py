"""Compile all fixed receiver inputs and verify the exact original selection; no archive access."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    here = Path(__file__).resolve(strict=True).parent
    lock_raw = (here / "source-lock.json").read_bytes()
    assert hashlib.sha256(lock_raw).hexdigest() == args.source_lock_sha256
    lock = json.loads(lock_raw)
    raw = (here / "receive.py").read_bytes()
    assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == lock["files"]["receive.py"]
    spec = importlib.util.spec_from_file_location("fixed1071_checked_receive", here / "receive.py")
    C = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(here / "receive.py"), "exec", dont_inherit=True, optimize=0), C.__dict__)
    checked_lock, checked, sources = C.inputs(args.source_lock_sha256)
    assert checked_lock == lock_raw and checked == lock
    S = C.load_module("stream_archive.py", sources["stream_archive.py"])
    T = C.load_module("transport.py", sources["transport.py"])
    D = C.load_module("original_download.py", sources["original_download.py"])
    manifest, selection = C.original_selection(D, S, T, D.parse_json(sources["contract.json"]), sources)
    expected = selection["complete_ordered_originals"]
    intervals, files = [], []
    for row in expected:
        size = row["identity"]["bytes"]
        ranges = [(start, min(start+675000, size)) for start in range(0, size, 675000)] or [(0,0)]
        assert len(ranges) == row["complete_raw_part_count"]
        assert ranges[0][0] == 0 and ranges[-1][1] == size
        assert all(a <= b <= a+675000 and (i == 0 or ranges[i-1][1] == a)
                   for i, (a,b) in enumerate(ranges))
        files.append(dict(path=row["path"], identity=row["identity"], parts=len(ranges)))
        intervals.extend((row["path"],a,b) for a,b in ranges)
    assert len(files) == 1071 and len(intervals) == 1301
    assert T.DATA_RAW_ALLOCATION + 2 * T.RAW_PART == T.MAX_SELECTED == 67108864
    assert T.DATA_ALLOCATION + T.INDEX_ALLOCATION + T.DELIVERY_ALLOCATION == T.MAX_ENCODED == 4194304
    assert T.MAX_FILES - 2 == 254 and T.RAW_PART <= T.MAX_STREAM == 1048576
    assert sum(r["identity"]["bytes"] for r in expected) == 231463063
    assert len(expected[:672]) == 672 and all(r["kind"] == "original-case-file" for r in expected[:672])
    assert sum(r["identity"]["bytes"] for r in expected[:672]) == 58477200
    assert not any(r["kind"] == "original-case-file" for r in expected[672:])
    rejected = []
    for original in selection["complete_fixed_oversized_originals"]:
        T.original_allowed(S, selection, selection["complete_original_manifest"], original)
        for field in ("path", "bytes", "sha256", "mode"):
            wrong = dict(original, identity=dict(original["identity"]))
            if field == "path":
                wrong["path"] += ".wrong"
            elif field == "bytes":
                wrong["identity"]["bytes"] += 1
            elif field == "sha256":
                wrong["identity"]["sha256"] = "0"*64
            else:
                wrong["mode"] ^= 1
            try:
                T.original_allowed(S, selection, selection["complete_original_manifest"], wrong)
            except ValueError as error:
                rejected.append(dict(path=original["path"], changed_field=field, exception=str(error)))
            else:
                raise AssertionError("unfixed oversized original accepted")
    assert len(rejected) == 8
    result = dict(status="PASS_ACTUAL_CPYTHON_COMPLETE_FIXED1071_SOURCE_AND_SELECTION_ONLY",
        complete_source_lock=S.identity(lock_raw), complete_sources={n:S.identity(v) for n,v in sources.items()},
        manifest_files=4467, original_files=1071, original_bytes=231463063,
        arbitrary_byte_parts=1301, priority_case_files=672, priority_case_bytes=58477200,
        complete_file_partition_census=files, exact_oversize_metadata_refusals=rejected,
        all_Python_sources_compiled=True, original_ZIP_or_TAR_read=False, original_payload_received=False,
        archived_code_executed=False, native_or_Torch_executed=False,
        original16MiB_global_predicate_passed=False, native_or_application_qualified=False)
    output = args.output.absolute()
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    assert output.parent == temp / "hia-main3908-original48-streaming-receive" and output.name.startswith("checks")
    assert not output.exists()
    output.mkdir(parents=True)
    pin,_=S.write_json(output/"source-result.json",result,16777216)
    print(json.dumps(dict(status=result["status"], complete_report=pin,
                         original_files=1071, arbitrary_byte_parts=1301, metadata_refusals=8,
                         original_ZIP_or_TAR_read=False),sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
