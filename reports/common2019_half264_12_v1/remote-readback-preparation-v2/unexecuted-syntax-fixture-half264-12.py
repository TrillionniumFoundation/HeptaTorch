"""Bind all actual remote half264-12 bytes and run the unchanged whole original archive member reader."""
import ast,hashlib,io,json,os,stat,sys,tarfile,traceback
from pathlib import Path
COMMIT="0000000000000000000000000000000000000000"
RANGE=Path("/home/qian-qi/heptatorch-1b03-half264-12-all229-full-range-v1")
OUT=Path("/home/qian-qi/heptatorch-1b03-half264-12-final-remote-archive-v2")
PREFIX="evidence/common2019-half264-12-complete/"
ARCH=Path("/home/qian-qi/heptatorch-1b03-half264-12-archive-v1")
PLAN=Path("/home/qian-qi/heptatorch-1b03-half264-12-publication-v1/publication-plan.json")
def need(v,m):
 if not v:raise AssertionError(m)
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
def physical(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
watched={}
def read(p,expected=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary explicit complete input");b=p.read_bytes();z=p.lstat();need(physical(a)==physical(z),"stable complete input")
 pin=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),physical=physical(z))
 need(expected is None or pin["sha256"]==expected,"whole explicit input SHA256 "+str(p))
 key=str(p);need(key not in watched or watched[key]==pin,"repeated input unchanged")
 watched[key]=pin;return b
def complete_tree_census(root):
 root=Path(root);need(root.is_dir()and not root.is_symlink(),"ordinary complete evidence root")
 files=set();directories={}
 for base,dirs,names in os.walk(root,topdown=True,followlinks=False):
  base=Path(base);a=base.lstat();need(stat.S_ISDIR(a.st_mode)and not base.is_symlink(),"ordinary evidence directory");directories[str(base)]=physical(a)
  for name in dirs:
   p=base/name;need(stat.S_ISDIR(p.lstat().st_mode)and not p.is_symlink(),"ordinary evidence child directory")
  for name in names:
   p=base/name;z=p.lstat();need(stat.S_ISREG(z.st_mode)and z.st_nlink==1 and not p.is_symlink(),"ordinary complete evidence member");files.add(str(p))
  need(physical(base.lstat())==directories[str(base)],"directory stable during census")
 return dict(files=sorted(files),directories=directories)
