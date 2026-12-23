#!/usr/bin/env python3
"""Restore either complete cumulative source60 and its exact public client14; build with the committed HIA tools."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time,types
from pathlib import Path,PurePosixPath
HERE=Path(__file__).absolute().parent
SOURCE_INPUTS_SHA256="2c897e974b322905b82d20397af9f95775ad12654dbb9e0098dd9c84910e4887"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCHED={}
def require(value,message):
 if not value:raise ValueError(message)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def clean(path):
 require(path.is_absolute()and".."not in path.parts,"absolute canonical path required")
 require(not any(p.is_symlink()for p in(path,*path.parents)),"symlink path refused")
 return path
def relative(root,name):
 require(isinstance(name,str)and name and"\\"not in name,"relative path required")
 p=PurePosixPath(name);require(not p.is_absolute()and str(p)==name and".."not in p.parts,"canonical member required")
 return clean(root/name)
def read(path,expected=None):
 clean(path)
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as stream:
  s=os.fstat(stream.fileno());require(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary one-link input")
  physical={k:str(getattr(s,k))for k in FIELDS};raw=stream.read()
  require(physical=={k:str(getattr(os.fstat(stream.fileno()),k))for k in FIELDS},"opened identity changed")
 require(physical=={k:str(getattr(path.lstat(),k))for k in FIELDS},"path identity changed")
 value={**pin(raw),"physical":physical}
 if isinstance(expected,str):require(value["sha256"]==expected,"input SHA-256 differs: "+str(path))
 elif expected is not None:require(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete input differs: "+str(path))
 require(str(path)not in WATCHED or WATCHED[str(path)]==value,"input bytes or nine physical fields changed")
 WATCHED[str(path)]=value;return raw
def write(path,raw):
 clean(path);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700);clean(path.parent)
 with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb")as f:
  require(f.write(raw)==len(raw),"short write");f.flush();os.fsync(f.fileno())
 require(read(path)==raw,"complete output readback");return{"path":str(path),**pin(raw)}
def unique_object(pairs):
 result={}
 for k,v in pairs:require(k not in result,"duplicate JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique_object)
def membership(root):
 clean(root);result=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for n in dirs:clean(Path(directory)/n)
  for n in files:
   p=clean(Path(directory)/n);require(p.is_file(),"ordinary member required");result.append(p.relative_to(root).as_posix())
 return sorted(result)
def stable():
 for p in list(WATCHED):read(Path(p))
def load_module(path,name):
 raw=read(path);m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def run(output,name,argv,timeout,input_bytes=None):
 directory=output/"phases"/name;directory.mkdir(parents=True,exist_ok=False)
 request={"argv":list(map(str,argv)),"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False,"stdin":None if input_bytes is None else pin(input_bytes)}
 write(directory/"request.json",encode(request));started=time.monotonic()
 with(directory/"stdout").open("xb")as so,(directory/"stderr").open("xb")as se:
  proc=subprocess.run(list(map(str,argv)),input=input_bytes,stdout=so,stderr=se,cwd=output,env={"PATH":""},timeout=timeout)
 result={"exit_code":proc.returncode,"seconds":time.monotonic()-started,"stdout":pin(read(directory/"stdout")),"stderr":pin(read(directory/"stderr")),"automatic_retry":False}
 write(directory/"process.json",encode(result));require(proc.returncode==0,name+" failed; all original logs preserved")
 print(json.dumps({"phase":name,"status":"PASS","exit_code":proc.returncode}),flush=True);return result
def restore_source(contract,output,variant):
 encoded=[]
 for item in contract["parts"]:
  raw=read(relative(HERE,item["path"]),item);require(raw.endswith(b"\n")and b"\n"not in raw[:-1],"canonical base64 line")
  encoded.append(raw[:-1])
 compressed=base64.b64decode(b"".join(encoded),validate=True);require(pin(compressed)==contract["compressed"],"complete compressed source")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(compressed,max_length=contract["tar"]["bytes"]+1)
 require(decoder.eof and not decoder.unused_data and pin(raw)==contract["tar"],"one complete pinned archive stream")
 wanted=contract["members"];require(contract["source_files"]==len(wanted)==134 and sum(v["bytes"]for v in wanted.values())==contract["source_bytes"],"two exact source60 variants plus one exact client14")
 require(set(contract["variants"])=={"selection20fd","copy3d1"} and variant in contract["variants"],"explicit fixed source variant")
 restored=output/"restored";restored.mkdir(mode=0o700)
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  entries=archive.getmembers();require(len(entries)==134 and[item.name for item in entries]==sorted(wanted),"exact sorted source members")
  for item in entries:
   expected=wanted[item.name]
   require(item.isfile()and not item.pax_headers and item.size==expected["bytes"]and item.mode==expected["mode"]==0o600 and item.uid==item.gid==0 and item.mtime==0 and item.uname==item.gname=="","ordinary deterministic source member")
   value=archive.extractfile(item).read();require(pin(value)=={k:expected[k]for k in("bytes","sha256")},"whole source member")
   require(hashlib.sha1(b"blob "+str(len(value)).encode()+b"\0"+value).hexdigest()==expected["git_blob"],"whole source Git identity")
   write(relative(restored,item.name),value)
 require(membership(restored)==sorted(wanted),"complete134 restored source membership")
 selected=contract["variants"][variant];require(len(selected["members"])==60 and len(contract["client14"])==14,"fixed source and public client cardinalities")
 candidate=output/"candidate";candidate.mkdir(mode=0o700);client=output/"client";client.mkdir(mode=0o700)
 for name,expected in selected["members"].items():
  data=read(relative(restored,"variants/"+variant+"/"+name),expected);write(relative(candidate,name),data)
 for name,expected in contract["client14"].items():
  data=read(relative(restored,"client/"+name),expected);write(relative(client,name),data)
 require(membership(candidate)==sorted(selected["members"])and membership(client)==sorted(contract["client14"]),"exact selected source60 and public client14 membership")
 return candidate,client
def main():
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"unoptimized Python -I -S -B required")
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--repository",type=Path,required=True,help="Checkout with the committed exact-toolchain archive")
 parser.add_argument("--output",type=Path,required=True,help="New isolated output directory")
 parser.add_argument("--inputs-sha256",help="Optional exact public INPUTS.json SHA-256")
 parser.add_argument("--variant",choices=("selection20fd","copy3d1"),default="copy3d1",help="Explicit frozen cumulative native variant")
 parser.add_argument("--restore-only",action="store_true",help="Restore source60 and client14 without native execution")
 args=parser.parse_args();repository,output=clean(args.repository.absolute()),clean(args.output.absolute())
 require(repository.is_dir()and not output.exists(),"existing repository and absent output required")
 package_raw=read(HERE/"INPUTS.json",args.inputs_sha256);package=parse(package_raw)
 require(package["schema"]=="heptatorch.cumulative.source-entry-inputs.r43.v1"and membership(HERE)==sorted(["INPUTS.json"]+list(package["files"])),"complete public entry package membership")
 for name,expected in package["files"].items():read(relative(HERE,name),expected)
 contract_raw=read(HERE/"SOURCE_INPUTS.json",SOURCE_INPUTS_SHA256);contract=parse(contract_raw)
 require(contract["schema"]=="heptatorch.cumulative.source134-capsule.r43.v1","exact source capsule schema")
 output.mkdir(parents=True,mode=0o700)
 write(output/"invocation.json",encode({"argv":sys.argv,"executable":sys.executable,"source_inputs":pin(contract_raw),"entry_inputs":pin(package_raw),"automatic_retry":False}))
 report={"schema":"heptatorch.cumulative.source-entry-build.r43.v1","status":"RUNNING","variant":args.variant,"source_inputs":pin(contract_raw),"entry_inputs":pin(package_raw),"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
 started=time.monotonic()
 try:
  candidate,client=restore_source(contract,output,args.variant);selected=contract["variants"][args.variant]
  write(output/"SOURCE_RESTORE.json",encode({"status":"PASS_EXACT_SOURCE60_AND_CLIENT14","variant":args.variant,"files":60,"client_files":14,"archive_files":134,"candidate":str(candidate),"client":str(client),"source_bytes":sum(v["bytes"]for v in selected["members"].values()),"members":selected["members"],"client_members":contract["client14"],"historical_parent_builds_run":0}))
  if args.restore_only:
   stable();report.update(status="PASS_SOURCE60_AND_CLIENT14_RESTORE_ONLY",candidate=str(candidate),client=str(client),native_executed=False,all_input_bytes_and_nine_fields_unchanged=True,seconds=time.monotonic()-started)
   result=write(output/"REPORT.json",encode(report));print(json.dumps({"status":report["status"],"report":result,"candidate":str(candidate),"client":str(client)}),flush=True);return 0
  tool_contract=contract["tools"];archive=relative(repository,tool_contract["archive"])
  read(archive,{"bytes":tool_contract["archive_bytes"],"sha256":tool_contract["archive_sha256"]})
  run(output,"restore-tools",[sys.executable,"-I","-S","-B",HERE/"restore_tools.py","--repository",repository,"--output",output/"toolchain"],120)
  compiler,linker=output/"toolchain/stack-module-compiler",output/"toolchain/stack-linker-session"
  read(compiler,tool_contract["compiler"]);read(linker,tool_contract["linker"])
  tools=parse(read(output/"toolchain/toolchain.json"));require(tools["status"]=="PASS_EXACT_TOOLCHAIN_RECOVERY"and tools["all_four_members_verified"]and not tools["tools_rebuilt"],"complete exact tool recovery")
  native=selected["native"];builder_path=candidate/"tools/current_runtime/build.py";builder=load_module(builder_path,"fixed_source60_builder");source=candidate/"tools/current_runtime/source"
  manifest_raw=read(source/"manifest.json",native["manifest"]);runtime,units,summary=builder.check_sources(parse(manifest_raw),source,read)
  external_calls=sum(sum(call.decode()in parsed["imports"]for call in builder.CALL.findall(raw))for _,raw,parsed in units)
  require(summary==native["source_summary"]and builder.LIMITS==native["limits"]and len(units)==native["units"]==42 and pin(runtime)==native["runtime"]and external_calls==native["external_calls"] and external_calls<=32768,"original whole-source/DAG/all14-limit checks")
  source_report={"schema":"heptatorch.cumulative.source-qualified.r43.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"exact_source60_restored":True,"source_summary":summary,"external_calls":{"union":external_calls,"headroom":32768-external_calls},"limits":native["limits"],"accepted_inputs":[{"path":p,**{k:v[k]for k in("bytes","sha256")},"identity":[v["physical"][k]for k in FIELDS]}for p,v in sorted(WATCHED.items())]}
  source_report_pin=write(output/"source-qualification-v1/report.json",encode(source_report));cold_path=HERE/"cold.py"
  driver={"root":str(output),"source_report":source_report_pin,"runtime":{**native["runtime"],**{k:summary[k]for k in("functions","blocks","instructions")}},"manifest":native["manifest"],"units":42,"source_external_calls":external_calls,"limits":native["limits"],"recovery":str(HERE/"support"),"check":contract["support"]["check"],"supervisor":contract["support"]["supervisor"],"elf_inspector":contract["support"]["elf_inspector"],"compiler":str(compiler),"linker":str(linker),"driver_files":{str(p):WATCHED[str(p)]for p in(HERE/"build.py",cold_path)}}
  write(output/"cold-request.json",encode(driver));run(output,"cold",[sys.executable,"-I","-S","-B",cold_path],1200,encode(driver))
  cold_report_path=output/"cold-qualification-v1/report.json";cold_raw=read(cold_report_path);cold=parse(cold_raw)
  require(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["native_compiler_and_linker_processes"]==43 and cold["actual_elf_external_calls"]==external_calls and cold["all_input_and_output_bytes_and_nine_physical_fields_unchanged"],"complete actual cold qualification")
  product=cold["products"]["cold1"];require(product["whole_products"]==native["expected_products"]and product["native_processes"]==43,"all42 objects and complete image/runtime/manifest/link request exactly reproduced")
  build_root=Path(product["directory"])
  for name,expected in native["expected_products"].items():read(relative(build_root,name),expected)
  require(membership(candidate)==sorted(selected["members"])and membership(client)==sorted(contract["client14"]),"source60 and public client14 membership after cold")
  for name,expected in selected["members"].items():read(relative(candidate,name),expected)
  for name,expected in contract["client14"].items():read(relative(client,name),expected)
  stable()
  artifacts={"status":"PASS_EXACT_COLD43","binary":str(build_root/"heptatorch"),"binary_identity":native["expected_products"]["heptatorch"],"client":str(client),"source":str(candidate),"variant":args.variant,"source_files":60,"client_modules":14,"native_build":str(build_root/"build.json"),"cold_report":{"path":str(cold_report_path),**pin(cold_raw)},"native_processes":43,"external_calls":external_calls,"historical_parent_builds_run":0,"repository_default_client_replaced":False}
  artifacts_pin=write(output/"ARTIFACTS.json",encode(artifacts))
  report.update(status="PASS_SOURCE60_CLIENT14_AUTOMATIC_TOOLS_COLD43",native_executed=True,source_files=60,client_modules=14,functions=native["functions"],units=42,native_processes=43,external_calls=external_calls,external_headroom=32768-external_calls,all42_objects_and_complete_products_byte_identical=True,all14_limits_unchanged=True,exact_source60_membership_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True,historical_parent_builds_run=0,artifacts=artifacts_pin,binary=artifacts["binary"],client=artifacts["client"],repository_default_client_replaced=False,seconds=time.monotonic()-started)
  result=write(output/"REPORT.json",encode(report));print(json.dumps({"status":report["status"],"report":result,"artifacts":artifacts_pin,"binary":artifacts["binary"],"client":artifacts["client"]}),flush=True);return 0
 except BaseException as error:
  report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error)},seconds=time.monotonic()-started);write(output/"REPORT.json",encode(report));raise
if __name__=="__main__":raise SystemExit(main())
