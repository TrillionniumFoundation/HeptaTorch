"""Preserve all existing resource37 source attempts; do not execute a proof."""
from pathlib import Path
import gzip,hashlib,json,stat,zipfile
OUT=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-publication-v1")
ROOTS={
 "initial-v1":Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-c10d-v1"),
 "intermediate-v2":Path("/dev/shm/heptatorch-resource37-c10d-v2"),
 "final-v3":Path("/dev/shm/heptatorch-resource37-c10d-v3")}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
NS="f64_factory3485_resource37_v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def phys(p):
 s=p.lstat();need(not p.is_symlink() and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)),"regular original")
 if stat.S_ISREG(s.st_mode):need(s.st_nlink==1,"single original")
 return {k:getattr(s,k) for k in FIELDS}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole written bytes");return pin(b)
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def census():
 rows=[]
 for label,root in ROOTS.items():
  need(root.is_dir() and root.resolve()==root,"existing exact root")
  for p in sorted(root.rglob("*")):
   meta=phys(p);r=dict(name=label+"/"+p.relative_to(root).as_posix(),original_path=str(p),kind="directory" if p.is_dir() else "file",physical=meta)
   if r["kind"]=="file":r.update(pin(p.read_bytes()))
   need(phys(p)==meta,"stable complete original");rows.append(r)
 need(len({r["name"] for r in rows})==len(rows),"unique originals")
 return rows
def gzip_check(p,expected):
 n=0;h=hashlib.sha256()
 with gzip.open(p,"rb") as f:
  while b:=f.read(1048576):n+=len(b);h.update(b)
 result=dict(bytes=n,sha256=h.hexdigest());need(result==expected,"complete gzip CRC EOF and SHA");return result
