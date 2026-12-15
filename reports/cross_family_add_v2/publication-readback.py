import hashlib,json,os,stat,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-add2281-publication-readback-v1");root.mkdir(exist_ok=False);os.umask(0o077)
source=Path("/home/qian-qi/heptatorch-1b03-add2281-publication-v1/run")
report_raw=(source/"report.json").read_bytes()
assert hashlib.sha256(report_raw).hexdigest()=="31aec0e726f11181754d046d6d618d20e5afe848eadc8341def6beb53cd0c77d"
report=json.loads(report_raw);assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
assert report["remote_readback"]==report["commit"]=="f50ac2d4e581b61ee6f53fbc9c622aded5e577c2"
rows=[];observed=[]
for step in report["steps"]:
 assert step["exit_code"]==0
 for ch in("stdout","stderr"):
  name=step[ch+"_file"];p=source/name;assert p.parent==source and p.name==name
  s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
  assert len(raw)==step[ch+"_bytes"]and h==step[ch+"_sha256"]
  rows.append(dict(name=name,bytes=len(raw),sha256=h,hex=raw.hex()))
  observed.append((p,raw))
for name in("common.stdout","common.stderr","real-index.stdout","real-index.stderr"):
 p=source/name;s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 raw=p.read_bytes();rows.append(dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),hex=raw.hex()));observed.append((p,raw))
assert len(rows)==68 and len({x["name"]for x in rows})==68
assert all(p.read_bytes()==raw for p,raw in observed)and(source/"report.json").read_bytes()==report_raw
data=dict(schema="heptatorch.cross-family-add2281.complete-publication-streams.v1",
 status="PASS_ALL_PUBLICATION_STREAMS_RECONSTRUCTABLE_AND_UNCHANGED",publication_commit=report["commit"],
 publication_report_sha256=hashlib.sha256(report_raw).hexdigest(),streams=rows,original_bytes=sum(x["bytes"]for x in rows),
 exact_hex_encoding=True,all32_git_commands_succeeded=True,source_unchanged=True)
(root/"streams.json").write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
(root/"reader.py").write_text(sys.argv[1])
print(json.dumps(dict(status=data["status"],streams=len(rows),original_bytes=data["original_bytes"],json_bytes=(root/"streams.json").stat().st_size,
 sha256=hashlib.sha256((root/"streams.json").read_bytes()).hexdigest())))
