"""Archive the complete actual source-only audit join and its original input closure."""
from pathlib import Path
import gzip,hashlib,json,stat,zipfile
ROOT=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1")
OUT=Path("/dev/shm/heptatorch-resource37-audit-publication-v2")
NS="f64_factory3485_resource37_v1"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"entire written bytes");return pin(b)
def census():
 rows=[]
 for p in sorted(ROOT.rglob("*")):
  s=p.lstat();need(not p.is_symlink() and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)),"only regular originals")
  r=dict(name=p.relative_to(ROOT).as_posix(),path=str(p),kind="directory" if p.is_dir() else "file",physical={k:getattr(s,k) for k in FIELDS})
  if r["kind"]=="file":
   need(s.st_nlink==1,"single regular original");r.update(pin(p.read_bytes()))
  t=p.lstat();need(all(getattr(t,k)==r["physical"][k] for k in FIELDS),"stable original")
  rows.append(r)
 return rows
def check_report():
 t=json.loads((ROOT/"actual-v1/terminal.json").read_bytes())
 q=json.loads((ROOT/"actual-v1/proof/summary.json").read_bytes())
 k=json.loads((ROOT/"controls-actual-v1/terminal.json").read_bytes())
 r=json.loads((ROOT/"controls-actual-v1/report.json").read_bytes())
 need(t["returncode"]==k["returncode"]==0 and not t["timed_out"] and not k["timed_out"],"both clean original terminals")
 need(t["stderr"]["bytes"]==k["stderr"]["bytes"]==0 and all(x[n]["eof"] for x in (t,k) for n in ("stdout","stderr")),"whole original streams")
 need(q["status"]=="PASS_COMPLETE_CURRENT37_RESOURCE_SOURCE_JOIN_ONLY" and q["complete_actual_audit_executed"] is True and q["input_paths"]==146 and r["reject_count"]==20,"actual complete source-only gates")
 need(q["original7_qualified"] is False and q["original35_qualified"] is False and q["actual_cold_profile_supplied"] is False,"retained qualification boundaries")
 p=ROOT/"actual-v1/proof/report.json.gz";compressed=pin(p.read_bytes());h=hashlib.sha256();n=0
 need({k:compressed[k] for k in ("bytes","sha256")}==q["report"]["compressed"],"complete original report gzip")
 with gzip.open(p,"rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 need(dict(bytes=n,sha256=h.hexdigest())==q["report"]["complete_json"],"full JSON CRC EOF digest")
 return t,q,k,r
def main():
 need(not OUT.exists(),"new exclusive archive");OUT.mkdir();t,q,k,r=check_report();rows=census()
 archive=OUT/"CompleteOriginal37AuditJoinSourcesAndActual_v1.zip"
 with zipfile.ZipFile(archive,"x",allowZip64=True) as z:
  for row in rows:
   directory=row["kind"]=="directory";i=zipfile.ZipInfo(row["name"]+("/" if directory else ""),(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(row["physical"]["st_mode"]<<16)|(16 if directory else 0);i.compress_type=zipfile.ZIP_STORED if directory else zipfile.ZIP_DEFLATED
   raw=b"" if directory else Path(row["path"]).read_bytes()
   if not directory:need(pin(raw)=={k:row[k] for k in ("bytes","sha256","git_sha")},"whole original bytes")
   z.writestr(i,raw,compresslevel=6)
 expected={r["name"]+("/" if r["kind"]=="directory" else ""):r for r in rows}
 with zipfile.ZipFile(archive) as z:
  need(len(z.infolist())==len(expected) and set(z.namelist())==set(expected),"complete member census")
  for i in z.infolist():
   r=expected[i.filename];raw=z.read(i);need(i.external_attr>>16==r["physical"]["st_mode"],"whole mode")
   need((not raw and i.is_dir()) if r["kind"]=="directory" else pin(raw)=={k:r[k] for k in ("bytes","sha256","git_sha")},"complete member CRC EOF SHA")
 need(census()==rows,"all complete original files and physical identities unchanged")
 raw=archive.read_bytes();need(raw[-22:-18]==b"PK\x05\x06","exact archive EOF")
 repo=OUT/"repository";reports=repo/"reports"/NS/"audit-join-v1";parts=[]
 for i,start in enumerate(range(0,len(raw),196608)):
  name="complete-originals.zip.part%03d"%i;parts.append(dict(name=name,offset=start,**write(reports/"complete-originals"/name,raw[start:start+196608])))
 need(b"".join((reports/"complete-originals"/x["name"]).read_bytes() for x in parts)==raw,"whole ordered join")
 manifest=dict(schema="heptatorch.original37.complete-audit-source-originals.v1",root=str(ROOT),archive=pin(raw),entries=rows,files=sum(x["kind"]=="file" for x in rows),directories=sum(x["kind"]=="directory" for x in rows),file_bytes=sum(x.get("bytes",0) for x in rows),all_original_files_unchanged=True,all_member_sha_gitsha_mode_crc_eof=True)
 write(reports/"complete-originals/manifest.json",js(manifest))
 write(reports/"complete-originals/join.json",js(dict(archive=pin(raw),parts=parts,part_max_bytes=196608,filename=archive.name)))
 write(reports/"complete-originals/readback.json",js({k:v for k,v in manifest.items() if k!="entries"}))
 for name in ["common.py","inputs.json"]:
  write(repo/"tools/current_runtime"/NS/name,(ROOT/"repository/tools/current_runtime"/NS/name).read_bytes())
 write(repo/"tools/current_runtime"/NS/"README.md",Path("/workspace/scratch/c10d27f434b9/resource37-final-README.md").read_bytes())
 for name in ["full_join.py","run_full_join.py","controls.py","run_controls.py","audit-binding-inverse.json","controls-inverse.json","controls-controller-inverse.json"]:
  write(reports/"producers"/name,(ROOT/name).read_bytes())
 for name in ["prepare_execution.py","runtime.py","transition.py","actual-source-partition.json"]:
  write(reports/"source-join-inputs"/name,(ROOT/"source-join-inputs"/name).read_bytes())
 for label in ["actual-v1","controls-actual-v1"]:
  for p in sorted((ROOT/label).rglob("*")):
   if p.is_file() and p.stat().st_size<200000:
    write(reports/label/p.relative_to(ROOT/label),p.read_bytes())
 qualification=dict(schema="heptatorch.final3485.resource37.complete-source-qualification.v1",status=q["status"],actual_join_terminal=t,actual_controls_terminal=k,actual_refusal_count=json.loads((ROOT/"controls-actual-v1/report.json").read_bytes())["reject_count"],actual_join=q,whole_original_sources_modified=False,complete_37_source_join_executed=True,whole_source_forward_inverse_executed=True,actual_cold_profile_supplied=False,normal_result_owner_family_conditions_preserved=True,native_executed=False,Torch_executed=False,original7_qualified=False,original35_qualified=False,complete_archive={k:v for k,v in manifest.items() if k!="entries"},previous_component_commit="f9b1dd95230eab6f059b8bc52c3aecd9e5e99d5f")
 write(reports/"qualification.json",js(qualification))
 print(json.dumps(dict(status="PASS_COMPLETE_AUDIT_JOIN_ORIGINALS_PRESERVATION",archive=pin(raw),files=manifest["files"],directories=manifest["directories"],original_bytes=manifest["file_bytes"],parts=len(parts),source_only=True,output=str(OUT)),sort_keys=True))
if __name__=="__main__":main()

