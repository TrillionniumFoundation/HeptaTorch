import sys,json,pathlib,hashlib,tarfile,lzma,io,os,time,traceback
q=json.load(sys.stdin);A=pathlib.Path(q["basis"]);O=pathlib.Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(name,v):
 b=v if isinstance(v,bytes)else enc(v);p=O/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
def filepin(p):
 h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b);size+=len(b)
 return{"path":str(p),"bytes":size,"sha256":h.hexdigest()}
put("controller.py",q["controller"].encode());put("REQUEST.json",q);ar=json.loads((A/"REPORT.json").read_bytes());old=json.loads((A/"FULL_MEMBERS.json").read_bytes());assert filepin(A/"complete-host.tar.xz")==ar["full_archive"]
full=[];public=[];excluded=[];groups={}
def excluded_reason(r):
 parts=r.split("/")
 if parts[0]=="joint-v6-basis-recovery-v1" and len(parts)>1 and parts[1].startswith("candidate.basis") and (r.endswith(".hepta")or "/client/"in r):return "duplicate_historical_source_restore_intermediate"
 if "cold1"in parts and r.endswith(".hepta"):return "duplicate_exact_source_copied_into_cold_build"
 if "/inputs/native-inputs/"in r and parts[-1]in("runtime.hepta","heptatorch"):return "duplicate_same_image_or_runtime_bound_into_regression"
 if parts[0]=="paired-basis-restore-v1" and parts[1]=="candidate":return "duplicated_exact_paired_source60_publicly_restorable"
 if parts[0]=="joint-v6-basis-recovery-v1" and parts[1]in("candidate","package"):return "duplicated_exact_jointv6_source_or_parent_package_publicly_restorable"
 if "candidate"in parts or "reverse-source"in parts:return "duplicated_source_tree_full_bytes_in_host_archive_and_source_proofs"
 if parts[0]in("publication-v1","publication-v2") and r.startswith(parts[0]+"/package/public/"):
  if parts[0]=="publication-v1" and parts[-1]in("build.py","INPUTS.json","BUILDER_DERIVATION.json"):return None
  return "duplicate_of_published_public_package_member"
 if "cold1"in parts:
  leaf=parts[-1]
  if leaf in("heptatorch","link.request.bin","link.reply.bin","link.reply.raw") or leaf.endswith(".o") or leaf in("stack-module-compiler","stack-linker-session"):return "cold_binary_product_or_binary_link_frame_reproducible_from_pinned_source_and_tools"
 if any(p.startswith("part-")and p.endswith(".b64")for p in parts):return "duplicate_frozen_dependency_archive_piece_original_public_or_host_archive"
 return None

for previous in old["files"]:
 f=dict(previous);f.pop("host_only_reason",None);why=excluded_reason(f["path"]);f["public_evidence"]=why is None
 if why:f["host_only_reason"]=why;excluded.append(f)
 else:public.append(f)
 full.append(f);g=groups.setdefault(why or "public",{"files":0,"bytes":0});g["files"]+=1;g["bytes"]+=f["bytes"]
by={f["path"]:f for f in full};selected={f["path"]:f for f in public};seen=set();blobs={};start=time.monotonic()
with lzma.open(O/"evidence.tar.xz","xb",format=lzma.FORMAT_XZ,preset=6)as z:
 with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as out,tarfile.open(A/"complete-host.tar.xz","r:xz")as inp:
  for m in inp:
   assert m.isfile()and m.name in by and m.name not in seen;memb=by[m.name];assert m.size==memb["bytes"]and m.mode==memb["mode"];b=inp.extractfile(m).read();assert pin(b)=={k:memb[k]for k in("bytes","sha256")};seen.add(m.name)
   if m.name in selected:
    sha=memb["sha256"]
    if sha not in blobs:
     ti=tarfile.TarInfo("blobs/"+sha);ti.size=len(b);ti.mode=0o644;ti.uid=ti.gid=0;ti.uname=ti.gname="";ti.mtime=0;out.addfile(ti,io.BytesIO(b));blobs[sha]=len(b)
   if len(seen)%5000==0:print(json.dumps({"stage":"deduplicated-archive","read_members":len(seen),"blob_count":len(blobs)}),flush=True)
assert seen==set(by)
found=set()
with tarfile.open(O/"evidence.tar.xz","r:xz")as t:
 for m in t:
  assert m.isfile()and m.name.startswith("blobs/");sha=m.name[6:];assert sha in blobs and sha not in found and m.mode==0o644 and m.size==blobs[sha];b=t.extractfile(m).read();assert hashlib.sha256(b).hexdigest()==sha;found.add(sha)
assert found==set(blobs)
fm=put("FULL_MEMBERS.json",{"schema":"heptatorch.f64-partition.complete-custody.r43.v2","root":old["root"],"files":full,"count":len(full),"source_bytes":sum(f["bytes"]for f in full),"original_physical_identity_from_verified_v1_archive":True})
pm=put("PUBLIC_MEMBERS.json",{"schema":"heptatorch.f64-partition.public-evidence-members.r43.v2","files":public,"count":len(public),"source_bytes":sum(f["bytes"]for f in public),"archive_storage":"sha256_blobs","unique_blobs":len(blobs),"unique_blob_bytes":sum(blobs.values()),"excluded_host_only_count":len(excluded)})
em=put("EXCLUDED.json",{"files":excluded,"groups":groups,"all_excluded_present_in_complete_host_archive":True})
for name in("FULL_MEMBERS.json","PUBLIC_MEMBERS.json","EXCLUDED.json"):
 with lzma.open(O/(name+".xz"),"xb",format=lzma.FORMAT_XZ,preset=6)as z:z.write((O/name).read_bytes())
report={"status":"PASS_COMPLETE_HOST_AND_PUBLIC_EVIDENCE_ARCHIVES_VERIFIED","archive_storage":"sha256_blobs","all_original_nine_fields_and_membership_unchanged":ar["all_original_nine_fields_and_membership_unchanged"],"complete_host_full_bytes_reverified":True,"full_archive":ar["full_archive"],"public_archive":filepin(O/"evidence.tar.xz"),"full_members":fm,"public_members":pm,"excluded":em,"compressed_manifests":{n:filepin(O/n)for n in("FULL_MEMBERS.json.xz","PUBLIC_MEMBERS.json.xz","EXCLUDED.json.xz")},"full_verify":{"members":len(full),"bytes":sum(f["bytes"]for f in full),"all_modes_and_full_bytes_match":True},"public_verify":{"members":len(public),"bytes":sum(f["bytes"]for f in public),"unique_blobs":len(blobs),"unique_blob_bytes":sum(blobs.values()),"all_modes_and_full_bytes_match":True},"groups":groups,"seconds":time.monotonic()-start,"host_archive_public":False,"prior_archive_report":filepin(A/"REPORT.json"),"prior_public_archive_retained":ar["public_archive"]}
rp=put("REPORT.json",report);print(json.dumps({"report":rp,**report}),flush=True)
