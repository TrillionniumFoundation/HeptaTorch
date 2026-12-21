#!/usr/bin/env python3
"""Whole-byte product and original stack-inspector readback after a fresh cold."""
import argparse,hashlib,json,stat,struct,sys,time,types
from pathlib import Path
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
CENSUS="784a495f64bb091ad14df155f72b60ab49a7ecc1e0d7ba09b65a2e11fc809449"
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(p):
 s=p.stat();req(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular file")
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--materialization",type=Path,required=True);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--native",type=Path,required=True);ap.add_argument("--census",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 req(not sys.flags.optimize,"assertions enabled");start=time.monotonic();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);M=a.materialization.resolve(strict=True);N=a.native.resolve(strict=True);C=M/"candidate";S=C/"tools/current_runtime/source";P=a.parent.resolve(strict=True);ledger={};saved={}
 def read(p,pin=None):
  p=p.resolve(strict=True);before=identity(p);b=p.read_bytes();req(before==identity(p),"input changed during read")
  if pin:req(sha(b)==pin,"SHA: "+str(p))
  if p in saved:req(saved[p]==b and ledger[p]["physical"]==before,"rebound file changed")
  saved[p]=b;ledger[p]=dict(path=str(p),bytes=len(b),sha256=sha(b),mode=before["mode"],physical=before)
  return b
 read(Path(__file__).resolve());craw=read(a.census,CENSUS);census=json.loads(craw);sr=json.loads(read(M/"source-report.json"));buildraw=read(N/"build.json");build=json.loads(buildraw);manifestraw=read(S/"manifest.json");manifest=json.loads(manifestraw)
 br=read(C/"tools/current_runtime/build.py",BUILDER);B=types.ModuleType("original_builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 ir=read(C/"tools/stack_budget/inspect_stack.py",INSPECTOR);I=types.ModuleType("original_inspector");exec(compile(ir,"<original-inspector>","exec"),I.__dict__)
 runtime,units,summary=B.check_sources(manifest,S,read)
 req(sr["status"]=="PASS_COMPLETE_COMPLEX_CONSTRUCTION_SOURCE"and sr["source_sha256"]==sha(runtime)and census["source_sha256"]=="35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88","source identity")
 constructor_old=read(M/"delta/before/scalar_previous_typed_from_wire.hepta","2d097ada9ab7e4d0884a23d3c72020f66c78b983a9914682b3300e3f05dfc557")
 constructor_new=read(M/"delta/after/scalar_previous_typed_from_wire.hepta","075827934414488763f41b1e7f42399bff57f5dd300db013d8322332ce2a2b89")
 req(runtime.count(constructor_new)==1,"one exact constructor body")
 parent_runtime=runtime.replace(constructor_new,constructor_old)
 req(sha(parent_runtime)=="dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6","whole constructor source inverse")
 old_body=read(P/"delta/before/complex_scalar_binary_forward_v1.hepta","59704acd6722e06d079350b829354538760b52e26c5c30817cda3f2c703cc9b7")
 new_body=read(P/"delta/after/complex_scalar_binary_forward_v1.hepta","1bc92bd5376e243451870943a0eb545e82386d57ff9198a47fbe17924f4ecee1")
 req(parent_runtime.count(new_body)==1 and sha(parent_runtime.replace(new_body,old_body))==census["source_sha256"],"complete two-step runtime inverse")
 new_unit=read(S/"units/scan3920v1_19.hepta");old_unit=read(P/"delta/unit19.before.hepta","17164fb358e00f1cf18387ac82039038102d663dc4fdd25184c9963b4c7d279b");declaration=read(P/"delta/div64-import.hepta")
 req(new_unit.count(new_body)==1 and new_unit.count(declaration)==1 and new_unit.replace(new_body,old_body).replace(declaration,b"",1)==old_unit,"complete unchanged parent unit19 inverse")
 constructor_unit=read(S/"units/scan3920v1_27.hepta")
 constructor_old_unit=read(M/"delta/scan3920v1_27.before.hepta","d628af4c189619b2628a1607758190b5b5ab9e96d6301c0818f5837199a403ef")
 req(constructor_unit.count(constructor_new)==1 and constructor_unit.replace(constructor_new,constructor_old)==constructor_old_unit,"complete constructor unit27 inverse")
 req(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["source_sha256"]==sha(runtime)and build["manifest_sha256"]==sha(manifestraw),"cold admission source")
 req(build["limits"]==B.LIMITS==census["limits"]and build["objects_reused"]is False and build["all_inputs_unchanged"]is True,"cold original budgets/inputs")
 req(build["compiler_sha256"]==B.COMPILER and build["linker_sha256"]==B.LINKER and build["stack_inspector_sha256"]==INSPECTOR,"complete unchanged toolchain")
 req(len(units)==31 and len(build["units"])==31 and len(build["processes"])==32,"exact full cold population")
 req([r["name"]for r in build["units"]]==[e["name"]for e,_,_ in units],"all unit build order")
 req([r["name"]for r in build["processes"]]==[e["name"]for e,_,_ in units]+["link"],"all process order")
 products=[];views=[];objects=[];unitrows=[];native_records={};native_size_changes=[]
 def product(p,pin=None,expected=None):
  raw=read(p,pin)
  if expected is not None:req(raw==expected,"whole source/product copy")
  products.append(dict(path=str(p.relative_to(N)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode)))
  return raw
 product(N/"manifest.json",expected=manifestraw);product(N/"runtime.hepta",expected=runtime)
 for (entry,raw,parsed),reported,proc in zip(units,build["units"],build["processes"]):
  name=entry["name"];product(N/(name+".hepta"),expected=raw);obj=product(N/(name+".o"),reported["object_sha256"]);objects.append(obj)
  req(len(obj)==reported["object_bytes"]<=B.LIMITS["object_bytes"],"actual object bound")
  req(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62,"actual relocatable ELF")
  req(reported["source_sha256"]==sha(raw)and reported["functions"]==parsed["functions"]and reported["blocks"]==parsed["blocks"]and reported["instructions"]==parsed["instructions"],"reported all source fields")
  req(proc["started"]is True and proc["exit_code"]==0 and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["stderr_bytes"]==0 and proc["stdout_bytes"]==len(obj)and proc["stdout_sha256"]==sha(obj),"real compiler complete process")
  req(proc["input_bytes"]==len(raw)and proc["input_sha256"]==sha(raw),"real complete compiler payload")
  req(read(N/(name+".stderr"))==b""and proc["stderr_sha256"]==sha(b""),"raw compiler stderr")
  view=I.inspect(raw,obj);views.append(view)
  shoff=struct.unpack_from("<Q",obj,40)[0];shnum=struct.unpack_from("<H",obj,60)[0];relocations=0;reloc_sections=[]
  for index in range(shnum):
   sec=struct.unpack_from("<IIQQQQIIQQ",obj,shoff+64*index)
   if sec[1]in(4,9):
    expected=24 if sec[1]==4 else 16;req(sec[9]==expected and sec[5]%expected==0,"complete relocation section width")
    relocations+=sec[5]//expected;reloc_sections.append(dict(index=index,kind=sec[1],offset=sec[4],bytes=sec[5],entries=sec[5]//expected))
  local=set(parsed["definitions"]);external=sum(1 for b in parsed["definitions"].values()for g in B.CALL.findall(b)if g.decode()not in local)
  req(relocations==external,"actual complete relocations/source calls")
  for record in view["records"]:
   if record["imported"]or name in B.SUPPORT:continue
   f=record["name"];req(f not in native_records and f in census["functions"],"global code record population")
   old=census["functions"][f];req(f in ("complex_scalar_binary_forward_v1","scalar_previous_typed_from_wire")or record["decoded_frame"]==old["native_frame_bytes"],"unchanged whole body decoded frame")
   if record["size"]!=old["native_code_bytes"]:native_size_changes.append(dict(function=f,old_bytes=old["native_code_bytes"],new_bytes=record["size"]))
   native_records[f]=dict(unit=name,bytes=record["size"],frame_bytes=record["decoded_frame"],source_body_sha256=sha(parsed["definitions"][f]),machine_code_sha256=sha(obj[view["text_at"]+record["offset"]:view["text_at"]+record["offset"]+record["size"]]))
  unitrows.append(dict(name=name,source_bytes=len(raw),object_bytes=len(obj),object_sha256=sha(obj),definitions=parsed["functions"],signatures=len(parsed["signatures"]),instructions=parsed["instructions"],blocks=parsed["blocks"],external_calls=external,relocations=relocations,relocation_sections=reloc_sections,object_headroom_bytes=B.LIMITS["object_bytes"]-len(obj)))
 req(set(native_records)==set(census["functions"]),"complete3770 native records")
 for f,r in native_records.items():req(r["source_body_sha256"]==(sha(new_body)if f=="complex_scalar_binary_forward_v1"else sha(constructor_new)if f=="scalar_previous_typed_from_wire"else census["functions"][f]["sha256"]),"whole recompiled function identity")
 budget=I.longest(views);budgetsmall={k:v for k,v in budget.items()if k!="per_function_path_bytes"}
 req(budgetsmall==build["stack"],"new original complete stack inspector replay")
 req(budget["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"],"original path ceiling")
 previous_budget_equal=budgetsmall==census["stack"]
 link=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
 product(N/"link.request.bin",expected=link);req(len(link)<=B.LIMITS["link_bytes"],"original full link bound")
 image=product(N/"heptatorch",build["native_sha256"]);req(len(image)==build["native_bytes"]<=B.LIMITS["image_bytes"]and struct.unpack_from("<H",image,16)[0]==2,"new complete image")
 req(stat.S_IMODE((N/"heptatorch").stat().st_mode)==0o500,"native executable mode")
 p=build["processes"][-1];req(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["input_bytes"]==len(link)and p["input_sha256"]==sha(link)and p["stdout_bytes"]==len(image)and p["stdout_sha256"]==sha(image)and p["stderr_bytes"]==0,"real linker complete process")
 req(read(N/"link.stderr")==b""and p["stderr_sha256"]==sha(b""),"raw linker stderr")
 read(N/"toolchain/stack-module-compiler",B.COMPILER);read(N/"toolchain/stack-linker-session",B.LINKER)
 req(len(products)==66,"all66 complete products")
 total=sum(r["relocations"]for r in unitrows);req(total==sr["external_calls"]<32000,"complete materially reduced relocations")
 for path,row in build["inputs"].items():b=read(Path(path),row["sha256"]);req(len(b)==row["bytes"],"all original cold inputs reread")
 for p,b in saved.items():req(identity(p)==ledger[p]["physical"]and p.read_bytes()==b,"readback whole input physical stability")
 (O/"native-function-records.json").write_bytes(enc(native_records));(O/"products66.json").write_bytes(enc(products));(O/"input-ledger.json").write_bytes(enc([ledger[p]for p in sorted(ledger,key=str)]))
 report=dict(schema="heptatorch.complex-ieee640.native-readback.v1",status="PASS_COMPLETE_SEMANTIC_COLD_READBACK",source_sha256=sha(runtime),manifest_sha256=sha(manifestraw),native_sha256=sha(image),native_bytes=len(image),build_sha256=sha(buildraw),products=66,units=unitrows,real_tool_processes=32,all_tools_actual_exit0_double_EOF_zero_stderr=True,complete_runtime_whole_inverse=True,unmodified_function_count=3768,changed_functions=["complex_scalar_binary_forward_v1","scalar_previous_typed_from_wire"],unmodified3768_decoded_frames_unchanged=True,native_code_size_changes=native_size_changes,old_external_calls=census["external_calls"],external_calls=total,external_relocations=total,external_relocation_bound=32768,external_relocation_headroom=32768-total,maximum_object_bytes=max(r["object_bytes"]for r in unitrows),minimum_object_headroom_bytes=min(r["object_headroom_bytes"]for r in unitrows),stack=budgetsmall,complete_original_stack_inspector_replayed=True,old_program_stack_requirements_equal=previous_budget_equal,limits=B.LIMITS,all_inputs_whole_bytes_and_physical_unchanged=True,elapsed_seconds=time.monotonic()-start,result_executable_executed=False,torch_executed=False,old_numerical_qualification_transferred=False,strict_pair_qualified=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 (O/"report.json").write_bytes(enc(report));print(json.dumps({k:report[k]for k in("status","source_sha256","native_sha256","real_tool_processes","external_calls","external_relocation_headroom","maximum_object_bytes","minimum_object_headroom_bytes","elapsed_seconds")},sort_keys=True))
if __name__=="__main__":main()
