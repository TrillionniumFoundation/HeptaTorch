import sys,os,json,base64,hashlib,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(20);os.umask(0o077)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
started=time.monotonic();Q=json.load(sys.stdin);name=Q["name"]
expected={"stack-module-compiler":(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),"stack-linker-session":(450560,"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")}
assert name in expected and Q["source"]["mode"]==320 and Q["source"]["metadata"]["xattr_names"]==[]
raw=base64.b64decode(Q["data_base64"],validate=True)
assert(len(raw),hashlib.sha256(raw).hexdigest())==expected[name]
assert raw[:7]==b"\x7fELF\x02\x01\x01"and int.from_bytes(raw[18:20],"little")==62
D=Path("/home/qq/HeptaTorch-work/r47-complex32-c6d8-parent110-recovered-numeric-v1/toolchain");D.mkdir(mode=0o700,exist_ok=True)
assert D.is_dir()and not D.is_symlink()
p=D/name;fd=os.open(p,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,320)
try:
 at=0
 while at<len(raw):
  count=os.write(fd,raw[at:]);assert count>0;at+=count
 os.fsync(fd);os.lseek(fd,0,os.SEEK_SET);back=b""
 while True:
  part=os.read(fd,65536)
  if not part:break
  back+=part
 st=os.fstat(fd);assert back==raw and stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==320
finally:os.close(fd)
report=dict(schema="r47.c6d8.fixed-original-tool-exact-transfer.v1",status="PASS_EXACT_ORIGINAL_TOOL_BYTES_MODE_AND_ELF",source=Q["source"],destination=dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=320),ELF=dict(class_bits=64,endianness="little",machine=62,prefix_hex=raw[:32].hex()),original_source_untouched=True,only_fresh_destination_created=True,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-started)
rp=D/(name+".TRANSPORT.json")
with rp.open("xb")as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(report,sort_keys=True),flush=True)
