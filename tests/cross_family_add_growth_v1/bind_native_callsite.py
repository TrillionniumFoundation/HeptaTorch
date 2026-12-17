import hashlib,json,os,re,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-add2281-native-callsite-binding-v1");OUT.mkdir(exist_ok=False)
(OUT/"producer.py").write_text(sys.argv[1])
ROOT=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native")
COMPILER=Path("/data/heptatorch-1b03-unified2191-build-v1/fresh/native/toolchain/stack-module-compiler")
watched={}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 st=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 b=p.read_bytes();t=p.lstat();assert st==[t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns]
 assert pin is None or sha(b)==pin
 f=dict(bytes=len(b),sha256=sha(b),physical=st)
 assert str(p)not in watched or watched[str(p)]==f
 watched[str(p)]=f;return b
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def parse(raw):
 h=struct.unpack_from("<16sHHIQQQIHHHHHH",raw);assert h[1:4]==(1,62,1)
 sh=[struct.unpack_from("<IIQQQQIIQQ",raw,h[6]+i*h[11])for i in range(h[12])]
 def z(b,n):return b[n:b.index(0,n)].decode()
 names=raw[sh[h[13]][4]:sh[h[13]][4]+sh[h[13]][5]]
 ti=next(i for i,s in enumerate(sh)if z(names,s[0])==".text");text=raw[sh[ti][4]:sh[ti][4]+sh[ti][5]]
 tables={}
 for i,s in enumerate(sh):
  if s[1]!=2:continue
  assert s[9]==24;strings=sh[s[6]];strings=raw[strings[4]:strings[4]+strings[5]];table=[]
  for at in range(s[4],s[4]+s[5],24):
   n,info,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,at);table.append(dict(name=z(strings,n),info=info,other=other,section=section,value=value,size=size))
  tables[i]=table
 rel=[]
 for s in sh:
  if s[1]!=4 or s[7]!=ti:continue
  assert s[9]==24
  for at in range(s[4],s[4]+s[5],24):
   off,info,add=struct.unpack_from("<QQq",raw,at);sym=tables[s[6]][info>>32]
   rel.append(dict(offset=off,kind=info&0xffffffff,addend=add,symbol=sym))
 return dict(text=text,section=ti,symbols=[x for t in tables.values()for x in t],relocations=rel)
