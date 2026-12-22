import hashlib,json,os,stat,struct,sys
from pathlib import Path
D=json.loads(sys.stdin.read());out=Path(D["root"]);out.mkdir(mode=0o700,parents=True,exist_ok=False)
def read(p):
 st=p.stat();keys=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");ph={k:str(getattr(st,k))for k in keys};assert stat.S_ISREG(st.st_mode)and not p.is_symlink()and st.st_nlink==1
 b=p.read_bytes();assert ph=={k:str(getattr(p.stat(),k))for k in keys};return b,{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":ph}
def save(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
before={};reports={}
for label,root in D["builds"].items():
 root=Path(root);raw,ph=read(root/"build.json");before[str(root/"build.json")]=ph;build=json.loads(raw);units=[];total=external=0
 for u in build["units"]:
  p=root/(u["name"]+".o");raw,ph=read(p);before[str(p)]=ph;assert ph["sha256"]==u["object_sha256"]and ph["bytes"]==u["object_bytes"]
  assert raw[:6]==b"\x7fELF\x02\x01";shoff=struct.unpack_from("<Q",raw,40)[0];entsize,num=struct.unpack_from("<HH",raw,58);assert entsize==64 and shoff+num*entsize<=len(raw)
  sections=[struct.unpack_from("<IIQQQQIIQQ",raw,shoff+i*entsize)for i in range(num)];alln=extn=0;types={}
  for s in sections:
   if s[1]not in(4,9):continue
   assert s[6]<len(sections);sy=sections[s[6]];assert sy[1]in(2,11)and sy[9]==24;assert sy[4]+sy[5]<=len(raw);step=24 if s[1]==4 else 16;assert s[9]==step and s[5]%step==0 and s[4]+s[5]<=len(raw)
   for pos in range(s[4],s[4]+s[5],step):
    info=struct.unpack_from("<Q",raw,pos+8)[0];idx=info>>32;rtype=info&0xffffffff;assert (idx+1)*24<=sy[5];shndx=struct.unpack_from("<H",raw,sy[4]+idx*24+6)[0];alln+=1;types[str(rtype)]=types.get(str(rtype),0)+1
    if idx!=0 and shndx==0:extn+=1
  units.append({"name":u["name"],"relocations":alln,"undefined_symbol_relocations":extn,"types":types});total+=alln;external+=extn
 reports[label]={"native_sha256":build.get("native_sha256"),"runtime_sha256":build["source_sha256"],"units":units,"relocations":total,"undefined_symbol_relocations":external,"limits":build["limits"]}
after={p:read(Path(p))[1]for p in before};assert before==after;labels=list(reports);assert labels;assert all(reports[k]["limits"]==reports[labels[0]]["limits"] for k in labels)
report={"schema":"heptatorch.joint-runtime.elf-relocation-census.v1","status":"PASS_EXACT_BUILD_OBJECTS","builds":reports,"external_delta":(reports[labels[1]]["undefined_symbol_relocations"]-reports[labels[0]]["undefined_symbol_relocations"] if len(labels)==2 else None),"all_input_bytes_and_nine_physical_fields_unchanged":True,"native_Torch_compiler_executed":False}
save(out/"inputs-before.json",before);save(out/"inputs-after.json",after);rp=save(out/"report.json",report);print(json.dumps({"status":report["status"],"report":rp,"external_delta":report["external_delta"],"counts":{k:{"external":v["undefined_symbol_relocations"],"all":v["relocations"]}for k,v in reports.items()}},sort_keys=True))
