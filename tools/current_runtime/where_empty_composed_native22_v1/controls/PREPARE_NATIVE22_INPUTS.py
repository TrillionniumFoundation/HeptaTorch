#!/usr/bin/env python3
"""Restore exact original Owner/wire sources and bind the complete fixed native image. No native/model execution."""
import ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-where-composed-native22-v1")
BARE=Path("/tmp/heptatorch-shared-cp165-v1/repository.git")
NATIVE=Path("/tmp/heptatorch-empty-where4483-native-cp169-v2/native/result/cold/heptatorch")
SOURCE=NATIVE.with_name("runtime.hepta")
MACHINE=Path("/tmp/heptatorch-empty-where4483-machine-cp170-v1/result/REPORT.json")
MACHINE_PROOF=MACHINE.with_name("COMPLETE64_MACHINE_STACK_PROOF.json.zlib")
PINS={
 "ALL75_ASSETS.json":("0671a7df855a223920c4349df573340d852e3472",2635411,"add5ef9642a69bb57cdccc16b1fc33910bab40fe21aae0ac801a5854c17b6e70"),
 "FIXED_CASES.json":("17084e07ec99dce87a8bc1802772fb97062d453d",27581,"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"),
 "TORCH_ORACLE.json":("239f0a9858aaf9a3b458b5fe536e65fed3d81ebb",142371,"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca")}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in input path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  blocks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   blocks.append(b)
  raw=b"".join(blocks);z=os.fstat(fd);need(fields(a)==fields(z)==fields(p.lstat())and len(raw)==a.st_size,"whole stable physical EOF")
  if w is not None:need(pin(raw)==w,"whole exact input pin "+str(p))
  return raw,dict(path=str(p),**pin(raw),git_blob_sha=git(raw),physical_fields=fields(a))
 finally:os.close(fd)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write");f.flush();os.fsync(f.fileno())
 raw,row=read(p);need(raw==b,"whole create-only readback");return row
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def resource_observation():
 cg=Path("/proc/self/cgroup").read_text();rels=[x[3:]for x in cg.splitlines()if x.startswith("0::")];r=dict(pid=os.getpid(),ppid=os.getppid(),nice=os.getpriority(os.PRIO_PROCESS,0),proc_cgroup=cg,proc_stat=Path("/proc/self/stat").read_text(),rlimit_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),rlimit_AS=list(resource.getrlimit(resource.RLIMIT_AS)),cgroups=[])
 for rel in rels:
  p=Path("/sys/fs/cgroup")/rel.lstrip("/");item=dict(path=str(p),fields=fields(p.stat()))
  for key in("memory.max","memory.current","memory.peak","memory.events","cpu.max","cpu.stat","cgroup.procs","cgroup.events"):
   try:item[key]=(p/key).read_text()
   except OSError as e:item[key]=dict(unavailable=type(e).__name__,message=str(e))
  r["cgroups"].append(item)
 return r
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated preparation")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);signal.alarm(180)
 start=time.monotonic();cpu=time.process_time();need(not ROOT.exists(),"fresh independent preparation root");ROOT.mkdir()
 rows=[];assets=None
 for name,(sha,n,h)in PINS.items():
  p=subprocess.run(["/usr/bin/git","--git-dir",str(BARE),"cat-file","blob",sha],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=min(20,180-(time.monotonic()-start)),check=False)
  need(p.returncode==0 and not p.stderr,"exact existing bare Git body "+name);b=p.stdout;need(git(b)==sha and pin(b)==dict(bytes=n,sha256=h),"whole independent Git body");rows.append(put(ROOT/"inputs"/name,b))
  if name=="ALL75_ASSETS.json":assets=json.loads(b)
 need(len(assets["files"])==75,"all exact original75 source records");whole75=[]
 for item in assets["files"]:
  b=item["utf8"].encode();need(pin(b)=={k:item[k]for k in("bytes","sha256")},"every whole original asset");whole75.append(dict(path=item["path"],**pin(b),git_blob_sha=git(b)))
 for label,prefix,count in(("owner-root",assets["root"]+"/repository/tests/f64_rankn_fill_cross40_v4/",25),("original-observer",assets["root"]+"/observer-r53-v1/",14)):
  selected={x["path"][len(prefix):]:x["utf8"].encode()for x in assets["files"]if x["path"].startswith(prefix)}
  need(len(selected)==count,"complete original source closure count")
  index=json.loads(selected["source-index.json"]);need(set(selected)==set(index["files"])|{"source-index.json"},"complete original indexed closure")
  for name,b in selected.items():
   path=Path(name);need(not path.is_absolute()and ".."not in path.parts,"contained source name")
   if name!="source-index.json":need(pin(b)==index["files"][name],"whole original indexed body")
   rows.append(put(ROOT/label/name,b))
 native,native_row=read(NATIVE,dict(bytes=16723968,sha256="7c8609e3f71dbf9252c45639f48960273be3b02c8870b143d0c510da4fcee2e7"));need(native[:4]==b"\x7fELF"and NATIVE.stat().st_mode&0o111,"actual executable ELF");del native
 source,source_row=read(SOURCE,dict(bytes=15676925,sha256="7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3"))
 mr,machine_row=read(MACHINE,dict(bytes=142118,sha256="25149fadad27f041afb6e1f9c91928f1d8391020819f4f8a2d9a4012a0c300c5"));m=json.loads(mr);rows.append(put(ROOT/"inputs/MACHINE_REPORT.json",mr))
 need(m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["error"]is None and m["units_decoded"]==64 and m["imported_call_occurrences"]==26553 and m["all_inputs_unchanged"]and m["all14_limits_unchanged"],"complete exact all64 machine observation")
 need(m["native"]=={k:native_row[k]for k in("path","bytes","sha256")}and m["source_summary"]["source_sha256"]==source_row["sha256"]and m["stack"]["required_stack_bytes"]==472848,"same complete image/source/stack")
 proof,proof_row=read(MACHINE_PROOF,{k:m["complete_machine_proof"]["compressed"][k]for k in("bytes","sha256")});d=zlib.decompressobj();decoded=d.decompress(proof,4034330)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and pin(decoded)==dict(bytes=4034329,sha256="e8b62f1ed13d4073005a4b3a5ed017d1138a3fc4754d5f878f4a3fef2f701ffc"),"complete original machine proof CRC and EOF")
 rows.append(put(ROOT/"inputs/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",proof));del proof,decoded
 native_report_path=Path(m["actual_ci65_report"]["path"]);nr,native_report_row=read(native_report_path,{k:m["actual_ci65_report"][k]for k in("bytes","sha256")});rows.append(put(ROOT/"inputs/NATIVE_BUILD_REPORT.json",nr))
 definitions={x[1]:x[0]for x in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",source.decode(),re.M|re.S)}
 need(len(definitions)==4483,"same complete source population")
 for name in("dtype_width","u1524_rankn_where_promoted_dtype","u1524_rankn_where_command","u1524_rankn_where_tensor"):
  need(name in definitions,"whole fixed relevant function");rows.append(put(ROOT/"source-contracts"/(name+".hepta"),definitions[name].encode()))
 original=(ROOT/"owner-root/observer-basis/probe.py").read_bytes();before='width={0:4,4:8,5:2,6:2}[dtype]';after='width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]';text=original.decode();need(text.count(before)==1,"one complete original observer width selector");derived=text.replace(before,after);need(derived.count(after)==1 and derived.replace(after,before)==text,"whole observer forward inverse")
 ast.parse(derived);rows.append(put(ROOT/"controls/DERIVED_RANKN_OWNER_READER.py",derived.encode()));rows.append(put(ROOT/"controls/OWNER_READER_SOURCE_RELATION.json",enc(dict(before=pin(original),after=pin(derived.encode()),before_utf8=text,after_utf8=derived,edits=[dict(before=before,after=after)],whole_forward_inverse=True,only_complete_width_selector_changed=True,added_dtype_observation={1:1,2:8},native_runtime_changed=False))))
 for p in ROOT.rglob("*.py"):ast.parse(read(p)[0],filename=str(p))
 plan=json.loads((ROOT/"inputs/FIXED_CASES.json").read_bytes());oracle=json.loads((ROOT/"inputs/TORCH_ORACLE.json").read_bytes())
 need(len(plan["cases"])==len(oracle["cases"])==22 and plan["cases"][8]["left"]["strides"][0]==9223372036854775807,"complete original22 and exact signed64 boundary")
 need(oracle["status"]=="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"and sum(x["status"]=="RETURNED"for x in oracle["cases"])==20,"fixed actual20 success plus2 error oracle")
 for p,row in((NATIVE,native_row),(SOURCE,source_row),(MACHINE,machine_row),(MACHINE_PROOF,proof_row),(native_report_path,native_report_row)):need(read(p)[1]==row,"all shared native/source/qualification input identities unchanged")
 report=dict(schema="heptatorch.where.native22.exact-original-harness-preparation.v1",status="PASS_ALL_ORIGINAL39_HARNESS_FILES_AND_COMPLETE_SAME_PROFILE_NATIVE_BINDINGS",files=rows,complete_original75=whole75,original_closure_files=39,native=native_row,source=source_row,machine=machine_row,machine_proof=proof_row,native_build=native_report_row,original14_caps=m["original_limits"],resource=resource_observation(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,model_or_native_executed=False,registry_or_defaults_changed=False,qualification_inherited=False,source_contracts_extracted_from_whole_fixed_source=True)
 raw=enc(report);put(ROOT/"PREPARATION_REPORT.json",raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(raw),files=len(rows),native=native_row["sha256"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
if __name__=="__main__":main()
