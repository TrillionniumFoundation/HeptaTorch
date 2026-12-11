#!/usr/bin/env python3
"""Full fixed-library dispatch and serial entry disassembly, no kernel execution."""
import gzip,hashlib,json,re,stat,struct,subprocess,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");P=B/"softmax-fixed-avx2-lastdim-disassembly-v1";O=B/"softmax-fixed-avx2-backward-nonlast-entry-v1";WATCH={}
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,pin=None):
 a=p.lstat();v=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and sig(a)==sig(z)and len(v)==a.st_size,"stable complete regular bytes");need(pin is None or sha(v)==pin,"pinned full SHA "+str(p));WATCH[str(p)]=dict(bytes=len(v),sha256=sha(v));return v
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),bytes=len(b),sha256=sha(b))
def save(p,x):return write(p,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated")
 O.mkdir(exist_ok=False);prior=json.loads(read(P/"report.json","c3c63c008f06b32fdeccac79d741047fb07c7317c6df22cf8d10f89548bb962f"))
 nm=gzip.decompress(read(Path(prior["nm"]["complete_stdout_gzip"])))
 need(len(nm)==prior["nm"]["raw_stdout_bytes"] and sha(nm)==prior["nm"]["raw_stdout_sha256"],"whole pinned original nm")
 symbols=[line for line in nm.decode().splitlines() if "softmax" in line and "backward" in line and "lastdim" not in line]
 save(O/"complete-symbol-matches.json",symbols)
 lib=Path(prior["library"]["path"]);raw=read(lib,prior["library"]["sha256"]);need(raw[:6]==b"\x7fELF\x02\x01","fixed little endian ELF64")
 eh=struct.unpack_from("<16sHHIQQQIHHHHHH",raw,0);phoff,shoff,phents,phnum,shents,shnum=eh[5],eh[6],eh[9],eh[10],eh[11],eh[12]
 need(phents==56 and shents==64,"actual ELF complete header layout")
 segments=[struct.unpack_from("<IIQQQQQQ",raw,phoff+i*phents)for i in range(phnum)]
 sections=[struct.unpack_from("<IIQQQQIIQQ",raw,shoff+i*shents)for i in range(shnum)]
 def rawat(address,size):
  selected=[s for s in segments if s[0]==1 and s[3]<=address and address+size<=s[3]+s[5]];need(len(selected)==1,"unique file-backed load")
  s=selected[0];off=s[2]+address-s[3];return raw[off:off+size]
 slots=[]
 for line in symbols:
  cols=line.split(None,3)
  if len(cols)!=4 or cols[2]!="D"or"AVX2E"not in cols[3]:continue
  address=int(cols[0],16);relocations=[]
  for s in sections:
   if s[1]!=4:continue
   need(s[9]==24,"fixed complete RELA entries")
   for at in range(s[4],s[4]+s[5],24):
    offset,info,addend=struct.unpack_from("<QQq",raw,at)
    if offset==address:relocations.append(dict(offset=offset,type=info&0xffffffff,symbol=info>>32,addend=addend))
  slots.append(dict(symbol=line,address=address,raw_u64=struct.unpack("<Q",rawat(address,8))[0],relocations=relocations))
 need(len(slots)==2 and all(len(x["relocations"])==1 and x["relocations"][0]["type"]==8 and x["relocations"][0]["symbol"]==0 for x in slots),"two exact AVX2 relative dispatch slots")
 chosen=[line for line in symbols if len(line.split(None,3))==4 and line.split()[2]=="t" and ("kernel_impl" in line or re.search(r"If(?:E|L)",line))]
 need(0<len(chosen)<100,"bounded full nonlast kernel and F32 function set")
 tool=Path("/usr/bin/objdump").resolve(strict=True);read(tool,"e704a8337428ce037b666a9ca6f4b22cc75b6e0acbcd065dfbfc81beec760e7a");rows=[]
 for i,line in enumerate(chosen):
  cols=line.split(None,3);address,size=int(cols[0],16),int(cols[1],16);cmd=[str(tool),"-d","-M","intel","--start-address="+str(address),"--stop-address="+str(address+size),str(lib)]
  q=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False);out=write(O/("kernel-%02d.asm"%i),q.stdout);err=write(O/("kernel-%02d.stderr"%i),q.stderr);need(q.returncode==0,"actual disassembler exit")
  compact=re.sub(r"<[^>\n]+>","<symbol>",q.stdout.decode()).encode();c=write(O/("kernel-%02d.complete-instructions.txt"%i),compact)
  rows.append(dict(index=i,address=address,size=size,symbol=line,command=cmd,exit_code=q.returncode,assembly=out,complete_instructions=c,stderr=err,ymm=b"ymm"in q.stdout,zmm=b"zmm"in q.stdout))
 soft=[s for s in slots if re.search(r"\d+softmax_backward_kernel",s["symbol"])];need(len(soft)==1,"one AVX2 softmax slot");target=soft[0]["relocations"][0]["addend"]
 entry=[r for r in rows if r["address"]==target];need(len(entry)==1 and not entry[0]["zmm"],"actual AVX2 dispatch full entry")
 need(sha(read(lib,prior["library"]["sha256"]))==prior["library"]["sha256"],"complete library unchanged")
 report=dict(status="PASS_FIXED_AVX2_DISPATCH_AND_COMPLETE_NONLAST_BACKWARD_ENTRY_READONLY",slots=slots,actual_softmax_avx2_entry=entry[0],functions=rows,inputs=WATCH,library=prior["library"],Torch_executed=False,native_kernel_executed=False,HIA_modified=False)
 save(O/"report.json",report);print(json.dumps(dict(status=report["status"],entry=entry[0],report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":main()