def save(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete checks")
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"reader.py").write_text(sys.argv[1]);payload_raw=sys.stdin.buffer.read();(OUT/"authority.json").write_bytes(payload_raw);payload=json.loads(payload_raw)
report=dict(status="RUNNING",commit=COMMIT,native_executed=False,Torch_executed=False,original_numerical_scope_unchanged=True,original_failed_transports_relabelled=False,complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
failure=None
try:
 state=unwrap(payload["range_status"]);streams=unwrap(payload["range_streams"])
 need(state["job_id"]==streams["job_id"]=="1abcdef-abc-def"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"],"actual unique full-range execution succeeded")
 for ch in("stdout","stderr"):
  b=bytes.fromhex(streams[ch]["bytes_hex"]);need(streams[ch]["offset"]==0 and streams[ch]["eof"]and streams[ch]["size"]==streams[ch]["next_offset"]==len(b)==state["log_bytes"][ch]["stored"]==state["log_bytes"][ch]["seen"],"complete authoritative range stream")
  (OUT/("actual-range."+ch)).write_bytes(b)
 rr=read(RANGE/"report.json",payload["range_report_sha256"]);remote=json.loads(rr)
 need(remote["status"]=="PASS_EVERY_EXPLICIT_REMOTE_MANIFEST_BYTE"and remote["commit"]==COMMIT and remote["actual_count"]==remote["expected_count"]==229 and remote["whole_remote_bytes"]==232362353 and remote["prefix"]==PREFIX[:-1],"complete exact final remote denominator")
 for k in("all_actual_remote_bytes_equal_original","every_original_input_before_after_equal","original_fetch_function_body_unchanged","complete_request_receipt_and_response_body_census_retained"):need(remote[k],"complete original range predicate "+k)
 need(remote["source"]==dict(bytes=8454,sha256="8d5294ceb128dc4c80eadf718c73f8c63f057c09feec8374608fa7aaea12ce7b")and remote["original_reader"]==dict(bytes=12478,sha256="270ea10b655c62324e91b645469a88c20e3403d53ffcb458a80a3cc92604a9f3"),"whole original range producers")
 mr92=read(RANGE/"manifest.json","d8086b319714652f18da31a46ebaf03b9cad29cc9117a5ebed06d5a90de43a1b");items=json.loads(mr92)
 need(len(items)==229 and len({x["path"]for x in items})==229 and {x["path"]for x in remote["files"]}=={x["path"]for x in items}and len(remote["files"])==229,"all and only every original229 object")
 bypath={x["path"]:x for x in remote["files"]};body_map=[];request_files=set();downloaded_files=set();expected_download_directories={str(RANGE/"files")};expected_request_directories={str(RANGE/"requests")}
 for item_index,item in enumerate(items):
  r=bypath[item["path"]];need(r["status"]=="PASS_WHOLE_REMOTE_BLOB"and {k:r[k]for k in("bytes","sha256","git_blob_sha1")}=={k:item[k]for k in("bytes","sha256","git_blob_sha1")},"exact whole remote object result")
  folder=RANGE/"requests"/("%04d"%item_index);expected_request_directories.add(str(folder))
  per_file_report=folder/"report.json";need(json.loads(read(per_file_report))==r,"entire per-object original request report matches complete range report");request_files.add(str(per_file_report))
  expected_path=RANGE/"files"/item["path"][len(PREFIX):]
  downloaded_files.add(str(expected_path));parent=expected_path.parent
  while parent!=RANGE/"files":
   need(parent.is_relative_to(RANGE/"files"),"complete downloaded directory namespace");expected_download_directories.add(str(parent));parent=parent.parent
  need(Path(r["downloaded"])==expected_path and expected_path.resolve().is_relative_to((RANGE/"files").resolve()),"unique exact hierarchical downloaded file")
  b=read(expected_path,item["sha256"]);need(len(b)==item["bytes"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob_sha1"]and b==read(item["source"],item["sha256"]),"whole actual downloaded bytes equal original")
  cursor=0;successful=0
  for c in r["chunks"]:
   rp=Path(c["receipt"]);need(rp.resolve().is_relative_to(folder.resolve())and rp.name.endswith(".receipt.json"),"exact retained request namespace")
   base=str(rp)[:-len(".receipt.json")];requestp=Path(base+".request.json");bodyp=Path(base+".body")
   request=json.loads(read(requestp));receipt=json.loads(read(rp));body=read(bodyp,c["sha256"]);request_files.update((str(requestp),str(rp),str(bodyp)))
   need(len(body)==c["bytes"]and receipt["request"]==request and receipt["success"]==c["success"]and receipt["body"]==dict(bytes=len(body),sha256=c["sha256"]),"complete actual response and request bytes")
   need(request["method"]=="GET"and request["url"]=="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/"+item["path"]and request["expected_total"]==item["bytes"]and c["offset"]==cursor,"exact immutable remote request and no offset gap")
   if c["success"]:
    need(body==b[cursor:cursor+len(body)],"every successful actual HTTP body is the exact remote object interval")
    body_map.append(dict(body_path=str(bodyp),bytes=len(body),sha256=c["sha256"],git_path=item["path"],git_blob_sha1=item["git_blob_sha1"],commit=COMMIT,offset=cursor,entire_actual_body_equal_to_published_blob_slice=True))
    cursor+=len(body);successful+=1
  need(cursor==len(b)and successful>0,"all bytes including a real empty response")
 need(len({x["body_path"]for x in body_map})==len(body_map),"unique successful response bodies")
 request_census=complete_tree_census(RANGE/"requests");download_census=complete_tree_census(RANGE/"files")
 need(set(request_census["files"])==request_files and set(request_census["directories"])==expected_request_directories,"all and only every actual request, receipt, successful or failed body, and per-object report")
 need(set(download_census["files"])==downloaded_files and set(download_census["directories"])==expected_download_directories,"all and only every actual downloaded object and directory")
 plan_raw=read(PLAN,"1cd3e61afe262348c983d4e40ca2aa69535663b12e3c19f5aa61c4cc4cfc0869");original_plan=json.loads(plan_raw)
 need(original_plan["status"]=="PASS_COMPLETE_LOCAL_TRANSPORT_PREPARATION"and original_plan["original_archive"]["bytes"]==227727432 and original_plan["original_archive"]["sha256"]=="2b6ab1a38113486a73bf844ab81dce2f8a54f95c04cbc936f088ba3c9412c1b4"and len(original_plan["parts"])==37 and(original_plan["raw_files"],original_plan["raw_bytes"],original_plan["member_count"])==(4529,387548101,4530),"exact unchanged original archive partition")
 plan=dict(selected_parts=original_plan["parts"],sha256=original_plan["original_archive"]["sha256"])
 archive=OUT/"complete-from-actual-remote.tar.xz";cursor=0;h=hashlib.sha256();parts=[]
 with archive.open("xb")as target:
  for part in plan["selected_parts"]:
   need(part["offset"]==cursor and part["path"]in bypath,"contiguous complete remote archive part")
   r=bypath[part["path"]];b=read(r["downloaded"],part["sha256"])
   need(len(b)==part["bytes"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==part["git_blob_sha1"],"complete exact actual remote archive fragment")
   target.write(b);h.update(b);cursor+=len(b);parts.append({k:part[k]for k in("path","offset","bytes","sha256","git_blob_sha1")})
 need(cursor==227727432 and h.hexdigest()==plan["sha256"],"whole original compressed archive identity")
 archive_sha256=h.hexdigest();canonical_before=physical((ARCH/"complete.tar.xz").lstat())
 with archive.open("rb")as a,(ARCH/"complete.tar.xz").open("rb")as b:
  while block:=a.read(1<<20):need(block==b.read(len(block)),"every actual remote archive byte equals canonical original")
  need(b.read(1)==b"","canonical archive exact EOF")
 need(physical((ARCH/"complete.tar.xz").lstat())==canonical_before,"canonical original archive remained physically stable during complete comparison")
 mr=read(RANGE/"files/archive/manifest.json","3d15809a5a257cc0e4d12c45c232233e467f91dab44e9983f8ead169fce814bb")
 need(mr==read(ARCH/"manifest.json"),"exact original full archive manifest")
 manifest=json.loads(mr);files=manifest["files"]
 need(manifest["total_files"]==len(files)==4529 and manifest["total_bytes"]==387548101 and len({r["archive_name"]for r in files})==4529,"all original raw members")
 need((manifest["original_cases"],manifest["native_sessions"],manifest["frames"],manifest["assertions"],manifest["Owner_snapshots"])==(276,284,5664,23926,2036),"unchanged complete original276 numerical scope")
 original=read(RANGE/"files/archive/producer.py","30ea1dbd89061bea01ba038d60f37967fc518f23f637777811e2ed6537e05663").decode()
 definitions=original[original.index("def sha(raw):"):original.index('report=dict(status="RUNNING"')]
 fragment=original[original.index(" seen=set();count=0;total=0;lookup="):original.index(" actual=inspect(archive);parts=[]")]
 need(original.count(" seen=set();count=0;total=0;lookup=")==1 and original.count(" actual=inspect(archive);parts=[]")==1,"unique entire original member reader and post-census")
 (OUT/"unchanged-original-definitions.py").write_text(definitions);(OUT/"unchanged-original-member-reader.py").write_text(fragment)
 exec(compile(definitions,"original-half264-12-archive::whole-definitions","exec"),globals())
 exec(compile("if True:\n"+fragment,"original-half264-12-archive::whole-member-reader-and-original-post-census","exec"),globals())
 need(count==4529 and len(seen)==4530 and total==387548101,"complete remote member reader actual totals")
 for p,pin in list(watched.items()):
  a=Path(p).lstat();b=Path(p).read_bytes();need(physical(a)==physical(Path(p).lstat())==pin["physical"]and len(b)==pin["bytes"]and hashlib.sha256(b).hexdigest()==pin["sha256"],"all remote evidence and source inputs unchanged after complete readback")
 need(complete_tree_census(RANGE/"requests")==request_census and complete_tree_census(RANGE/"files")==download_census,"complete actual request and download trees unchanged after all member readback")
 save(OUT/"complete-actual-request-tree.json",request_census);save(OUT/"complete-actual-download-tree.json",download_census)
 save(OUT/"all-inputs.json",watched);save(OUT/"all-successful-response-body-reconstruction.json",body_map)
 report.update(status="PASS_ALL229_REMOTE_BYTES_AND_ALL4530_ORIGINAL_ARCHIVE_MEMBERS",archive=dict(bytes=cursor,sha256=archive_sha256),remote_files=229,remote_bytes=232362353,archive_parts=parts,raw_files=count,raw_bytes=total,archive_members=len(seen),original_cases=276,native_sessions=284,range_report=dict(bytes=len(rr),sha256=hashlib.sha256(rr).hexdigest()),all_original_raw_bytes_sha256_mode_unique_membership_and_physical_identity_rechecked=True,all_actual_remote_bytes_rejoined_without_substitution=True,original_archive_reader_and_complete_post_census_unchanged=True,original_reader_fragment_sha256=hashlib.sha256(fragment.encode()).hexdigest(),every_successful_response_body_verified_as_exact_published_blob_slice=True,successful_response_bodies=len(body_map),all_input_census_files=len(watched),all_input_before_after_unchanged=True,complete_actual_request_tree_and_all_failed_response_body_census_rechecked=True,actual_request_files=len(request_files),downloaded_file_census_exact=True,raw_archive_remote_publication_complete=True,final_transport_receipts_publication_pending=True)
except BaseException as e:
 failure=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:save(OUT/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","remote_files","remote_bytes","raw_files","raw_bytes","archive_members","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
