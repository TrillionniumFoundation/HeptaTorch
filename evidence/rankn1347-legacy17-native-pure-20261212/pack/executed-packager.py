#!/usr/bin/env python3
"""Freeze complete existing legacy17 source/native/pure evidence; no product gate, compiler, Torch or Git operation."""
from pathlib import Path,PurePosixPath
import argparse,ast,base64,hashlib,io,json,lzma,os,shutil,stat,subprocess,sys,tarfile,time,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs";H=B/"tensor-rankn-geometry-draft-v1"
P=B/"publication-rankn1347-legacy17-complete-v1";E="evidence/rankn1347-legacy17-native-pure-20261212"
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94";IMAGE="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def data(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link original:"+str(p));b=p.read_bytes();z=p.lstat()
 k=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)
 need(k(a)==k(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"complete stable original:"+str(p))
 return b,stat.S_IMODE(a.st_mode)
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);v,m=read(p);need(v==b and m==mode,"complete exact publication output");return p
def info(p):
 b,m=read(p);return dict(path=str(p),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),physical_mode=m)
def unpack(t):
 need(not t.get("isError",False)and len(t["content"])==1 and t["content"][0]["type"]=="text","original successful H tool text")
 return json.loads(t["content"][0]["text"])
def authority(path,job,report_pin,status_key="terminal"):
 a=json.loads(read(path)[0]);st=unpack(a[status_key]);out=unpack(a["output"]);need(a["job_id"]==st["job_id"]==out["job_id"]==job,"exact original job")
 need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is st["output_durable"]is st["terminal_publication_confirmed"]is True and st["timed_out"]is st["cancelled"]is False,"actual authoritative original completion")
 for n in("stdout","stderr"):
  q=out[n];b=bytes.fromhex(q["bytes_hex"])
  need(q["offset"]==0 and q["next_offset"]==q["size"]==len(b)and q["text"].encode()==b and q["eof"]is True,"full original H stream")
  need(st["log_bytes"][n]==dict(seen=len(b),stored=len(b))and st["log_synced"][n]is True and st["log_truncated"][n]is False and st["log_errors"][n]is None,"all original bytes durable")
 need(out["stderr"]["size"]==0,"successful actual stderr empty")
 end=json.loads(out["stdout"]["text"].splitlines()[-1]);need(end["report_sha256"]==report_pin,"actual completion emits whole report")
 return dict(job_id=job,status="succeeded",exit_code=0,stdout_bytes=out["stdout"]["size"],stderr_bytes=0,authority=info(path))