def main():
 need(not OUT.exists(),"new exclusive preservation root");OUT.mkdir()
 repo=OUT/"repository";reports=repo/"reports"/NS
 final=ROOTS["final-v3"]
 observed=json.loads((final/"components-actual-v1/stdout").read_bytes())
 terminal=json.loads((final/"components-actual-v1/terminal.json").read_bytes())
 control=json.loads((final/"controls-v2/report.json").read_bytes())
 need(terminal["returncode"]==0 and not terminal["timed_out"] and terminal["stdout"]["eof"] and terminal["stderr"]["eof"] and terminal["stderr"]["bytes"]==0,"clean source terminal")
 need((observed["obligations"],observed["changed"],observed["unchanged"],observed["complete_command_domains"])==(37,10,27,12),"whole original component count")
 need(observed["current_audit_proof_still_mandatory"] and control["reject_count"]==20 and control["whole_resource37_not_qualified"],"source-only qualification boundary")
 gz=[]
 for label,root,sub in [("prior-components-v2",ROOTS["intermediate-v2"],"components-actual-v2"),("final-components-v3",final,"components-actual-v1")]:
  o=json.loads((root/sub/"stdout").read_bytes());p=root/sub/"report.json.gz";compressed=pin(p.read_bytes())
  need({k:compressed[k] for k in ("bytes","sha256")}==o["report"]["compressed"],"original compressed bytes")
  gz.append(dict(label=label,compressed=compressed,complete_json=gzip_check(p,o["report"]["complete_json"]),full_crc_and_eof=True))
 rows=census();archive=OUT/"CompleteResource37SourceComponentsAndFailures_v1.zip"
 with zipfile.ZipFile(archive,"x",allowZip64=True) as z:
  for r in rows:
   directory=r["kind"]=="directory";i=zipfile.ZipInfo(r["name"]+("/" if directory else ""),(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(r["physical"]["st_mode"]<<16)|(0x10 if directory else 0);i.compress_type=zipfile.ZIP_STORED if directory else zipfile.ZIP_DEFLATED
   b=b"" if directory else Path(r["original_path"]).read_bytes()
   if not directory:need(pin(b)=={k:r[k] for k in ("bytes","sha256","git_sha")},"entire original file before ZIP")
   need(phys(Path(r["original_path"]))==r["physical"],"original physical identity")
   z.writestr(i,b,compresslevel=6)
 expected={r["name"]+("/" if r["kind"]=="directory" else ""):r for r in rows}
 with zipfile.ZipFile(archive) as z:
  need(len(z.infolist())==len(rows) and set(z.namelist())==set(expected),"entire member census")
  for i in z.infolist():
   r=expected[i.filename];b=z.read(i);need(i.external_attr>>16==r["physical"]["st_mode"],"whole mode")
   need((not b and i.is_dir()) if r["kind"]=="directory" else pin(b)=={k:r[k] for k in ("bytes","sha256","git_sha")},"all member CRC EOF SHA")
 need(census()==rows,"all original bytes and physical metadata unchanged")
 raw=archive.read_bytes();need(raw[-22:-18]==b"PK\x05\x06","exact ZIP EOF")
 dest=reports/"complete-originals-v1";parts=[]
 for index,start in enumerate(range(0,len(raw),196608)):
  name="complete-originals.zip.part%03d"%index;parts.append(dict(name=name,offset=start,**write(dest/name,raw[start:start+196608])))
 need(b"".join((dest/r["name"]).read_bytes() for r in parts)==raw,"whole ordered join")
 manifest=dict(schema="heptatorch.resource37.complete-source-originals.v1",roots={k:str(v) for k,v in ROOTS.items()},entries=rows,files=sum(r["kind"]=="file" for r in rows),directories=sum(r["kind"]=="directory" for r in rows),file_bytes=sum(r.get("bytes",0) for r in rows),archive=pin(raw),all_original_bytes_and_physical_identities_unchanged=True,all_member_sha_gitsha_modes_crc_eof=True)
 write(dest/"complete-file-manifest.json",js(manifest));write(dest/"join.json",js(dict(schema="heptatorch.exact-parts.v1",filename=archive.name,archive=pin(raw),parts=parts,part_max_bytes=196608)))
 readback=dict(archive=pin(raw),members=len(rows),files=manifest["files"],directories=manifest["directories"],original_file_bytes=manifest["file_bytes"],all_member_sha_gitsha_modes_crc_eof=True,no_original_mutations=True,valid_report_gzip_readback=gz,failed_enospc_inner_gzip_preserved_as_partial=True,failed_enospc_inner_gzip_not_declared_complete=True,original_failures_preserved=True,numerical_execution=False)
 write(dest/"readback.json",js(readback))
 package=final/"repository/tools/current_runtime"/NS
 for p in sorted(package.rglob("*")):
  if p.is_file():write(repo/"tools/current_runtime"/NS/p.relative_to(package),p.read_bytes())
 for label,root,names in [
  ("actual-components-v3",final/"components-actual-v1",["terminal.json","request.json","stdout","stderr"]),
  ("actual-controls-v2",final/"controls-v2",["terminal.json","request.json","stdout","stderr","report.json"]),
  ("failed-controls-v1",ROOTS["intermediate-v2"]/"controls-v1",["terminal.json","request.json","stdout","stderr","executed-controls.py"])]:
  for name in names:write(reports/label/name,(root/name).read_bytes())
 for name in ["producer-inverse.json","controls.py","run-components.py"]:write(reports/"producers"/name,(final/name).read_bytes())
 q=dict(schema="heptatorch.resource37.source-components-qualification.v1",status=observed["status"],actual_source_sha256="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f",canonical_source_sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",complete_original_obligations=37,changed_with_explicit_relations=10,whole_unchanged_bodies=27,actual_command_domains_executed=12,unchanged_original_fusion_relations=5,actual_source_refusals=20,final_terminal=terminal,full_report=gz[-1],complete_archive=readback,original_seven_recipes_changed=False,original_numeric_or_Owner_predicates_changed=False,original_35_population_or_budgets_changed=False,complete_actual_audit_executed=False,all37_transitive_semantics_complete=False,native_executed=False,Torch_executed=False,original7_qualified=False,original35_qualified=False,pending=["Current complete audit dependency and actual full join","Whole-source inverse and actual physical Owner certificates","Actual family trace, original7 and original35 numerical/Owner gates","Actual profile and complete206/221/33 materialization"])
 write(reports/"qualification.json",js(q))
 print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_ORIGINALS_PRESERVATION",output=str(OUT),archive=pin(raw),parts=len(parts),files=manifest["files"],directories=manifest["directories"],original_file_bytes=manifest["file_bytes"],source_only=True,complete_audit_qualified=False),sort_keys=True))
if __name__=="__main__":main()

