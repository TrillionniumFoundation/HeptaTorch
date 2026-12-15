import hashlib,json,sys,urllib.request,urllib.error
from pathlib import Path
args=json.load(sys.stdin)
out=Path("/data/heptatorch-1b03-originalsum32-zero-byte-remote-supplement-v1");out.mkdir(exist_ok=False)
(out/"producer.py").write_text(args["producer"])
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
original=Path("/data/heptatorch-1b03-originalsum32-remote-readback-v1/report.json")
raw=original.read_bytes()
assert ident(raw)==dict(bytes=87722,sha256="e1da119f2351f7e736149d643d66536af9ac1541ebc965afc97e1a93c8d29f18")
report=json.loads(raw)
assert report["status"]=="PASS_EVERY_REMOTE_SUM32_BLOB_AND_COMPLETE_ARCHIVE" and report["file_count"]==22
commit="011ad2e4377df65e27184d00517a85efd89eaa55"
assert report["commit"]==commit
empty=[r for r in report["files"] if r["bytes"]==0]
assert len(empty)==1
row=empty[0];path="reports/common2019_originalsum32_v1/desktop-complete-raw-20261215/archive-verify.stderr"
assert row["path"]==path and row["chunks"]==[] and row["sha256"]==ident(b"")["sha256"] and row["git_blob_sha1"]==blob(b"")
assert sum(len(r["chunks"]) for r in report["files"])==223
request=dict(url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+commit+"/"+path,method="GET",headers={"Accept-Encoding":"identity","User-Agent":"HeptaTorch-complete-empty-evidence-readback/1"},range_header_omitted=True,expected_bytes=0)
save(out/"request.json",request)
receipts=[];passed=False
for attempt in range(4):
 receipt=dict(attempt=attempt,request=request,success=False);body=b""
 try:
  req=urllib.request.Request(request["url"],headers=request["headers"],method="GET")
  with urllib.request.urlopen(req,timeout=60) as response:
   receipt.update(status_code=response.status,headers=dict(response.headers.items()),final_url=response.url)
   body=response.read(1)
   assert response.status==200 and body==b"","complete actual empty public blob response"
   assert response.read(1)==b"","actual response EOF"
  receipt.update(success=True,response_EOF=True,body=ident(body),git_blob_sha1=blob(body))
 except BaseException as error:
  if isinstance(error,urllib.error.HTTPError):body=error.read()
  receipt.update(error_type=type(error).__name__,error=str(error),body=ident(body))
 (out/("attempt-%02d.body"%attempt)).write_bytes(body)
 save(out/("attempt-%02d.receipt.json"%attempt),receipt);receipts.append(receipt)
 if receipt["success"]:passed=True;break
assert passed,"missing empty-file remote GET remains unclosed"
assert original.read_bytes()==raw,"original historical readback evidence was not rewritten"
result=dict(schema="heptatorch.originalsum32.actual-empty-blob-supplement.v1",status="PASS_ACTUAL_EMPTY_REMOTE_BLOB_GET_AND_EOF",
 fixed_raw_commit=commit,path=path,original_report=ident(raw),original_report_unchanged=True,
 original_reader_gap="The zero-byte file had chunks=[] and was marked downloaded without an HTTP request.",
 original_nonempty_remote_files=21,original_actual_HTTP_requests=223,supplemental_actual_HTTP_requests=len(receipts),
 whole_remote_bytes=report["whole_remote_bytes"],empty_blob=ident(b""),git_blob_sha1=blob(b""),
 all22_files_now_have_actual_HTTP_evidence=True,original_archive_identity=report["archive"],original_decoded_archive_identity=report["decoded_archive"],
 prior_native_numeric_owner_transport_or_archive_results_changed=False,original_records_rewritten=False,
 native_executed=False,qualification="transport-only",attempts=receipts,full_pytorch_rewrite_complete=False)
save(out/"report.json",result)
print(json.dumps({k:v for k,v in result.items() if k!="attempts"},sort_keys=True))
