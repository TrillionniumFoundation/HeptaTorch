from pathlib import Path
import base64,gzip,hashlib,json,zlib
ROOT=Path("/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39")
OUT=ROOT/"publication-v1"
OUT.mkdir()
PREFIX="reports/f64_factory3485_original35_v1/source-inverse-v1/"
rows=[]
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def put(path,raw):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(raw)
    rows.append(dict(path=path,**pin(raw),encoding="base64" if path.endswith(".gz")else"utf-8"))
for p in sorted((ROOT/"original/tools/current_runtime/f64_factory3485_original35_v1").iterdir()):
    put("tools/current_runtime/f64_factory3485_original35_v1/"+p.name,p.read_bytes())
put("tests/f64_factory3485_original35_v1/source_inverse_controls.py",(ROOT/"source_inverse_controls.py").read_bytes())
for name in ("comparison-exec-tool.json","comparison-terminal-tool.json","callback-request.json","callback-exec-tool.json","callback-terminal-tool.json","controls-request.json","controls-exec-tool.json","controls-terminal-tool.json","source-comparison.py"):
    put(PREFIX+name,(ROOT/name).read_bytes())
reports=[]
for label,relative in (("complete-source-comparison","comparison-v1/report.json"),("complete-production-callback","actual-callback-v1/report.json"),("complete-controls","controls-v1/report.json"),("complete-private-copy-proof","controls-v1/positive-complete-private-copy/complete-proof.json")):
    raw=(ROOT/relative).read_bytes();compressed=gzip.compress(raw,compresslevel=9,mtime=0)
    reader=zlib.decompressobj(31);decoded=reader.decompress(compressed)+reader.flush()
    assert decoded==raw and reader.eof and not reader.unused_data and not reader.unconsumed_tail
    value=json.loads(decoded)
    put(PREFIX+label+".json.gz",compressed)
    reports.append(dict(name=label,raw=pin(raw),gzip=pin(compressed),status=value.get("status"),whole_bytes_equal=True,complete_gzip_EOF=True,all_fields=json.loads(raw)==value))
manifest=dict(schema="heptatorch.f64-factory3485.source-inverse-report-custody.v1",status="PASS_FOUR_COMPLETE_REPORT_GZIP_READBACKS",reports=reports,original_process_records_retained=True,negative_control_file_trees_included=False,native_or_Torch_executed=False)
put(PREFIX+"complete-report-readback.json",(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode())
(ROOT/"publication-index.json").write_text(json.dumps(rows,indent=2,sort_keys=True)+"\n")
print(json.dumps(dict(files=len(rows),bytes=sum(r["bytes"]for r in rows),compressed_reports=reports),sort_keys=True))
