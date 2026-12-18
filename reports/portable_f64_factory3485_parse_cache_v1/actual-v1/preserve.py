"""Preserve complete existing source-only evidence; do not rerun any child."""
import gzip
import hashlib
import json
import stat
import zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/"repository"
DEST=REPO/"reports/portable_f64_factory3485_parse_cache_v1/actual-v1"
RUN=ROOT/"execution-v1"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    before=path.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();after=path.stat()
    assert all(getattr(before,n)==getattr(after,n) for n in FIELDS) and len(raw)==before.st_size
    return raw,{n:getattr(before,n) for n in FIELDS}
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes()==raw
    return pin(raw)
assert not DEST.exists()
DEST.mkdir(parents=True,mode=0o755)
selected=[("execute.py",ROOT/"execute.py"),("preserve.py",Path(__file__)),
          ("inputs-before.json",RUN/"inputs-before.json"),
          ("inputs-after.json",RUN/"inputs-after.json"),("terminal.json",RUN/"terminal.json")]
for stage in ("source","controls"):
    selected += [(stage+"/"+name,RUN/stage/name) for name in ("request.json","terminal.json","stdout","stderr")]
    selected += [(stage+"/"+name,RUN/stage/"actual"/name) for name in ("join3470.py","guard_relations.py")]
selected.append(("source/report.json",RUN/"source/actual/report.json"))
records={}
for name,path in selected:
    raw,physical=read(path)
    records[name]=dict(original_path=str(path),original_physical_identity=physical,
                      original=pin(raw),stored=save(DEST/name,raw),whole_original_bytes_retained=True)
path=RUN/"controls/actual/report.json";raw,physical=read(path)
packed=gzip.compress(raw,compresslevel=9,mtime=0)
decoder=zlib.decompressobj(31);restored=decoder.decompress(packed)+decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==raw
records["controls/report.json.gz"]=dict(original_path=str(path),original_physical_identity=physical,
    original=pin(raw),stored=save(DEST/"controls/report.json.gz",packed),
    full_gzip_crc_eof_and_original_byte_comparison=True)
for row in records.values():
    raw,physical=read(Path(row["original_path"]))
    assert pin(raw)==row["original"] and physical==row["original_physical_identity"]
source=json.loads((RUN/"source/actual/report.json").read_bytes())
controls=json.loads((RUN/"controls/actual/report.json").read_bytes())
assert source["status"]=="PASS_TWO_FIXED_PURE_PARSER_SOURCE_DERIVATIONS_ONLY"
assert controls["status"]=="PASS_FINITE_ORIGINAL_PARSER_VALUE_ORDER_AND_ACTIVE_GUARD_EQUIVALENCE_ONLY"
index=dict(schema="heptatorch.noalias3485.pure-parser-cache-complete-original-evidence.v1",
    status="PASS_COMPLETE_EXISTING_SOURCE_ONLY_EVIDENCE_PRESERVATION",
    records=records,source_status=source["status"],controls_status=controls["status"],
    differential_cases=len(controls["differential_cases"]),accepted=controls["accepted"],rejected=controls["rejected"],
    additional_controls=len(controls["additional_controls"]),source_and_api_rejections=len(controls["source_and_api_rejections"]),
    new_parser_or_reader_execution=False,compiler_executed=False,native_executed=False,Torch_executed=False,
    performance_qualified=False,runtime_qualified=False)
save(DEST/"index.json",(json.dumps(index,sort_keys=True,indent=2)+"\n").encode())
inventory=[]
for path in sorted(p for p in REPO.rglob("*") if p.is_file()):
    raw=path.read_bytes()
    inventory.append(dict(path=path.relative_to(REPO).as_posix(),**pin(raw)))
save(ROOT/"publication-files.json",(json.dumps(inventory,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=index["status"],files=len(inventory),bytes=sum(r["bytes"] for r in inventory),
                      compressed_controls=pin(packed),original_controls=pin(restored)),sort_keys=True))
