#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,stat,sys,zipfile,gzip,base64
R=Path("/workspace/scratch/26f138161a0c/unified3124-r116-results")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
mraw=(R/"HeptaTorch_Unified3124_Original48_Complete_r116_v1.manifest.json").read_bytes()
need(pin(mraw)==dict(bytes=1863527,sha256="af9af8c0d7e572f1b7cfb17f0b7f48e27fc3c6344ba2feff5398254ae6d1ca99"),"whole original manifest")
m=json.loads(mraw);archive=R/"HeptaTorch_Unified3124_Original48_Complete_r116_v1.zip"
need(pin(archive.read_bytes())==dict(bytes=11464684,sha256="9f0af2b5a3735a1a66d58ca0e2cde4cf24e09b81e28033c4b942b58d755b3fdd"),"whole original archive")
prefixes=["/dev/shm/heptatorch-root-unified3124-regressions-r116-v1/","/tmp/heptatorch-root-unified3124-r115-v1/paired-v2/native-first/"]
same_script=R/"run-original48.py"
with zipfile.ZipFile(archive) as z:
 need(z.read("manifest.json")==mraw and len(z.namelist())==len(m["rows"])+1,"whole manifest and population")
 for row in m["rows"]:
  p=Path(row["original_path"]);need(any(str(p).startswith(a) for a in prefixes) or p==same_script,"explicit original path scope")
  b=z.read(row["member"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"complete member")
  need(stat.S_IMODE(z.getinfo(row["member"]).external_attr>>16)==row["mode"],"complete original mode")
  if p.exists():need(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row["mode"],"only identical existing path")
  else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row["mode"])
  need(pin(p.read_bytes())=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==row["mode"],"independent physical readback")
root=Path(prefixes[0]);N=root/"original48/native"
actual=json.loads((N/"report.json").read_bytes())
terminal=json.loads((root/"original48/process-native48/terminal.json").read_bytes())
need(actual["cases"]==48 and actual["failed"]==[] and actual["observed_gaps"]==0,"actual original48 zero differences")
need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not terminal["forced_cleanup"],"original actual native terminal")
for path,want in actual["inputs"].items():need(pin(Path(path).read_bytes())==want,"every original input restored whole")
receipt=dict(schema="heptatorch.unified3124.original48.physical-restore-r116.v2",status="PASS",files=len(m["rows"]),logical_bytes=m["logical_bytes"],archive=pin(archive.read_bytes()),manifest=pin(mraw),whole_original_native_terminal=terminal,actual_native_report=pin((N/"report.json").read_bytes()),actual_native_status=actual["status"],actual_cases=48,observed_gaps=0,frames=actual["frames"],complete_Owner_observations=actual["complete_Owner_observations"],all_original_inputs_verified=True,all_CRC_SHA_modes_verified=True,native_reexecuted=False,original_pure_after_reset="UNKNOWN",new_independent_pure_validation="NOT_STARTED")
(R/"original48-physical-restore.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
files=[];prefix="reports/unified3124_original48_r116_v1/"
for rel in ["process-native48/request.json","process-native48/terminal.json","process-native48/runner.json","process-native48/runner.stdout","process-native48/runner.stderr","native-summary.json"]:
 p=root/"original48"/rel;files.append(dict(path=prefix+rel,content=p.read_text()))
for name in ["original48-physical-restore.json","original48-library-local-check.json","HeptaTorch_Unified3124_Original48_Complete_r116_v1.readback.json"]:
 files.append(dict(path=prefix+name,content=(R/name).read_text()))
raw=(N/"report.json").read_bytes();compressed=gzip.compress(raw,mtime=0);encoded=base64.b64encode(compressed).decode()+"\n"
files.append(dict(path=prefix+"complete-native-report.json.gz.base64",content=encoded))
files.append(dict(path=prefix+"complete-native-report-pin.json",content=json.dumps(dict(original=pin(raw),gzip=pin(compressed),base64=pin(encoded.encode())),sort_keys=True,indent=2)+"\n"))
(R/"original48-publication-inputs.json").write_text(json.dumps(files,sort_keys=True,indent=2)+"\n")
print(json.dumps({"receipt":receipt,"publication":pin((R/"original48-publication-inputs.json").read_bytes())},sort_keys=True),flush=True)
