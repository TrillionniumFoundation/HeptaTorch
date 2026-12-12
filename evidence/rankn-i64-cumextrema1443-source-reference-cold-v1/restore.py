#!/usr/bin/env python3
"""Losslessly publish1443 source, fixed-reference originals and completed owncold; never execute product."""
from pathlib import Path
import argparse,ast,base64,hashlib,io,json,lzma,re,stat,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumextrema_v2";S=B/"rankn-i64-cumextrema-draft-v1/source-v2"
WATCH={};ROOT_WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=Path(n);need(type(n)is str and n and not p.is_absolute()and ".."not in p.parts and "."not in p.parts and str(p)==n,"exact safe relative path");return p
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input "+str(p))
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"stable whole pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged input bytes/mode");WATCH[str(p)]=row;return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==mode,"whole create-only bytes/mode")
def restore(catalog_path,archive_path,output,verified_blob=None):
 cat=json.loads(Path(catalog_path).read_bytes());need(cat["schema"]=="heptatorch.cumextrema1443.complete-review-catalog.v1","exact restore schema")
 if verified_blob is None:
  ap=Path(archive_path);st=ap.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single-link regular archive");blob=ap.read_bytes()
 else:blob=verified_blob
 meta=cat["archive"]
 need(len(blob)==meta["bytes"]and sha(blob)==meta["sha256"]and git(blob)==meta["git_blob_sha1"],"entire archive hash")
 members=cat["members"];need(type(members)is dict and len(members)==cat["files"]and members,"exact nonempty member map")
 for n,m in members.items():
  safe(n);need(type(m["bytes"])is int and m["bytes"]>=0 and type(m["mode"])is int and 0<=m["mode"]<=0o777 and re.fullmatch("[0-9a-f]{64}",m["sha256"])and re.fullmatch("[0-9a-f]{40}",m["git_blob_sha1"]),"exact member metadata")
 hashes={m["sha256"]for m in members.values()};objects={}
 with tarfile.open(fileobj=io.BytesIO(blob),mode="r:xz")as tf:
  all_members=tf.getmembers();need(len(all_members)==len(hashes)and{m.name for m in all_members}=={"objects/"+h for h in hashes},"exact CAS population without duplicate/missing/extra")
  for m in all_members:
   need(m.isfile()and not m.issym()and not m.islnk()and m.mode==0o444 and m.uid==m.gid==m.mtime==0,"regular deterministic CAS only")
   raw=tf.extractfile(m).read();h=m.name.split("/")[1];need(sha(raw)==h and len(raw)==m.size,"entire CAS bytes");objects[h]=raw
 out=Path(output);need(not out.exists(),"create-only restore");out.mkdir(parents=True)
 for n,m in members.items():
  raw=objects[m["sha256"]];need(len(raw)==m["bytes"]and git(raw)==m["git_blob_sha1"],"entire original bytes")
  p=out/safe(n);write(p,raw,m["mode"]);st=p.lstat();need(st.st_nlink==1 and stat.S_ISREG(st.st_mode),"regular restored output")
 need({p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}==set(members),"whole restored file census")
 return dict(status="PASS_COMPLETE_RESTORE_ONLY",files=len(members),objects=len(hashes),bytes=sum(m["bytes"]for m in members.values()),Tensor_executed=False)
def whole_tree(root):
 root=Path(root);need(root.is_dir()and not root.is_symlink(),"ordinary input root");files=[]
 for p in sorted(root.rglob("*")):
  st=p.lstat();need(not stat.S_ISLNK(st.st_mode),"no symlink in input tree")
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"ordinary single-link tree file");files.append(p)
 names=[p.relative_to(root).as_posix()for p in files]
 need(str(root)not in ROOT_WATCH or ROOT_WATCH[str(root)]==names,"exact complete source tree unchanged")
 ROOT_WATCH[str(root)]=names;return files