def main(a):
 started=time.monotonic();need(sha(read(Path(__file__))[0])==a.expected_self_sha256,"whole packager externally pinned")
 rest=read(a.restorer,a.expected_restorer_sha256)[0];ast.parse(rest)
 source_report=H/"legacy17-source-v9/report.json";native_report=H/"legacy17-native-v9/report.json";pure_report=H/"legacy17-pure-v9/report.json"
 sr=json.loads(read(source_report,"143f79776649760dcce641072263d67bedd6a4dc938d2a045887f0a8553830f5")[0])
 nr=json.loads(read(native_report,"68e6f99a7054a79dfcd81b7f60c76747496272e901671123833682ff79b1b4d4")[0])
 pr=json.loads(read(pure_report,"f9841fead7b5acab3b416fd85d53de6c2fb58fea6b04e73ec06672553fadcbf2")[0])
 need(nr["source_sha256"]==pr["source_sha256"]==SOURCE and nr["native_sha256"]==pr["native_sha256"]==IMAGE and nr["frames"]==pr["frames"]==1086 and nr["counts"]==pr["counts"]and nr["counts"]["cases"]==17 and nr["counts"]["extended_fixtures"]==40 and nr["counts"]["expected_legacy_refusals"]==112 and nr["counts"]["positive_controls"]==86 and pr["Owner_files"]==243 and pr["Owner_raw_bytes"]==169163808,"entire actual scope and readback counts")
 need(nr["status"]=="PASS_LEGACY17_REFUSALS_NATIVE_ONLY"and pr["status"]=="PASS_LEGACY17_REFUSALS_AND_COMPLETE_PHYSICAL_REPLAY"and pr["complete_request_response_Owner_sequence"]is True and pr["native_or_Torch_executed"]is False,"no qualification transfer")
 actual_native=authority(H/"legacy17-native-v9/actual-authority-raw-v1.json","1a269137b7d-10ced-cfcf",sha(read(native_report)[0]))
 actual_pure=authority(H/"legacy17-pure-v9/actual-authority-raw-v1.json","1a26918e772-10ced-d052",sha(read(pure_report)[0]))
 directories=[T/("tensor_rankn_geometry_legacy_qualification_v%d"%n)for n in range(1,10)]
 for q in directories:need(q.is_dir()and not q.is_symlink(),"all preserved qualification versions")
 histories=sorted(x for x in H.iterdir()if x.name.startswith("legacy17-"))
 need(all(x.is_dir()and not x.is_symlink()for x in histories),"frozen legacy execution directories")
 directories+=histories+[B/"rankn1347-legacy-public-entry-source-v1"]
 extras=[Path(__file__),a.restorer]
 for pattern in("prepare-rankn1347-legacy17-*","diagnose-rankn1347-legacy17-*","native-ops-rankn1347-legacy17-*-continuation-v*.json","native-ops-rankn1347-legacy17-*-checkpoint-v*.json"):
  extras+=sorted(C.glob(pattern))
 extras+=[B/"scope-rankn-negative-controls-v1/manifest.json"]
 files={};roots={};sources={}
 def add(p):
  b,m=read(p);name="workspace/"+str(p.relative_to(B));row=dict(source_path=str(p),bytes=len(b),sha256=sha(b),mode=m)
  if name in files:need(files[name]==row,"identical overlapping declared root");return
  files[name]=row;sources.setdefault(row["sha256"],p)
 for d in directories:
  names=[]
  for f in sorted(d.rglob("*")):
   need(not f.is_symlink(),"no symlink within original root")
   if f.is_dir():continue
   add(f);names.append(str(f.relative_to(d)))
  roots[str(d)]=sorted(names)
 for f in extras:add(f)
 need(len(roots[str(T/"tensor_rankn_geometry_legacy_qualification_v9")])==18,"entire final18 production files")
 raw_total=sum(r["bytes"]for r in files.values());unique_total=sum(read(p)[0].__len__()for p in sources.values())
 need(shutil.disk_usage(B).free>raw_total+unique_total+268435456,"enough actual space for complete original restoration")
 P.mkdir(exist_ok=False);payload=P/"payload";payload.mkdir();ev=payload/E;ev.mkdir(parents=True)
 catalog=dict(schema="heptatorch.rankn1347.legacy17.complete-original-catalog.v1",source_sha256=SOURCE,native_sha256=IMAGE,files=files,files_count=len(files),raw_bytes=raw_total,unique_objects=len(sources),unique_bytes=unique_total,complete_directory_census=roots,originals_only=True,outside_scope=["physical sources outside captured source-input snapshots","resource8 native/pure not yet executed","other candidate or1409 qualification"],prior_failed_versions_preserved=True)
 cat=data(catalog);write(P/"complete-members.json",cat)
 write(ev/"complete-members.json.xz",lzma.compress(cat,preset=6))
 archive=P/"complete.cas.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
  def member(name,b):
   q=tarfile.TarInfo(name);q.size=len(b);q.mode=0o600;q.uid=q.gid=0;q.uname=q.gname="";q.mtime=0;tf.addfile(q,io.BytesIO(b))
  member("catalog.json",cat)
  for digest,p in sorted(sources.items()):
   b,_=read(p,digest);member("cas/"+digest,b)
 parts=[];total_sha=hashlib.sha256()
 with archive.open("rb")as f:
  i=0
  while True:
   b=f.read(9000000)
   if not b:break
   target=ev/("archive/complete.cas.tar.xz.part-%04d"%i);write(target,b);parts.append(dict(path=str(target.relative_to(ev)),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b)));total_sha.update(b);i+=1
 ar=info(archive);need(total_sha.hexdigest()==ar["sha256"],"all archive volumes reconstruct original")
 index=dict(schema="heptatorch.rankn1347.legacy17.cas-archive.v1",archive_bytes=ar["bytes"],archive_sha256=ar["sha256"],parts=parts,catalog=dict(path="complete-members.json.xz",bytes=len(cat),sha256=sha(cat),compressed_bytes=(ev/"complete-members.json.xz").stat().st_size,compressed_sha256=sha(read(ev/"complete-members.json.xz")[0])),files=len(files),raw_bytes=raw_total,unique_objects=len(sources))
 write(ev/"archive-index.json",data(index));write(ev/"restore.py",rest,0o644)
 run=subprocess.run([str(PURE),"-I","-S","-B",str(ev/"restore.py"),"--output",str(P/"roundtrip")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
 write(P/"restore.stdout",run.stdout);write(P/"restore.stderr",run.stderr);need(run.returncode==0 and run.stderr==b"","actual full restoration success")
 restored=json.loads(run.stdout);need(restored["files"]==len(files)and restored["raw_bytes"]==raw_total and restored["unique_objects"]==len(sources),"whole actual restore census")
 for name,row in files.items():
  rebuilt,mode=read(P/"roundtrip"/name,row["sha256"]);live,live_mode=read(Path(row["source_path"]),row["sha256"])
  need(rebuilt==live and len(live)==row["bytes"]and mode==live_mode==row["mode"],"each restored original matches all live bytes and modes")
 for spelling,names in roots.items():need(sorted(str(f.relative_to(spelling))for f in Path(spelling).rglob("*")if f.is_file())==names,"all frozen input directory censuses unchanged")
 roundtrip=dict(status="PASS_COMPLETE_BYTES_MODES_CENSUS_AND_LIVE_ORIGINAL_RECOMPARE",files=len(files),original_bytes=raw_total,unique_objects=len(sources),archive_sha256=ar["sha256"],catalog_sha256=sha(cat),restore_exit_code=run.returncode,restore_stdout_sha256=sha(run.stdout),restore_stderr_sha256=sha(run.stderr),native_Torch_compiler_or_qualification_executed=False)
 write(ev/"roundtrip-verification.json",data(roundtrip))
 rows=[];entries=[]
 def put(name,b,mode=0o644,source=None):
  target=payload/name
  if target.exists():need(read(target)==(b,mode),"already exact payload")
  else:write(target,b,mode)
  gm="100755"if mode&0o111 else"100644";row=dict(path=name,physical_path=str(target),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),mode=gm,physical_mode=mode,source_path=str(source)if source else None)
  try:content=b.decode("utf-8","strict")
  except UnicodeDecodeError:content=None
  if content is not None and len(b)<=250000:entry=dict(path=name,mode=gm,type="blob",content=content);row["transport"]="inline"
  else:entry=dict(path=name,mode=gm,type="blob",sha=row["git_blob_sha1"]);row["transport"]="binary"
  rows.append(row);entries.append(entry)
 for q in directories[:9]:
  for name in roots[str(q)]:
   f=q/name;b,m=read(f);put(str(f.relative_to(R)),b,m,f)
 for f in sorted(ev.rglob("*")):
  if f.is_file():b,m=read(f);put(str(f.relative_to(payload)),b,m,f)
 summaries=[]
 for d in histories:
  for f in sorted(d.iterdir()):
   if f.is_file()and f.suffix==".json"and f.name in("report.json","failure.json","actual-authority-raw-v1.json","actual-authority-raw-v2.json")and f.stat().st_size<=65536:
    b,m=read(f);target=E+"/original-small-results/"+d.name+"/"+f.name;put(target,b,m,f);summaries.append(dict(path=target,source_path=str(f),bytes=len(b),sha256=sha(b)))
 put(E+"/pack/executed-packager.py",read(Path(__file__))[0],0o644,Path(__file__))
 put(E+"/pack/restore.stdout",run.stdout,0o644,P/"restore.stdout");put(E+"/pack/restore.stderr",run.stderr,0o644,P/"restore.stderr")
 claims=dict(schema="heptatorch.rankn1347.legacy17.publication-results.v1",status="PASS_ORIGINAL_LEGACY17_NATIVE_AND_FULL_PURE_ONLY",source_sha256=SOURCE,native_sha256=IMAGE,final_source_contract_sha256="542c9896d5272ca2febbd3edffed6e6e3b3a028adb725391c0c73dae4b7e7706",actual_native=actual_native,actual_pure=actual_pure,counts=nr["counts"],frames=1086,Owner_files=243,Owner_raw_bytes=169163808,source_controls_report=info(source_report),native_report=info(native_report),pure_report=info(pure_report),original_small_reports=summaries,preserved_failure_jobs=["1a268a95a20-10ced-c689","1a268b4cf56-10ced-c79b","1a268bb758d-10ced-c845","1a268edcaf4-10ced-cc8a","1a26901e68a-10ced-ce2b","1a269047aeb-10ced-ce87","1a26907fa51-10ced-cee3","1a2690e5564-10ced-cf52"],resource8_qualified=False,whole1409_or_other_candidate_qualification_transferred=False,full_upstream_or_default_runtime_qualified=False,source_inputs_scope="Every file under the enumerated frozen qualification/execution roots, including all complete captured source-input snapshots. Original physical sources outside those snapshots are indexed by their unchanged manifests, not claimed independently archived.")
 put(E+"/RESULTS.json",data(claims))
 readme="# Own 1347 legacy-entry isolation: complete native and pure evidence\n\nCandidate source b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94 and executable 5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260 passed all 17 legacy-entry families, 40 fixtures, 112 expected legacy refusals, 86 positive controls, and 41 stale-handle refusals. The complete pure replay consumed all 1,086 frames and 243 whole Owner snapshots (169,163,808 bytes).\n\nThe final gate corrects one malformed positive-test 80-byte geometry packet using the frozen wire ABI. It does not change the runtime, status expectations, Owner rollback predicates, or any original negative fixture. Before the final native execution, the source gate executed every positive/negative fixture and result-construction branch through the actual HIA entry model. All earlier native and source-model failures remain failures and are preserved in this archive, together with all nine source versions and their complete inverse records.\n\nRun python3 restore.py --output /new/empty/path in this evidence directory. The compressed catalog names every complete original path, size, SHA256 and physical mode; the ordered archive volumes restore all bytes. The packager actually restored and re-compared all originals. This publication does not transfer qualification to the external rank-N candidate or 1409, does not qualify resource8, and does not claim full upstream or default-runtime acceptance.\n"
 put(E+"/README.md",readme.encode())
 rows.sort(key=lambda r:r["path"]);entries.sort(key=lambda r:r["path"])
 manifest=dict(schema="heptatorch.rankn1347.legacy17.publication-manifest.v1",files=rows,files_count=len(rows),final_production_files=18,preserved_qualification_versions=9,production_files=sum(len(roots[str(q)])for q in directories[:9]),source_sha256=SOURCE,native_sha256=IMAGE,complete_original_files=len(files),complete_original_bytes=raw_total,archive_sha256=ar["sha256"],archive_parts=len(parts),all_original_frames_and_Owners_archived=True,Git_tree_commit_ref_created=False)
 for name,v in(("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",[x for x in entries if"content"in x]),("binary-entries.json",[x for x in entries if"sha"in x])):write(P/name,data(v))
 transport=[]
 for ordinal,row in enumerate(x for x in rows if x["transport"]=="binary"):
  target=Path(row["physical_path"]);raw,_=read(target,row["sha256"]);d=P/"binary-transport-v1"/("object-%04d"%ordinal);d.mkdir(parents=True);chunks=[]
  for i,at in enumerate(range(0,len(raw),45000)):
   piece=raw[at:at+45000];encoded=base64.b64encode(piece);f=d/("chunk-%04d.b64"%i);write(f,encoded)
   chunks.append(dict(index=i,offset=at,raw_bytes=len(piece),raw_sha256=sha(piece),path=str(f),bytes=len(encoded),sha256=sha(encoded)))
  ix=dict(schema="heptatorch.immutable-blob-base64-transport.v1",source_path=str(target),publication_path=row["path"],bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),chunks=chunks)
  write(d/"index.json",data(ix));transport.append(dict(index=ordinal,index_file=info(d/"index.json"),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 write(P/"binary-transport-v1/report.json",data(dict(schema="heptatorch.binary-transports.v1",objects=transport)))
 metadata=[]
 for label in("publication-manifest.json","tree-entries.json","binary-entries.json"):
  original,_=read(P/label);packed=zlib.compress(original,9);d=P/"metadata-zlib-transport-v1"/label;d.mkdir(parents=True);chunks=[]
  for i,at in enumerate(range(0,len(packed),45000)):
   part=packed[at:at+45000];encoded=base64.b64encode(part);f=d/("chunk-%04d.b64"%i);write(f,encoded);chunks.append(dict(path=str(f),bytes=len(encoded),sha256=sha(encoded),decoded_bytes=len(part),decoded_sha256=sha(part)))
  ix=dict(schema="heptatorch.complete-text-zlib-transport.v1",path=str(P/label),bytes=len(original),sha256=sha(original),zlib_bytes=len(packed),zlib_sha256=sha(packed),chunks=chunks);write(d/"index.json",data(ix));metadata.append(info(d/"index.json"))
 write(P/"metadata-zlib-transport-v1/report.json",data(dict(schema="heptatorch.metadata-transports.v1",indices=metadata)))
 result=dict(status="PASS_COMPLETE_RESTORABLE_LEGACY17_SOURCE_NATIVE_PURE_PACKET_ONLY",production_files=manifest["production_files"],final_production_files=18,payload_files=len(rows),binary_files=len(transport),original_files=len(files),original_bytes=raw_total,unique_objects=len(sources),unique_bytes=unique_total,archive_bytes=ar["bytes"],archive_sha256=ar["sha256"],archive_parts=len(parts),catalog=info(P/"complete-members.json"),manifest=info(P/"publication-manifest.json"),tree_entries=info(P/"tree-entries.json"),binary_transport=info(P/"binary-transport-v1/report.json"),metadata_transport=info(P/"metadata-zlib-transport-v1/report.json"),roundtrip=info(ev/"roundtrip-verification.json"),whole_restore_recompare=True,no_new_product_or_Torch_execution=True,no_Git_operation=True,seconds=time.monotonic()-started)
 write(P/"report.json",data(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--expected-self-sha256",required=True);ap.add_argument("--restorer",required=True,type=Path);ap.add_argument("--expected-restorer-sha256",required=True);main(ap.parse_args())
