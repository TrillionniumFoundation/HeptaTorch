"""Seal all Index866 publication history and exact remote-readback proofs, with explicit byte-proven duplicate exclusions."""
import hashlib,io,json,os,stat,sys,tarfile,traceback
from pathlib import Path
P=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1")
A=Path("/home/qian-qi/heptatorch-1b03-index866-archive-v2")
R=Path("/home/qian-qi/heptatorch-1b03-index866-all92-full-range-v1")
F=Path("/home/qian-qi/heptatorch-1b03-index866-final-remote-archive-v2")
O=Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-archive-v2")
COMMIT="472d666902878ce724dec986570f4438e64cadbe"
XZ_SHA="edeae772ba6092dbd7070e622757539ad3324d53612d233cd71a9f4a8092b219"
PREFIX="evidence/common2019-index866-complete/"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def inspect(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p));h=hashlib.sha256();n=0
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 need(physical(s)==physical(p.lstat())and n==s.st_size,"unchanged physical full input "+str(p))
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=physical(s))
def read(p,want=None):
 pin=inspect(p);b=Path(p).read_bytes();need(len(b)==pin["bytes"]and sha(b)==pin["sha256"]and physical(Path(p).lstat())==pin["physical"],"whole stable bytes");need(want is None or pin["sha256"]==want,"fixed whole input "+str(p));return b
