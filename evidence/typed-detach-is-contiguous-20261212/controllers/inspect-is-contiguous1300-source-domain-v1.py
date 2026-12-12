#!/usr/bin/env python3
import hashlib,json,re,shutil,stat,subprocess,time,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
S=B/"integrated-retaintrue-math1300-draft-v1/source-v1";O=B/"is-contiguous-native-draft-v1/source-discovery-v1"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p,pin=None):
 a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable full input "+str(p));return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def main():
 start=time.monotonic();O.mkdir(parents=True,exist_ok=False)
 source=read(S/"aggregate.hepta",SOURCE);builder=read(S/"build.py",BUILD)
 m=types.ModuleType("is_contiguous_frozen_builder");m.__file__=str(S/"build.py")
 exec(compile(builder,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 parsed=m.parse_source(source);need(parsed["functions"]==1300,"exact final1300")
 defs=parsed["definitions"];bodies=[];all144=[]
 exact={"command","inspect_command","public_node","public_f32","resolve_handle","valid","valid_tensor","valid_f32","command_argument","word","record","encode","record_body"}
 for name,body in defs.items():
  if name in exact or any(x in name.lower()for x in("contiguous","channels_last","reply_bool","reply_word","is_dense","is_view","tensor_dtype")):
   rec=write(O/"parent-bodies"/(name+".hepta"),body);rec["function"]=name;bodies.append(rec)
  lines=body.decode().splitlines()
  for i,line in enumerate(lines):
   if re.search(r"(?<![A-Za-z0-9_])144(?![A-Za-z0-9_])",line):all144.append(dict(function=name,line=i+1,text=line,context=lines[max(0,i-2):i+3]))
 records=[];matched_files={};roots=[R/"tests",T,R/"compatibility"]
 pattern=re.compile(r"\bis_contiguous\b|\bchannels_last(?:_3d)?\b|\b(?:opcode|wire|command|unsupported|unknown)\b[^\n]{0,90}\b144\b|\b144\b[^\n]{0,90}\b(?:opcode|wire|command|unsupported|unknown)\b",re.I)
 rg=shutil.which("rg");listed=[]
 if rg:
  proc=subprocess.run([rg,"--files",*[str(x)for x in roots if x.is_dir()]],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
  write(O/"rg-files.stdout",proc.stdout);write(O/"rg-files.stderr",proc.stderr);need(proc.returncode==0,"complete rg file list")
  listed=[Path(x)for x in proc.stdout.decode().splitlines()]
 else:
  for root in roots:
   if root.is_dir():listed.extend(root.rglob("*"))
 paths=sorted({p for p in listed if p.is_file()and p.suffix in(".py",".json",".yaml",".yml",".md",".hepta")and p.stat().st_size<=10000000 and "evidence"not in p.parts and "__pycache__"not in p.parts})
 for p in paths:
  try:raw=read(p);text=raw.decode()
  except UnicodeDecodeError:continue
  hits=[dict(line=i+1,text=line)for i,line in enumerate(text.splitlines())if pattern.search(line)]
  if hits:
   matched_files[str(p)]=dict(bytes=len(raw),sha256=sha(raw),hits=len(hits));records.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),matches=hits))
 write(O/"repository-query-and-wire144-census.json",enc(records))
 wire_exact=[]
 for p in sorted((R/"tests").rglob("*.py")):
  raw=read(p);text=raw.decode()
  hits=[dict(line=i+1,text=line)for i,line in enumerate(text.splitlines())if re.search(r"(?<![A-Za-z0-9_])144(?![A-Za-z0-9_])",line)]
  if hits:wire_exact.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),matches=hits))
 write(O/"all-test-literal144.json",enc(wire_exact))
 inventories=[str(p)for p in listed if p.is_file()and any(x in p.name.lower()for x in("capabilit","target","ledger","native_functions","current-audit"))]
 need(read(S/"aggregate.hepta",SOURCE)==source and read(S/"build.py",BUILD)==builder,"frozen source unchanged")
 report=dict(schema="is-contiguous-fixed1300-source-discovery-v1",status="PASS_READ_ONLY_PARENT_SOURCE_DISCOVERY_ONLY",
 source_sha256=SOURCE,functions=1300,proposed_wire=144,wire_not_yet_allocated=True,bodies=bodies,
 parent_all_literal144=all144,repository_matching_files=matched_files,repository_paths_scanned=len(paths),
 fixture_literal144_files=len(wire_exact),possible_inventory_paths=inventories,rg_available=bool(rg),
 no_source_modified=True,no_torch_model_compiler_or_native_executed=True,seconds=time.monotonic()-start)
 rec=write(O/"report.json",enc(report))
 print(json.dumps(dict(status=report["status"],report=rec,bodies=len(bodies),repository_matches=len(records),fixture_literal144_files=len(wire_exact),source_sha256=SOURCE),sort_keys=True),flush=True)
if __name__=="__main__":main()
