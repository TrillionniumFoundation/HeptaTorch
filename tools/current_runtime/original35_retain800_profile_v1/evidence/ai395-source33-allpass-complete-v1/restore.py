#!/usr/bin/env python3
"""Restore every original all33-source record and verify complete byte identities."""
import argparse,hashlib,json,lzma,stat,tarfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--packet",type=Path,default=Path(__file__).resolve().parent);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 root=a.packet.resolve();out=a.output.absolute();need(out.resolve()==out and not out.exists(),"new independent output required");out.mkdir(parents=True)
 t=json.loads((root/"transport-index.json").read_bytes())
 def restore(parts,name,expected):
  p=out/name;offset=0
  with p.open("xb")as f:
   for row in parts:
    b=(root/row["path"]).read_bytes();need(row["offset"]==offset and len(b)==row["bytes"]and sha(b)==row["sha256"],"complete transport member");f.write(b);offset+=len(b)
  b=p.read_bytes();need(len(b)==expected["bytes"]and sha(b)==expected["sha256"],"complete transport object");return p,b
 archive,_=restore(t["parts"],"complete-records.tar.xz",t["archive"])
 _,z=restore(t["index_parts"],"index.json.xz",t["compressed_index"]);ib=lzma.decompress(z)
 need(len(ib)==t["index"]["bytes"]and sha(ib)==t["index"]["sha256"],"whole original archive index");(out/"index.json").write_bytes(ib);idx=json.loads(ib)
 need(idx["member_count"]==313 and idx["member_bytes"]==102369213 and idx["source_stages_pass"]==33 and idx["source_stages_fail"]==0 and idx["candidate_files"]==18807,"entire original all33 actual source population")
 need(idx["original206_whole_inverses"]==206 and idx["original_groups"]==35 and idx["original_cases"]==16365 and idx["mandatory_F64_cases"]==1124 and idx["mandatory_F64_sessions"]==1175 and idx["numerical_qualification"]is False and idx["formal_original35_gate"]=="OPEN","all original source and numerical denominators, with no numeric qualification")
 expected={r["path"]:r for r in idx["files"]};need(len(expected)==313,"unique full original catalog");target=out/"original";target.mkdir();seen=set();records=[]
 with tarfile.open(archive,"r:xz")as tf:
  for m in tf:
   need(m.isfile()and m.name in expected and m.name not in seen,"only declared unique regular members");rel=Path(m.name);need(not rel.is_absolute()and".."not in rel.parts,"safe whole original member")
   r=expected[m.name];b=tf.extractfile(m).read();need(m.size==len(b)==r["bytes"]and sha(b)==r["sha256"]and blob(b)==r["git_blob"]and stat.S_IMODE(m.mode)==r["mode"],"full member bytes/SHA/Git blob/mode")
   p=target/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b)
   p.chmod(r["mode"]);q=p.read_bytes();need(q==b and stat.S_IMODE(p.stat().st_mode)==r["mode"]and p.stat().st_nlink==1,"independent full readback")
   records.append(dict(path=m.name,bytes=len(q),sha256=sha(q),git_blob=blob(q),mode=stat.S_IMODE(p.stat().st_mode)));seen.add(m.name)
 need(seen==set(expected)and sum(r["bytes"]for r in records)==102369213,"all313 originals")
 copy=json.loads((target/"complete-v3/actual-v1/integrated/copied-original-reference-snapshots.json").read_bytes())
 need(copy["installed_members"]==len(copy["files"])==12567 and copy["installed_bytes_per_copy"]==751277549,"whole original copied snapshot census")
 actual=json.loads((target/"complete-v3/actual-v1/original33/report.json").read_bytes())
 need(actual["status"]=="PASS_SOURCE_ADMISSION_ONLY"and actual["failures"]==[]and len(actual["stages"])==33 and all(row["status"]=="PASS_SOURCE_ADMISSION_ONLY"for row in actual["stages"]),"all33 full actual stage reports")
 report=dict(schema="heptatorch.original35.source33-allpass-complete-independent-restore.v1",status="PASS_ALL313_FULL_BYTES_SHA_GIT_BLOB_AND_MODES",original_count=313,original_bytes=102369213,files=records,archive=t["archive"],index=t["index"],complete_original33_stages=33,original33_pass=33,original33_fail=0,independent_reference_members_per_copy=12567,immutable_reference_bytes_per_copy=751277549,original_source_files=206,original_groups=35,original_cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175,Torch_executed=False,native_executed=False,numerical_qualification=False,formal_original35_gate="OPEN",explicit_nonduplicated_file_count=len(idx["unchanged_candidate_copies_explicitly_not_duplicated"]),candidate_delta_count=len(idx["candidate_delta_files"]))
 rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"restore-report.json").write_bytes(rb)
 print(json.dumps(dict(status=report["status"],members=313,bytes=102369213,report=dict(bytes=len(rb),sha256=sha(rb))),sort_keys=True))
if __name__=="__main__":main()