def save(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
def compare_interval(p,canonical,offset,expected):
 pin=inspect(p);need({k:pin[k]for k in("bytes","sha256")}==expected,"exact planned duplicate identity")
 before=physical(canonical.lstat());n=0
 with p.open("rb")as left,canonical.open("rb")as right:
  right.seek(offset)
  while b:=left.read(1<<20):need(b==right.read(len(b)),"entire duplicate equals exact canonical byte interval");n+=len(b)
 need(n==pin["bytes"]and physical(canonical.lstat())==before and inspect(p)==pin,"full interval and both physical identities unchanged")
 return pin
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled seal")
os.umask(0o077);O.mkdir(exist_ok=False);(O/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(O/"controls-input.json").write_bytes(raw);payload=json.loads(raw)
report=dict(status="RUNNING",commit=COMMIT,native_executed=False,Torch_executed=False,original866_scope_changed=False,previous_failures_relabelled=False,complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
failure=None
try:
 need(os.statvfs(O).f_bavail*os.statvfs(O).f_frsize>2<<30,"at least 2 GiB free for a bounded transport-proof archive")
 fr_raw=read(F/"report.json",payload["final_reader_report_sha256"]);fr=json.loads(fr_raw)
 need(fr["status"]=="PASS_ALL92_REMOTE_BYTES_AND_ALL21091_ORIGINAL_ARCHIVE_MEMBERS"and fr["commit"]==COMMIT and(fr["remote_files"],fr["remote_bytes"],fr["raw_files"],fr["raw_bytes"],fr["archive_members"],fr["original866_cases"],fr["native_sessions"])==(92,246124104,21090,489205668,21091,866,869),"actual full remote and every original member qualification")
 need(fr["archive"]==dict(bytes=230635760,sha256=XZ_SHA)and fr["raw_archive_remote_publication_complete"]and fr["all_original_raw_bytes_sha256_mode_unique_membership_and_physical_identity_rechecked"]and fr["all_input_before_after_unchanged"],"complete original archive admission")
 need(fr["complete_actual_request_tree_and_all_failed_response_body_census_rechecked"]and fr["downloaded_file_census_exact"],"complete physical HTTP request and download censuses were rechecked")
 need(sha(read(F/"reader.py"))=="999b35657bdaaa38cdf26c22a7f3421dfc1431eaceffcfba2d030654e2ffa5d1","exact final full-member reader")
 canonical=A/"complete.tar.xz";canonical_pin=inspect(canonical);need(canonical_pin["bytes"]==230635760 and canonical_pin["sha256"]==XZ_SHA,"unchanged canonical archive")
 controls=O/"controls";controls.mkdir()
 jobs=[("firsttwo-range","1a27baaedef-10ced-1e959",0),("connector-retention","1a27bca0cf6",0),("tail02","1a27bb3cf19-10ced-1e997",0),("suffix03-http408","1a27bbc88e2-10ced-1e9e9",1),("exact-tail10-recovery","1a27bddfbf0-10ced-1eb23",0),("all92-manifest","1a27bd316a4-10ced-1eab5",0),("metadata-final","1a27be13fc8-10ced-1eb43",0),("all92-range","1a27be34728-10ced-1eb53",0),("final-reader-source","1a27be8893c-10ced-1eb80",0),("transport-inventory","1a27bea85d6-10ced-1eb9f",0),("exclusion-probe","1a27bf4716e-10ced-1ebf5",0)]
 jobs.extend([("final-reader-source-v2","1a27c011953-10ced-1ec74",0),("transport-proof-source-v1","1a27bf8c797-10ced-1ec1f",0)])
 # Only a complete authoritative original job id is accepted for the reader executed after this source was frozen.
 final_status=unwrap(payload["final_reader_status"]);final_streams=unwrap(payload["final_reader_streams"])
 need(final_status["job_id"]==final_streams["job_id"]and final_status["state"]=="succeeded"and final_status["exit_code"]==0 and final_status["output_complete"]and final_status["output_durable"]and final_status["terminal_publication_confirmed"],"actual final reader authority")
 jobs.append(("final-reader",final_status["job_id"],0));save(controls/"final-reader-external-status.json",final_status);save(controls/"final-reader-external-streams.json",final_streams)
 authority=[];jobroot=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs");names=("child.json","exit.json","exit.witness.json","launch.json","owner-intent.json","request.json","started.json","stderr.log","stdout.log")
 for label,job,expected in jobs:
  # The connector-retention id was known before suffix publication; exact prefix resolution is recorded if its final suffix differs.
  candidates=list(jobroot.glob(job.split("-")[0]+"-*"));need(len(candidates)==1,"one exact already-existing durable job for "+label);jd=candidates[0];actual_job=jd.name
  if label!="connector-retention":need(actual_job==job,"fixed full durable job identity")
  dest=controls/"actual-H"/label;dest.mkdir(parents=True);pins={}
  for name in names:
   b=read(jd/name);(dest/name).open("xb").write(b);need((dest/name).read_bytes()==b,"complete exact durable authority copy");pins[name]=dict(bytes=len(b),sha256=sha(b))
  request=json.loads(read(dest/"request.json"));ex_raw=read(dest/"exit.json");ex=json.loads(ex_raw);wit=json.loads(read(dest/"exit.witness.json"))
  need(request["job_id"]==ex["job_id"]==wit["job_id"]==actual_job and request["launch_nonce"]==ex["launch_nonce"]==wit["launch_nonce"]and wit["exit_sha256"]==sha(ex_raw),"complete matching durable authority and exit witness")
  need(ex["exit_code"]==expected and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"],"original process terminal result remains exact")
  for ch in("stdout","stderr"):
   n=pins[ch+".log"]["bytes"];need(ex["log_bytes"][ch]==dict(seen=n,stored=n)and ex["log_synced"][ch]and not ex["log_truncated"][ch],"all original process stream bytes and EOF")
  if label=="final-reader":
   need(all(ex[k]==final_status[k]for k in("job_id","launch_nonce","exit_code","output_complete","output_durable","log_bytes","log_synced","log_truncated","cancelled","timed_out")),"final durable and external authority")
   for ch in("stdout","stderr"):
    s=final_streams[ch];b=read(dest/(ch+".log"));need(s["offset"]==0 and s["eof"]and s["size"]==s["next_offset"]==len(b)and bytes.fromhex(s["bytes_hex"])==b,"full final reader external and durable streams")
  authority.append(dict(label=label,job_id=actual_job,exit_code=expected,files=pins))
 save(controls/"all-original-terminal-authorities.json",authority)
 # Each excluded data duplicate has a complete hash, physical census, and an exact original byte interval.
 duplicate_specs={}
 def register(path,offset,n,digest):
  p=str(Path(path));v=dict(offset=offset,bytes=n,sha256=digest)
  need(p not in duplicate_specs or duplicate_specs[p]==v,"consistent explicit duplicate intervals");duplicate_specs[p]=v
 old=json.loads(read(P/"transport.json","8a95e8d10e08a47704e2b0863fa7a1415d03cf6f365df88a310ce1b38bd70094"));offset=0
 need(len(old["transport_parts"])==19,"complete original transport partition")
 for x in old["transport_parts"]:register(x["path"],offset,x["bytes"],x["sha256"]);offset+=x["bytes"]
 need(offset==230635760,"complete original12MiB partition")
 for path,pin in((P/"remainder8-v2/transport.json","6c76c723070e4662f6ae3a504b9608e62380bfff5663a573d79b98d820dedb66"),(P/"transport6-tail-v3/plan.json","ed1400eb247038376138c389ba25987fdc4fccf2696741f3d2eded82dc872ecd")):
  plan=json.loads(read(path,pin))
  for x in plan["selected_parts"]:register(x["source"],x["offset"],x["bytes"],x["sha256"])
 excluded={};derived=[];file_records=[]
 for name,spec in sorted(duplicate_specs.items()):
  p=Path(name)
  if p.is_relative_to(P):
   pin=compare_interval(p,canonical,spec["offset"],{k:spec[k]for k in("bytes","sha256")})
   excluded[name]=dict(reason="exact byte-proven duplicate canonical archive interval",**pin,canonical_archive_sha256=XZ_SHA,canonical_archive_bytes=230635760,offset=spec["offset"],actual_whole_interval_equal=True)
 remote=json.loads(read(R/"report.json",fr["range_report"]["sha256"]));need(remote["commit"]==COMMIT and len(remote["files"])==92,"same complete original range report")
 bypath={x["path"]:x for x in remote["files"]};need(len(bypath)==92,"all unique exact remote objects")
 for gitpath,x in bypath.items():
  p=Path(x["downloaded"]);need(p==R/"files"/gitpath[len(PREFIX):]and gitpath.startswith(PREFIX),"exact hierarchical downloaded duplicate")
  pin=inspect(p);need({k:pin[k]for k in("bytes","sha256")}=={k:x[k]for k in("bytes","sha256")},"complete actual downloaded duplicate")
  b=read(p);need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==x["git_blob_sha1"],"actual whole duplicate Git identity")
  excluded[str(p)]=dict(reason="actual whole remote blob retained verbatim at immutable Git commit",**pin,commit=COMMIT,git_path=gitpath,git_blob_sha1=x["git_blob_sha1"])
 body_map=json.loads(read(F/"all-successful-response-body-reconstruction.json"));need(len(body_map)==fr["successful_response_bodies"],"every successful original response")
 for x in body_map:
  p=Path(x["body_path"]);need(p.resolve().is_relative_to((R/"requests").resolve())and x["commit"]==COMMIT and x["git_path"]in bypath and x["entire_actual_body_equal_to_published_blob_slice"],"exact retained actual response provenance")
  pin=compare_interval(p,Path(bypath[x["git_path"]]["downloaded"]),x["offset"],{k:x[k]for k in("bytes","sha256")})
  need(str(p)not in excluded and x["git_blob_sha1"]==bypath[x["git_path"]]["git_blob_sha1"],"unique complete response exclusion")
  excluded[str(p)]=dict(reason="actual successful HTTP body fully compared with immutable published blob interval",**pin,**{k:x[k]for k in("commit","git_path","git_blob_sha1","offset")},actual_whole_interval_equal=True)
 assembled=F/"complete-from-actual-remote.tar.xz";pin=compare_interval(assembled,canonical,0,dict(bytes=230635760,sha256=XZ_SHA));excluded[str(assembled)]=dict(reason="fully read-back exact canonical remote archive duplicate",**pin,canonical_archive_sha256=XZ_SHA,offset=0,actual_whole_interval_equal=True)
 roots=[("publication",P),("first-two-range",Path("/home/qian-qi/heptatorch-1b03-index866-firsttwo-full-range-v1")),("complete-range",R),("final-remote-archive",F),("complete-range-source",Path("/home/qian-qi/heptatorch-1b03-index866-complete-remote-readback-source-v1")),("retained-final-reader-source-v1",Path("/home/qian-qi/heptatorch-1b03-index866-final-remote-archive-source-v1")),("final-reader-source",Path("/home/qian-qi/heptatorch-1b03-index866-final-remote-archive-source-v2")),("retained-transport-proof-source-v1",Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-archive-source-v1")),("transport-proof-source",Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-archive-source-v2")),("transport-inventory",Path("/home/qian-qi/heptatorch-1b03-index866-transport-proof-inventory-v1")),("controls",controls)]
 encountered=set()
 for label,root in roots:
  need(root.is_dir()and not root.is_symlink(),"ordinary explicit task root")
  for base,dirs,names0 in os.walk(root,topdown=True,followlinks=False):
   dirs.sort();base=Path(base)
   for name in list(dirs):
    p=base/name;need(p.is_dir()and not p.is_symlink(),"ordinary source directory")
    if label=="publication"and name=="objects":
     # These are generated Git databases, not process streams or numerical evidence.
     census=[]
     for db,dd,nn in os.walk(p,topdown=True,followlinks=False):
      dd.sort()
      for child in dd:need(not(Path(db)/child).is_symlink(),"ordinary derived object directory")
      for child in sorted(nn):
       q=Path(db)/child;census.append(dict(relative=q.relative_to(p).as_posix(),**inspect(q)))
     derived.append(dict(path=str(p),reason="derived isolated Git object database; complete commit/tree/blob identities and all original Git commands and streams remain included",files=census));dirs.remove(name)
   for name in sorted(names0):
    p=base/name;key=str(p)
    if key in excluded:encountered.add(key);continue
    if label=="publication"and name in("git-index","unused-private-index"):
     derived.append(dict(path=key,reason="derived private Git index; complete tree identities, shared-index custody, and all original Git streams remain included",**inspect(p)));continue
    pin=inspect(p);file_records.append(dict(path=key,archive_name=label+"/"+p.relative_to(root).as_posix(),**pin))
 need(encountered==set(excluded),"all explicitly excluded duplicates belonged to the full selected root census")
 for p,name in((O/"producer.py","producer.py"),(O/"controls-input.json","controls-input.json")):file_records.append(dict(path=str(p),archive_name=name,**inspect(p)))
 need(len({x["path"]for x in file_records})==len(file_records)==len({x["archive_name"]for x in file_records}),"all unique selected original transport files")
 file_records.sort(key=lambda x:x["archive_name"]);manifest=dict(schema="heptatorch.index866.complete-transport-proof-archive.v1",commit=COMMIT,original_numerical_archive=dict(bytes=230635760,sha256=XZ_SHA,raw_files=21090,members=21091),native_executed=False,Torch_executed=False,original866_scope_unchanged=True,files=file_records,raw_files=len(file_records),raw_bytes=sum(x["bytes"]for x in file_records),byte_proven_duplicate_exclusions=excluded,derived_Git_working_object_and_index_exclusions=derived,all_failed_HTTP_bodies_and_all_Git_streams_included=True,all_original_failure_results_preserved=True,successful_response_bodies_exactly_reconstructable_from_immutable_full_blobs=True)
 mr=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"manifest.json").write_bytes(mr)
 archive=O/"complete-transport-proofs.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6)as tar:
  ti=tarfile.TarInfo("manifest.json");ti.size=len(mr);ti.mode=0o600;ti.mtime=0;tar.addfile(ti,io.BytesIO(mr))
  for x in file_records:
   p=Path(x["path"]);need(inspect(p)=={k:x[k]for k in("bytes","sha256","mode","physical")},"original full file before packing")
   ti=tarfile.TarInfo(x["archive_name"]);ti.size=x["bytes"];ti.mode=x["mode"];ti.mtime=0
   with p.open("rb")as f:tar.addfile(ti,f)
 seen=set();count=0;total=0;lookup={x["archive_name"]:x for x in file_records}
 with tarfile.open(archive,"r:xz")as tar:
  for member in tar:
   need(member.isfile()and member.name not in seen,"ordinary unique complete proof member");seen.add(member.name);stream=tar.extractfile(member);need(stream is not None,"read every proof member")
   if member.name=="manifest.json":need(member.mode==0o600 and member.size==len(mr)and stream.read()==mr,"exact embedded complete manifest")
   else:
    x=lookup[member.name];h=hashlib.sha256();n=0
    while b:=stream.read(1<<20):h.update(b);n+=len(b)
    need(n==member.size==x["bytes"]and member.mode==x["mode"]and h.hexdigest()==x["sha256"],"every complete proof member byte, size, mode and hash");count+=1;total+=n
 need(seen==set(lookup)|{"manifest.json"}and count==len(file_records)and total==manifest["raw_bytes"],"all and only every intended transport proof member")
 for x in file_records:need(inspect(Path(x["path"]))=={k:x[k]for k in("bytes","sha256","mode","physical")},"all original included files remain unchanged")
 for name,x in excluded.items():need(inspect(Path(name))=={k:x[k]for k in("bytes","sha256","mode","physical")},"all original byte-proven duplicates remain unchanged")
 need(inspect(canonical)==canonical_pin,"original numerical archive remained unchanged")
 parts=[];cursor=0
 with archive.open("rb")as f:
  while b:=f.read(6*1024*1024):
   p=O/("complete-transport-proofs.tar.xz.part-%03d"%len(parts));p.open("xb").write(b);need(read(p)==b,"exact transport-proof fragment reread");parts.append(dict(path=str(p),offset=cursor,bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()));cursor+=len(b)
 ap=inspect(archive);need(cursor==ap["bytes"],"entire proof archive partition")
 report.update(status="PASS_COMPLETE_INDEX866_TRANSPORT_HISTORY_AND_ALL_PROOF_MEMBERS",archive=dict(path=str(archive),**ap),manifest=dict(path=str(O/"manifest.json"),**inspect(O/"manifest.json")),raw_files=count,raw_bytes=total,members=len(seen),parts=parts,original_numerical_archive_unchanged=True,all_proof_member_bytes_sha256_modes_and_unique_census_rechecked=True,all_included_inputs_before_after_equal=True,all_excluded_data_duplicates_byte_proven_and_before_after_equal=True,all_original_publication_failures_retained=True,GitHub_publication_complete=False)
except BaseException as e:failure=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:save(O/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","raw_files","raw_bytes","members","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None else 1)
