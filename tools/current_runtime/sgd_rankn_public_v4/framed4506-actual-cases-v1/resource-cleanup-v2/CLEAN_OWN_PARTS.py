#!/usr/bin/env python3
import base64,hashlib,json,os,pathlib,shutil
R=pathlib.Path("/workspace/heptatorch-precision-rankn-cached-address-v1/transport-cleanup-v2")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def stat(p):
 s=p.stat();return dict(dev=s.st_dev,ino=s.st_ino,size=s.st_size,blocks=s.st_blocks,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
raw=(R/"PLAN.json").read_bytes();assert pin(raw)["sha256"]=="d902f37338fc260526dd724cebccf00423a54c9a500d837589c20d72460dcb37"
P=json.loads(raw);rows=[];backup=[];before_free=shutil.disk_usage("/workspace").free
for group in P["groups"]:
 d=pathlib.Path(group["directory"]);zpath=d/"complete.zip";zb=zpath.read_bytes();assert pin(zb)==group["backup"];backup.append(dict(path=str(zpath),pin=pin(zb),physical=stat(zpath)))
 chunks=[]
 for row in group["parts"]:
  p=d/row["name"];assert p.is_file()and not p.is_symlink();b=p.read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")};q=json.loads(b);body=base64.b64decode(q["content_base64"],validate=True);assert pin(body)==q["chunk"];chunks.append(body);rows.append(dict(path=str(p),pin=pin(b),physical=stat(p)))
 assert b"".join(chunks)==zb
save(R/"BEFORE_DELETE.json",enc(dict(schema=P["schema"],plan=pin(raw),whole_backups=backup,all37_checked_parts=rows,workspace_free=before_free)))
for row in rows:
 p=pathlib.Path(row["path"]);assert stat(p)==row["physical"];p.unlink()
for b in backup:assert pin(pathlib.Path(b["path"]).read_bytes())==b["pin"]
report=dict(schema=P["schema"],status="PASS_REMOVED_ONLY_COMPLETE_FROZEN_DUPLICATE_PARTS",plan=pin(raw),before_delete=pin((R/"BEFORE_DELETE.json").read_bytes()),removed=len(rows),allocated_bytes_released=sum(x["physical"]["blocks"]*512 for x in rows),logical_bytes_removed=sum(x["pin"]["bytes"]for x in rows),workspace_free_before=before_free,workspace_free_after=shutil.disk_usage("/workspace").free,all_unique_ZIP_and_INDEX_preserved=True,all_original_sources_and_case_captures_preserved=True,model_executed=False)
save(R/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
