#!/usr/bin/env python3
"""Read complete existing rankN cold/source and bind its actual allocation accounting; no native launch."""
from pathlib import Path
import hashlib,importlib.util,json,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"tensor-rankn-geometry-draft-v1/resource8-allocation-authority-v1"
CORE=T/"tensor_rankn_geometry_core_qualification_v1"
OLD=T/"activation1173_resource_capacity_v2/capacity.py"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),"single regular input")
 raw=path.read_bytes();z=path.lstat();fields=lambda q:(q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns)
 need(fields(a)==fields(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable input "+str(path));return raw
def dump(path,obj):
 with path.open("x")as f:f.write(json.dumps(obj,sort_keys=True,indent=2)+"\n")
inputs={}
def bind(path,pin=None):
 path=Path(path);raw=read(path,pin);row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
 need(str(path)not in inputs or inputs[str(path)]==row,"one complete input identity");inputs[str(path)]=row;return raw
def load(path,name,pin):
 raw=bind(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
started=time.monotonic();stage="complete-original-admission";O.mkdir(parents=True,exist_ok=False)
try:
 core=load(CORE/"support.py","rankn_resource_original_core","904b04f45279493284d139ab60d116fbe18beb49d1b60f25838b4ad3e8889d9d")
 contract,rows,proof=core.admit("e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de",bind)
 old=load(OLD,"rankn_resource_original_capacity","511f8c60064329a16d8fb48fee9c61809dd7cc26a954d16a8b447cbdc07d7549")
 receipt=json.loads(bind(core.D/"cold/build.json",core.BUILD_SHA));source=bind(core.S/"aggregate.hepta",core.SOURCE_SHA)
 ownerrows=[(Path(n),r)for n,r in receipt["inputs"].items()if Path(n).name=="owners.hepta"]
 need(len(ownerrows)==1,"one actual owners build input");ownerpath,ownerrow=ownerrows[0];owners=bind(ownerpath,ownerrow["sha256"])
 need(len(owners)==ownerrow["bytes"],"all executed owners bytes")
 sources=old.functions(source);ownerbodies=old.functions(owners);(O/"bodies").mkdir()
 bodies={}
 for table,pins,prefix in((sources,old.CORE_PINS,"runtime"),(ownerbodies,old.OWNER_PINS,"owners")):
  for name,oldpin in pins.items():
   body=table[name];same=sha(body)==oldpin
   if name!="step_impl":need(same,"unchanged complete allocation arithmetic "+name)
   with(O/"bodies"/(name+".hepta")).open("xb")as f:f.write(body)
   bodies[name]=dict(path=str(O/"bodies"/(name+".hepta")),bytes=len(body),sha256=sha(body),old_sha256=oldpin,whole_original_equal=same,source=prefix)
 stage="whole-ELF-allocator-binding";elf=bind(core.D/"cold/heptatorch",core.NATIVE_SHA)
 need(elf[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",elf,18)[0]==62,"exact little-endian ELF64 x86_64")
 phoff=struct.unpack_from("<Q",elf,32)[0];phentsize,phnum=struct.unpack_from("<HH",elf,54)
 need(phentsize==56 and 0<phnum<=128 and phoff<=len(elf)and phnum*phentsize<=len(elf)-phoff,"complete bounded program table")
 regions=[]
 for i in range(phnum):
  row=struct.unpack_from("<II6Q",elf,phoff+i*phentsize);kind,flags,offset,vaddr,paddr,filesz,memsz,align=row
  need(offset<=len(elf)and filesz<=len(elf)-offset,"all program file extents")
  if kind==1 and flags&1:regions.append(dict(offset=offset,bytes=filesz,virtual_address=vaddr,flags=flags))
 def occurrences(pattern):
  found=[];at=0
  while True:
   at=elf.find(pattern,at)
   if at<0:return found
   found.append(at);at+=1
 allocation=occurrences(old.ALLOCATOR_CODE);free=occurrences(old.FREE_CODE);joined=occurrences(old.ALLOCATOR_CODE+old.FREE_CODE)
 need(len(allocation)==len(free)==len(joined)==1 and free[0]==allocation[0]+len(old.ALLOCATOR_CODE)and joined==allocation,"unique complete149+47 adjacent196-byte allocator/free bodies")
 matching=[r for r in regions if r["offset"]<=joined[0]and joined[0]+196<=r["offset"]+r["bytes"]]
 need(len(matching)==1,"all actual helper bytes belong to one complete executable PT_LOAD")
 authority=dict(schema="heptatorch.rankn1347.existing-cold-allocation-authority.v1",source_sha256=core.SOURCE_SHA,native_sha256=core.NATIVE_SHA,functions=1347,
  build_directory=str(core.D/"cold"),build_sha256=core.BUILD_SHA,build_authority_path=str(core.D/"actual-authority-raw-v1.json"),build_authority_sha256="d11286e3d57479e29e643c4c89c7cfc36caee8644775f7d89947d6f75c61f4e3",
  owners_path=str(ownerpath),owners_sha256=sha(owners),source_bodies=bodies,allocator_offset=allocation[0],allocator_bytes=149,allocator_sha256=sha(old.ALLOCATOR_CODE),
  free_offset=free[0],free_bytes=47,free_sha256=sha(old.FREE_CODE),adjacent_code_bytes=196,adjacent_code_sha256=sha(old.ALLOCATOR_CODE+old.FREE_CODE),
  executable_segment=matching[0],buffer_header_bytes=16,scratch_bytes=5056,page_bytes=4096,fixed_margin=65536,policy=old.POLICY,
  actual_cold_builds=1,two_cold_builds_claimed=False,new_native_executed=False,allocation_failure_site_observed=False,production_mutated=False)
 dump(O/"allocator-authority.json",authority);dump(O/"complete-source-proof.json",proof)
 dump(O/"input-manifest.json",inputs)
 for path,row in inputs.items():need(len(read(Path(path),row["sha256"]))==row["bytes"],"every complete input unchanged")
 report=dict(status="PASS_COMPLETE_RANKN1347_EXISTING_BUILD_ALLOCATION_AUTHORITY_ONLY",source_sha256=core.SOURCE_SHA,native_sha256=core.NATIVE_SHA,
  allocator_authority_sha256=sha(read(O/"allocator-authority.json")),input_manifest_sha256=sha(read(O/"input-manifest.json")),inputs=len(inputs),
  unchanged_original_accounting_functions=[n for n,r in bodies.items()if r["whole_original_equal"]],new_native_executed=False,new_Torch_executed=False,production_mutated=False,seconds=time.monotonic()-started)
 dump(O/"report.json",report);print(json.dumps(dict(report=report,report_sha256=sha(read(O/"report.json")))),flush=True)
except BaseException:
 dump(O/"failure.json",dict(status="FAIL",stage=stage,traceback=traceback.format_exc(),new_native_executed=False));raise
