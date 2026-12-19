"""Restore exact new H step16 raw bytes and all135 joined immutable067 cold inputs."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path
INDEX=dict(bytes=237631,sha256="75a2c5908ea9b68a423ae3a6e3da8693f34cef03a7f5b3ffbaf92f96379c7133")
COLD_INDEX=dict(bytes=624246,sha256="12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read_package(package,wanted):
 raw=(package/"archive-index.json").read_bytes();need(pin(raw)==wanted,"complete fixed archive index");index=json.loads(raw)
 chunks=[];at=0
 for row in index["parts"]:
  text=(package/row["path"]).read_bytes();need(pin(text)==row["encoded"]and text.endswith(b"\n"),"entire encoded chunk")
  b=base64.b64decode(text[:-1],validate=True);need(pin(b)==row["raw"]and row["offset"]==at,"entire contiguous raw chunk");chunks.append(b);at+=len(b)
 compressed=b"".join(chunks);need(pin(compressed)==index["archive"],"complete original gzip")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);payload=d.decompress(compressed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(payload)==index["uncompressed"],"gzip CRC EOF and complete payload")
 data=json.loads(payload);need(data["schema"]=="heptatorch.complete-original-deduplicated-files.v1"and data["files"]==index["files"],"complete original records")
 need(len(data["files"])==index["file_count"]and len(data["blobs"])==index["blob_count"],"whole archive populations")
 need(len({r["path"]for r in data["files"]})==len(data["files"])and {r["sha256"]for r in data["files"]}==set(data["blobs"]),"closed member/blob coverage")
 blobs={}
 for sha,text in data["blobs"].items():
  b=base64.b64decode(text,validate=True);need(hashlib.sha256(b).hexdigest()==sha,"every complete blob SHA");blobs[sha]=b
 need(sum(r["bytes"]for r in data["files"])==index["materialized_bytes"],"full original byte extent")
 for row in data["files"]:need(pin(blobs[row["sha256"]])=={k:row[k]for k in("bytes","sha256")}and row["nlink"]==1,"every full original member")
 return raw,index,data,blobs
def write(root,row,b):
 rel=Path(row["path"]);need(not rel.is_absolute()and ".."not in rel.parts and "\\"not in row["path"],"safe exact member")
 need(pin(b)=={k:row[k]for k in("bytes","sha256")},"entire member identity")
 p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(row["mode"]);s=p.lstat()
 need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]and p.read_bytes()==b,"actual entire restored bytes and mode")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("package","cold-package","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();os.umask(0o022)
 _,index,data,blobs=read_package(a.package,INDEX);coldraw,cold,colddata,coldblobs=read_package(a.cold_package,COLD_INDEX)
 need(index["file_count"]==196 and index["blob_count"]==136 and cold["file_count"]==1225 and cold["blob_count"]==465,"complete two frozen scopes")
 need(index["external_original_cold_index"]==COLD_INDEX and data["external_original_cold_members"]==index["external_original_cold_members"]and len(data["external_original_cold_members"])==135,"whole external cold join")
 own={r["path"]:r for r in data["files"]};need(blobs[own["basis/full-original067-index.json"]["sha256"]]==coldraw,"whole old index physically inside new archive")
 a.output.mkdir(parents=True,exist_ok=False);root=a.output/"files";root.mkdir();coldroot=a.output/"cold-inputs";coldroot.mkdir()
 for row in data["files"]:write(root,row,blobs[row["sha256"]])
 prior={r["path"]:r for r in colddata["files"]};aliases=[]
 for member in data["external_original_cold_members"]:
  alias=member["original_archive_member"];row=prior[alias];need(row==member["original_archive_record"],"entire original cold historical record")
  current=member["current_physical"];need({k:current[k]for k in("bytes","sha256","mode")}=={k:row[k]for k in("bytes","sha256","mode")}and current["nlink"]==1,"whole observed current cold bytes and mode")
  write(coldroot,row,coldblobs[row["sha256"]]);aliases.append(alias)
 need(len(set(aliases))==135 and {p.relative_to(coldroot).as_posix()for p in coldroot.rglob("*")if p.is_file()}==set(aliases),"all135 physical cold inputs restored")
 need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(own),"complete196 raw files restored")
 pure=json.loads((root/"original/strict-v1/pure/report.json").read_bytes());native=root/"original/native-observed-v1/native/report.json";reference=root/"reference/adam-step-word-f64-report.json"
 need(pin(native.read_bytes())==pure["native"]and pin(reference.read_bytes())==pure["reference"]and pure["difference_count"]==0 and pure["differences"]==[]and pure["snapshots"]==3168 and pure["frames"]==12744,"whole native/reference/strict relationship")
 report=dict(status="PASS_COMPLETE196_ORIGINALS_AND135_FROZEN_COLD_MEMBERS_REASSEMBLY",schema="heptatorch.step-word-F64.H-archive-reassembly.v1",index=INDEX,cold_index=COLD_INDEX,archive=index["archive"],uncompressed=index["uncompressed"],files=196,blobs=136,cold_members=135,all_old1225_members_and465_blobs_validated=True,all_original_physical_identities_preserved_as_historical_records=True,all_restored_files_are_new_physical_objects=True,native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False)
 with(a.output/"report.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
