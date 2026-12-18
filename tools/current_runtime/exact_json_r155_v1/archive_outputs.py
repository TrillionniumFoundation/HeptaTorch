#!/usr/bin/env python3
"""Archive both exact-json acceptance outputs without rerunning any checker."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:
        raise ValueError(message)
root=Path(sys.argv[1])
report_raw=(root/"report.json").read_bytes()
report=json.loads(report_raw)
need(report["status"]=="PASS_EXACT_JSON_AND_COMPLETE_REFERENCE_PRETTY_ROUNDTRIP","completed exact-json acceptance")
files=[]
for name,key in (("reference-pretty.json","reference_pretty_plus_LF"),("reference-compact.json","reference_compact")):
    source=root/name
    raw=source.read_bytes()
    need(pin(raw)==report[key],"whole completed output")
    compressed=gzip.compress(raw,compresslevel=9,mtime=0)
    need(gzip.decompress(compressed)==raw,"entire compressed output roundtrip")
    transport=base64.b64encode(compressed)+b"\n"
    output=root/(name+".gz.base64")
    need(not output.exists(),"new complete output transport")
    output.write_bytes(transport)
    reread=output.read_bytes()
    need(reread==transport and gzip.decompress(base64.b64decode(reread[:-1],validate=True))==raw,"whole materialized transport readback")
    need(source.read_bytes()==raw,"completed source output unchanged")
    files.append(dict(name=name,original=pin(raw),gzip=pin(compressed),transport_name=output.name,transport=pin(transport),whole_roundtrip=True))
need((root/"report.json").read_bytes()==report_raw,"completed acceptance report unchanged")
manifest=dict(schema="heptatorch.exact-json.complete-output-archive.r155.v1",status="PASS_BOTH_COMPLETE_JSON_OUTPUTS_LOSSLESSLY_ARCHIVED",acceptance_report=pin(report_raw),files=files,original_project_files_modified=False,reference_or_native_or_Torch_or_observer_executed=False)
encoded=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
(root/"output-archive.json").write_bytes(encoded)
print(json.dumps(dict(status=manifest["status"],manifest=pin(encoded),files=files),sort_keys=True),flush=True)
