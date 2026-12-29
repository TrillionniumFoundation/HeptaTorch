import os,sys,json,hashlib,time,resource,signal,termios,stat,base64
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(20)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
start=time.monotonic();source="/home/qian-qi/HeptaTorch-work/r47-complex32-c6d8-parent110-transport-numeric-v1/ORIGINAL_PARENT110.json.zlib"
fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
try:
 a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
 b=os.fstat(fd)
 assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
finally:os.close(fd)
assert len(raw)==7611998 and hashlib.sha256(raw).hexdigest()=="e3b4933233f6e2aa291bdb48ea3d9a42aa913bdc7d3ed26ed6cebdfcff7149db"
attrs=termios.tcgetattr(1);attrs[1]&=~termios.OPOST;termios.tcsetattr(1,termios.TCSANOW,attrs)
def emit(obj):
 data=(json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n").encode()
 while data:
  n=os.write(1,data);assert n>0;data=data[n:]
emit(dict(schema="r47.parent110.exact-zlib-readonly-pty-transport.v1",source=source,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),start_offset=2097152,frame_bytes=786432,budget=dict(cpu_seconds=10,wall_seconds=20,address_space_bytes=536870912)))
frames=[]
for offset in range(2097152,len(raw),786432):
 part=raw[offset:offset+786432];row=dict(offset=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest())
 emit(dict(kind="frame",**row,data_base64=base64.b64encode(part).decode()));frames.append(row)
emit(dict(status="PASS_READ_ONLY_EXACT_FIXED_BYTES",frames=frames,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time(),original_source_unchanged=True,SOURCE_executed=False,compiler_executed=False,native_executed=False))
