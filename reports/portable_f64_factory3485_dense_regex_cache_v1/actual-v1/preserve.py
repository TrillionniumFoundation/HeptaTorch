"""Archive complete already-finished finite evidence; never rerun a parser."""
import gzip
import hashlib
import json
import stat
import zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RUN=ROOT/"execution-v1"
REPO=ROOT/"repository"
DEST=REPO/"reports/portable_f64_factory3485_dense_regex_cache_v1/actual-v1"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    a=path.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644
    raw=path.read_bytes();b=path.lstat()
    assert all(getattr(a,n)==getattr(b,n) for n in FIELDS) and len(raw)==a.st_size
    return raw,{n:getattr(a,n) for n in FIELDS}
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert read(path)[0]==raw
    return pin(raw)
assert not DEST.exists()
DEST.mkdir(parents=True,mode=0o755)
rows={}
selected=[("execute.py",ROOT/"execute.py"),("preserve.py",Path(__file__).resolve())]
selected += [(p.relative_to(RUN).as_posix(),p) for p in sorted(RUN.rglob("*")) if p.is_file()]
assert len({label for label,_ in selected})==len(selected)
for label,path in selected:
    raw,before=read(path)
    if label=="controls/actual/report.json":
        payload=gzip.compress(raw,compresslevel=9,mtime=0)
        saved=label+".gz";dest_pin=save(DEST/saved,payload)
        checker=zlib.decompressobj(31);decoded=checker.decompress(payload)+checker.flush()
        assert checker.eof and not checker.unused_data and not checker.unconsumed_tail
        assert decoded==raw and gzip.decompress(payload)==raw
        method="complete-gzip-original-with-CRC-EOF-and-byte-equality"
    else:
        payload=raw;saved=label;dest_pin=save(DEST/saved,payload)
        method="complete-original-bytes"
    again,after=read(path)
    assert again==raw and before==after
    rows[label]=dict(original_path=str(path),original=pin(raw),physical_before=before,
                    physical_after=after,stored_path=saved,stored=dest_pin,method=method)
terminal=json.loads((RUN/"terminal.json").read_bytes())
assert terminal["status"]=="PASS_SOURCE_AND_FINITE_DENSE_REGEX_CONTROLS_ONLY"
assert len(terminal["stages"])==2 and all(row["terminal"]["returncode"]==0
    and row["terminal"]["stdout_eof"] and row["terminal"]["stderr_eof"]
    and not row["terminal"]["timed_out"] for row in terminal["stages"])
control=json.loads((RUN/"controls/actual/report.json").read_bytes())
assert control["finite_population"]==563 and control["original_accepted"]==531 and control["original_rejected"]==32
assert len(control["complete_original_rejection_traces"])==32
assert len(control["additional_controls"])==16 and len(control["source_and_API_rejections"])==16
assert len(control["original_trace_boundary_counterexamples"])==2
index=dict(schema="heptatorch.noalias3485.dense-regex-finite-evidence-custody.v1",
    status="PASS_COMPLETE_ALREADY_FINISHED_SOURCE_ONLY_EVIDENCE_CUSTODY",
    actual_terminal=terminal,files=rows,original_files_count=len(rows),
    source_only_scope=dict(finite_population=563,original_accepts=531,original_rejects=32,
        complete_rejection_trace_equalities=32,additional_controls=16,source_and_API_rejections=16,
        original_trace_boundary_counterexamples=2),
    complete_originals_preserved=True,full_reader_executed=False,compiler_executed=False,
    native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False)
save(DEST/"index.json",(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
print(json.dumps(dict(status=index["status"],original_files_count=len(rows),
    original_controls=rows["controls/actual/report.json"]["original"],
    compressed_controls=rows["controls/actual/report.json"]["stored"]),sort_keys=True))
