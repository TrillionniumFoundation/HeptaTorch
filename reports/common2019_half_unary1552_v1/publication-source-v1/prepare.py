"""Publish the complete verified Unary1552 archive in bounded exact-byte segments."""
import ast,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
P=json.load(sys.stdin)
BASE=Path("/data/heptatorch-1b03-half-unary1552-complete-publication-v1")
S=BASE/"git-source";assert not S.exists();S.mkdir()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return raw
def pin(p):
 r=read(p);return dict(bytes=len(r),sha256=sha(r))
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
for name,key in(("publisher.py","publisher"),("original_publisher.py","original_publisher"),("prepare.py","self_source")):
 raw=P[key].encode();ast.parse(raw);(S/name).write_bytes(raw)
assert pin(S/"publisher.py")["sha256"]==P["inverse"]["current_sha256"]=="d66cd8e6f64f8d1f37041c9585e3a0b78471e1bffdc29a99239e4b82ae08b70e"
restored=P["publisher"]
for item in reversed(P["inverse"]["substitutions"]):
 assert restored.count(item["after"])==item["count"]
 restored=restored.replace(item["after"],item["before"])
assert restored==P["original_publisher"]and sha(restored.encode())=="9afe9e191f69698ea709ec791d3296c7547fb750d41e92e102c32bf52160ad43"
dump(S/"publisher-scope-inverse.json",P["inverse"]);dump(S/"archive-authority.json",P["authority"])
a=P["authority"];assert a["status"]["job_id"]==a["streams"]["job_id"]=="1a27bdb98c9-10ced-1eb11"
assert a["status"]["state"]=="succeeded"and a["status"]["exit_code"]==0 and a["status"]["output_complete"]and a["status"]["output_durable"]
for c in("stdout","stderr"):
 row=a["streams"][c];raw=bytes.fromhex(row["bytes_hex"])
 assert row["offset"]==0 and row["eof"]and row["next_offset"]==row["size"]==len(raw)and raw==row["text"].encode()
 assert a["status"]["log_bytes"][c]["seen"]==a["status"]["log_bytes"][c]["stored"]==len(raw)
 assert a["status"]["log_synced"][c]and not a["status"]["log_truncated"][c]
assert not a["streams"]["stderr"]["text"]
declared={
 "complete.tar.xz":dict(bytes=81507944,sha256="ea1807822f6827551bbb87ae507091896d58499463309665c670c92297fd10f3"),
 "files.json":dict(bytes=14940739,sha256="b523b7cd29cbf2c7e4670b63734199c0ef04bf818abc162f81eaf0442fdb7831"),
 "archive-receipt.json":dict(bytes=940,sha256="04fd77916b9eed3b7e21f8e80c304fbbaf4ad8c20456792e89947758504459e1"),
 "qualification-summary.json":dict(bytes=58470,sha256="23adfa6659b1267034e0b8b41319e27bf9c880bc0f32012b6c151979ae30c7a7")}
for name,expected in declared.items():assert pin(BASE/name)==expected
receipt=json.loads(read(BASE/"archive-receipt.json"));summary=json.loads(read(BASE/"qualification-summary.json"))
assert receipt["status"]=="PASS_COMPLETE_RAW_ARCHIVE"and receipt["original_cases"]==1552 and not receipt["missing_inputs"]
assert receipt["every_member_name_mode_bytes_and_original_metadata_verified"]and receipt["all_original_input_bytes_and_identities_unchanged"]
assert summary["status"]=="PASS_COMPLETE_ORIGINAL_THREE_GROUPS"and summary["original_cases"]==1552
assert summary["all_original_native_and_both_original_pure_gates_pass"]and summary["all_five_original_failed_authorities_and_complete_prior_raw_included"]
fs=os.statvfs(BASE);assert fs.f_bavail*fs.f_frsize>=10*(1<<30)+3*declared["complete.tar.xz"]["bytes"],"actual complete segment/object budget plus10GiB reserve"
parts=BASE/"parts";parts.mkdir()
whole=read(BASE/"complete.tar.xz");assert sha(whole)==declared["complete.tar.xz"]["sha256"]
rows=[];rebuilt=hashlib.sha256();cursor=0
for number,start in enumerate(range(0,len(whole),6*(1<<20))):
 data=whole[start:start+6*(1<<20)];name="complete.tar.xz.part"+str(number).zfill(3);path=parts/name
 with path.open("xb")as f:f.write(data)
 actual=read(path);assert actual==data
 row=dict(number=number,offset=start,path="evidence/common2019-half-unary1552-complete/archive/"+name,
  source=str(path),bytes=len(data),sha256=sha(data),git_blob_sha1=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest())
 rows.append(row);assert start==cursor;cursor+=len(actual);rebuilt.update(actual)
