"""Preserve every existing parser-v2 subprocess result without rerunning it."""
import gzip
import hashlib
import json
import stat
import zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RUN=ROOT/"execution-v1"
DEST=ROOT/"repository/reports/portable_f64_factory3485_parse_cache_v2/actual-v1"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();after=path.lstat()
    assert len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in FIELDS)
    return raw,{k:getattr(before,k) for k in FIELDS}
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw
    return pin(raw)
assert not DEST.exists()
DEST.mkdir(parents=True,mode=0o755)
selected=[("execute.py",ROOT/"execute.py"),("preserve.py",Path(__file__))]
for path in sorted(RUN.rglob("*")):
    assert not path.is_symlink()
    if path.is_file():selected.append((path.relative_to(RUN).as_posix(),path))
records={}
for name,path in selected:
    raw,physical=read(path)
    packed=raw
    compressed=name in ("controls/actual/report.json","trace/actual/report.json")
    if compressed:
        packed=gzip.compress(raw,compresslevel=9,mtime=0)
        decoder=zlib.decompressobj(31)
        restored=decoder.decompress(packed)+decoder.flush()
        assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==raw
        name+=".gz"
    records[name]=dict(original_path=str(path),original_physical_identity=physical,
                      original=pin(raw),stored=save(DEST/name,packed),
                      full_original_bytes_preserved=True,
                      full_gzip_crc_eof_and_original_byte_comparison=compressed)
for row in records.values():
    raw,physical=read(Path(row["original_path"]))
    assert pin(raw)==row["original"] and physical==row["original_physical_identity"]
terminal=json.loads((RUN/"terminal.json").read_bytes())
controls=json.loads((RUN/"controls/actual/report.json").read_bytes())
trace=json.loads((RUN/"trace/actual/report.json").read_bytes())
assert len(terminal["stages"])==4 and all(r["terminal"]["returncode"]==0 and
    r["terminal"]["stdout_eof"] and r["terminal"]["stderr_eof"] and not r["terminal"]["timed_out"]
    for r in terminal["stages"])
assert (len(controls["differential_cases"]),controls["accepted"],controls["rejected"])==(702,560,142)
assert (len(controls["additional_controls"]),len(controls["source_and_api_rejections"]))==(22,17)
assert (len(trace["full_trace_cases"]),len(trace["additional_positive_sanity"]),
        len(trace["additional_rejection_controls"]))==(142,2,8)
assert all(r["original"]==r["derived_miss"]==r["derived_hit"] for r in trace["full_trace_cases"])
index=dict(schema="heptatorch.noalias3485.parser-v2-complete-original-evidence.v1",
    status="PASS_COMPLETE_EXISTING_PARSER_V2_SOURCE_AND_TRACE_EVIDENCE_PRESERVATION",
    records=records,original_cases=702,original_accepted=560,original_rejected=142,
    original_additional=22,original_source_api_rejections=17,
    complete_trace_cases=142,additional_trace_positive=2,additional_trace_rejections=8,
    new_control_execution=False,full_reader_executed=False,compiler_executed=False,
    native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False)
save(DEST/"index.json",(json.dumps(index,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=index["status"],archived_files=len(records)+1,
    reports={key:dict(original=value["original"],stored=value["stored"])
             for key,value in records.items() if key.endswith(".gz")}),sort_keys=True))
