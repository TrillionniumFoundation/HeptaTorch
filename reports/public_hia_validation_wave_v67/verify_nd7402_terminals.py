"""Join all original ND7402 terminal pages with the complete archived children."""
import hashlib,json
from pathlib import Path
ROOT=Path("/run/heptatorch-root-workbench")
P=ROOT/"wave49-evidence/checkout/tests/class_index_common3692_public192_generation3_pure_v2/evidence/complete-original-controller-resource-v2"
D=ROOT/"nd7402-complete-original-root-recovery"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def sdk(path):
 x=json.loads(path.read_bytes());need(not x.get("isError"),"original SDK success")
 return x.get("structuredContent") or json.loads(next(c["text"] for c in x["content"] if c["type"]=="text"))
a=sdk(P/"authority-sdk.json")
need(a["job_id"]=="1a28c7b28f5-774e-7402" and a["state"]=="succeeded" and a["exit_code"]==0
     and a["output_complete"] and a["output_durable"] and not a["timed_out"] and not a["cancelled"],"original completed durable controller")
out=b"";err=b""
for i in range(5):
 s=sdk(P/("official-stream-"+str(i)+".json"));need(s["job_id"]==a["job_id"],"same original job")
 for name,offset in [("stdout",len(out)),("stderr",len(err))]:
  row=s[name];b=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==offset and row["next_offset"]==offset+len(b)
       and row["text"].encode()==b,"exact original contiguous stream page")
  need(row["size"]==(80515 if name=="stdout" else 0),"original full size")
  if name=="stdout":out+=b
  else:err+=b
need(s["stdout"]["eof"] and s["stderr"]["eof"] and len(out)==80515 and err==b"","both complete streams")
need(out==(P/"original-official.stdout").read_bytes() and err==(P/"original-official.stderr").read_bytes(),"whole official stream originals")
for name,size in [("stdout",80515),("stderr",0)]:
 need(a["log_bytes"][name]=={"seen":size,"stored":size} and a["log_synced"][name]
      and not a["log_truncated"][name] and a["log_errors"][name] is None,"authority complete output")
spec=json.loads((P.parent/"complete-original-pure-records-v2/reassembly.json").read_bytes())
base=D/"files"/spec["original_pure_root"].lstrip("/")
controller=(P/"original-controller.json").read_bytes()
observed=(P/"original-observed.json").read_bytes()
need(controller==(base/"report.json").read_bytes() and observed==(base/"observed/report.json").read_bytes(),"original small/big capsules are identical")
c=json.loads(controller);o=json.loads(observed)
need(c["pure_observed"]==pin(observed),"full controller observation link")
for k in ["source","native","pair","cases","cycles","snapshots","frames","compared_fields"]:
 need(c[k]==o[k],"all controller observation scope joins")
for k in ["source-process","pure-process"]:
 t=(base/k/"terminal.json").read_bytes()
 need(pin(t)==c[k]["terminal"],"whole source and pure terminal")
 j=json.loads(t);need(j["exit_code"]==0,"actual original child successful")
r=(base/"observed/control/resource-report.json").read_bytes();resource=json.loads(r)
report={"status":"PASS_COMPLETE_ND7402_TERMINAL_AND_ORIGINAL_CHILD_JOINS","job_id":a["job_id"],
        "exit_code":0,"official_stdout":pin(out),"official_stderr":pin(err),
        "controller":pin(controller),"observed":pin(observed),"resource":pin(r),
        "cases":192,"cycles":384,"snapshots":2850,"frames":9444,"compared_fields":34200,
        "original14_qualification":False,"new_native_or_Torch_execution":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (D/"root-terminal-review.json").open("xb") as f:f.write(raw)
print(json.dumps({"status":report["status"],"report":pin(raw)}))
