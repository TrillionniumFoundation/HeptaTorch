#!/usr/bin/env python3
"""Build the complete independent contiguous145 source with the unchanged fixed builder."""
import hashlib,importlib.util,json,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";S=B/"tensor-contiguous-memory-format-draft-v1/source-v1";O=B/"tensor-contiguous-memory-format-draft-v1/native-build-v1"
SOURCE="3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625";PARENT="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a";WATCH={}
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,h=None):
 b=Path(p).read_bytes();need(h is None or sha(b)==h,"whole fixed input "+str(p));need(str(p)not in WATCH or WATCH[str(p)]==b,"unchanged entire input");WATCH[str(p)]=b;return b
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated pure CPython flags");O.mkdir(exist_ok=False)
 source_report=json.loads(read(S/"report.json","36525d6b537e174b4072b41d724a82209bd6f8070c34c700fff82868851e450a"))
 authority=json.loads(read(S/"actual-authority-raw-v1.json","50f3ba41edd8e7a33a7289d924c79371dfa046742804091dbebe341bf0833f10"));terminal=json.loads(authority["status"]["content"][0]["text"]);output=json.loads(authority["output"]["content"][0]["text"])
 need(terminal["job_id"]==output["job_id"]=="1a2678cbee1-10ced-b1a4"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and not terminal["timed_out"]and not terminal["cancelled"],"actual complete source success")
 for k in("stdout","stderr"):
  r=output[k];raw=bytes.fromhex(r["bytes_hex"]);need(r["offset"]==0 and r["eof"]and r["next_offset"]==r["size"]==len(raw)and raw==r["text"].encode()and terminal["log_bytes"][k]["stored"]==terminal["log_bytes"][k]["seen"]==len(raw),"actual source full EOF "+k)
 need(output["stderr"]["size"]==0,"source stderr empty")
 reported=json.loads(output["stdout"]["text"]);need(all(source_report[k]==v for k,v in reported.items()),"actual source emission equals full report")
 build_raw=read(S/"build.py",BUILD);sp=importlib.util.spec_from_file_location("contiguous_fixed_build",S/"build.py");build=importlib.util.module_from_spec(sp);sys.modules[sp.name]=build;exec(compile(build_raw,str(S/"build.py"),"exec",dont_inherit=True,optimize=0),build.__dict__)
 raw=read(S/"aggregate.hepta",SOURCE);old=read(S/"complete-parent.hepta",PARENT);d=json.loads(read(S/"whole-source-derivation.json"));new_defs=build.parse_source(raw)["definitions"];old_defs=build.parse_source(old)["definitions"]
 suffix=b"".join(new_defs[n]for n in d["appended_functions_in_order"]);need(raw.endswith(suffix),"whole exact new suffix")
 restored=raw[:-len(suffix)];need(restored.count(new_defs["command"])==1,"one whole dispatcher");restored=restored.replace(new_defs["command"],old_defs["command"],1)
 need(restored==old and len(new_defs)==1306 and len(old_defs)==1300 and {n for n in old_defs if new_defs[n]!=old_defs[n]}=={"command"},"complete parent byte inverse")
 for row in d["added_functions"]:need(read(row["path"],row["sha256"])==new_defs[row["name"]],"complete added body")
 need(read(S/"source-contract.json","8eda3007ba8f944faf0e792799b5b8c445cd993010e9ed17c2d9e02ce02ebfa2"),"frozen source contract")
 manifest=json.loads(read(S/"partition/manifest.json"));full,units,summary=build.check_sources(manifest,S/"partition",read)
 need(full==raw and summary==source_report["partition_summary"]and len(units)==26,"all original26 units actual exact partition")
 start=time.monotonic();rc=build.main(["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler","--linker","/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker","--output",str(O/"cold")])
 need(rc==0,"unchanged builder actual success");r=json.loads(read(O/"cold/build.json"));image=read(O/"cold/heptatorch",r["native_sha256"])
 need(r["status"]=="PASS_NATIVE_BUILD_ONLY"and r["source_sha256"]==SOURCE and r["functions"]==1306 and len(r["units"])==26 and len(r["processes"])==27 and r["all_inputs_unchanged"]and not r["objects_reused"]and not r["result_executable_executed"],"complete independent native build status")
 need(all(x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in r["processes"]),"all original compiler/linker child predicates")
 need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and len(image)<=build.LIMITS["link_bytes"],"original complete ELF")
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all entire inputs unchanged")
 report=dict(status="PASS_CONTIGUOUS1306_INDEPENDENT_NATIVE_BUILD_ONLY",source_sha256=SOURCE,parent_sha256=PARENT,native_sha256=sha(image),native_bytes=len(image),functions=1306,units=26,processes=r["processes"],original_builder_sha256=BUILD,original_limits=build.LIMITS,whole_parent_inverse=True,objects_reused=False,native_runtime_executed=False,model_or_reference_qualification_transferred=False,seconds=time.monotonic()-start,inputs={p:dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()})
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","source_sha256","native_sha256","functions","units")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL_BUILD",traceback=traceback.format_exc(),native_runtime_executed=False))
  raise