def validate_authority(raw,job,request=None):
 a=json.loads(raw);need(type(a["launch_raw"])is str and type(a["terminal_raw"])is str and type(a["output_pages_raw"])is list and a["output_pages_raw"],"complete original H strings")
 t=json.loads(a["terminal_raw"]);launch=json.loads(a["launch_raw"])
 need(a["job_id"]==t["job_id"]==launch["job"]["id"]==job and launch["launch"]["ok"]is True and(request is None or a["request"]==request),"exact job and request")
 need(t["state"]=="succeeded"and type(t["exit_code"])is int and t["exit_code"]==0 and t["output_complete"]is True and t["output_durable"]is True and not t["timed_out"]and not t["cancelled"],"actual durable success")
 streams={n:bytearray()for n in("stdout","stderr")};closed={n:False for n in streams}
 for rawpage in a["output_pages_raw"]:
  need(type(rawpage)is str,"original page text");page=json.loads(rawpage);need(page["job_id"]==job,"exact page job")
  for n in streams:
   p=page[n];data=bytes.fromhex(p["bytes_hex"])
   need(p["offset"]==len(streams[n])and p["next_offset"]==p["offset"]+len(data)and data.decode("utf-8")==p["text"]and p["size"]==t["log_bytes"][n]["stored"],"contiguous whole H stream")
   need(not closed[n]or(not data and p["eof"]is True),"no appended content after EOF");streams[n].extend(data);closed[n]=p["eof"]is True
 for n,b in streams.items():
  need(closed[n]and len(b)==t["log_bytes"][n]["seen"]==t["log_bytes"][n]["stored"]and t["log_synced"][n]is True and t["log_truncated"][n]is False and t["log_errors"][n]is None,"full untruncated durable H EOF")
 return a,{n:bytes(v)for n,v in streams.items()}
def transport(raw,original_path,directory,name):
 compressed=zlib.compress(raw,9);need(zlib.decompress(compressed)==raw,"full metadata zlib inverse")
 directory.mkdir(parents=True);write(directory/"complete-original.zlib",compressed);chunks=[]
 for i,start in enumerate(range(0,len(compressed),45000)):
  part=compressed[start:start+45000];b64=base64.b64encode(part);filename="chunk-%04d.txt"%i;write(directory/filename,b64)
  need(base64.b64decode(b64,validate=True)==part,"full metadata chunk inverse")
  chunks.append(dict(name=filename,bytes=len(part),sha256=sha(part),base64_bytes=len(b64),base64_sha256=sha(b64)))
 index=dict(bytes=len(compressed),sha256=sha(compressed),chunk_directory=str(directory),chunks=chunks,codec="zlib-deflate",compressed_path=str(directory/"complete-original.zlib"),name=name,original_path=str(original_path),original_bytes=len(raw),original_sha256=sha(raw))
 ir=js(index);write(directory/"index.json",ir);return dict(path=str(directory/"index.json"),bytes=len(ir),sha256=sha(ir),original_bytes=len(raw),original_sha256=sha(raw),chunks=len(chunks))
def joined_volumes(split,directory):
 need(split["schema"]=="heptatorch.cumextrema1443.fixed-split-archive.v1","exact split schema")
 rows=split["volumes"];need(type(rows)is list and rows and len(rows)==split["volume_count"],"nonempty exact volume count")
 names=[r["name"]for r in rows];need(len(set(names))==len(names),"unique volume names")
 root=Path(directory);need(root.is_dir()and not root.is_symlink()and{p.name for p in root.iterdir()}==set(names),"no missing or extra volume")
 chunks=[]
 for ordinal,row in enumerate(rows):
  need(type(row["ordinal"])is int and row["ordinal"]==ordinal and safe(row["name"]).name==row["name"]and row["name"]=="part-%04d"%ordinal,"fixed volume order")
  raw=read(root/row["name"]);need(type(row["bytes"])is int and len(raw)==row["bytes"]and 0<len(raw)<=9000000 and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"entire original volume")
  chunks.append(raw)
 blob=b"".join(chunks);m=split["archive"];need(len(blob)==m["bytes"]and sha(blob)==m["sha256"]and git(blob)==m["git_blob_sha1"],"whole archive fixed concatenation")
 return blob