assert len(rows)==13 and cursor==len(whole)==81507944 and rebuilt.hexdigest()==declared["complete.tar.xz"]["sha256"]
dump(BASE/"archive-parts.json",dict(schema="heptatorch.unary1552.complete-archive-parts.v1",
 status="PASS_ALL_ORIGINAL_ARCHIVE_BYTES_SEGMENTED_AND_READ_BACK",archive=declared["complete.tar.xz"],
 ordered_parts=rows,part_bytes=6*(1<<20),complete_byte_reconstruction_equal=True,bytes_omitted=0))
common=[]
for target in("files.json","archive-receipt.json","qualification-summary.json","archive-parts.json"):
 path=BASE/target;common.append(dict(path="evidence/common2019-half-unary1552-complete/"+target,source=str(path),**pin(path)))
for path in sorted(S.iterdir()):
 if path.is_file():common.append(dict(path="evidence/common2019-half-unary1552-complete/publication/source/"+path.name,source=str(path),**pin(path)))
groups=[rows[:7]+common,rows[7:]];assert all(0<sum(x["bytes"]for x in group)<=80000000 for group in groups)
assert len({x["path"]for group in groups for x in group})==sum(map(len,groups))
parent="3a1d5aa6d8e89814b7a3afebf633658bb7d07f20";published=[]
for index,files in enumerate(groups):
 manifest=S/("manifest-"+str(index).zfill(3)+".json");dump(manifest,dict(schema="heptatorch.explicit-files.v1",files=files))
 output=BASE/("publication-"+str(index).zfill(3))
 argv=[sys.executable,"-I","-S","-B",str(S/"publisher.py"),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
  "--manifest",str(manifest),"--output",str(output),"--objects",str(BASE/"git-objects"),
  "--parent",parent,"--branch","codex/hia-common2019-half-unary1552-raw-20261215",
  "--message","Publish complete original Unary1552 actual raw evidence segment "+str(index+1)+"/2"]
 if index==0:argv.append("--create-branch")
 start=time.monotonic();proc=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 for channel,raw in(("stdout",proc.stdout),("stderr",proc.stderr)):(S/("publisher-"+str(index).zfill(3)+"."+channel)).write_bytes(raw)
 process=dict(argv=argv,exit_code=proc.returncode,elapsed_seconds=time.monotonic()-start,
  stdout=pin(S/("publisher-"+str(index).zfill(3)+".stdout")),stderr=pin(S/("publisher-"+str(index).zfill(3)+".stderr")),
  stdout_EOF=True,stderr_EOF=True)
 dump(S/("publisher-"+str(index).zfill(3)+"-process.json"),process)
 assert proc.returncode==0,(index,proc.returncode,proc.stderr.decode("utf8","replace"))
 report=json.loads(read(output/"report.json"))
 assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["remote_readback"]==report["commit"]
 assert report["parent"]==parent and report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
 assert report["real_index_before"]==report["real_index_after"]and report["shared_worktree_not_modified"]
 assert report["files"]==files and report["expected_remote"]==(None if index==0 else parent)
 parent=report["commit"];published.append(dict(index=index,commit=parent,tree=report["tree"],report=pin(output/"report.json"),
  process=pin(S/("publisher-"+str(index).zfill(3)+"-process.json")),files=len(files),bytes=sum(x["bytes"]for x in files)))
 print(json.dumps(dict(segment=index,status=report["status"],commit=parent,tree=report["tree"],files=len(files)),sort_keys=True),flush=True)
for name,expected in declared.items():assert pin(BASE/name)==expected
for row in rows:assert pin(row["source"])=={k:row[k]for k in("bytes","sha256")}
result=dict(schema="heptatorch.unary1552.two-segment-publication.v1",status="PASS_COMPLETE_ARCHIVE_AND_METADATA_PUBLISHED",
 branch="codex/hia-common2019-half-unary1552-raw-20261215",final_commit=parent,publications=published,
 archive=declared["complete.tar.xz"],parts=13,original_files=37989,original_bytes=574760611,
 total_published_files=sum(len(g)for g in groups),total_published_bytes=sum(x["bytes"]for g in groups for x in g),
 all_source_bytes_and_shared_HEAD_index_unchanged=True,complete_remote_subtree_readback_pending=True,
 numerical_qualification_inferred_from_transport=False)
dump(BASE/"publication-summary.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
