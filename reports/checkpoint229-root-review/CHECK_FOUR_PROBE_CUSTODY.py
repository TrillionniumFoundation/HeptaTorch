"""Read the complete original four-probe archive; execute none of its programs."""
import base64, hashlib, io, json, resource, signal, struct, time, zipfile, zlib
from pathlib import Path
ROOT = Path("/workspace/library-files/heptatorch-execution-cp175/root-cp229-custody-review")
resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
signal.alarm(15)
start, cpu = time.monotonic(), time.process_time()
def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()}
t = json.loads((ROOT / "FOUR_PROBE_TRANSPORT.json").read_bytes())
archive = base64.b64decode(t["data_base64"], validate=True)
assert pin(archive) == t["archive"]
originals = {}
with zipfile.ZipFile(io.BytesIO(archive)) as source:
    infos = source.infolist()
    assert len(infos) == t["member_count"] == 24
    assert len({i.filename for i in infos}) == 24
    census_raw = source.read("COMPLETE_CENSUS.json")
    assert pin(census_raw) == t["census"]
    census = json.loads(census_raw)
    assert len(census) == t["payload_count"] == 23
    expected = {r["path"]: {k:r[k] for k in ("bytes","sha256","git_blob_sha")} for r in census}
    assert len(expected) == 23
    expected["COMPLETE_CENSUS.json"] = t["census"]
    assert set(expected) == {i.filename for i in infos}
    for info in infos:
        assert info.compress_type == zipfile.ZIP_DEFLATED and not info.flag_bits
        raw = source.read(info)
        assert pin(raw) == expected[info.filename]
        at = info.header_offset
        assert archive[at:at+4] == b"PK\x03\x04"
        name_len, extra_len = struct.unpack_from("<HH", archive, at+26)
        data_at = at + 30 + name_len + extra_len
        compressed = archive[data_at:data_at+info.compress_size]
        decoder = zlib.decompressobj(-15)
        again = decoder.decompress(compressed, info.file_size+1)
        assert again == raw and decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
        assert zlib.crc32(raw) & 0xffffffff == info.CRC
        originals[info.filename] = raw
report_raw = originals["function-diagnostic-v1/REPORT.json"]
assert pin(report_raw)["sha256"] == "f5ee3340fcb150b5ec7daa36bb8a9f1e34811c0a793fd4289001070c8b5429a1"
report = json.loads(report_raw)
assert report["case_count"] == 4 and len(report["successes"]) == 3
assert report["refusals"] == ["adagrad_public_state_bind_v1"]
terminal_raw = originals["function-diagnostic-process-v1/TERMINAL.json"]
terminal = json.loads(terminal_raw)
assert terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
result = {"schema":"heptatorch.root.original-four-probe-complete-custody.v1",
          "status":"PASS_ALL24_MEMBERS_AND23_ORIGINALS",
          "archive":pin(archive),"original_census":pin(census_raw),
          "original_report":pin(report_raw),"original_outer_terminal":pin(terminal_raw),
          "members": [{"path":n, **pin(v)} for n,v in sorted(originals.items())],
          "all_CRC_DEFLATE_EOF_SHA256_and_Git_bytes_equal": True,
          "all_three_original_successful_ELF_objects_preserved": True,
          "original_result":"3 compile successes / one state_bind exit2",
          "native_reexecuted":False,"physical_observations_kept_in_original_raw_census":True,
          "CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,
          "limits":{"CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456}}
assert result["CPU_seconds"] <= 10 and result["wall_seconds"] <= 15
(ROOT / "FOUR_PROBE_ARCHIVE_REVIEW.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
signal.alarm(0)
print(json.dumps({k:result[k] for k in ("status","archive","original_report","original_outer_terminal","CPU_seconds","wall_seconds")},sort_keys=True))
