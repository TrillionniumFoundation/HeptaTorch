from pathlib import Path
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request
ROOT = Path("/tmp/heptatorch_runtime_f64_original_diagnostic219_recovery_v2")
SPECS = {
 "original-job.log": (5500787, "077d1ce6bc902f556e8b1ea794639bdf4349dc26537038967565a35dc092468c", "510a8f57ebdf47f7d460d63134bc8145b8c6d5c4"),
 "original-api.json": (124815, "232956e687573ba3ed8bc9a65e98e30295339b4ba92ef15a6685c9ab24ef077a", "8c5e233d94652f8f0be23e8f88d816dcc5799f75"),
 "frozen-sources.json": (70172, "9b1c1d9ad861d1f35441d6825c174cbcd0585c4a1a86c88866989adda4b12647", "dd1cf1298238655973aad2fc47993be056a2bff3"),
 "verify_original_packet_failure_v2.py": (19607, "1f4df5a5b27e9f222bc0124fbc1c6f1b31949685061eb4c922ffe32d921e6710", "e315331d7b6b57fe19e3bf7bfe97a1b546a38eac"),
 "receive_log_bom_v2.py": (6538, "5ee0ab1408c321f07e7bafeb3bfe79f68f6948cc3ba7d357039bea92a5e61582", "e8200b639babac024d41fe3ce2625202bb9e10c6"),
 "carrier.py": (10090, "7896b684c32833ba7d42bcae1e319a5adefefa91ff18a1329f94b94ac704698f", "18231e03936fa0e1352012f055502dd4f6ffb3ce"),
 "config.json": (2545, "58ef122e680a2bd7c5fb14cbdd216e40883e02e64758422c038c1180108e38cd", "97b3d6ecf62872db096f3a4d686e08098bb24d51"),
}
def pin(data):
    return {"bytes":len(data), "sha256":hashlib.sha256(data).hexdigest(),
            "git_blob_sha1":hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()}
def write(path, raw):
    with path.open("xb") as stream: stream.write(raw)
    assert path.read_bytes() == raw
def execute(label, command):
    started = time.monotonic()
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result = {"command":command, "exit_code":run.returncode, "elapsed_seconds":time.monotonic()-started,
              "stdout":pin(run.stdout), "stderr":pin(run.stderr), "product_execution":False}
    write(ROOT/(label+".stdout"), run.stdout)
    write(ROOT/(label+".stderr"), run.stderr)
    write(ROOT/(label+".execution.json"), (json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps(result,sort_keys=True),flush=True)
    if run.returncode: raise RuntimeError(label+" failed; complete stderr saved")
    return result
assert not ROOT.exists() and not ROOT.is_symlink()
ROOT.mkdir(mode=0o700)
receipts = {}
for name,(size,sha,git) in SPECS.items():
    url="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+git+"?readback=f64-complete-original-recovery-v2"
    request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"HeptaTorch-original-evidence-reader"})
    with urllib.request.urlopen(request,timeout=45) as response:
        raw=response.read(16*1024*1024+1)
        assert len(raw)<=16*1024*1024 and response.status==200
        receipt={"url":url,"status":response.status,"original_response":pin(raw)}
    write(ROOT/(name+".original-git-sdk.json"),raw)
    parsed=json.loads(raw)
    assert parsed["sha"]==git and parsed["encoding"]=="base64"
    data=base64.b64decode(parsed["content"])
    assert pin(data)=={"bytes":size,"sha256":sha,"git_blob_sha1":git}
    write(ROOT/name,data)
    receipt["body"]=pin(data)
    receipts[name]=receipt
    print(json.dumps({"materialized":name,"identity":pin(data)},sort_keys=True),flush=True)
write(ROOT/"input-receipts.json",(json.dumps(receipts,sort_keys=True,indent=2)+"\n").encode())
api=json.loads((ROOT/"original-api.json").read_bytes())
entries={row["key"]:row["sdk"] for row in api["original_sdk_entries"]}
run=json.loads(entries["f64Diagnostic219Obs4SDK"]["structuredContent"]["content"])
jobs=entries["f64Diagnostic219Jobs1SDK"]["structuredContent"]
assert run["id"]==49502512061 and jobs["jobs"][0]["id"]==152396285502
write(ROOT/"original-run.json",(json.dumps(run,sort_keys=True,indent=2)+"\n").encode())
write(ROOT/"original-jobs.json",(json.dumps(jobs,sort_keys=True,indent=2)+"\n").encode())
execute("receiver-readonly-reconstruction",[
 sys.executable,"-I","-S","-B",str(ROOT/"receive_log_bom_v2.py"),
 "--log",str(ROOT/"original-job.log"),"--run",str(ROOT/"original-run.json"),
 "--jobs",str(ROOT/"original-jobs.json"),"--config",str(ROOT/"config.json"),
 "--carrier",str(ROOT/"carrier.py"),"--head","0243404822d2943bd507d4aa8f3ed653e5e0e214",
 "--output",str(ROOT/"recovered-bom-v2")])
result=execute("semantic-readonly-reconstruction",[
 sys.executable,"-I","-S","-B",str(ROOT/"verify_original_packet_failure_v2.py"),
 "--root",str(ROOT),"--output",str(ROOT/"full-semantic-result-v2.json")])
body=(ROOT/"full-semantic-result-v2.json").read_bytes()
assert pin(body)=={"bytes":104029,"sha256":"b9f67b21fb14b61e258e154e2ac3b0729db62c4c45075fc013e088a8e2762a30",
                  "git_blob_sha1":"b48dda4e2e55cf3fc044a8be6ab77b249b548fa4"}
print(json.dumps({"status":"PASS_RESTORED_ORIGINAL_DIAGNOSIS_EXACT104029",
 "root":str(ROOT),"result":pin(body),"new_product_execution":False,
 "original_product_job_replayed":False,"original_failed_status_changed":False},sort_keys=True),flush=True)
