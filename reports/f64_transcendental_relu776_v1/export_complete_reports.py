import gzip,hashlib,json
from pathlib import Path
root=Path("/data/heptatorch-26f138-f64trans2448-relu776-v1")
out=root/"publication-v1";out.mkdir(exist_ok=False)
names={"qualification-complete.json":root/"actual-v1/report.json","native-complete.json":root/"actual-v1/native/report.json","pure-complete.json":root/"actual-v1/pure/report.json","source-stage-complete.json":root/"source-stage.json"}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
rows=[]
for name,path in names.items():
 raw=path.read_bytes();doc=json.loads(raw)
 packed=gzip.compress(raw,compresslevel=9,mtime=0)
 assert gzip.decompress(packed)==raw
 output=out/(name+".gz")
 with output.open("xb") as f:f.write(packed)
 rows.append(dict(name=name,path=str(output),original_path=str(path),raw=pin(raw),gzip=pin(packed),status=doc["status"]))
before=(root/"actual-v1/complete-build-before.json").read_bytes()
after=(root/"actual-v1/complete-build-after.json").read_bytes()
assert before==after
q=json.loads(names["qualification-complete.json"].read_bytes())
pure=json.loads(names["pure-complete.json"].read_bytes())
actual=json.loads(names["native-complete.json"].read_bytes())
assert q["status"]=="PASS_EXACT2448_TYPEDRELU776_UNARY15_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY"
assert pure["status"]=="PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_EXACT2448"
assert actual["status"]=="PASS" and actual["cases"]==776 and actual["failures"]==[]
assert q["counts"]==pure["original_qualifier_result"]
assert q["private_before_after_equal"] is True and q["all_inputs_unchanged"] is True
snapshot=dict(q)
for k in ("inputs","stages"):snapshot.pop(k,None)
snapshot.update(schema="heptatorch.f64-2448.relu776.full-report-publication.v1",entire_native_report=rows[1],entire_pure_report=rows[2],complete_raw_json_files_gzipped=rows,complete_original_reports_read=True,whole_before_after_build_bytes_equal=True,original_files_modified=False,full_raw_owner_archive_preserved_remotely=False)
(out/"qualification-index.json").write_text(json.dumps(snapshot,sort_keys=True,indent=2)+"\n")
(out/"report-transfer.json").write_text(json.dumps(dict(schema="heptatorch.f64-2448.relu776.complete-report-transfer.v1",files=rows,original_full_source_and_native_reports_unchanged=True),sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=q["status"],files=rows,index=dict(path=str(out/"qualification-index.json"),**pin((out/"qualification-index.json").read_bytes())),complete_files_read=pure["complete_files_read"],complete_owner_archives=pure["complete_captured_Owner_archives"],complete_owner_logical_bytes=pure["complete_captured_Owner_logical_bytes"])),flush=True)
