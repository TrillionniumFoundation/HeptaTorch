#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,pathlib
ROOT=pathlib.Path("/dev/shm/heptatorch-branch252-transport-readback-c10d-v1")
COMMIT="8c88c4002825c2d88538444a1c48057ecfed5bf5"
PREFIX="reports/typed_overlap_branch252_native2962_v1/actual-native-desktop-v1/complete-originals-v1/"
def encoded(x): return json.dumps(x,sort_keys=True,indent=2).encode()+b"\n"
def main():
 p=argparse.ArgumentParser();p.add_argument("indices",nargs="+",type=int);a=p.parse_args()
 expected=json.loads((ROOT/"expected-entries.json").read_bytes())
 for i in a.indices:
  row=expected[i];src=ROOT/"incoming"/(str(i)+".json")
  v=json.loads(src.read_bytes());assert v["ref"]==COMMIT and v["path"]==row["path"]
  assert v["sha"]==row["sha"] and v["encoding"]=="base64"
  assert row["mode"]=="100644" and row["type"]=="blob"
  assert row["path"].startswith(PREFIX) and not any(x in ("..",".") for x in pathlib.PurePosixPath(row["path"]).parts)
  raw=base64.b64decode(v["content"],validate=True)
  assert len(raw)==row["bytes"],("size",i)
  assert hashlib.sha256(raw).hexdigest()==row["sha256"],("sha256",i)
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["sha"],("Git SHA",i)
  dest=ROOT/"repository"/row["path"];dest.parent.mkdir(parents=True,exist_ok=True)
  if dest.exists():assert dest.is_file() and not dest.is_symlink() and dest.read_bytes()==raw
  else:
   with dest.open("xb") as f:f.write(raw)
   dest.chmod(0o644)
  assert dest.read_bytes()==raw and (dest.stat().st_mode&0o777)==0o644
  receipt={**row,"commit":COMMIT,"whole_remote_post_read_equal":True,"returned_git_sha":v["sha"],"url":v["url"],"local_path":str(dest)}
  ledger=ROOT/"verified"/(str(i)+".json");ledger.parent.mkdir(exist_ok=True)
  if ledger.exists():assert json.loads(ledger.read_bytes())==receipt
  else:
   with ledger.open("xb") as f:f.write(encoded(receipt))
  src.unlink()
 print(json.dumps({"status":"PASS_COMPLETE_REMOTE_FILE_BYTES","batch":a.indices,"complete":len(list((ROOT/"verified").glob("*.json")))}))
if __name__=="__main__":main()
