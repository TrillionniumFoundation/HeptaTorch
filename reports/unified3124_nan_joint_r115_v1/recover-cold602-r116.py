#!/usr/bin/env python3
from pathlib import Path, PurePosixPath
import hashlib,json,os,stat,subprocess,sys,zipfile,gzip,base64
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
H=Path("/tmp/heptatorch-root-r116-library-helpers")
transfers=json.loads((H/"transfers.json").read_bytes())["transfers"]
pins={"HeptaTorch_Unified3124_NanV2_CompleteCold_r115_v1.zip":dict(bytes=33125631,sha256="54d06add7baa69328cdfdaf3504d9671970dab6bbf957c93f433700d12aa700a"),"HeptaTorch_Unified3124_NanV2_CompleteCold_r115_v1.members.json":dict(bytes=124581,sha256="fc5b00572d3efdab3591b6c288f0e67c97524b852f51156ba16a45f388b863a7")}
for t in transfers:
    p=Path(t["workspace_path"]);want=pins[t["file_name"]];need(pin(p.read_bytes())==want,"whole saved Library input")
    r=subprocess.run([sys.executable,str(H/"library_file_transfer.py"),"apply-xattrs",str(p),"--expected-sha256",want["sha256"]],input=json.dumps(t).encode(),capture_output=True)
    need(r.returncode==0,"official Library transfer attributes: "+r.stderr.decode())
R=Path("/tmp/heptatorch-root-unified3124-r116-restored")
R.mkdir(exist_ok=False)
manifest=Path(transfers[1]["workspace_path"]);m=json.loads(manifest.read_bytes())
zpath=Path(transfers[0]["workspace_path"])
with zipfile.ZipFile(zpath) as z:
    entries={x.filename:x for x in z.infolist() if not x.is_dir()}
    need(len(entries)==602 and len(m["members"])==602,"complete physical population")
    need(set(entries)=={r["path"] for r in m["members"]},"whole exact entry population")
    for row in m["members"]:
        rel=PurePosixPath(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"bounded original member")
        b=z.read(row["path"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"whole original member")
        p=R/row["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row["mode"])
        need(pin(p.read_bytes())=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==row["mode"],"physical complete bytes and mode")
receipt=dict(schema="heptatorch.unified3124.full-cold602-restoration.r116",status="PASS",archive=pin(zpath.read_bytes()),manifest=pin(manifest.read_bytes()),restored_root=str(R),files=602,logical_bytes=sum(r["bytes"] for r in m["members"]),all_crc_sha_modes_verified=True,no_native_or_reference_execution=True)
P=Path("/workspace/scratch/26f138161a0c/unified3124-r116-results")
(P/"cold602-recovery.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
files=[]
for p in sorted((R/"repository/tools/current_runtime").glob("unified3124_v*/*")):
    if p.is_file(): files.append(dict(path=str(p.relative_to(R/"repository")),content=p.read_text(),**pin(p.read_bytes())))
prefix="reports/unified3124_nan_joint_r115_v1/"
for rel in ["cold-request.json","cold-summary.json","cold-terminal.json","cold-process/runner.json","cold-process/runner.stdout","cold-process/runner.stderr"]:
    p=R/rel;files.append(dict(path=prefix+rel,content=p.read_text(),**pin(p.read_bytes())))
reports={}
for rel in ["composed/source-admission.json","composed-v2/source-admission.json","paired-v2/composed/source-admission.json","paired-v2/report.json","paired-v2/native-first/build.json","paired-v2/native-second/build.json"]:
    raw=(R/rel).read_bytes();c=gzip.compress(raw,mtime=0);text=base64.b64encode(c).decode()+"\n"
    path=prefix+"complete-reports/"+rel.replace("/","-")+".gz.base64"
    files.append(dict(path=path,content=text,**pin(text.encode())))
    reports[rel]=dict(original=pin(raw),gzip=pin(c),encoded=pin(text.encode()),repository_path=path)
files.append(dict(path=prefix+"complete-reports/index.json",content=json.dumps(reports,sort_keys=True,indent=2)+"\n"))
files.append(dict(path=prefix+"complete-cold602-members.json",content=manifest.read_text()))
files.append(dict(path=prefix+"cold602-recovery-r116.json",content=json.dumps(receipt,sort_keys=True,indent=2)+"\n"))
(P/"cold-publication-inputs.json").write_text(json.dumps(files,sort_keys=True,indent=2)+"\n")
print(json.dumps({"recovery":receipt,"source_files":len([r for r in files if r["path"].startswith("tools/")]),"publication_files":len(files),"publication_packet":pin((P/"cold-publication-inputs.json").read_bytes()),"restored_source":pin((R/"paired-v2/native-first/runtime.hepta").read_bytes()),"restored_native":pin((R/"paired-v2/native-first/heptatorch").read_bytes())},sort_keys=True),flush=True)