def restore_split(split_path,directory,catalog_path,output):
 split=json.loads(Path(split_path).read_bytes());raw=Path(catalog_path).read_bytes()
 need(len(raw)==split["catalog"]["bytes"]and sha(raw)==split["catalog"]["sha256"],"whole fixed catalog")
 return restore(catalog_path,None,output,joined_volumes(split,directory))
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unchanged isolated packaging")
 own=read(Path(__file__),a.expected_self_sha256);plan_raw=read(a.plan,a.expected_plan_sha256);plan=json.loads(plan_raw)
 O=a.output;need(not O.exists(),"new review output");O.mkdir(parents=True)
 ct=json.loads(read(Q/"source-contract.json",plan["source_contract_sha256"]));report=json.loads(read(S/"report.json",plan["source_report_sha256"]))
 au=json.loads(read(S/"actual-authority-raw-v1.json",plan["source_authority_sha256"]));terminal=json.loads(au["terminal_raw"])
 need(au["job_id"]==terminal["job_id"]=="1a26a5b9221-10ced-efbd"and au["request"]==plan["source_request"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and not terminal["timed_out"]and not terminal["cancelled"],"exact original SOURCE completion")
 need(ct["functions"]==report["functions"]==1443 and report["source_variants"]==20 and report["source_refusals"]==40 and report["units_planned"]==28 and ct["source_sha256"]==report["source_sha256"]==plan["source_sha256"]and not report["native_executed"]and not report["compiler_executed"]and not report["HIA_interpreted"],"actual source-only scope")
 members={};objects={};inline={}
 def add(n,raw,mode,original=None,role=None,as_text=True):
  safe(n);need(n not in members,"distinct archive path");h=sha(raw);need(h not in objects or objects[h]==raw,"CAS whole collision check");objects[h]=raw
  m=dict(bytes=len(raw),sha256=h,git_blob_sha1=git(raw),mode=mode,source_path=None if original is None else str(original),role=role);members[n]=m
  if as_text:inline[n]=dict(m,encoding="utf8",text=raw.decode("utf-8"))
 def take(n,p,h=None,role=None,as_text=True):
  raw=read(p,h);mode=WATCH[str(Path(p))][1]
  if n in members:
   m=members[n];need(m["sha256"]==sha(raw)and m["bytes"]==len(raw)and m["mode"]==mode and m["source_path"]==str(Path(p)),"duplicate exact original only");return raw
  add(n,raw,mode,p,role,as_text);return raw
 local=set(ct["local_inputs"])|{"source-contract.json"}
 need(len(local)==46 and{p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==local,"exact46 production files")
 for n in sorted(local):take("production/"+n,Q/n,plan["source_contract_sha256"]if n=="source-contract.json"else ct["local_inputs"][n],"complete-production")
 names=["aggregate.hepta","source-proof.json","source-controls.json","partition.stdout","partition.stderr","partition-process.json","source-contract.json","source-controller.py","source-controller-origin.py","source-controller-derivation.json","reference-actual-authority.json","reference-observation-census-actual-authority.json","input-inventory.json","report.json","actual-authority-raw-v1.json"]
 for n in names:take("actual-source/"+n,S/n,role="actual-SOURCE-original",as_text=n not in("aggregate.hepta","input-inventory.json"))
 for p in sorted((S/"partition").rglob("*")):
  if p.is_file():take("actual-source/partition/"+p.relative_to(S/"partition").as_posix(),p,role="actual28-partition-original",as_text=p.suffix!=".hepta")
 candidate=read(S/"aggregate.hepta",plan["source_sha256"]);pattern=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M);bodies={m[1].decode():m[0]for m in pattern.finditer(candidate)}
 need(len(bodies)==1443,"complete function set")
 tail=b"".join(read(Q/"added"/(n+".hepta"),ct["local_inputs"]["added/"+n+".hepta"])for n in ct["added_functions"]);before=read(Q/"before/command.hepta");after=read(Q/"after/command.hepta")
 need(candidate.endswith(tail)and candidate[:-len(tail)].count(after)==1,"whole inverse boundary")
 parent=candidate[:-len(tail)].replace(after,before,1)
 need(parent==read(B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta","8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"),"whole published1437 inverse")
 pb={m[1].decode():m[0]for m in pattern.finditer(parent)};need(len(pb)==1437 and[n for n in pb if pb[n]!=bodies[n]]==["command"],"all1436 other bodies unchanged")
 original_controller=read(S/"source-controller.py",ct["source_controller_sha256"]);tree=ast.parse(original_controller)
 assignment=[n for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="mutations"for t in n.targets)];need(len(assignment)==1,"one full actual mutation expression")
 def variant_read(p,h=None):
  p=Path(p);need(p.is_relative_to(Q),"only original bound mutation input");return read(p,h)
 env=dict(candidate=candidate,after=after,lane=bodies["rankn_i64_cumextrema_lane"],command=bodies["rankn_i64_cumextrema_command"],fill=bodies["rankn_i64_cumextrema_fill"],output=bodies["rankn_i64_cumextrema_output"],emit=bodies["rankn_i64_cumextrema_emit_response"],bodies=bodies,parent_bodies=pb,read=variant_read,Q=Q)
 variants=eval(compile(ast.Expression(assignment[0].value),str(S/"source-controller.py"),"eval"),{"__builtins__":{}},env)
 controls=json.loads(read(S/"source-controls.json"));need(len(variants)==len(controls)==20,"complete20 original variants")
 rebuilt=[]
 for (name,raw),m in zip(variants,controls,strict=True):
  need(name==m["name"]and raw!=candidate and len(raw)==m["bytes"]and sha(raw)==m["sha256"]and len(m["refusals"])==2,"whole original variant hash/refusals")
  n="reconstructed-actual-variants/"+name+".hepta";add(n,raw,0o644,role="reconstruction-of-original-in-memory-variant",as_text=False);rebuilt.append(dict(m,archive_path=n))
 add("reconstructed-actual-variants/manifest.json",js(dict(schema="heptatorch.cumextrema1443.full-variant-reconstruction.v1",controller_sha256=sha(original_controller),actual_variants=20,actual_refusals=40,rows=rebuilt,SOURCE_checkers_rerun=False)),0o644,role="exact20-variant-manifest")
 for row in plan["extra_files"]:take(row["archive_path"],row["path"],row["sha256"],row["role"],row.get("inline",True))
 for row in plan["complete_roots"]:
  root=Path(row["path"]);raw=read(root/row["contract_name"],row["contract_sha256"]);contract=json.loads(raw);all_names=set(contract["local_inputs"])|{row["contract_name"]}
  need(len(all_names)==row["files"]and{p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==all_names,"complete pinned source directory")
  for n in sorted(all_names):take(row["archive_prefix"]+"/"+n,root/n,sha(raw)if n==row["contract_name"]else contract["local_inputs"][n],row["role"])
 for row in plan["complete_execution_roots"]:
  root=Path(row["path"]);pins=row.get("pins",{})
  for p in whole_tree(root):
   rel=p.relative_to(root).as_posix();as_text=p.suffix in(".json",".py",".md",".stdout",".stderr",".txt")and p.stat().st_size<=524288
   take(row["archive_prefix"]+"/"+rel,p,pins.get(rel),row["role"],as_text)
  need(set(pins)<=set(ROOT_WATCH[str(root)]),"all pinned execution files present")
 source_auth,source_streams=validate_authority(read(S/"actual-authority-raw-v1.json",plan["source_authority_sha256"]),"1a26a5b9221-10ced-efbd",plan["source_request"])
 need(json.loads(source_streams["stdout"])==report and not source_streams["stderr"],"SOURCE full output exactly actual report")
 D=Path(plan["cold_root"]);cold_report=json.loads(read(D/"own-controller-report.json",plan["cold_report_sha256"]));build=json.loads(read(D/"build.json",plan["cold_build_sha256"]))
 cold_auth,cold_streams=validate_authority(read(D/"actual-authority-raw-v1.json",plan["cold_authority_sha256"]),"1a26a783981-10ced-f14d",plan["cold_request"])
 lines=cold_streams["stdout"].splitlines();need(len(lines)==2 and json.loads(lines[1])==cold_report and not cold_streams["stderr"],"cold full output exactly own report")
 envelope=json.loads(lines[0]);need(envelope["status"]==build["status"]=="PASS_NATIVE_BUILD_ONLY"and envelope["source_sha256"]==build["source_sha256"]==plan["source_sha256"]and envelope["units_planned"]==build["units_planned"]==28 and envelope["functions"]==build["functions"]==1443,"whole builder envelope")
 need(cold_report["status"]=="PASS_OWN_CUMEXTREMA1443_COLD_BUILD_ONLY"and cold_report["build_sha256"]==plan["cold_build_sha256"]and cold_report["units"]==28 and cold_report["tool_processes"]==29 and cold_report["objects_reused"]is False and cold_report["Tensor_executed"]is False and cold_report["Torch_executed"]is False,"cold scope")
 need(len(build["units"])==28 and len(build["processes"])==29 and build["objects_reused"]is False and build["result_executable_executed"]is False and build["torch_executed"]is False and build["all_inputs_unchanged"]is True and build["stack"]["required_stack_bytes"]==174464,"whole actual builder result")
 for process in build["processes"]:
  need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True and process["stderr_bytes"]==0,"all29 actual successful tools/full EOF")
 native=read(D/"heptatorch",plan["cold_native_sha256"]);need(len(native)==build["native_bytes"]==cold_report["native_bytes"]==6066176 and sha(native)==build["native_sha256"]==cold_report["native_sha256"]==envelope["native_sha256"],"entire actual executable")
 ref_report=json.loads(read(Path(plan["reference_root"])/"report.json",plan["reference_report_sha256"]));ref_raw=read(Path(plan["reference_root"])/"observations.jsonl",plan["reference_observations_sha256"])
 need(len(ref_raw)==348216564 and ref_report["counts"]==dict(observed=43264,success=29736,rejected=13528,by_operation={"cummax":{"success":14868,"rejected":6764},"cummin":{"success":14868,"rejected":6764}})and ref_report["custody"]["installed_before_members"]==ref_report["custody"]["installed_after_members"]==12567 and len(ref_report["custody"]["original_eleven_checks"])==11 and all(v is True for v in ref_report["custody"]["original_eleven_checks"].values()),"entire original reference and custody")
 ref_auth,ref_streams=validate_authority(read(Path(plan["reference_root"])/"actual-authority-raw-v1.json",plan["reference_authority_sha256"]),"1a26a41b4f3-10ced-ed9a",plan["reference_request"])
 need(json.loads(ref_streams["stdout"].splitlines()[-1])==ref_report and not ref_streams["stderr"],"original fixed-reference full stdout/report")
 census_root=Path(plan["census_root"]);census_report=json.loads(read(census_root/"report.json",plan["census_report_sha256"]))
 census_auth,census_streams=validate_authority(read(census_root/"actual-authority-raw-v1.json",plan["census_authority_sha256"]),"1a26a451a7d-10ced-edda")
 need(json.loads(census_streams["stdout"].splitlines()[-1])==census_report and not census_streams["stderr"]and census_report["cases"]==43264 and census_report["counts"]["two_output_version_witnesses"]==59472,"complete actual census full stdout/report")
 cold=json.loads(read(plan["cold_intent"]["path"],plan["cold_intent"]["sha256"]))
 need(cold["source_sha256"]==plan["source_sha256"]and cold["source_contract_sha256"]==plan["source_contract_sha256"]and cold["source_job"]=="1a26a5b9221-10ced-efbd"and cold["request"]["timeout_seconds"]==3600 and cold["request"]["cpu_quota_percent"]==100 and cold["request"]["memory_max_bytes"]==17179869184 and not cold["result_executable_will_run"],"exact owncold intent and unchanged budgets")
 take("packaging/prepare-and-restore.py",Path(__file__),a.expected_self_sha256,"whole-packager-restorer")
 take("packaging/plan.json",a.plan,a.expected_plan_sha256,"whole-pinned-plan")
 archive=O/"complete-source.cas.tar.xz"
 with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as xz:
  with tarfile.open(fileobj=xz,mode="w|",format=tarfile.USTAR_FORMAT)as tf:
   for h,raw in sorted(objects.items()):
    m=tarfile.TarInfo("objects/"+h);m.mode=0o444;m.uid=m.gid=m.mtime=0;m.uname=m.gname="";m.size=len(raw);tf.addfile(m,io.BytesIO(raw))
 blob=archive.read_bytes();am=dict(path=str(archive),bytes=len(blob),sha256=sha(blob),git_blob_sha1=git(blob))
 cat=dict(schema="heptatorch.cumextrema1443.complete-review-catalog.v1",files=len(members),objects=len(objects),original_bytes=sum(m["bytes"]for m in members.values()),archive=am,members=members)
 cr=js(cat);write(O/"complete-members.json",cr);write(O/"prepare-and-restore.py",own)
 volumes=[];VD=O/"archive-volumes";VD.mkdir()
 for i,start in enumerate(range(0,len(blob),9000000)):
  part=blob[start:start+9000000];name="part-%04d"%i;write(VD/name,part);volumes.append(dict(ordinal=i,name=name,bytes=len(part),sha256=sha(part),git_blob_sha1=git(part)))
 split=dict(schema="heptatorch.cumextrema1443.fixed-split-archive.v1",archive=am,catalog=dict(bytes=len(cr),sha256=sha(cr)),volume_count=len(volumes),volumes=volumes)
 sr=js(split);write(O/"archive-split.json",sr);need(joined_volumes(split,VD)==blob,"published complete archive inverse")
 rt=restore_split(O/"archive-split.json",VD,O/"complete-members.json",O/"roundtrip")
 for n,m in members.items():
  p=O/"roundtrip"/n;need(p.read_bytes()==objects[m["sha256"]]and stat.S_IMODE(p.stat().st_mode)==m["mode"],"all restored bytes and modes equal original")
 for p,(raw,mode)in list(WATCH.items()):need(read(p,sha(raw))==raw and WATCH[p][1]==mode,"every original retained unchanged")
 for root in list(ROOT_WATCH):whole_tree(root)
 prefix=plan["git_evidence_prefix"];payload=O/"payload";entries=[];manifest=[];binary=[];published=set()
 def publish(path,raw,mode,role,source=None):
  safe(path);need(path not in published,"one precise Git leaf");published.add(path)
  gm="100755"if mode&0o111 else"100644";pm=0o755 if gm=="100755"else 0o644;write(payload/path,raw,pm)
  row=dict(path=path,mode=gm,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),role=role,original_mode=mode,source_path=source);manifest.append(row)
  entry=dict(path=path,mode=gm,type="blob")
  try:text=raw.decode("utf-8")
  except UnicodeDecodeError:text=None
  if text is not None and len(raw)<=524288:entry["content"]=text
  else:entry["sha"]=row["git_blob_sha1"];binary.append(dict(row,physical_path=str(payload/path),encoding="base64"))
  entries.append(entry)
 for n,m in sorted(members.items()):
  raw=objects[m["sha256"]]
  if n.startswith("production/"):dest="tools/current_runtime/rankn_i64_cumextrema_v2/"+n.removeprefix("production/")
  elif n.startswith("reference-source/"):dest="tools/current_runtime/rankn_i64_cumextrema_reference_v1/"+n.removeprefix("reference-source/")
  elif n in inline:dest=prefix+"/originals/"+n
  elif n=="actual-source/aggregate.hepta":dest=prefix+"/aggregate.hepta"
  else:continue
  publish(dest,raw,m["mode"],m["role"],m["source_path"])
 publish(prefix+"/archive/complete-members.json",cr,0o644,"complete-restorable-original-catalog",str(O/"complete-members.json"))
 publish(prefix+"/archive/split-manifest.json",sr,0o644,"fixed-ordered-full-archive-volumes",str(O/"archive-split.json"))
 for row in volumes:publish(prefix+"/archive/volumes/"+row["name"],read(VD/row["name"]),0o644,"complete-CAS-archive-volume",str(VD/row["name"]))
 publish(prefix+"/restore.py",own,0o644,"complete-strict-restore-entry",str(Path(__file__)))
 original_catalog=dict(schema="heptatorch.cumextrema1443.publication-original-scope.v1",files=len(members),objects=len(objects),original_bytes=cat["original_bytes"],complete_catalog_sha256=sha(cr),archive_sha256=sha(blob),whole_restore=rt,source_job="1a26a5b9221-10ced-efbd",reference_job="1a26a41b4f3-10ced-ed9a",census_job="1a26a451a7d-10ced-edda",owncold_job="1a26a783981-10ced-f14d",functions=1443,source_variants=20,source_refusals=40,units=28,tool_processes=29,reference_cases=43264,reference_success=29736,reference_rejections=13528,native_Tensor_executed=False,all_transitive_input_bytes_packaged=False,external_boundaries=plan["external_boundaries"])
 publish(prefix+"/complete-original-scope.json",js(original_catalog),0o644,"actual-complete-package-scope")
 readme=("# CPU I64 paired cumulative extrema: 1443 source, fixed reference and own cold build\n\n"
 "This packet contains all 46 product source files, all 41 fixed-reference source files, the complete generated 1443-function HIA source, original source reports and raw H receipts, all 20 reconstructed whole-source negative variants bound to the original 40 refusals, all 28 actual compiler partitions, and every original own-cold output. The complete CAS archive also includes the original 348,216,564-byte / 43,264-case fixed Torch observations and their complete provenance records.\n\n"
 "The actual source job efbd passed. The actual own-cold job f14d compiled 28 new objects and linked them in 29 successful tool processes. No Tensor operation or generated executable was run by this packet or by the cold build. Native and pure 157 qualification are separate work and receive no credit from these source/reference/build results. Full PyTorch schema closure remains 0/2590.\n\n"
 "The fixed reference observed 29,736 successful paired outputs and 13,528 IndexError rejections. Both output initial versions were observed as zero, and two independent version witnesses were recorded. Complete fixed-reference files preserve the original 11 checks and before/after 12,567 installed-member custody. The oracle installation itself, and transitive published-parent source objects, remain separately pinned external inputs; the archive is not a claim to contain the entire installation.\n\n"
 "Historical 157-on-1431 source-only evidence is preserved. The new candidate composes on published cumprod1437 and completely restores that parent and the historical 157 candidate. The frozen README's preliminary 27-partition prediction is preserved byte-for-byte; the separate actual-partition correction and reports fix the real count at 28. The inactive edc6 launch-unknown record is preserved and is not presented as a successful execution.\n\n"
 "The precise first versus second output Storage-allocation failure point has not yet been established by a legal Owner fixture. Whole-packet rollback requirements remain in force; source inspection or earlier single-output resource results do not prove those two internal boundaries.\n\n"
 "Restore all packaged originals with: python3 -I -S -B restore.py --restore --catalog archive/complete-members.json --split-manifest archive/split-manifest.json --volumes archive/volumes --output NEW_DIRECTORY. Every listed volume, original byte count, SHA256, Git blob SHA1, POSIX mode and exact member set is checked; missing, duplicate or additional volumes are rejected. No compiler, Torch process or product process is started by restoration.\n").encode()
 publish(prefix+"/README.md",readme,0o644,"complete-scope-and-limitations")
 manifest.sort(key=lambda x:x["path"]);entries.sort(key=lambda x:x["path"]);binary.sort(key=lambda x:x["path"])
 mr=js(dict(schema="heptatorch.publication.complete-payload.v1",files=manifest,complete_original_catalog_sha256=sha(cr),whole_restore=rt,Git_ref_mutated=False,native_Tensor_executed=False));tr=js(entries);br=js(binary)
 write(O/"manifest.json",mr);write(O/"tree-entries.json",tr);write(O/"blob-required.json",br)
 indices={}
 for name,raw in(("tree-entries",tr),("manifest",mr),("blob-required",br)):
  indices[name]=transport(raw,O/(name+".json"),O/"metadata-transport"/name,name)
 binary_indices=[]
 for ordinal,row in enumerate(binary):
  raw=read(row["physical_path"],row["sha256"]);D2=O/"binary-transport"/("object-%04d"%ordinal);D2.mkdir(parents=True);parts=[]
  for i,start in enumerate(range(0,len(raw),45000)):
   part=raw[start:start+45000];b64=base64.b64encode(part);name="chunk-%04d.txt"%i;write(D2/name,b64);parts.append(dict(name=name,bytes=len(part),sha256=sha(part),base64_bytes=len(b64),base64_sha256=sha(b64)))
  index=dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=row["physical_path"],git_path=row["path"],chunk_directory=str(D2),chunks=parts,encoding="base64")
  ir=js(index);write(D2/"index.json",ir);binary_indices.append(dict(ordinal=ordinal,path=str(D2/"index.json"),bytes=len(ir),sha256=sha(ir),blob_bytes=len(raw),blob_sha256=sha(raw),git_blob_sha1=git(raw)))
 for row in manifest:
  raw=read(payload/row["path"]);need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and stat.S_IMODE((payload/row["path"]).stat().st_mode)==(0o755 if row["mode"]=="100755"else 0o644),"all payload bytes modes and both hashes")
 result=dict(status="PASS_COMPLETE_1443_SOURCE_REFERENCE_COLD_PUBLICATION_RESTORE_ONLY",source_sha256=plan["source_sha256"],production_files=46,reference_source_files=41,source_variants=20,source_refusals=40,partitions=28,cold_tool_processes=29,files=len(members),objects=len(objects),original_bytes=cat["original_bytes"],archive=am,archive_split=dict(path=str(O/"archive-split.json"),bytes=len(sr),sha256=sha(sr),volumes=len(volumes)),publication_files=len(manifest),inline_files=len(entries)-len(binary),blob_required=len(binary),manifest=dict(path=str(O/"manifest.json"),bytes=len(mr),sha256=sha(mr)),tree=dict(path=str(O/"tree-entries.json"),bytes=len(tr),sha256=sha(tr)),catalog=dict(path=str(O/"complete-members.json"),bytes=len(cr),sha256=sha(cr)),metadata_transport=indices,binary_transport=binary_indices,whole_restore=rt,all_original_bytes_modes_unchanged=True,SOURCE_gates_rerun=False,compiler_executed=False,Tensor_executed=False,Torch_executed=False,Git_ref_mutated=False,external_boundaries=plan["external_boundaries"])
 rr=js(result);write(O/"report.json",rr);print(rr.decode(),end="",flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--restore",action="store_true");p.add_argument("--catalog",type=Path);p.add_argument("--archive",type=Path);p.add_argument("--split-manifest",type=Path);p.add_argument("--volumes",type=Path);p.add_argument("--plan",type=Path);p.add_argument("--expected-plan-sha256");p.add_argument("--expected-self-sha256");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 if a.restore:print(json.dumps(restore_split(a.split_manifest,a.volumes,a.catalog,a.output)if a.split_manifest else restore(a.catalog,a.archive,a.output),sort_keys=True))
 else:main(a)
