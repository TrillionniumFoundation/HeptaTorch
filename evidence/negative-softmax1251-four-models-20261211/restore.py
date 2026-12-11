#!/usr/bin/env python3
"""Restore complete model originals from a SHA256-addressed archive.

--streaming-check is an exhaustive per-member restore/verify/unlink procedure.
It does not claim simultaneous materialization of a second complete output tree.
"""
import argparse,hashlib,io,json,lzma,os,pathlib,shutil,stat,tarfile
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def pathcheck(value):
 need(isinstance(value,str)and value,"path text")
 p=pathlib.PurePosixPath(value)
 need(not p.is_absolute()and".."not in p.parts and str(p)==value,"unsafe member path")
 return p
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--catalog",type=pathlib.Path,required=True)
 p.add_argument("--index",type=pathlib.Path,required=True)
 p.add_argument("--archive-directory",type=pathlib.Path,required=True)
 p.add_argument("--out",type=pathlib.Path,required=True)
 p.add_argument("--report",type=pathlib.Path,required=True)
 p.add_argument("--streaming-check",action="store_true")
 a=p.parse_args();idx=json.loads(a.index.read_bytes())
 compressed=a.catalog.read_bytes()
 need(sha(compressed)==idx["catalog"]["compressed_sha256"]and len(compressed)==idx["catalog"]["compressed_bytes"],"whole compressed catalog")
 plain=lzma.decompress(compressed)
 need(sha(plain)==idx["catalog"]["sha256"]and len(plain)==idx["catalog"]["bytes"],"whole catalog")
 catalog=json.loads(plain);rows=catalog["members"]
 need(catalog["schema"]=="heptatorch.complete-model-originals-cas.v1","catalog schema")
 need(len(rows)==catalog["member_count"]and sum(r["bytes"]for r in rows)==catalog["original_bytes"],"full member census")
 byobject={};paths=set()
 for row in rows:
  pathcheck(row["archive_path"]);need(row["archive_path"]not in paths,"duplicate original path")
  paths.add(row["archive_path"]);byobject.setdefault(row["sha256"],[]).append(row)
 need(len(byobject)==catalog["unique_objects"],"unique object census")
 pieces=[];offset=0
 for part in idx["volumes"]:
  pathcheck(part["file"]);raw=(a.archive_directory/part["file"]).read_bytes()
  need(part["offset"]==offset and len(raw)==part["bytes"]and sha(raw)==part["sha256"]and git(raw)==part["git_blob_sha1"],"whole archive volume")
  pieces.append(raw);offset+=len(raw)
 packed=b"".join(pieces)
 need(sha(packed)==idx["archive"]["sha256"]and len(packed)==idx["archive"]["bytes"],"whole reconstructed archive")
 need(not a.out.exists()and not a.out.is_symlink(),"new absent output")
 if not a.streaming_check:
  need(shutil.disk_usage(a.out.parent).free>=catalog["original_bytes"]+(1<<30),"insufficient space for full independent output; use bounded streaming check separately")
 a.out.mkdir(parents=True)
 seen=set();restored=set();mode_counts={};max_single=0
 with tarfile.open(fileobj=io.BytesIO(packed),mode="r:xz")as tf:
  for member in tf:
   name=member.name
   need(member.isfile()and not member.islnk()and not member.issym()and name.startswith("objects/"),"regular CAS member")
   key=name[8:];need(len(key)==64 and key in byobject and key not in seen and name=="objects/"+key,"exact CAS path")
   stream=tf.extractfile(member);need(stream is not None,"CAS reader")
   raw=stream.read()
   need(sha(raw)==key,"complete CAS bytes")
   for row in byobject[key]:
    need(len(raw)==row["bytes"]and git(raw)==row["git_blob_sha1"],"complete original object")
    target=a.out.joinpath(*pathcheck(row["archive_path"]).parts)
    target.parent.mkdir(parents=True,exist_ok=True)
    need(target.resolve().is_relative_to(a.out.resolve()),"escaped output")
    fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row["mode"])
    with os.fdopen(fd,"wb")as stream:stream.write(raw)
    os.chmod(target,row["mode"])
    st=target.lstat()
    need(stat.S_ISREG(st.st_mode)and not target.is_symlink()and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==row["mode"],"independent regular file/mode")
    actual=target.read_bytes()
    need(actual==raw and sha(actual)==row["sha256"]and git(actual)==row["git_blob_sha1"],"full restored original bytes")
    restored.add(row["archive_path"]);mode_counts[str(row["mode"])]=mode_counts.get(str(row["mode"]),0)+1
    max_single=max(max_single,len(raw))
    if a.streaming_check:
     # Only this create-only test output is unlinked; no original, payload,
     # archive, reference or external path is ever removed.
     target.unlink()
   seen.add(key)
 need(seen==set(byobject)and restored==paths,"complete restored member and CAS census")
 actual={p.relative_to(a.out).as_posix()for p in a.out.rglob("*")if p.is_file()}
 need(actual==(set()if a.streaming_check else paths),"exact final output file census")
 need(not any(p.is_symlink()for p in a.out.rglob("*")),"no output links")
 report={"status":"PASS_ALL_ORIGINAL_MEMBERS_RESTORED_AND_BYTE_MODE_VERIFIED",
 "member_count":len(rows),"original_bytes":catalog["original_bytes"],"unique_objects":len(byobject),
 "bounded_streaming_member_restoration":a.streaming_check,"full_output_tree_materialized":not a.streaming_check,
 "all_restored_files_created_regular_single_link":True,"all_bytes_SHA256_GitSHA1_modes_verified":True,
 "maximum_single_temporary_file_bytes":max_single,"mode_counts":mode_counts,
 "archive_sha256":idx["archive"]["sha256"],"catalog_sha256":idx["catalog"]["sha256"],
 "candidate_native_qualification":False,"OS_transaction_rollback_claimed":False}
 with a.report.open("x")as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
