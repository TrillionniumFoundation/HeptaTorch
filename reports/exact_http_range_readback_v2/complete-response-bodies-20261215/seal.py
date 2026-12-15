import hashlib,json,stat,sys
from pathlib import Path
p=json.loads(sys.stdin.read());assert sys.orig_argv[-1]==p["code"]
root=Path("/home/qian-qi/heptatorch-1b03-range-readback-publication-v1");root.mkdir(exist_ok=False)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)
 return raw
blob=read("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/raw-publication-v2/parts/part-000316.xzpart")
assert identity(blob)==dict(bytes=6291456,sha256="66fc73d60d3de5bd2f87f54e45e1db2e2f717d8f1b485327499d98142cb7c521")
assert hashlib.sha1(b"blob "+str(len(blob)).encode()+b"\0"+blob).hexdigest()=="fd93cf5ce57935d9789326f486aee8634b026429"
origin=dict(commit="aa9439aecb8cf88140d953d547928a1697423813",path="reports/exact_api_blob_recovery_v2/connector-blob316-20261215/part-000316.xzpart",git_blob_sha1="fd93cf5ce57935d9789326f486aee8634b026429",**identity(blob))
rows=[];files=[]
for scope,directory in (("original_scope","/home/qian-qi/heptatorch-1b03-f64-evidence-v1/connector-raw-readback316-v1"),("generic_v2","/home/qian-qi/heptatorch-1b03-exact-http-range-readback-v2/actual-blob316-v1")):
 d=Path(directory);report_raw=read(d/"report.json");report=json.loads(report_raw);result=report["result"]if scope=="original_scope"else report["files"][0]
 assert result["status"]=="PASS_WHOLE_REMOTE_BLOB"and len(result["chunks"])==12
 assert read(result["downloaded"])==blob
 expected={d/"requests/0000/report.json"}
 for chunk in result["chunks"]:
  receipt_path=Path(chunk["receipt"]);stem=receipt_path.with_suffix("");body_path=stem.with_suffix(".body");request_path=stem.with_suffix(".request.json")
  body=read(body_path);receipt_raw=read(receipt_path);request_raw=read(request_path);receipt=json.loads(receipt_raw)
  assert receipt["success"]is True and receipt["status_code"]==206 and chunk["success"]is True and chunk["attempt"]==0
  assert len(body)==524288 and identity(body)=={k:chunk[k]for k in("bytes","sha256")}and body==blob[chunk["offset"]:chunk["offset"]+len(body)]
  expected.update((receipt_path,body_path,request_path))
  rows.append(dict(scope=scope,source_body=str(body_path),body=identity(body),byte_offset=chunk["offset"],reconstruct_from=origin,full_actual_body_compared_equal=True,request=dict(source=str(request_path),raw_utf8=request_raw.decode(),**identity(request_raw)),receipt=dict(source=str(receipt_path),raw_utf8=receipt_raw.decode(),**identity(receipt_raw))))
 assert {x for x in(d/"requests/0000").iterdir()}==expected
 files.append(dict(scope=scope,source=str(d/"report.json"),raw_utf8=report_raw.decode(),**identity(report_raw)))
 (root/(scope+"-report.json")).write_bytes(report_raw)
for name,raw in p["sdk"].items():(root/name).write_text(raw)
report=dict(status="PASS_COMPLETE_24_RESPONSE_BODIES_EXACT_PUBLISHED_BLOB_SLICES",response_count=len(rows),response_bytes=sum(x["body"]["bytes"]for x in rows),published_original=origin,original_files_not_removed=True,all_requests_and_receipts_retained_verbatim=True,every_body_full_byte_compared=True,old_failed_attempts_relabelled=False,numeric_qualification_claimed=False,rows=rows)
(root/"complete-response-evidence.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");(root/"seal.py").write_text(p["code"])
result={f.name:identity(f.read_bytes())for f in root.iterdir()if f.is_file()}
(root/"manifest.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],files=result),sort_keys=True))
