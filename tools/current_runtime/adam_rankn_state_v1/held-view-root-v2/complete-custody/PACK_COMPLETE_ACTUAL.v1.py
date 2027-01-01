#!/usr/bin/env python3
"""Whole read-only custody of the two exact Adam held-view work roots; executes no saved worker."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/owner")
ROOT=Path(__file__).resolve().parent
INPUTS={"history-step2-v1":BASE/"adam-rankn-step2-v1","current-held-view-root-v2":BASE/"adam-held-view-root-v2"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 v=physical(p);need(stat.S_ISREG(v["st_mode"])and not p.is_symlink(),"ordinary original file");b=p.read_bytes();need(physical(p)==v and len(b)==v["st_size"],"whole same input and EOF");return b,v
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only artifact");f.flush()
 need(p.read_bytes()==b,"whole output readback")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 out=ROOT/"actual-v1";out.mkdir(exist_ok=False);archive=out/"COMPLETE_ACTUAL_ARTIFACT.zip";rows=[];files={}
 for label,root in INPUTS.items():
  need(root.is_dir()and not root.is_symlink(),"exact original root")
  for p in sorted(root.rglob("*")):
   need(not p.is_symlink(),"no links in originals")
   if p.is_file():files[label+"/"+p.relative_to(root).as_posix()]=p
 need(len(files)==724,"exact observed two-root population")
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for name,p in sorted(files.items()):
   b,meta=read(p);q=zipfile.ZipInfo(name,(1980,1,1,0,0,0));q.compress_type=zipfile.ZIP_DEFLATED;q.create_system=3;q.external_attr=(meta["st_mode"]&0xffff)<<16;q.flag_bits|=0x800;z.writestr(q,b,compresslevel=6)
   rows.append(dict(path=name,source_path=str(p),content=pin(b),historical_physical=meta))
 carrier=archive.read_bytes();reconstruction=out/"independent-restoration";reconstruction.mkdir()
 byname={x["path"]:x for x in rows};checks=[]
 with zipfile.ZipFile(archive)as z:
  info=z.infolist();need(len(info)==len(rows)and {x.filename for x in info}==set(byname),"whole original ZIP member population")
  for q in info:
   row=byname[q.filename];offset=q.header_offset;need(carrier[offset:offset+4]==b"PK\x03\x04","local header")
   fn,extra=struct.unpack_from("<HH",carrier,offset+26);bodyat=offset+30+fn+extra;packed=carrier[bodyat:bodyat+q.compress_size];d=zlib.decompressobj(-15);body=d.decompress(packed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(packed)==q.compress_size,"whole raw DEFLATE end")
   need(len(body)==q.file_size and zlib.crc32(body)&0xffffffff==q.CRC and pin(body)==row["content"]and z.read(q)==body,"whole ZIP CRC/SHA/Git independent decode")
   original,meta=read(files[q.filename]);need(original==body and meta==row["historical_physical"],"all original contents and nine historical fields unchanged")
   p=reconstruction/q.filename;put(p,body);os.chmod(p,meta["st_mode"]&0o777);os.utime(p,ns=(meta["st_mtime_ns"],meta["st_mtime_ns"]));restored,now=read(p)
   need(restored==body and now["st_mode"]==meta["st_mode"]and now["st_mtime_ns"]==meta["st_mtime_ns"],"whole independent restored bytes/mode/mtime")
   row["restored_physical"]=now;row["new_entity_not_original_inode"]=True
   checks.append(dict(path=q.filename,header_offset=offset,body_offset=bodyat,compressed_bytes=q.compress_size,decoded_bytes=len(body),CRC32=q.CRC,complete_deflate_EOF=True))
 index=dict(schema="heptatorch.adam-held-view.complete-actual-custody.v1",archive=pin(carrier),source_roots={k:str(v)for k,v in INPUTS.items()},files=rows,ZIP_members=checks,files_count=len(rows),decoded_bytes=sum(x["content"]["bytes"]for x in rows),all_original_nine_fields_and_bytes_unchanged=True,all724_complete_members_independently_restored=True,original_native28_not_retried=True,historical_45780_remains_failed_resource=True,historical_19_damaged_owner_tests_not_reexecuted_or_qualified=True,no_native_VM_or_Torch_executed=True,aggregate_cgroup_qualification=False,whole_Adam_qualification=False)
 put(out/"COMPLETE_ARTIFACT_INDEX.json",enc(index))
 parts=[];chunk=524288
 for i,offset in enumerate(range(0,len(carrier),chunk)):
  body=carrier[offset:offset+chunk];doc=dict(schema="heptatorch.complete-lossless-base64-part.v1",index=i,offset=offset,decoded=pin(body),whole_archive=pin(carrier),base64=base64.b64encode(body).decode());raw=enc(doc);name="part-%04d.json"%i;put(out/"parts"/name,raw);parts.append(dict(path="parts/"+name,content=pin(raw),decoded=pin(body),offset=offset))
 joined=b"".join(base64.b64decode(json.loads((out/x["path"]).read_bytes())["base64"],validate=True)for x in parts);need(joined==carrier,"whole complete part inverse")
 report=dict(schema="heptatorch.adam-held-view.complete-custody-process.v1",status="PASS_COMPLETE724_CRC_SHA_GIT_EOF_AND_RESTORATION",archive=pin(carrier),index=pin((out/"COMPLETE_ARTIFACT_INDEX.json").read_bytes()),files_count=len(rows),decoded_bytes=index["decoded_bytes"],parts=parts,parts_count=len(parts),all_original_files_unchanged=True,actual_readback_checks=len(checks),new_execution_not_requested=True,historical_failures_preserved=True,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<90,"original custody bounds");signal.alarm(0);put(out/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","archive","files_count","decoded_bytes","parts_count","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
