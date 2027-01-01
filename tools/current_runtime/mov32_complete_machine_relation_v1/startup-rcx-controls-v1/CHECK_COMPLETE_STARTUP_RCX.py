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
  record=dict(name="@startup",offset=176,size=1309,decoded_frame=0,imported=False)
  A=R.decoded_function(dict(name="old-startup",text=old[:4096]),record,D,True);B=R.decoded_function(dict(name="new-startup",text=new[:4096]),record,D,True)
  need(len(A)==len(B),"full startup instruction bijection");positions={r["offset"]:i for i,r in enumerate(A)}
  for x,y in zip(A,B):
   need((x["offset"],x["size"],x["kind"])==(y["offset"],y["size"],y["kind"]),"same exact instruction boundaries/kinds")
   if x["kind"]==1:need(x["offset"]in calls and x["raw"][:-4]==y["raw"][:-4],"only bound E8 relocation")
   else:need(x["raw"]==y["raw"]and x.get("target_index")==y.get("target_index"),"all startup raw instructions/control targets identical")
  states=[-1]*len(A);states[0]=0;todo=[0];seen=set();iterations=0
  while todo:
   i=todo.pop();r=A[i];o=r["operands"];state=states[i];seen.add(i);iterations+=1
   if r["kind"]==1:
    s=summaries[calls[r["offset"]]];need(not s["reads_entry_RCX"],"public entries do not consume caller RCX")
    state=(state if s["returned_RCX_dependencies"]&1 else 0)|(2 if s["returned_RCX_dependencies"]&2 else 0)
   elif r["kind"]==5:
    need(r["raw"]==b"\x0f\x05","only exact syscall");state=0
   else:
    if 1 in o["reads"]:need(not(state&2),"startup observes relocated callee RCX at"+str(r["offset"]))
    if 1 in o["full_writes"]:state=0
   if o["opcode"]==0x0f and o["second"]==0x0b:continue
   need(o["opcode"]not in(0xc3,0xc9),"no unbound startup return")
   if r["kind"]in(2,3):
    successors=[r["target_index"]]
    if o["opcode"]not in(0xe9,0xeb):successors.append(i+1)
   else:successors=[i+1]
   for j in successors:
    need(0<=j<len(A),"no reachable instruction fallthrough outside complete startup")
    updated=state if states[j]<0 else states[j]|state
    if updated!=states[j]:states[j]=updated;todo.append(j)
  need(all(positions[k]in seen for k in calls),"both actual public entry calls reachable")
  need(physical(a.proof)==ph,"same entire proof physical version")
  for path,q in inputs.items():need(physical(Path(path))==q["physical"]and pin(Path(path).read_bytes())==q["content"],"all complete selected inputs final readback")
  observations=[dict(index=i,offset=x["offset"],size=x["size"],kind=x["kind"],old_hex=x["raw"].hex(),new_hex=B[i]["raw"].hex(),RCX_input_state=states[i],reads=sorted(x["operands"]["reads"]),full_writes=sorted(x["operands"]["full_writes"]),branch_target_index=x.get("target_index"),callee=calls.get(x["offset"]))for i,x in enumerate(A)]
  out.update(status="PASS_COMPLETE_STARTUP_RCX_COMPOSITION_ONLY",inputs=inputs,core_proof=proofpin,decoded_proof=report["proof_decoded"],all4572_original_RCX_summaries=True,actual_entry_summaries={k:{p:v for p,v in q.items()if p!="complete_instruction_states"}for k,q in summaries.items()},all_startup_instructions=len(A),reachable_instructions=len(seen),dataflow_iterations=iterations,complete_startup_instruction_relation=observations,all_relocated_callee_RCX_reads_absent=True,original_core_relation_changed=False,scope="Existing complete64 proof plus original startup CFG. OriginalABI ordinary buffers exclude control-stack words and code-as-data; literal/register/flags equivalence assumes original x86-64 semantics. Startup syscall PC addresses are identical; every relocated callee RCX value is overwritten or unused before a startup read.")
 except BaseException as e:out["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 out.update(CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)
 if out["status"].startswith("PASS_")and(out["CPU_seconds"]>10 or out["wall_seconds"]>15):out["status"]="FAIL_OBSERVED_ORIGINAL_BOUND"
 with(a.output/"REPORT.json").open("xb")as f:f.write(enc(out))
 signal.alarm(0);print(json.dumps({k:out.get(k)for k in("status","CPU_seconds","wall_seconds","all_startup_instructions","reachable_instructions","dataflow_iterations","failure")}),flush=True)
 return 0 if out["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
