"""Restore every original byte/mode and replay all 600 frames without native/Torch execution."""
import argparse,base64,hashlib,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def content(path):
 b=path.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pin(path):
 s=path.stat();r=content(path);t=path.stat()
 a=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 assert a==[t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns]
 return dict(**r,mode=stat.S_IMODE(s.st_mode),physical=a)
def restore(entry,output):
 directory=ROOT/entry["directory"]
 for filename,key in [("manifest.json","manifest"),("members.json","members")]:
  assert content(directory/filename)==entry[key]
 manifest=json.loads((directory/"manifest.json").read_bytes())
 index=json.loads((directory/"members.json").read_bytes())
 assert content(directory/"members.json")=={k:manifest["members"][k] for k in ("bytes","sha256")}
 output.mkdir(parents=True,exist_ok=False)
 archive=output.parent/(output.name+".tar.gz")
 with archive.open("xb") as f:
  for row in manifest["parts"]:
   p=directory/row["file"];b=p.read_bytes()
   assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
   decoded=base64.b64decode(b.strip(),validate=True)
   assert len(decoded)==row["decoded_bytes"] and hashlib.sha256(decoded).hexdigest()==row["decoded_sha256"]
   assert f.tell()==row["offset"];f.write(decoded)
  f.flush();os.fsync(f.fileno())
 assert content(archive)=={k:manifest["archive"][k] for k in ("bytes","sha256")}
 rows={r["relative"]:r for r in index["files"]}
 assert len(rows)==len(index["files"])==manifest["member_count"]
 seen=set();restored=[]
 with tarfile.open(archive,"r|gz") as tar:
  for member in tar:
   rel=Path(member.name)
   assert member.isfile() and not rel.is_absolute() and ".." not in rel.parts and member.name not in seen
   assert member.name in rows;row=rows[member.name];raw=tar.extractfile(member).read()
   assert len(raw)==member.size==row["bytes"] and member.mode==row["mode"]
   assert hashlib.sha256(raw).hexdigest()==row["sha256"]
   p=output/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb") as f:f.write(raw)
   p.chmod(member.mode);actual=pin(p)
   assert {k:actual[k] for k in ("bytes","sha256","mode")}=={k:row[k] for k in ("bytes","sha256","mode")}
   restored.append(dict(relative=member.name,**actual,original_physical=row["physical"]))
   seen.add(member.name)
 assert seen==set(rows) and sum(r["bytes"] for r in rows.values())==manifest["logical_bytes"]
 return dict(scope=entry["name"],files=restored,count=len(restored),
   logical_bytes=manifest["logical_bytes"],original_physical_identity_not_transferred=True,
   complete_whole_bytes_modes=True,archive=content(archive))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 index=json.loads((ROOT/"archive-index.json").read_bytes())
 assert index["schema"]=="heptatorch.relu-sqrt.peer-eight.complete-archive-index.v1"
 originals=a.output/"originals";originals.mkdir()
 records=[]
 for entry in index["archives"]:
  target=originals/entry["name"] if entry["name"] in ("native","oracle") else a.output/entry["name"]
  records.append(restore(entry,target))
 assert sum(r["count"] for r in records if r["scope"] in ("native","oracle"))==95
 (a.output/"complete-restoration.json").write_bytes(encoded(records))
 argv=[sys.executable,"-I","-S","-B",str(ROOT/"verify.py"),"--originals",str(originals),"--output",str(a.output/"replay")]
 control=a.output/"control";control.mkdir()
 (control/"request.json").write_bytes(encoded(dict(argv=argv,timeout_seconds=120)))
 started=time.monotonic()
 with (control/"stdout.bin").open("xb") as out,(control/"stderr.bin").open("xb") as err:
  result=subprocess.run(argv,stdout=out,stderr=err,timeout=120)
 terminal=dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-started,
   stdout_eof=True,stderr_eof=True,stdout=content(control/"stdout.bin"),stderr=content(control/"stderr.bin"))
 (control/"terminal.json").write_bytes(encoded(terminal))
 assert result.returncode==0 and terminal["stderr"]["bytes"]==0
 for name,wanted in index["expected_replay_products"].items():assert content(a.output/"replay"/name)==wanted,name
 for record in records:
  target=originals/record["scope"] if record["scope"] in ("native","oracle") else a.output/record["scope"]
  for row in record["files"]:
   assert pin(target/row["relative"])=={k:row[k] for k in ("bytes","sha256","mode","physical")}
 report=dict(schema="heptatorch.relu-sqrt.peer-eight.recovery.v1",status="PASS_COMPLETE_RESTORE_AND_REPLAY",
   restored_H_originals=95,restored_local_originals=sum(r["count"] for r in records if r["scope"]=="local"),
   restored_logical_bytes=sum(r["logical_bytes"] for r in records),all_restored_inputs_physical_unchanged=True,
   expected_Torch_alignment="6/8; two saved-version refusal prefixes differ in retained output gradient presence",
   native_process_started=False,torch_process_started=False,source33_qualified=False,
   full_numerical_interoperability_qualified=False,default_promoted=False,global_owner_qualified=False,
   replay_report=content(a.output/"replay/report.json"),process=terminal)
 (a.output/"report.json").write_bytes(encoded(report));print(json.dumps(report,sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
