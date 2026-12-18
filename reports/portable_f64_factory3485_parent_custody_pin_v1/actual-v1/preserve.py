"""Archive complete already-executed parent6107 finite evidence."""
import gzip,hashlib,json,stat,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/"repository"
RUN=ROOT/"execution-v1"
DEST=REPO/"reports/portable_f64_factory3485_parent_custody_pin_v1/actual-v1"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
    raw=path.read_bytes();t=path.lstat();assert len(raw)==s.st_size and all(getattr(s,n)==getattr(t,n) for n in FIELDS)
    return raw,{n:getattr(s,n) for n in FIELDS}
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
    return pin(raw)
assert not DEST.exists()
DEST.mkdir(parents=True,mode=0o755)
records,links={},{}
selected=[("execute.py",ROOT/"execute.py"),("preserve.py",Path(__file__))]
for path in sorted(RUN.rglob("*")):
    relative=path.relative_to(RUN).as_posix()
    if path.is_symlink():
        s=path.lstat();links[relative]=dict(target=str(path.readlink()),physical_identity={n:getattr(s,n) for n in FIELDS},
                                         archived_as_metadata_not_recreated=True)
    elif path.is_file():
        selected.append((relative,path))
for relative,path in selected:
    raw,physical=read(path);stored=raw
    if relative=="controls/report.json":
        stored=gzip.compress(raw,compresslevel=9,mtime=0)
        d=zlib.decompressobj(31);plain=d.decompress(stored)+d.flush()
        assert d.eof and not d.unused_data and not d.unconsumed_tail and plain==raw
        relative+=".gz"
    records[relative]=dict(original_path=str(path),original_physical_identity=physical,original=pin(raw),
                           stored=save(DEST/relative,stored),whole_original_bytes_preserved=True)
for row in records.values():
    raw,physical=read(Path(row["original_path"]))
    assert pin(raw)==row["original"] and physical==row["original_physical_identity"]
report=json.loads((RUN/"controls/report.json").read_bytes())
assert (report["accepted_cases"],report["rejected_read_cases"],report["source_mutations_rejected"])==(33,29,4)
index=dict(schema="heptatorch.noalias3485.parent6107-complete-finite-evidence.v1",
    status="PASS_COMPLETE_EXISTING_PARENT6107_SOURCE_AND_CONTROL_EVIDENCE_PRESERVATION",
    records=records,symlink_metadata=links,accepted_cases=33,rejected_read_cases=29,source_mutations_rejected=4,
    full_binding_executed=False,new_control_execution=False,native_executed=False,Torch_executed=False,
    performance_qualified=False)
save(DEST/"index.json",(json.dumps(index,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=index["status"],files=len(records)+1,original_controls=pin((RUN/"controls/report.json").read_bytes()),
                      compressed_controls=pin((DEST/"controls/report.json.gz").read_bytes())),sort_keys=True))
