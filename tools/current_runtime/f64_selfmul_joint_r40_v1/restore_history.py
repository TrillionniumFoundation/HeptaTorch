"""Restore and verify every archived byte from the preserved failed attempts."""
import argparse,base64,io,sys,tarfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);out=c.direct(a.output);idx=c.index(pkg,a.inputs_sha256)
 c.need(not out.exists()and out.parent.is_dir()and pkg not in out.parents,"fresh external history directory")
 manifest=c.parse(c.read(pkg/"history/MANIFEST.json",idx["files"]["history/MANIFEST.json"])[0]);chunks=[]
 for row in manifest["parts"]:
  raw=c.read(pkg/c.relative(row["path"]),row)[0];chunks.append(base64.b64decode(raw,validate=True))
 archive=b"".join(chunks);c.need(len(archive)==manifest["archive"]["bytes"]and c.sha(archive)==manifest["archive"]["sha256"],"complete exact history archive")
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
  members=tf.getmembers();names=[row.name for row in members];c.need(len(names)==len(set(names))==manifest["members"],"complete unique archive membership")
  for member in members:c.need(member.isfile()and c.relative(member.name).as_posix()==member.name,"safe regular archive member")
  ip=manifest["member_index"];ir=tf.extractfile(ip["path"]).read();c.need(len(ir)==ip["bytes"]and c.sha(ir)==ip["sha256"],"pinned complete member index")
  im=c.parse(ir);expected={row["path"]:row for row in im["members"]};c.need(len(expected)==len(im["members"])and set(expected)|{ip["path"]}==set(names),"all indexed members present without extras")
  expected[ip["path"]]={"path":ip["path"],"bytes":ip["bytes"],"sha256":ip["sha256"],"mode":0o600};c.unchanged();out.mkdir(mode=0o700);outputs={}
  for member in members:
   raw=tf.extractfile(member).read();entry=expected[member.name];c.need(len(raw)==entry["bytes"]and c.sha(raw)==entry["sha256"]and member.mode==entry["mode"],"full archived member bytes SHA256 and mode")
   target=out/c.relative(member.name);c.put(target,raw);target.chmod(member.mode&0o777);outputs[member.name]=c.read(target,entry)[1]
 c.need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==set(outputs),"complete restored tree membership")
 c.unchanged();report={"schema":"heptatorch.selfmul-joint.history-restore.r40.v1","status":"PASS_ALL_HISTORY_MEMBERS","files":len(outputs),"original_failure_payload_files":manifest["payload_files"],"archive":manifest["archive"],"member_index":ip,"all_members_full_byte_sha_and_mode_verified":True,"all_input_bytes_and_nine_fields_unchanged":True,"native_or_torch_executed":False,"source_archive_modified":False,"full_pytorch_rewrite_complete":False}
 pin=c.put(out/"RESTORE_HISTORY_REPORT.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":pin}).decode(),end="",flush=True)
if __name__=="__main__":main()
