#!/usr/bin/env python3
"""Complete read-only startup RCX composition for the existing full64 relation."""
import argparse,gzip,hashlib,importlib.util,json,os,resource,signal,stat,struct,time,traceback
from pathlib import Path
FIXED={"report":(652902,"73af95ab6ec73104991c026500712c81283bff5fcefef4291e71643b19b2d751"),"reader":(52960,"b15d9a84467205ab1ff84cb37342bd2bd34d3d6a9a7bf32de9327f585b563acd"),"decoder":(10326,"12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492")}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(q):return(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular exact file");return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def startup_rows(image,R,D):
 rows=[];at=176
 while at<1485:
  pos=at;rex=0
  if 64<=image[pos]<=79:rex=image[pos];pos+=1
  op=image[pos];code=D["stack_instruction"](image,at,1485);extension=None
  if code==0:
   if image[at:at+2]==b"\x0f\x05":code=(5<<8)|2;extension="unchanged_startup_syscall"
   elif op==0xc7:
    need(rex&4==0 and image[pos+1]&56==0,"original C7 extension0")
    sz=D["stack_modrm_size"](image,pos+1,1485);need(sz>0,"whole C7 ModRM");code=pos+1+sz+4-at;extension="unchanged_startup_C7"
   elif op==0x3d:
    need(rex in(0,0x48),"original CMP accumulator width");code=pos+1+4-at;extension="unchanged_startup_CMP_accumulator"
  size,kind=code&255,code>>8;need(0<size<=15 and at+size<=1485,"whole exact startup instruction at"+str(at))
  raw=image[at:at+size]
  if extension=="unchanged_startup_C7":
   fake=bytearray(raw);fake[pos-at]=0x89;o=R.instruction_operands(bytes(fake));reads={r for r in(o["base"],o["index"])if r is not None};writes={o["rm"]}if o["mode"]==3 else set();full_writes=writes
  elif extension=="unchanged_startup_CMP_accumulator":reads={0};writes=set();full_writes=set()
  else:
   o=R.instruction_operands(raw);reads=o["reads"];writes=o["writes"];full_writes=o["full_writes"]
  if kind==5:reads={0,7,6,2,10,8,9};writes={0,1,11};full_writes=set(writes)
  need(1 not in reads,"no startup instruction reads potentially relocated RCX")
  rows.append(dict(offset=at,size=size,kind=kind,raw=raw,reads=reads,writes=writes,full_writes=full_writes,extension=extension));at+=size
 need(at==1485,"whole startup instruction EOF");return rows
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("reader","decoder","report","proof","old-image","new-image","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time();inputs={}
 out=dict(status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,aggregate_cgroup_qualification=False,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 try:
  def read(p,want=None):
   ph=physical(p);b=p.read_bytes();need(physical(p)==ph and len(b)==ph[2],"immutable complete read")
   if want:need((len(b),pin(b)["sha256"])==want,"exact fixed whole file")
   inputs[str(p)]=dict(physical=ph,content=pin(b));return b
  report=json.loads(read(a.report,FIXED["report"]));reader=read(a.reader,FIXED["reader"]);dec=read(a.decoder,FIXED["decoder"])
  need(report["status"]=="PASS_COMPLETE_PAIRED_MOV32_OBJECT_AND_IMAGE_RELATION_ONLY","actual completed fixed core relation")
  spec=importlib.util.spec_from_file_location("fixed_pair_reader",a.reader);R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
  D=R.fixed_functions(dec,a.decoder,("stack_modrm_size","stack_instruction"),dict(readbuf=bytes,u64=int,byte=lambda b,i:b[i]))
  old=read(a.old_image,(report["old_image"]["bytes"],report["old_image"]["sha256"]));new=read(a.new_image,(report["new_image"]["bytes"],report["new_image"]["sha256"]))
  ph=physical(a.proof);h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(ph[2]).encode()+b"\0")
  with a.proof.open("rb")as f:
   while True:
    b=f.read(262144)
    if not b:break
    h.update(b);g.update(b)
  proofpin=dict(bytes=ph[2],sha256=h.hexdigest(),git_blob_sha=g.hexdigest());need(proofpin==report["complete_proof"]and physical(a.proof)==ph,"whole exact proof")
  sha=hashlib.sha256();n=lines=rcx=0;summaries={};linked={}
  with gzip.open(a.proof,"rb")as f:
   for line in f:
    sha.update(line);n+=len(line);lines+=1
    if b'"kind":"RCX-code-address-dataflow"'in line:
     rcx+=1
     if b'"id":"owners/step"'in line or b'"id":"owners/close"'in line:
      q=json.loads(line);need(q["id"]not in summaries,"unique entry summary");summaries[q["id"]]=q
    elif b'"kind":"whole-linked-image"'in line:
     q=json.loads(line);need(q["side"]not in linked,"unique linked image");linked[q["side"]]=q
  need(dict(decoded_bytes=n,decoded_sha256=sha.hexdigest(),lines=lines)==report["proof_decoded"],"complete proof CRC/decodedSHA/EOF")
  need(set(summaries)=={"owners/step","owners/close"}and set(linked)=={"old","new"}and rcx==4572,"all actual complete entry premises")
  calls={};patched=bytearray(old[:4096])
  for at in(96,104):struct.pack_into("<Q",patched,at,len(new))
  for x,y in zip(linked["old"]["startup_calls"],linked["new"]["startup_calls"]):
   need(x["target"]==y["target"]and x["operand"]==y["operand"]and x["target"]in summaries,"same exact entry")
   at=x["operand"];need(old[at-1]==new[at-1]==0xe8,"original actual E8")
   for image,q in((old,x),(new,y)):need(at+4+struct.unpack_from("<i",image,at)[0]==q["file_offset"],"actual image call target")
   calls[at-1]=x["target"];struct.pack_into("<i",patched,at,y["signed_rel32"])
  need(len(calls)==2 and bytes(patched)==new[:4096],"all4096 header bytes and precise four edits")
  need(struct.unpack_from("<Q",old,24)[0]==struct.unpack_from("<Q",new,24)[0]==4194480,"exact startup entry")
  need(old[1483:1485]==new[1483:1485]==b"\x0f\x0b"and old[1485:4096]==new[1485:4096]==bytes(2611),"complete original startup terminal and padding")
  A=startup_rows(old,R,D);B=startup_rows(new,R,D);need(len(A)==len(B),"full startup instruction bijection");positions={r["offset"]:i for i,r in enumerate(A)}
  branches=[];allcalls=[];returns=[];observations=[]
  for i,(x,y)in enumerate(zip(A,B)):
   need((x["offset"],x["size"],x["kind"])==(y["offset"],y["size"],y["kind"]),"same original instruction boundaries/kinds")
   at=x["offset"];size=x["size"];kind=x["kind"];raw=x["raw"];target=None;callee=None
   if kind==1:
    ox=at+size+int.from_bytes(raw[-4:],"little",signed=True);ny=at+size+int.from_bytes(y["raw"][-4:],"little",signed=True)
    if at in calls:
     callee=calls[at];need(raw[:-4]==y["raw"][:-4]and not summaries[callee]["reads_entry_RCX"],"same bound public entry opcode and unused caller RCX")
     need(ox==next(q["file_offset"]for q in linked["old"]["startup_calls"]if q["target"]==callee)and ny==next(q["file_offset"]for q in linked["new"]["startup_calls"]if q["target"]==callee),"exact relocated public call")
    else:need(raw==y["raw"]and ox==ny and ox in positions,"same complete local startup call target");target=positions[ox]
    allcalls.append(dict(offset=at,old_target=ox,new_target=ny,local_instruction_index=target,callee=callee))
   else:
    need(raw==y["raw"],"all other complete startup instruction bytes identical")
    if kind in(2,3):
     width=1 if kind==3 else 4;dest=at+size+int.from_bytes(raw[-width:],"little",signed=True);need(dest in positions,"every startup branch targets a complete instruction");target=positions[dest];branches.append(dict(offset=at,target_index=target,target_offset=dest))
    if raw==b"\xc3":returns.append(at)
   observations.append(dict(index=i,offset=at,size=size,kind=kind,old_hex=raw.hex(),new_hex=y["raw"].hex(),reads=sorted(x["reads"]),writes=sorted(x["writes"]),full_writes=sorted(x["full_writes"]),target_index=target,callee=callee,explicit_original_startup_extension=x["extension"]))
  need(len(allcalls)==6 and len([x for x in allcalls if x["callee"]])==2 and returns==[1148,1154,1212],"complete fixed six calls and three local returns")
  need(physical(a.proof)==ph,"same entire proof physical version")
  for path,q in inputs.items():need(physical(Path(path))==q["physical"]and pin(Path(path).read_bytes())==q["content"],"all complete selected inputs final readback")
  out.update(status="PASS_COMPLETE_STARTUP_RCX_COMPOSITION_ONLY",inputs=inputs,core_proof=proofpin,decoded_proof=report["proof_decoded"],all4572_original_RCX_summaries=True,actual_entry_summaries={k:{p:v for p,v in q.items()if p!="complete_instruction_states"}for k,q in summaries.items()},all_startup_instructions=len(A),complete_startup_instruction_relation=observations,all_startup_branches=branches,all_startup_calls=allcalls,all_startup_returns=returns,all_startup_instructions_RCX_read_free=True,all_relocated_callee_RCX_reads_absent=True,original_core_relation_changed=False,scope="Existing complete64 proof plus whole original startup instruction scan/branch/call targets. Exact unchanged startup C7 and CMP-accumulator instructions are explicitly decoded in this supplemental reader; the original object decoder is unchanged. No startup instruction reads RCX, including address operands. OriginalABI ordinary buffers exclude control-stack words and code-as-data; the result is conditional on original x86-64 instruction and syscall semantics.")
 except BaseException as e:out["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 out.update(CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)
 if out["status"].startswith("PASS_")and(out["CPU_seconds"]>10 or out["wall_seconds"]>15):out["status"]="FAIL_OBSERVED_ORIGINAL_BOUND"
 with(a.output/"REPORT.json").open("xb")as f:f.write(enc(out))
 signal.alarm(0);print(json.dumps({k:out.get(k)for k in("status","CPU_seconds","wall_seconds","all_startup_instructions","reachable_instructions","dataflow_iterations","failure")}),flush=True)
 return 0 if out["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
