#!/usr/bin/env python3
"""Preserve every finite control original, including deliberately rejected links."""
import argparse,base64,hashlib,json,os,stat,zipfile
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def stable(st):return {n:getattr(st,n) for n in FIELDS}
def main():
 q=argparse.ArgumentParser(allow_abbrev=False);q.add_argument("--root",type=Path,required=True);q.add_argument("--output",type=Path,required=True);a=q.parse_args()
 root=a.root;repo=root/"repository";production=repo/"tools/current_runtime/portable_training3478_int64_cold_v1"
 a.output.mkdir(exist_ok=False);out=a.output/"report";out.mkdir();inputs={}
 for top in (root/"controls-v1",root/"controls-v1-process"):
  for p in [top,*sorted(top.rglob("*"))]:inputs[p.relative_to(root).as_posix()]=p
 for n in ("controls.py","derivation-preview-v1.json","stored-source-newline-reconciliation.json"):inputs[n]=root/n
 for p in sorted(production.iterdir()):inputs["production/"+p.name]=p
 records={};payloads={};original={}
 for n,p in sorted(inputs.items()):
  s=p.lstat();mode=stat.S_IMODE(s.st_mode);original[n]=stable(s)
  if stat.S_ISDIR(s.st_mode):row={"type":"directory","mode":mode};raw=b""
  elif stat.S_ISLNK(s.st_mode):row={"type":"symlink","mode":mode,"target":os.readlink(p)};raw=row["target"].encode()
  else:
   assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
   raw=p.read_bytes();assert stable(p.lstat())==stable(s)
   row={"type":"file","mode":mode,**pin(raw)}
  records[n]=row;payloads[n]=raw
 archive=out/"Complete_ColdConsumer_Source_Controls_v1.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,r in records.items():
   zi=zipfile.ZipInfo(n+("/" if r["type"]=="directory" else ""));zi.create_system=3
   typ={"directory":stat.S_IFDIR,"file":stat.S_IFREG,"symlink":stat.S_IFLNK}[r["type"]]
   zi.external_attr=(typ|r["mode"])<<16
   z.writestr(zi,payloads[n],compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(archive) as z:
  assert len(z.infolist())==len(records)
  for info in z.infolist():
   n=info.filename.rstrip("/");r=records[n];raw=z.read(info)
   assert raw==payloads[n] and stat.S_IMODE(info.external_attr>>16)==r["mode"]
   typ={"directory":stat.S_IFDIR,"file":stat.S_IFREG,"symlink":stat.S_IFLNK}[r["type"]]
   assert stat.S_IFMT(info.external_attr>>16)==typ
   if r["type"]=="file":assert pin(raw)=={k:r[k] for k in ("bytes","sha256")}
 for n,r in records.items():
  p=inputs[n];assert stable(p.lstat())==original[n]
  if r["type"]=="file":assert p.read_bytes()==payloads[n]
  elif r["type"]=="symlink":assert os.readlink(p)==r["target"]
 manifest={"schema":"heptatorch.e891.cold-consumer-complete-controls-archive.v1","status":"PASS_ALL_CONTROL_ORIGINALS_ZIP_READBACK","archive":pin(archive.read_bytes()),"entries":records,"physical_inputs":original,"files":sum(r["type"]=="file" for r in records.values()),"original_file_bytes":sum(r.get("bytes",0) for r in records.values()),"full_CRC_EOF_read":True,"all_actual_names_types_modes_and_bytes_equal":True,"native_or_Torch_executed_by_packaging":False}
 (out/"complete-control-manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
 for n,p in (("controls.py",root/"controls.py"),("report.json",root/"controls-v1/report.json"),("complete-derivations.json",root/"controls-v1/complete-derivations.json"),("package-controls.py",Path(__file__).resolve())):(out/n).write_bytes(p.read_bytes())
 for p in sorted((root/"controls-v1-process").iterdir()):
  target=out/"execution"/p.name;target.parent.mkdir(exist_ok=True);target.write_bytes(p.read_bytes())
 prior=Path("/dev/shm/heptatorch-e891-cold-publication-c10d-v1/packaging-failure.json")
 (out/"first-packaging-failure.json").write_bytes(prior.read_bytes())
 readme="""# e891 fresh-cold consumer: source and finite controls

This independently named SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT consumer uses source 11,523,263 bytes / e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921. It does not modify or inherit the successful a7 native profile. No e891 compiler, native application or Torch was executed for this packet.

The whole original16,789-byte builder is reconstructed through the unchanged approved a7 adapter, followed by thirteen exact additional whole-file reversible edits. Every original helper, process body and deadline remains. The actual a7 aggregate and all3476/2962/3392 source proofs remain separate; the one-function e891 handoff consumes the independently completed new source gate. Full source verification is executed in an isolated child at both original boundaries, so permanent source audit hooks never enter the process that launches compilers.

The new reader consumes the unchanged f91c reader, all96 actual artifacts, all30 units/31 actual compile-link processes, full object/stack/Owner/input checks, all77 original source inputs, all18 successor producer files and the193 complete admission callees. The old physical-parent-binding body remains unchanged and is not called or claimed as passed. Initial free space21GiB, floor20GiB, original compose/partition/native1200/1200/1800 seconds and native-tool120 seconds remain.

The actual finite controls passed9 positives and51 refusals, with two ordinary isolated Python --help children. Complete inverses and every control original, actual small-file mode/link/inode controls, synthetic receipt corruptions and complete stdout/stderr are retained. Synthetic receipts/PIDs grant no source or native qualification. The AI395 source attempt independently owns complete new source admission; its actual report must pass and be pinned before any real cold execution.

## Build CLI

python -I -S -B build.py --parent-consumer OLD_COLD_PACKAGE --source-package OLD77_PACKAGE --prepared ACTUAL_A7_SOURCE --successor-consumer FIXED_E891_SOURCE_PACKAGE --successor-prepared ACTUAL_E891_SOURCE --successor-module FIXED18_PRODUCER --expected-source-report-sha256 ACTUAL_A7_REPORT_SHA --expected-successor-report-sha256 ACTUAL_E891_REPORT_SHA --expected-lock-sha256 CURRENT_INPUT_LOCK --output NEW_COLD

Append --check-only for source/command planning without compilation. Planning does not perform complete source replay. The outer supervisor must retain isolation, one CPU and the original4GiB child address-space contract.

## Independent binding CLI

python -I -S -B binding.py --build COLD --source-package OLD77_PACKAGE --expected-source-report-sha256 ACTUAL_A7_REPORT_SHA --expected-successor-report-sha256 ACTUAL_E891_REPORT_SHA --expected-lock-sha256 CURRENT_INPUT_LOCK --output OUTSIDE_COLD_RESULT

The full reader installs permanent source-only audit hooks and belongs in a dedicated process. For a pair, add --second OTHER_COLD, --expected-second-source-report-sha256 OTHER_A7_REPORT_SHA and --expected-second-successor-report-sha256 OTHER_E891_REPORT_SHA. It binds both sides, calls the complete original96-artifact comparison with independent inode checks, then fully binds both sides again. Numerical qualification remains false.
"""
 (out/"README.md").write_text(readme)
 files=[]
 for p in sorted(production.iterdir()):
  b=p.read_bytes();files.append({"path":p.relative_to(repo).as_posix(),"local":str(p),"mode":"100644",**pin(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"content":base64.b64encode(b).decode()})
 for p in sorted(out.rglob("*")):
  if p.is_file():
   b=p.read_bytes();files.append({"path":"reports/portable_training3478_int64_cold_v1/source-v1/"+p.relative_to(out).as_posix(),"local":str(p),"mode":"100644",**pin(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"content":base64.b64encode(b).decode()})
 (a.output/"publication-files.json").write_text(json.dumps(files,separators=(",",":"))+"\n")
 print(json.dumps({"files":len(files),"bytes":sum(r["bytes"] for r in files),"controls_original_files":manifest["files"],"control_archive":manifest["archive"],"source_lock_sha256":pin((production/"inputs.json").read_bytes())["sha256"]}),flush=True)
if __name__=="__main__":main()

