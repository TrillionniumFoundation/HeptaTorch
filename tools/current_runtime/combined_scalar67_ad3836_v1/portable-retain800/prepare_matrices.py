#!/usr/bin/env python3
"""Restore every frozen matrix input from committed, fully verified archives."""
import argparse,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREP=dict(bytes=11004,sha256="1de37475baa6a670098b0d1d2c5bd346e674a1190fea7daf5efab46969e0cecc")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def prepare(repository,output):
 if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("run with python3 -I -S -B")
 if pin((HERE/"prepare.py").read_bytes())!=PREP:raise ValueError("complete unchanged preparation primitives")
 M=module(HERE/"prepare.py","joint3836_matrix_materialization")
 repository=repository.resolve(strict=True);output=output.absolute()
 M.need(not output.exists()and not output.is_symlink(),"choose a fresh output")
 inputs={};identities={}
 def read(path,want=None):
  raw=M.stable_read(path,want);key=str(path.resolve());physical=list(M.physical(path.lstat()))
  if key in inputs:M.need(inputs[key]==pin(raw)and identities[key]==physical,"whole input unchanged")
  inputs[key]=pin(raw);identities[key]=physical;return raw
 read(HERE/"prepare.py",PREP);read(Path(__file__))
 config=json.loads(read(HERE/"matrix-inputs.json"))
 M.need(config["schema"]=="heptatorch.joint3836-retain800.portable-matrix-inputs.v1","complete matrix profile")
 reader=repository/M.relative(config["archive_reader"]["path"]);read(reader,config["archive_reader"])
 A=module(reader,"joint3836_unchanged_archive_reader")
 supervisor=repository/M.relative(config["supervisor"]["path"]);read(supervisor,config["supervisor"])
 P=module(supervisor,"joint3836_matrix_original_supervisor")
 output.mkdir(parents=True,exist_ok=False);phases=[];restored=[];copied=[];archive_inputs={}
 def phase(name,args):
  C=output/(name+"-control");C.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  M.save(C/"request-intent.json",dict(argv=argv,cwd=str(output),timeout_seconds=1200))
  t=P.execute(argv,C,1200,cwd=output,mirror_stderr=False);M.save(C/"terminal.json",t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
  M.need(t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0 and not any(t.get(k)for k in BAD),"entire original process succeeded")
 try:
  M.need([p["name"]for p in config["source_packages"]]==["legacy","f32"],"both original consumer packages")
  for p in config["source_packages"]:
   root=repository/M.relative(p["path"]);lock=json.loads(read(root/"source-lock.json",p["lock"]))
   rows=[dict(path="source-lock.json",**p["lock"]),*lock["files"]];names={r["path"]for r in rows}
   M.need(len(rows)==len(names)==p["files"]==(132 if p["name"]=="legacy"else 48),"all original source members")
   M.need(not any(q.is_symlink()for q in root.rglob("*"))and {q.relative_to(root).as_posix()for q in root.rglob("*")if q.is_file()}==names,"closed source package")
   for row in rows:
    rel=M.relative(row["path"]);raw=read(root/rel,row);target=output/p["name"]/rel;M.write_new(target,raw,0o644)
    copied.append(dict(path=target.relative_to(output).as_posix(),**pin(raw),mode=0o644))
  refs=output/"references";refs.mkdir()
  for spec in config["reference_archives"]:
   root=repository/M.relative(spec["path"]);selection=spec["selection"]
   result=A.restore_encoded(root,refs,archive_inputs,selection=selection.get,expected_archive=spec["archive"])
   M.need(result["restored_files"]==len(selection)and {r["original"]:r["destination"]for r in result["selected"]}==selection,"all selected complete references")
   restored.append(dict(name=spec["name"],**result))
  spec=config["f32_reference"];root=repository/M.relative(spec["path"])
  read(root/"reassemble.py",spec["reassemble"]);read(root/"verify.py",spec["verify"])
  transport=json.loads(read(root/"transport-index.json"));read(root/"manifest.json")
  M.need({k:transport["archive"][k]for k in("bytes","sha256")}==spec["archive"],"complete F32 archive identity")
  for row in transport["parts"]:read(root/M.relative(row["path"]),row)
  archive=output/"complete-originals.tar.gz"
  phase("f32-reassembly",[root/"reassemble.py","--index",root/"transport-index.json","--output",archive,"--report",output/"f32-transport-report.json"])
  read(archive,spec["archive"]);originals=output/"f32-reference-originals"
  phase("f32-all10-originals",[root/"verify.py","--archive",archive,"--report",output/"f32-reference-report.json","--output",originals])
  f=json.loads(M.stable_read(output/"f32-reference-report.json"))
  M.need(f["status"]=="PASS_ALL10_COMPLETE_REFERENCE_ORIGINALS"and f["files"]==10 and f["original_bytes"]==29022350 and len(f["original11_predicates"])==11 and all(f["original11_predicates"].values())and f["full_before_after_custody_equal"]and f["archive"]==spec["archive"],"every original reference and custody predicate")
  raw=M.stable_read(originals/M.relative(spec["member"]),config["references"]["f32step16"])
  M.write_new(refs/"f32step16.json",raw,0o644);restored.append(dict(name="f32-all10-originals",complete_report=pin(M.stable_read(output/"f32-reference-report.json")),**f))
  M.need(set(config["references"])=={"public48","wide8","beta27","f32step16"},"all four original fixed references")
  for name,want in config["references"].items():
   path=refs/(name+".json");raw=M.stable_read(path,want);path.chmod(0o644)
   M.need(M.stable_read(path)==raw and stat.S_IMODE(path.lstat().st_mode)==0o644,"whole fresh reference and mode")
   copied.append(dict(path=path.relative_to(output).as_posix(),**want,mode=0o644))
  M.need(len(copied)==184,"all180 source files and four references")
  for path,want in list(archive_inputs.items()):read(Path(path),want)
  for path,want in list(inputs.items()):read(Path(path),want)
  for row in copied:
   p=output/M.relative(row["path"]);M.stable_read(p,row);M.need(stat.S_IMODE(p.lstat().st_mode)==row["mode"],"all copied bytes and modes")
  report=dict(schema="heptatorch.joint3836-retain800.portable-regression-inputs.v1",status="PASS_ALL_COMPLETE_PORTABLE_MATRIX_INPUTS",files=184,legacy_sources=132,f32_sources=48,full_references=4,copied=copied,restorations=restored,phases=phases,inputs=inputs,all_inputs_unchanged=True,all_original_archive_members_verified=True,original_source_locks_preserved=True,original_inodes_claimed=False,Torch_executed=False,native_executed=False,numerical_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
  M.save(output/"report.json",report);return report
 except BaseException:
  M.save(output/"failure.json",dict(status="FAIL_COMPLETE_PORTABLE_MATRIX_INPUTS",phases=phases,restorations=restored,error=traceback.format_exc()));raise
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,default=HERE.parents[3]);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 report=prepare(a.repository,a.output);print(json.dumps({k:report[k]for k in("status","files","legacy_sources","f32_sources","full_references")},sort_keys=True),flush=True)
if __name__=="__main__":main()
