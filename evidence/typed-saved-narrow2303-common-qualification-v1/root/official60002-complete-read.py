#!/usr/bin/env python3
"""Independently read the original official compact bytes; no captured code is executed."""
import hashlib,json,subprocess,sys
from pathlib import Path
CONFIG=json.loads("{\"root\":\"/workspace/scratch/96be4b2d4f31/native_narrow60002_reference_actual_v1\",\"output\":\"/tmp/heptatorch_root_narrow_official_v817\",\"inputs\":{\"reassemble_zip.py\":{\"bytes\":1728,\"sha256\":\"65a6e3c8cb5f9a26754ed4da3243bf48a35fb74b723b26a38e143238ab318598\",\"git_blob_sha1\":\"418f612a7aebbb87c00a71ae98137103cc071ab3\"},\"recover_compact.py\":{\"bytes\":6382,\"sha256\":\"fef4a5baccaa9ad719544693d26de8c93cc4c38c995eac4122311fbac8f78d7f\",\"git_blob_sha1\":\"27a70998f477b30c381f701a0368a986d30e672d\"},\"zip-carriers/actual-manifest.json\":{\"bytes\":7127,\"sha256\":\"a010343d7928675cee4ea5762b08391628aece791ec29133846682f079d96207\",\"git_blob_sha1\":\"f767c230f4f2bac7ffd1db550456330bbbaba447\"}},\"expected_report\":{\"bytes\":86967,\"sha256\":\"1bcb1942bcffeea8aac86ed95a841cac050da1b0fab4809ce2e0d9697b93954c\",\"git_blob_sha1\":\"88342e9037a1991eaae3fa15ce66a319b1f07e12\"},\"expected_observations\":{\"bytes\":993284,\"sha256\":\"beeb77e6fadad9dd83dd099860e7c41eb3a3c837648b69930426a0749f72bf51\",\"git_blob_sha1\":\"77a2affd93aa784b36e8fd8a7b40dfabda5fd569\"}}")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def check(b,p):
    q=pin(b)
    assert q=={k:p[k] for k in q},(q,p)
    return q
root=Path(CONFIG["root"]);out=Path(CONFIG["output"])
assert not out.exists() and out.parent.resolve(strict=True)==out.parent
inputs={}
for name,p in CONFIG["inputs"].items():
    inputs[name]=check((root/name).read_bytes(),p)
out.mkdir()
commands=[
 [sys.executable,"-I","-B","-S",str(root/"reassemble_zip.py"),"--manifest",str(root/"zip-carriers/actual-manifest.json"),"--parts",str(root/"zip-carriers"),"--output",str(out/"original.zip")],
 [sys.executable,"-I","-B","-S",str(root/"recover_compact.py"),"--zip",str(out/"original.zip"),"--output",str(out/"recovered")]
]
processes=[]
for i,cmd in enumerate(commands):
    r=subprocess.run(cmd,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    (out/("process-"+str(i)+".stdout")).write_bytes(r.stdout)
    (out/("process-"+str(i)+".stderr")).write_bytes(r.stderr)
    row=dict(argv=cmd,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_pin=pin(r.stdout),stderr_pin=pin(r.stderr))
    processes.append(row)
    (out/"processes.json").write_text(json.dumps(processes,indent=2,sort_keys=True)+"\n")
    assert r.returncode==0,row
rb=(out/"recovered/recovery-report.json").read_bytes()
ob=(out/"recovered/observations.jsonl").read_bytes()
report_pin=check(rb,CONFIG["expected_report"]);obs_pin=check(ob,CONFIG["expected_observations"])
j=json.loads(rb)
assert (j["files"],j["payload_bytes"],j["entries"],j["all_original_entries"],j["observation_rows"])==(113,37780365,157,37527,144)
result=dict(schema="heptatorch.root-original60002-official-complete-byte-read.v817",status="PASS_COMPLETE_ORIGINAL_OFFICIAL_COMPACT_READ",source=pin(Path(__file__).read_bytes()),complete_source_inputs=inputs,processes=processes,original_recovery_report=report_pin,original_report_byte_identical=True,complete_original_observations=obs_pin,original_summary={k:j[k] for k in ("files","payload_bytes","entries","all_original_entries","observation_rows","before_after_whole_equal","omitted_roots")},no_captured_source_execution=True,no_native_Torch_or_compiler_execution=True,no_original_download_repeated=True,qualification_boundary=j["boundary"])
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
(out/"report.json").write_bytes(b)
print(json.dumps(dict(status=result["status"],report=pin(b),original_report=report_pin,files=j["files"],bytes=j["payload_bytes"],process_exit_codes=[x["exit_code"] for x in processes]),sort_keys=True))
