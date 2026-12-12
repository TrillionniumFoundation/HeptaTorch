#!/usr/bin/env python3
import base64,hashlib,json,stat,sys,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");P=B/"publication-softmin-final1300-original-native-pure-light-v2"
O=B/"publication-softmin-final1300-code-report-increment-v1";E="evidence/softmin-final1300-original-native-pure-20261211";G="tools/current_runtime/softmin_f32_qualification_final1300_v3"
WATCH={};MEMBERS=[];PRODUCTION=[]
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable ordinary input "+str(path));need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 if str(path)in WATCH:need(WATCH[str(path)]["sha256"]==sha(raw),"same input identity")
 WATCH[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));return raw
def js(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def emit(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def add(path,raw,origin=None,role="evidence",original_mode=420):
 need(path not in {q["path"]for q in MEMBERS},"unique payload path");raw.decode("utf-8")
 dest=O/"payload"/path;emit(dest,raw);dest.chmod(original_mode)
 need(read(dest,sha(raw))==raw and stat.S_IMODE(dest.stat().st_mode)==original_mode,"payload full bytes and mode")
 row=dict(path=path,physical_path=str(dest),bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),mode="100755"if original_mode&0o111 else"100644",original_mode=original_mode,origin=str(origin)if origin else None,role=role);MEMBERS.append(row)
 if role=="production":PRODUCTION.append(path)
def copy(source,path,pin=None,role="evidence"):
 raw=read(source,pin);add(path,raw,source,role,WATCH[str(source)]["mode"]);return raw

def main():
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("isolated publication")
 O.mkdir(parents=True,exist_ok=False)
 manifest=json.loads(read(P/"manifest.json","1972b4bc03f528c6b17355dd09172d50bf42c18a120a871e9ba34c42cf44c101"))
 report=json.loads(read(P/"report.json","fa1a2fdede27856481909acf7528f3ad8928c3f2a26e6b556adf22e24401b6aa"))
 need(report["status"]=="PASS_SELECTED_FINAL1300_CODE_NATIVE_AND_PURE_LIGHT_PACKET"and report["payload_files"]==72 and report["production_files"]==10 and report["restoration"]["selected_files"]==2380,"actual prior complete selected pack")
 binary=[r for r in manifest["files"]if r["role"]=="selected-binary-archive"];need(len(binary)==3,"exact three pending immutable objects")
 note="\n## Publication stage: code and reports only\n\nThe three selected-evidence archive volumes listed in publication-stage/pending-selected-archives.json have not been uploaded to Git and are explicitly external pending objects. Their exact immutable bytes exist on the source host and their prior full restoration passed, as recorded in the preserved original72 manifest and actual pack authority. The present Git increment contains all final execution code and small reports, but cannot restore the selected archive until those three volumes are supplied. This does not change or strengthen any numerical/native/cold claim. The larger per-frame raw exclusions described above remain external as well.\n"
 changes=[]
 for row in manifest["files"]:
  if row in binary:continue
  path=Path(row["physical_path"]);raw=read(path,row["sha256"]);need(len(raw)==row["bytes"]and gitsha(raw)==row["git_blob_sha1"]and WATCH[str(path)]["mode"]==row["original_mode"],"complete original72 text bytes and physical mode")
  if row["path"]in(G+"/README.md",E+"/README.md"):
   original=raw;raw=original+note.encode();backup=E+"/publication-stage/original-"+("production"if row["path"].startswith("tools/")else"evidence")+"-README.md";add(backup,original,path)
   changes.append(dict(path=row["path"],original_sha256=sha(original),derived_sha256=sha(raw),edits=[dict(before="",after=note,count=1,operation="append-exact-suffix")],whole_original_readme_preserved_at=backup))
  add(row["path"],raw,path,row["role"],row["original_mode"])
 for fn,pin in(("manifest.json","1972b4bc03f528c6b17355dd09172d50bf42c18a120a871e9ba34c42cf44c101"),("report.json","fa1a2fdede27856481909acf7528f3ad8928c3f2a26e6b556adf22e24401b6aa"),("actual-authority-raw-v1.json","c860c82ae354f537c4c619142885dfe449c705fd8b3e2facb1c377ab272bdcc0")):copy(P/fn,E+"/publication-stage/original72-"+fn,pin)
 pending=dict(schema="heptatorch.explicit-pending-publication-objects.v1",original_publication_root=str(P),original_manifest_sha256=sha(read(P/"manifest.json")),archive=report["archive"],pending_blobs=binary,binary_transports=report["binary_transports"],complete_catalog=report["catalog"],archive_objects_uploaded=False,archive_objects_in_this_git_tree=False,prior_physical_restoration=report["restoration"],large_raw_archive_included=False)
 add(E+"/publication-stage/pending-selected-archives.json",js(pending))
 add(E+"/publication-stage/complete-increment-derivation.json",js(dict(original72_manifest_sha256=sha(read(P/"manifest.json")),original_payload_files=72,unchanged_text_payload_files=67,readme_append_changes=changes,excluded_binary_entries=binary,all_original_execution_code_bytes_unchanged=True,all_original_actual_report_bytes_unchanged=True,source_native_or_pure_rerun=False)))
 copy(Path(__file__).resolve(),E+"/publication-stage/package-code-increment.py")
 for path,row in list(WATCH.items()):
  if not path.startswith(str(O)+"/"):read(path,row["sha256"])
 MEMBERS.sort(key=lambda r:r["path"]);entries=[]
 for row in MEMBERS:
  raw=read(Path(row["physical_path"]),row["sha256"]);need(gitsha(raw)==row["git_blob_sha1"],"whole Git blob text");entries.append(dict(path=row["path"],mode=row["mode"],type="blob",content=raw.decode()))
 meta=dict(schema="heptatorch.small-code-and-actual-report-increment.v1",files=MEMBERS,production_files=sorted(PRODUCTION),source_sha256=manifest["source_sha256"],native_sha256=manifest["native_sha256"],functions=1300,original72_manifest_sha256=sha(read(P/"manifest.json")),pending_archive_blobs=binary,archive_objects_included=False,large_raw_archive_included=False,all_complete_code_and_actual_small_reports_preserved=True,qualification_scope=manifest["qualification_scope"],git_tree_or_ref_mutated=False)
 emit(O/"manifest.json",js(meta));emit(O/"tree-entries.json",js(entries));transports={}
 for fn in("manifest.json","tree-entries.json"):
  raw=read(O/fn);compressed=zlib.compress(raw,9);rows=[];folder=O/"text-transport"/fn
  for i,off in enumerate(range(0,len(compressed),45000)):
   chunk=compressed[off:off+45000];text=base64.b64encode(chunk);name="chunk-%04d.txt"%i;emit(folder/name,text);rows.append(dict(path=name,offset=off,bytes=len(text),sha256=sha(text),raw_bytes=len(chunk),raw_sha256=sha(chunk)))
  index=dict(source_path=str(O/fn),source_bytes=len(raw),source_sha256=sha(raw),encoding="zlib+base64",compressed_bytes=len(compressed),compressed_sha256=sha(compressed),chunks=rows);emit(folder/"index.json",js(index));transports[fn]=dict(path=str(folder/"index.json"),bytes=len(js(index)),sha256=sha(js(index)),chunks=len(rows),source_bytes=len(raw),source_sha256=sha(raw))
 result=dict(status="PASS_FINAL1300_CODE_REPORT_INCREMENT_PENDING_THREE_ARCHIVES",payload_files=len(MEMBERS),production_files=len(PRODUCTION),payload_bytes=sum(r["bytes"]for r in MEMBERS),manifest=dict(path=str(O/"manifest.json"),bytes=(O/"manifest.json").stat().st_size,sha256=sha(read(O/"manifest.json"))),tree=dict(path=str(O/"tree-entries.json"),bytes=(O/"tree-entries.json").stat().st_size,sha256=sha(read(O/"tree-entries.json"))),transports=transports,pending_binary_objects=3,binary_objects_included=0,original72_unchanged=True,source_native_pure_or_reference_rerun=False,git_tree_or_ref_mutated=False)
 emit(O/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