source=read(ROOT/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
compiler=read(COMPILER,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
original=read(ROOT/"owners.o","958a245f6336a43e30bf3eb98e42a8e59c529c113c15aad4377fb0606a0c16a8")
native=read(ROOT/"heptatorch","57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a")
binding_raw=read("/data/heptatorch-1b03-add2281-native-symbol-binding-v2/report.json","49b9882c2dccbe32b0b88cf79a4ae2cebbca0b5b9dfd700122e2fd8764e72a61")
binding=json.loads(binding_raw);assert binding["status"]=="PASS_ALL_OWNER_TEXT_AND_RELOCATIONS_BOUND"and not binding["unresolved"]
owner=next(x for x in binding["objects"]if x["name"]=="owners.o")
names=[m[0].decode()for m in re.findall(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)[^\n]*(entry\(b0\))$",source,re.M)]
assert len(names)==10 and names[0]=="make_trial"and set(("step","close","step_impl"))<=set(names)
old=b"exports(step,close)";new=("exports("+",".join(names)+")").encode();assert source.count(old)==1
exported=source.replace(old,new);assert exported.count(new)==1 and exported.replace(new,old)==source
(OUT/"owners-original.hepta").write_bytes(source);(OUT/"owners-exported.hepta").write_bytes(exported)
started=time.monotonic()
with (OUT/"owners-exported.o").open("xb")as stdout,(OUT/"compiler.stderr").open("xb")as stderr:
 p=subprocess.run([str(COMPILER)],input=exported,stdout=stdout,stderr=stderr,timeout=60,check=False,env={"PATH":"/usr/bin:/bin","LANG":"C"},close_fds=True)
receipt=dict(argv=[str(COMPILER)],timeout_seconds=60,exit_code=p.returncode,elapsed_seconds=time.monotonic()-started,input_sha256=sha(exported),
 output_sha256=sha((OUT/"owners-exported.o").read_bytes()),stderr_sha256=sha((OUT/"compiler.stderr").read_bytes()))
dump(OUT/"compiler-process.json",receipt)
assert p.returncode==0 and (OUT/"compiler.stderr").read_bytes()==b""
a=parse(original);b=parse((OUT/"owners-exported.o").read_bytes())
assert a["text"]==b["text"]and a["relocations"]==b["relocations"]
functions=[x for x in b["symbols"]if x["section"]==b["section"]and x["info"]&15==2]
assert {x["name"]for x in functions}==set(names)and len(functions)==10
make=next(x for x in functions if x["name"]=="make_trial");assert make["value"]==0 and make["size"]>190
control_raw=read("/data/heptatorch-1b03-add2281-growth-syscall-probe-v2/record/controls/Add-first/control.json","904bb5089f0e1915dc91d9e17d1e964747dd849e82559cae61875fc358660d91")
control=json.loads(control_raw);failed=control["failed_mmap"];assert failed["nr"]==9 and failed["is_error"]and failed["exit_value"]==-12
return_address=struct.unpack_from("<Q",bytes.fromhex(failed["entry_stack_hex"]))[0];relative_return=return_address-owner["address"]
assert make["value"]<relative_return<=make["value"]+make["size"]and relative_return==190
call=owner["file_offset"]+relative_return-5;assert native[call]==0xe8
helper=return_address+struct.unpack_from("<i",native,call+1)[0];helper_offset=helper-owner["address"]
syscall_return=failed["entry_ip"];syscall_relative=syscall_return-owner["address"]
assert helper_offset>=max(x["value"]+x["size"]for x in functions)and helper<syscall_return<owner["address"]+owner["text_bytes"]
assert a["text"][syscall_relative-2:syscall_relative]==native[owner["file_offset"]+syscall_relative-2:owner["file_offset"]+syscall_relative]==b"\x0f\x05"
body=source[source.index(b"fn make_trial("):source.index(b"\nend\n",source.index(b"fn make_trial("))+5]
assert body.count(b"buffer.try_new(")==1 and b'{"function":"object_size"}'in body
assert b'failed:u64 = const() {"value":3}'in body
for row in control["all_target_mmaps"][1:]:
 assert row["entry_ip"]==syscall_return and struct.unpack_from("<Q",bytes.fromhex(row["entry_stack_hex"]))[0]==return_address
assert control["all_target_mmaps"][1]["exit_value"]>=0 and not control["all_target_mmaps"][1]["is_error"]
assert control["all_target_mmaps"][1]["args"][1]==control["ready_owner"]["length"]+16
assert failed["args"][1]==control["recovered_owner"]["length"]+16
for path,prior in list(watched.items()):assert sha(read(path))==prior["sha256"]
report=dict(status="PASS_EXACT_MAKE_TRIAL_ALLOCATION_CALLSITE",native_sha256=sha(native),original_owner_source_sha256=sha(source),original_owner_object_sha256=sha(original),
 metadata_only_export_change=dict(before=old.decode(),after=new.decode(),complete_source_inverse_equal=True,complete_text_bytes_equal=True,all_original_relocations_equal=True),
 compiler_process=receipt,functions=functions,owner_address=owner["address"],owner_file_offset=owner["file_offset"],
 failed_syscall_return_address=syscall_return,caller_return_address=return_address,caller_function="make_trial",caller_offset=relative_return,
 allocator_helper_address=helper,allocator_helper_text_offset=helper_offset,actual_mmap_old_owner_clone_succeeded=True,actual_grown_owner_mmap_ENOMEM=True,
 original_native_or_reference_reexecuted=False,original_probe_callsite_observation_unchanged=True,inputs=watched)
dump(OUT/"report.json",report);(OUT/"make_trial.hepta").write_bytes(body)
print(json.dumps({k:report[k]for k in("status","caller_function","caller_offset","allocator_helper_address","failed_syscall_return_address")}),flush=True)
