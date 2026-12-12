#!/usr/bin/env python3
"""Publish bounded, fully pinned source and actual build records; execute no native tools."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat,time,zlib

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
def main():
 started=time.monotonic();ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--config",type=Path,required=True);ap.add_argument("--expected-config",required=True)
 args=ap.parse_args();config_raw,_=read(args.config);need(sha(config_raw)==args.expected_config,"configuration SHA")
 cfg=json.loads(config_raw);need(cfg["schema"]=="heptatorch.issetto1317.source-cold-publication-inputs.v1","configuration schema")
 out=Path(cfg["output"]);need(out.is_absolute() and not out.exists(),"new output")
 evidence=cfg["evidence_prefix"];selected={};originals={}
 def add(path,raw,physical_mode=0o600,source=None):
  p=Path(path);need(not p.is_absolute() and ".." not in p.parts and str(p)==path and path not in selected,"unique relative Git path")
  content=raw.decode("utf-8");need(content.encode()==raw,"exact UTF8")
  selected[path]=(raw,physical_mode,source)
 for row in cfg["files"]:
  raw,mode=read(row["source"]);need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"complete configured original: "+row["source"])
  originals[row["source"]]=(raw,mode);add(row["path"],raw,mode,row["source"])
 for row in cfg["generated"]:add(row["path"],row["content"].encode())
 self_raw,self_mode=read(Path(__file__).resolve());add(evidence+"/package.py",self_raw,self_mode,str(Path(__file__).resolve()))
 add(evidence+"/package-inputs.json",config_raw,source=str(args.config))
 lookup=lambda suffix:next(raw for path,(raw,mode,source)in selected.items()if path.endswith(suffix))
 source=json.loads(lookup("/source/report.json"))
 cold=json.loads(lookup("/actual/cold/report.json"))
 build=json.loads(lookup("/actual/cold/build.json"))
 relocated=json.loads(lookup("/actual/relocated/report.json"))
 need(source["status"]=="PASS_IS_SET_TO1317_COMPLETE_SOURCE_ONLY" and source["source_sha256"]==cfg["source_sha256"] and source["functions"]==1317 and source["whole_previous_parent_inverse"] and source["whole_typed1300_inverse"] and source["whole_original1300_inverse"] and source["all1312_other_previous_functions_unchanged"] and source["all_inputs_unchanged"] and source["native_executed"] is False,"whole source composition only")
 need([r["opcode"] for r in source["proof"]["all_three_independent_candidates_reconstructed"]]==[143,144,145] and all(r["exact"] for r in source["proof"]["all_three_independent_candidates_reconstructed"]),"all three complete original candidates reconstructed")
 need(cold["status"]=="PASS_IS_SET_TO1317_OWN_COLD_ONLY" and cold["functions"]==1317 and cold["units"]==26 and cold["all_inputs_unchanged"] and not cold["objects_reused"] and not cold["runtime_executed"] and not cold["parent_native_qualification_transferred"],"complete own combined cold result")
 need(sha(lookup("/actual/cold/build.json"))==cold["build_report_sha256"] and build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==cfg["source_sha256"] and build["native_sha256"]==cfg["native_sha256"] and len(build["units"])==26 and len(build["processes"])==27 and all(r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 for r in build["processes"]),"complete actual native build report")
 need(relocated["status"]=="PASS_IS_SET_TO1317_RELOCATED_SOURCE_PARTITION_AND_NATIVE_BUILD_ONLY" and relocated["functions"]==1317 and relocated["physical_units"]==26 and relocated["native_tool_processes"]==27 and relocated["actual_cli_commands"]==2 and relocated["original_source_refusal_controls"]==2 and relocated["expected_all26_objects_and_whole_image_reproduced"] and not relocated["native_runtime_executed"] and not relocated["numerical_qualification_transferred"],"same candidate complete relocated result")
 for result in (cold,relocated):
  need(result["source_sha256"]==cfg["source_sha256"] and result["native_sha256"]==cfg["native_sha256"],"same exact source and image")
 need(len(relocated["complete_object_comparisons"])==26 and all(r["complete_bytes_equal"] for r in relocated["complete_object_comparisons"]),"whole independent object and image comparison")
 derivation=json.loads(lookup("/source/portable-build-derivation.json"));inverse=[]
 for item in derivation["files"]:
  new=selected[item["git_path"]][0];need(len(new)==item["derived_bytes"]and sha(new)==item["derived_sha256"],"portable source identity")
  restored=new.decode()
  for edit in reversed(item["edits"]):
   need(restored.count(edit["after"])==edit["count"],"whole inverse unique edit")
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  original,mode=read(item["original_path"]);need(restored.encode()==original and sha(original)==item["original_sha256"],"entire original module restored")
  originals[item["original_path"]]=(original,mode)
  inverse.append(dict(path=item["git_path"],original_sha256=sha(original),derived_sha256=sha(new),complete_original_module_equal=True))
 out.mkdir(parents=True,exist_ok=False);manifest=[];tree=[]
 for path,(raw,mode,source)in sorted(selected.items()):
  destination=out/"payload"/path;destination.parent.mkdir(parents=True,exist_ok=True)
  with destination.open("xb")as f:f.write(raw)
  actual,actual_mode=read(destination)
  need(actual==raw,"whole payload readback")
  manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100644",physical_mode=actual_mode,source_path=source,physical_path=str(destination),inline_utf8=True))
  tree.append(dict(path=path,mode="100644",type="blob",content=raw.decode()))
 for path,(raw,mode)in originals.items():
  after,after_mode=read(path);need(after==raw and after_mode==mode,"complete original inputs unchanged")
 need(read(args.config)[0]==config_raw and read(Path(__file__).resolve())[0]==self_raw,"configuration/controller unchanged")
 mf=dict(schema="heptatorch.issetto1317.source-cold-portable-publication.v1",files=manifest,files_count=len(manifest),source_sha256=cfg["source_sha256"],native_sha256=cfg["native_sha256"],source_runtime_qualification_transferred=False,compiled_object_or_image_bytes_included=False,all_complete_original_input_and_payload_bytes_verified=True)
 mr=js(mf);tr=js(tree)
 (out/"manifest.json").write_bytes(mr);(out/"tree-entries.json").write_bytes(tr)
 transport=out/"metadata-transport/tree";transport.mkdir(parents=True)
 compressed=zlib.compress(tr,9);(transport/"complete-original.zlib").write_bytes(compressed)
 chunks=[]
 for i,offset in enumerate(range(0,len(compressed),45000)):
  raw=compressed[offset:offset+45000];encoded=base64.b64encode(raw);name=f"chunk-{i:04d}.txt";(transport/name).write_bytes(encoded)
  need(base64.b64decode((transport/name).read_bytes(),validate=True)==raw,"complete transport chunk roundtrip")
  chunks.append(dict(name=name,bytes=len(raw),sha256=sha(raw),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
 need(zlib.decompress(compressed)==tr,"whole transport roundtrip")
 index=dict(name="tree",codec="zlib-deflate",chunk_directory=str(transport),bytes=len(compressed),sha256=sha(compressed),original_bytes=len(tr),original_sha256=sha(tr),original_path=str(out/"tree-entries.json"),chunks=chunks)
 (transport/"index.json").write_bytes(js(index))
 report=dict(status="PASS_PINNED_IS_SET_TO1317_SOURCE_COLD_PORTABLE_PACKAGE_ONLY",source_sha256=cfg["source_sha256"],native_sha256=cfg["native_sha256"],files=len(manifest),selected_originals=len(cfg["files"]),original_module_inverses=inverse,all_originals_unchanged=True,all_payload_bytes_and_modes_and_git_identities_verified=True,manifest_sha256=sha(mr),tree_sha256=sha(tr),transport_sha256=sha(compressed),native_reexecuted=False,git_mutated=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 (out/"report.json").write_bytes(js(report))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
