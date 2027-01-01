#!/usr/bin/env python3
"""Create a lossless content-addressed carrier for complete Scalar strict critical evidence."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path
ARCHIVE=dict(bytes=290372804,sha256="6aa20893c3a993691a4fbe311aeec1276ec8803fcdc77ff0f8aa8c4992f270e3")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary carrier source")
 a=p.stat();b=p.read_bytes();z=p.stat();v=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and v(a)==v(z)and len(b)==a.st_size,"whole stable carrier input");return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole saved carrier file");return pin(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("archive-root","git-root","review-root","census","git-inputs","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),"fresh carrier");a.output.mkdir(parents=True);start=time.monotonic()
 c=json.loads(read(a.census));need(c["archive"]==ARCHIVE and c["members"]==1452,"whole original census")
 selected=[];direct=["custody/","custody/artifact/custody/","custody/artifact/custody/artifact/scalar-runtime/","custody/artifact/custody/artifact/scalar-runtime/worker/"]
 for r in c["files"]:
  n=r["name"];wanted=n.startswith(("formal-audit/","preflight/","custody/artifact/formal-readback/"))
  wanted= wanted or any(n.startswith(p)and"/"not in n[len(p):]and not n.endswith(".zip")for p in direct)
  wanted= wanted or n=="custody/artifact/custody/artifact/scalar-runtime/worker/LIVE_FAMILIES_COMPLETE.zip"
  if wanted:selected.append(("original/"+n,a.archive_root/n,dict(kind="original-artifact-member",name=n,archive=ARCHIVE),r))
 need(sum(n.endswith("COMPLETE_PROOF.jsonl.gz")for n,_,_,_ in selected)==7,"all seven complete proofs")
 need(sum(n.endswith("COMPLETE_MUTATED_CAPSULE.zip")for n,_,_,_ in selected)==6,"all six complete mutants")
 need(sum(n.endswith("LIVE_FAMILIES_COMPLETE.zip")for n,_,_,_ in selected)==1,"complete positive capsule")
 bindings=json.loads(read(a.git_inputs))
 for r in bindings["files"]:selected.append(("independent-git/"+r["path"],a.git_root/r["path"],dict(kind="independent-fixed-Git-source",repository=bindings["repository"],head=bindings["head"],path=r["path"]),r))
 for p in sorted(a.review_root.rglob("*")):
  if p.is_file():selected.append(("independent-review/"+p.relative_to(a.review_root).as_posix(),p,dict(kind="actual-independent-pure-review"),None))
 selected += [("evidence/COMPLETE_ORIGINAL_ARTIFACT_CENSUS.json",a.census,dict(kind="complete-original-census"),None),("evidence/GIT_INPUT_BINDINGS.json",a.git_inputs,dict(kind="independent-Git-bindings"),None)]
 need(len({r[0]for r in selected})==len(selected),"unique logical carrier paths")
 entities=[];objects={};sources={};total=0
 for n,p,origin,want in selected:
  b=read(p);ident=pin(b);g=git(b);key=ident["sha256"];object_name="objects/"+key+".bin"
  if want:need(ident=={k:want[k]for k in("bytes","sha256")}and g==want["git_blob_sha"],"whole selected original identity")
  if key in objects:need(read(sources[key])==b,"whole content alias equality")
  else:objects[key]=dict(path=object_name,**ident,git_blob_sha=g);sources[key]=p
  entities.append(dict(path=n,object=object_name,**ident,git_blob_sha=g,origin=origin));total+=len(b)
 need(total<268435456,"bounded complete logical carrier")
 manifest=dict(schema="heptatorch.scalar-strict.complete-critical-body-manifest.v1",original_run=53059745018,attempt=1,
  original_head="997b01f442ffc7dcd10a81d1599821747114a9c0",original_artifact=ARCHIVE,
  entities=sorted(entities,key=lambda r:r["path"]),entity_count=len(entities),logical_bytes=total,
  objects=sorted(objects.values(),key=lambda r:r["path"]),object_count=len(objects),unique_body_bytes=sum(r["bytes"]for r in objects.values()),
  all_seven_original_proofs=True,all_six_complete_mutant_capsules=True,complete_positive_capsule=True,
  complete_actual_stdout_protocol_fixture=True,complete_independent_git53=True,
  original_whole_290MB_ZIP_carried=False,original_whole_144MB_readback_ZIP_carried=False,original_whole_45MB_runtime_ZIP_carried=False,
  native_executed=False,model_executed=False,runtime_qualified=False,whole_frontend_qualified=False,new_combined_image_admitted=False)
 mr=enc(manifest);save(a.output/"BODY_MANIFEST.json",mr);carrier=a.output/"critical-body-carrier.tar.xz"
 def add(t,n,b):
  info=tarfile.TarInfo(n);info.size=len(b);info.mode=0o600;info.uid=info.gid=info.mtime=0;info.uname=info.gname="";t.addfile(info,io.BytesIO(b))
 def order(item):
  key,r=item;p=sources[key];group=0 if p.suffix==".zip"else 1 if p.name=="COMPLETE_PROOF.jsonl.gz"else 2
  return(group,-r["bytes"]if group==0 else 0,str(p))
 with lzma.LZMAFile(carrier,"x",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[dict(id=lzma.FILTER_LZMA2,preset=6,dict_size=33554432)])as f:
  with tarfile.open(fileobj=f,mode="w|",format=tarfile.USTAR_FORMAT)as tar:
   add(tar,"MANIFEST.json",mr)
   for key,r in sorted(objects.items(),key=order):
    b=read(sources[key]);need(pin(b)=={k:r[k]for k in("bytes","sha256")},"all carrier originals unchanged");add(tar,r["path"],b)
 packed=read(carrier);d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1073741824);decoded=d.decompress(packed,max_length=536870913)
 need(len(decoded)<=536870912 and d.eof and not d.unused_data,"single whole bounded XZ CRC64 EOF")
 with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:")as tar:
  members=tar.getmembers();need(len(members)==1+len(objects)and len({m.name for m in members})==len(members),"whole unique manifest plus bodies")
  need(tar.extractfile("MANIFEST.json").read()==mr,"whole manifest inverse")
  for r in objects.values():
   m=tar.getmember(r["path"]);need(m.isfile()and m.size==r["bytes"],"whole ordinary body")
   b=tar.extractfile(m).read();need(pin(b)=={k:r[k]for k in("bytes","sha256")}and git(b)==r["git_blob_sha"]and b==read(sources[r["sha256"]]),"whole exact body reverse")
 cp=pin(packed);parts=[]
 for i,off in enumerate(range(0,len(packed),262144)):
  b=packed[off:off+262144];item=dict(schema="heptatorch.scalar-strict.complete-body-carrier-part.v1",carrier=cp,index=i,offset=off,raw=pin(b),base64=base64.b64encode(b).decode())
  n="parts/part-"+str(i).zfill(3)+".json";p=save(a.output/n,enc(item));parts.append(dict(path=n,index=i,offset=off,raw=pin(b),serialized=p))
 result=dict(schema="heptatorch.scalar-strict.complete-body-carrier.v1",carrier=cp,tar=pin(decoded),manifest=pin(mr),part_count=len(parts),parts=parts,
  complete_XZ_CRC64_EOF=True,complete_manifest_and_all_objects_reverse_equal=True,entity_count=len(entities),logical_bytes=total,
  object_count=len(objects),unique_body_bytes=manifest["unique_body_bytes"],original_archive=ARCHIVE,whole_original_archive_carried=False,
  native_executed=False,model_executed=False,local_compression_and_full_inverse_elapsed_seconds=time.monotonic()-start)
 rp=save(a.output/"TRANSPORT.json",enc(result))
 print(json.dumps(dict(status="PASS_COMPLETE_LOSSLESS_CRITICAL_CARRIER",transport=rp,carrier=cp,manifest=pin(mr),entities=len(entities),objects=len(objects),logical_bytes=total,unique_bytes=manifest["unique_body_bytes"],parts=len(parts),elapsed_seconds=result["local_compression_and_full_inverse_elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
