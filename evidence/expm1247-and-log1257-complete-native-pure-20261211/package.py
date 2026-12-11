#!/usr/bin/env python3
"""Publish bounded, fully pinned source and actual build records; execute no native tools."""
from pathlib import Path
import argparse,ast,base64,hashlib,io,json,lzma,os,stat,tarfile,time,zlib

def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(value):return(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
def read(path):
 path=Path(path)
 need(path.is_absolute() and path.resolve(strict=True)==path,"absolute canonical existing input")
 for parent in [path,*path.parents]:need(not stat.S_ISLNK(parent.lstat().st_mode),"no symlink input component")
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link file")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  opened=os.fstat(fd);need((opened.st_dev,opened.st_ino)==(a.st_dev,a.st_ino),"opened original descriptor")
  parts=[]
  while True:
   chunk=os.read(fd,1048576)
   if not chunk:break
   parts.append(chunk)
  z=os.fstat(fd)
 finally:os.close(fd)
 b=b"".join(parts);after=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)
 need(fields(a)==fields(z)==fields(after) and len(b)==a.st_size,"complete stable file")
 return b,stat.S_IMODE(a.st_mode)
RESTORE="#!/usr/bin/env python3\n\"\"\"Restore the exact selected large JSON records from the published metadata archive.\"\"\"\nimport argparse,hashlib,io,json,lzma,stat,tarfile\nfrom pathlib import Path\ndef need(x,m):\n if not x:raise ValueError(m)\ndef sha(b):return hashlib.sha256(b).hexdigest()\ndef main():\n p=argparse.ArgumentParser(description=__doc__);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);a=p.parse_args()\n index=json.loads(a.index.read_bytes());compressed=a.archive.read_bytes();need(len(compressed)==index[\"archive\"][\"bytes\"]and sha(compressed)==index[\"archive\"][\"sha256\"],\"whole compressed archive identity\")\n raw=lzma.decompress(compressed);need(len(raw)==index[\"tar_bytes\"]and sha(raw)==index[\"tar_sha256\"],\"whole original tar identity\")\n expected={r[\"name\"]:r for r in index[\"members\"]};need(len(expected)==len(index[\"members\"]),\"unique expected members\")\n out=a.output.absolute();need(not out.exists(),\"fresh output required\");out.mkdir(parents=True);seen=set()\n with tarfile.open(fileobj=io.BytesIO(raw),mode=\"r:\")as tar:\n  for member in tar:\n   need(member.isfile()and not member.issym()and not member.islnk()and member.name in expected and member.name not in seen,\"regular unique declared member\")\n   path=Path(member.name);need(not path.is_absolute()and \"..\"not in path.parts and str(path)==member.name,\"safe relative member\")\n   row=expected[member.name];need(member.size==row[\"bytes\"]and member.mode==row[\"mode\"],\"exact declared member size/mode\")\n   stream=tar.extractfile(member);data=stream.read();need(len(data)==row[\"bytes\"]and sha(data)==row[\"sha256\"],\"complete original bytes\")\n   target=out/path;target.parent.mkdir(parents=True,exist_ok=True)\n   with target.open(\"xb\")as f:f.write(data)\n   target.chmod(row[\"mode\"]);need(target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==row[\"mode\"],\"complete restored file\")\n   seen.add(member.name)\n need(seen==set(expected),\"complete exact member census\")\n print(json.dumps(dict(status=\"PASS_SELECTED_LARGE_METADATA_RESTORED\",members=len(seen),logical_bytes=sum(r[\"bytes\"]for r in expected.values()),raw_frames_or_owners_included=False),sort_keys=True))\nif __name__==\"__main__\":main()\n"
def main():
 started=time.monotonic()
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--config",type=Path,required=True);parser.add_argument("--expected-config",required=True);args=parser.parse_args()
 config_raw,_=read(args.config);need(sha(config_raw)==args.expected_config,"whole selected-input configuration")
 cfg=json.loads(config_raw);need(cfg["schema"]=="heptatorch.completed-expm-log-publication-inputs.v1","packet schema")
 out=Path(cfg["output"]);need(out.is_absolute()and not out.exists(),"fresh package directory")
 E=cfg["evidence_prefix"];B=Path(cfg["root"]);selected={};originals={};large={};censuses={}
 def skip(p,root):return any(part.startswith(".")or part=="__pycache__"for part in p.relative_to(root).parts)
 def census(root,recursive):
  iterator=root.rglob("*")if recursive else root.iterdir()
  files=[]
  for p in iterator:
   if skip(p,root):continue
   mode=p.lstat().st_mode
   need(not stat.S_ISLNK(mode),"no symlink in selected source/evidence directory")
   if stat.S_ISDIR(mode):continue
   need(stat.S_ISREG(mode),"regular selected original")
   files.append(p)
  return sorted(files)
 def add(git_path,raw,mode,source,archive_allowed):
  rel=Path(git_path);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==git_path,"exact safe Git path")
  need(git_path not in selected and git_path not in large,"one original per Git path")
  need(raw.decode().encode()==raw,"complete UTF8 code or metadata")
  if archive_allowed and len(raw)>cfg["archive_above_bytes"]:large[git_path]=(raw,mode,source)
  else:selected[git_path]=(raw,mode,source)
 def capture(p,git_path,archive_allowed):
  raw,mode=read(p);need(str(p)not in originals or originals[str(p)]==(raw,mode),"one immutable input")
  originals[str(p)]=(raw,mode);add(git_path,raw,mode,str(p),archive_allowed)
 for row in cfg["source_roots"]:
  root=Path(row["path"]);files=census(root,True);need(files,"nonempty actual production module")
  censuses[(str(root),True)]=[str(p)for p in files]
  for p in files:capture(p,row["git_prefix"]+"/"+p.relative_to(root).as_posix(),False)
 for row in cfg["evidence_roots"]:
  root=Path(row["path"]);files=census(root,False);need(files,"nonempty original evidence directory")
  censuses[(str(root),False)]=[str(p)for p in files]
  for p in files:capture(p,row["git_prefix"]+"/"+p.name,True)
 for row in cfg["additional"]:capture(Path(row["path"]),row["git_path"],True)
 for path,pin in cfg["pins"].items():need(path in originals and sha(originals[path][0])==pin,"exact actual gate/source pin "+path)
 get=lambda rel:json.loads(originals[str(B/rel)][0])
 main_report=get("exact1247-expm-native255-then6394-and42-v1/report.json")
 resources=get("exact1247-expm-four-c-f-resource-native-v1/report.json")
 post=get("logsoftmax1257-original462-post-readback-v1/report.json")
 need(main_report["status"]=="PASS_ORIGINAL6394_EXPM1_AND42_LIFECYCLE_WITH_COMPLETE_PURE_REPLAY"and main_report["cases"]==6394 and main_report["lifecycle_cases"]==42 and main_report["frames"]==320971 and main_report["physical_owner_files"]==63986,"complete actual Expm main result")
 need(resources["status"]=="PASS_FOUR_FIXED_C_F_RESOURCE_CASES_AND_COMPLETE_PHYSICAL_PURE"and resources["resource_cases"]==4 and resources["frames"]==102 and resources["physical_owner_files"]==30,"complete actual Expm resource result")
 for report in(main_report,resources):
  need(report["source_sha256"]=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"and report["native_sha256"]=="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"and report["functions"]==1247 and not report["qualification_of_other_candidates_transferred"],"exact Expm candidate only")
  need(all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out")for p in report["processes"]),"every actual completed Expm child")
 need(post["status"]=="PASS_ORIGINAL462_AND_THREE_RESOURCE_COMPLETE_POST_NATIVE_PURE_ONLY"and post["cases"]==462 and post["native_sessions"]==465 and post["frames"]==12108 and post["owner_snapshots"]==3609 and post["assertions"]==48630,"complete actual post result")
 need(post["source_sha256"]=="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"and post["native_sha256"]=="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"and not post["original_failed_integrated_job_reclassified"]and not post["original_integrated_1800_gate_pass_claimed"],"exact Log source and original failed gate preserved")
 old=get("logsoftmax1257-original462-runtime-unknown-suffix-v4/report.json");need(old["status"]=="FAIL","actual old master still failed")
 post_dir=Path(cfg["repository"])/"tools/current_runtime/logsoftmax_private_nan1257_runtime_post_readback_v1"
 fixed_run=originals[str(post_dir/"origin/run.py")][0];actual_run=originals[str(Path(cfg["repository"])/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v4/run.py")][0]
 need(fixed_run==actual_run and sha(fixed_run)==post["original_run_sha256"],"complete unchanged frozen qualifier module")
 invocation=json.loads(originals[str(post_dir/"invocation.json")][0]);tree=ast.parse(fixed_run);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="qualify")
 need(sha(ast.get_source_segment(fixed_run.decode(),node).encode())==invocation["whole_qualify_function_sha256"]and invocation["modified_original_functions"]==[]and invocation["report_fields_modified"]is False,"whole unchanged qualifier/comparator function")
 out.mkdir(parents=True,exist_ok=False)
 members=[];buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode="w",format=tarfile.USTAR_FORMAT)as tar:
  for path,(raw,mode,source)in sorted(large.items()):
   info=tarfile.TarInfo(path);info.size=len(raw);info.mode=mode;info.uid=info.gid=info.mtime=0;info.uname=info.gname=""
   tar.addfile(info,io.BytesIO(raw));members.append(dict(name=path,bytes=len(raw),sha256=sha(raw),mode=mode,original_path=source))
 tar_raw=buffer.getvalue();compressed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
 need(len(compressed)<=9000000,"bounded Git metadata blob")
 archive_path=E+"/selected-large-metadata.tar.xz"
 index=dict(schema="heptatorch.selected-complete-large-metadata-archive.v1",archive=dict(path=archive_path,bytes=len(compressed),sha256=sha(compressed),git_blob_sha1=git(compressed)),tar_bytes=len(tar_raw),tar_sha256=sha(tar_raw),members=members,logical_bytes=sum(x["bytes"]for x in members),raw_frames_or_owners_included=False)
 archive=out/"payload"/archive_path;archive.parent.mkdir(parents=True,exist_ok=True);archive.write_bytes(compressed)
 index_path=out/"metadata-archive-index.json";index_path.write_bytes(js(index))
 restore_path=out/"restore_metadata.py";restore_path.write_bytes(RESTORE.encode())
 import subprocess,sys
 command=[sys.executable,"-I","-S","-B",str(restore_path),"--index",str(index_path),"--archive",str(archive),"--output",str(out/"independently-restored-metadata")]
 tick=time.monotonic();process=subprocess.run(command,cwd=out,env={"PATH":"/usr/bin:/bin"},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
 need(process.returncode==0 and not process.stderr,"actual independent metadata restoration")
 result=json.loads(process.stdout);need(result["status"]=="PASS_SELECTED_LARGE_METADATA_RESTORED"and result["members"]==len(members)and result["logical_bytes"]==index["logical_bytes"],"entire restore process result")
 restored=[]
 for row in members:
  data,mode=read(out/"independently-restored-metadata"/row["name"]);original=large[row["name"]]
  need(data==original[0]and mode==original[1],"every original complete restored byte and mode")
  restored.append(dict(name=row["name"],bytes=len(data),sha256=sha(data),mode=mode))
 need({p.relative_to(out/"independently-restored-metadata").as_posix()for p in(out/"independently-restored-metadata").rglob("*")if p.is_file()}==set(large),"exact independent restored filesystem census")
 restore_record=dict(status="PASS_ALL_SELECTED_LARGE_METADATA_RESTORED",argv=command,exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,stdout=process.stdout.decode(),stderr=process.stderr.decode(),timeout_seconds=120,seconds=time.monotonic()-tick,members=restored,all_complete_bytes_modes_and_census_equal=True,native_or_Torch_executed=False)
 add(E+"/metadata-archive-index.json",js(index),0o600,None,False);add(E+"/restore_metadata.py",RESTORE.encode(),0o600,None,False)
 add(E+"/metadata-restoration.json",js(restore_record),0o600,None,False)
 selected[archive_path]=(compressed,0o600,None)
 source_inventory=[dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=mode)for path,(raw,mode)in sorted(originals.items())]
 add(E+"/selected-original-inputs.json",js(dict(schema="heptatorch.selected-code-and-native-result-originals.v1",files=source_inventory,all_originals_selected_explicitly=True,raw_frame_owner_contents_included=False)),0o600,None,False)
 overview="# Completed Expm1 and LogSoftmax native/pure records\n\nThis increment records completed executions on two explicitly different HIA candidates. No qualification transfers to the later integrated1300 candidate or to another backend.\n\n| Candidate and actual scope | Completed result |\n| --- | --- |\n| Exact1247 Expm1: source 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6, image f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b | Original16 target cases4080–4095, their pure replay, all6394 main and42 lifecycle cases, and complete physical/numerical pure replay passed. Main:401 native processes,320971 frames,63986 complete Owner files,44727050640 logical Owner bytes. |\n| Same exact1247 Expm1 resource domain | Four fixed C/F forward/backward resource cases and their complete pure replay passed:102 frames,30 Owners,2224384 compared words. Original capacity algorithm and time limits retained. |\n| LogSoftmax1257: source 7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e, image 0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05 | Separate actual pure replay passed all462 cases,465 sessions,243 autograd cases,37 protocol controls,3 allocation recoveries,12108 frames,3609 Owners,30 mappings and48630 assertions. |\n\n## New source and original execution boundaries\n\nComplete execution modules are published at `tools/current_runtime/integrated_activation1247_expm1_execution_v1`. The earlier Expm1 qualifier, fixed target and resource modules remain tracked at their original paths.\n\nLogSoftmax runtime qualification v3/v4 and the new post-readback module are included in full. The post-reader invokes the complete unchanged original v4 qualifier on the original serialized report. Its entire function, numerical/metadata/Owner/resource/custody predicates and original report bytes remain unchanged. The independently executed source gate includes143 negative controls. The pure run recomputes the complete original800 ancestry and checks all11 installation requirements and12567 installed members.\n\nThe original integrated LogSoftmax job `1a2671b950a-10ced-ad5c` remains failed. Its reports, process receipt and actual authority are preserved. The separate post-reader succeeds within its own original1800-second limit; it does not turn the failed integrated gate into a pass. This distinction is encoded in the source contract and result reports.\n\nExpm1 master jobs `1a26682db98-10ced-a63a` and `1a266830f59-10ced-a63f`, and LogSoftmax post-reader `1a2673e3d7f-10ced-ae9b`, each have actual exit0 and complete durable H output. Original raw H text is copied exactly. The main Expm1 native child's558 stderr bytes are retained by its original report identity; the complete pure result passed. The successful master H streams have no stderr.\n\n## Included records and remaining external data\n\nThe packet includes complete selected source modules, final reports, actual process authority, source controls, failure diagnosis and the original failed LogSoftmax gate. LARGE_METADATA_COUNT large JSON records are stored byte for byte in `selected-large-metadata.tar.xz`, including both original large native reports and full input identity inventories. The independent restoration checks every selected byte, original mode and exact member census.\n\nFrom this evidence directory, restore the large records into a new absolute directory:\n\n```bash\npython3 -I -S -B restore_metadata.py \\\n  --index metadata-archive-index.json \\\n  --archive selected-large-metadata.tar.xz \\\n  --output /absolute/path/to/new-metadata-restoration\n```\n\nThe original raw frame and Owner file contents, complete toolchains, installed oracle and transitive source execution trees remain external to this metadata packet. Identity inventories are inventories; they do not substitute for those contents. No numerical or native tests rerun while packaging.\n\nThese bounded completed domains do not establish the entire PyTorch rewrite. The fixed target remains2590 native declarations,688 derivative declarations and17 complete systems, with zero full declaration/system closures and an unchanged default800 application.\n".replace("LARGE_METADATA_COUNT",str(len(members)))
 add(E+"/README.md",overview.encode(),0o600,None,False)
 self_raw,self_mode=read(Path(__file__).resolve());add(E+"/package.py",self_raw,self_mode,str(Path(__file__).resolve()),False);add(E+"/package-inputs.json",config_raw,0o600,str(args.config),False)
 manifest=[];entries=[]
 for path,(raw,mode,source)in sorted(selected.items()):
  destination=out/"payload"/path;destination.parent.mkdir(parents=True,exist_ok=True)
  if path!=archive_path:
   with destination.open("xb")as f:f.write(raw)
  actual,actual_mode=read(destination);need(actual==raw,"entire payload readback")
  is_binary=path==archive_path
  manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100644",physical_mode=actual_mode,source_path=source,physical_path=str(destination),inline_utf8=not is_binary))
  entries.append(dict(path=path,mode="100644",type="blob",**({"sha":git(raw)}if is_binary else{"content":raw.decode()})))
 for path,(raw,mode)in originals.items():need(read(path)==(raw,mode),"every original unchanged before publication")
 for(root,recursive),files in censuses.items():need([str(p)for p in census(Path(root),recursive)]==files,"complete original selected directory census unchanged")
 need(read(args.config)[0]==config_raw and read(Path(__file__).resolve())[0]==self_raw,"unchanged publication configuration and controller")
 mf=dict(schema="heptatorch.expm-log-completed-native-pure-publication.v1",files=manifest,files_count=len(manifest),source_modules=len(cfg["source_roots"]),complete_selected_originals=len(originals),large_metadata_archive=index,all_complete_selected_original_and_payload_bytes_verified=True,raw_owner_frame_contents_included=False,full_pytorch_rewrite_complete=False)
 mr=js(mf);tr=js(entries);(out/"manifest.json").write_bytes(mr);(out/"tree-entries.json").write_bytes(tr)
 def transport(raw,name,original_path,codec=None,original=None):
  directory=out/"transport"/name;directory.mkdir(parents=True)
  chunks=[]
  for i,offset in enumerate(range(0,len(raw),45000)):
   chunk=raw[offset:offset+45000];encoded=base64.b64encode(chunk);filename=f"chunk-{i:04d}.txt";(directory/filename).write_bytes(encoded)
   need(base64.b64decode((directory/filename).read_bytes(),validate=True)==chunk,"exact transport roundtrip")
   chunks.append(dict(name=filename,offset=offset,bytes=len(chunk),sha256=sha(chunk),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
  record=dict(name=name,chunk_directory=str(directory),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),original_path=str(original_path),chunks=chunks)
  if codec:record.update(codec=codec,original_bytes=len(original),original_sha256=sha(original))
  (directory/"index.json").write_bytes(js(record));return record
 zipped=zlib.compress(tr,9);need(zlib.decompress(zipped)==tr,"whole source tree transport")
 ti=transport(zipped,"tree",out/"tree-entries.json","zlib-deflate",tr)
 bi=transport(compressed,"metadata-archive",archive);bi["git_path"]=archive_path;(out/"transport/metadata-archive/index.json").write_bytes(js(bi))
 report=dict(status="PASS_COMPLETE_SELECTED_EXPM_LOG_SOURCE_RESULTS_AND_METADATA_RESTORATION_ONLY",files=len(manifest),source_modules=len(cfg["source_roots"]),large_metadata_files=len(members),large_metadata_logical_bytes=index["logical_bytes"],compressed_metadata_bytes=len(compressed),metadata_archive_sha256=sha(compressed),metadata_archive_git_blob_sha1=git(compressed),all_selected_originals_and_censuses_unchanged=True,independent_restore_exit=0,all_restored_metadata_bytes_modes_and_census_equal=True,manifest_sha256=sha(mr),tree_entries_sha256=sha(tr),tree_transport_sha256=ti["sha256"],no_runtime_or_Torch_reexecution=True,original_failed_integrated_job_reclassified=False,raw_owner_frame_contents_included=False,git_mutated=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 (out/"report.json").write_bytes(js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
