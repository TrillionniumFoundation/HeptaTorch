import hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time()
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-native12-on6fa-r76-v1");OUT=Q/"independent-wire96-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
inputs={}
def read(p,sha=None):
 p=Path(p);a=physical(p);b=p.read_bytes();need(physical(p)==a,"stable original")
 if sha:need(hashlib.sha256(b).hexdigest()==sha,"fixed original SHA")
 inputs[str(p)]=dict(content=pin(b),physical_decimal_strings=a);return b
def typed(b):return json.loads(b,parse_int=lambda s:("integer",s),parse_float=lambda s:("float",s))
def frames(b,magic):
 a=0;v=[]
 while a<len(b):
  need(a+16<=len(b),"whole outer prefix");tag,n=struct.unpack_from("<8sQ",b,a);end=a+16+n;need(tag==magic and end<=len(b),"whole outer extent");v.append((b[a+16:end],b[a:end]));a=end
 need(a==len(b),"exact outer EOF");return v
def words(q):return struct.unpack_from("<8Q",q,32)
def ok(r,n):need(len(r)>=32 and struct.unpack_from("<8s3Q",r)==(b"HTORSP03",3,n,0),"complete successful header")
def fallback(qs,rs,i):
 q=qs[i][0];r=rs[i][0];need(len(q)==96 and q[:8]==b"HTORCH03"and struct.unpack_from("<3Q",q,8)==(1,96,0),"exact legacy probe");w=words(q);op,h=w[:2]
 need(op in(13,41)and h>0 and w[2:]==(0,)*6 and r==struct.pack("<8s3Q",b"HTORSP03",3,0,7),"only exact legacy7")
 action=2 if op==13 else 5
 need(i+1<len(qs)and qs[i+1][0]==struct.pack("<8s11Q",b"HTORCH03",1,96,0,147,1,action,h,0,0,0,0),"same-handle adjacent fallback")
 r=rs[i+1][0];ok(r,1);need(len(r)>=64,"full fallback");rop,err,val,n=struct.unpack_from("<4Q",r,32);p=r[64:];need(rop==147 and err==0 and len(p)==n,"fallback full EOF")
 if op==41:need(val==1 and n==0,"exact release success")
 else:
  need(val==h and n>=112 and n%8==0,"metadata shape");v=struct.unpack("<"+"Q"*(n//8),p)
  ver,dt,rank,count,offset,elements,storage,version,current,req,view,base,hold,gbytes=v[:14]
  need(ver==1 and dt==0 and 5<=rank<=64 and len(v)==14+2*rank and req in(0,1)and view in(0,1)and storage>0 and version>0,"whole typed metadata")
  shape=v[14:14+rank];strides=v[14+rank:];product=1
  for x in shape:product*=x
  need(product==count and count<=16777216 and all(x<=262144 for x in shape)and all(x<1<<63 for x in strides)and offset<=elements,"full geometry")
  need(count==0 or offset+sum((n-1)*s for n,s in zip(shape,strides))<elements,"initialized extent")
  need(i+2<len(qs)and qs[i+2][0]==struct.pack("<8s11Q",b"HTINSP01",1,96,1,96,h,6,0,0,0,0,0),"exact adjacent typed physical")
  r=rs[i+2][0];need(len(r)==104 and struct.unpack_from("<8s7Q",r)==(b"HTORSP03",3,1,0,96,0,0,40),"typed full response")
  dtype,width,inc,leaf,tview=struct.unpack_from("<5Q",r,64)
  need(dtype==0 and width==4 and inc>0 and leaf in(0,1,2)and tview==view and(leaf!=2 or(req==1 and view==1)),"all physical predicates")
 return dict(probe_frame=i+1,fallback_frame=i+2,opcode=op,handle=h,action=action)
OUT.mkdir(exist_ok=False)
report=dict(schema="heptatorch.mean6fa.independent96-wire.v1",status="FAIL",cases=[],new_native_or_Torch_or_VM_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19))
try:
 q=json.loads(read(Q/"REQUEST.json","ac02ee8f8cbda636a4a7d66b465dba6d3979f727d31362f673ce8977a376d413"))
 rb=read(q["worker_report_path"],"96336e44408564e0cd69d201df364b8d53cb23cff12ee8d2a87d76091999c661");r=json.loads(rb);rt=typed(rb)
 fb=read(q["reference"]["path"],"f498faf679468f3a0c5ac16c916e7b35f310cd7bf0f6b1576c21059064c1c18b");ref=json.loads(fb);ft=typed(fb)
 tb=read(Q/"actual-native12-v1"/"process"/"TERMINAL.json","002fd069a3549091afe77c47fb52d2cf8c87991824dde7ac8d2cdc4ecc2ff42c");term=json.loads(tb)
 need(r["status"]=="PASS_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT"and r["completed_cases"]==r["passed_cases"]==12 and r["completed_stages"]==96,"actual12/96")
 need(ref["completed_cases"]==ref["passed_cases"]==12 and ref["completed_stages"]==96,"fixed reference")
 need(term["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and term["exit_code"]==0 and term["stdout_EOF"]and term["stderr_EOF"]and term["cleanup_complete"],"original full terminal")
 need(r["final_children"]==[]and r["input_bindings_before"]==r["input_bindings_after"],"original final children and inputs")
 totals=dict(frames=0,observations=0,public53=0,backward=0,mean=0,clear=0,zero=0,retain=0,saved=0,fallback=0)
 labels=["initial","mean_forward","backward_seed","backward_accumulated","zero_grad_false","backward_after_zero","zero_grad_none","backward_after_none"]
 for ci,(row,want)in enumerate(zip(r["cases"],ref["cases"])):
  spec=row["spec"];need(row["case"]==spec["case"]==ci and row["status"]=="PASS_COMPLETE_NATIVE_CASE","complete case identity")
  need(rt["cases"][ci]["spec"]==ft["cases"][ci]["spec"],"entire spec exact numeric tokens")
  need(len(row["stages"])==8 and[x["label"]for x in row["stages"]]==labels,"original8 stages")
  for a,b in zip(rt["cases"][ci]["stages"],ft["cases"][ci]["stages"]):need(a==b,"entire typed observation and all number tokens")
  need(len(row["comparisons"])==8 and all(x["differences"]==[]for x in row["comparisons"]),"original comparison results")
  for st in row["stages"][1:]:
   g=st["graph"];need(g["type"]==g["name"]=="MeanBackward0"and len(g["next_functions"])==1 and g["saved_self_sym_sizes"]==spec["shape"]and g["saved_self_sym_numel"]==spec["logical_count"],"actual mean graph/edge/saved metadata")
   o=st["output"];need(o["dtype"]==0 and o["rank"]==0 and o["count"]==1 and o["shape"]==[],"F32 scalar output")
  d=Q/"actual-native12-v1"/"result"/("case-%02d"%ci);fs={p.name:read(p)for p in sorted(d.iterdir())if p.is_file()}
  need(set(fs)==set(row["complete_saved_files"]),"whole case file census")
  for name,b in fs.items():need(pin(b)==row["complete_saved_files"][name],"exact case file pin")
  qs=frames(fs["requests.frames.bin"],b"HTOWNR01");rs=frames(fs["responses.frames.bin"],b"HTOWNS01");ev=[json.loads(x)for x in fs["frames.jsonl"].splitlines()]
  need(len(qs)==len(rs)==len(ev),"all raw frame associations")
  records={x:[]for x in(53,57,58,92,8,93,63328)};saved=[];fbs=[];statuses=[];ops={}
  for i,((qb,qw),(reply,rw),event)in enumerate(zip(qs,rs,ev)):
   need(event["frame"]==i+1 and event["request"]=={k:pin(qw)[k]for k in("bytes","sha256")}and event["response"]=={k:pin(rw)[k]for k in("bytes","sha256")},"whole monotone event byte join")
   need(len(qb)>=32 and qb[:8]in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066",b"HTOPT067")and struct.unpack_from("<Q",qb,16)[0]==len(qb),"complete inner request")
   count=struct.unpack_from("<Q",qb,8)[0];need(len(qb)>=32+64*count and len(reply)>=32,"whole tables");status=struct.unpack_from("<Q",reply,24)[0]
   need(status==event["status"],"actual reply status");statuses.append(status)
   for j in range(count):
    op=struct.unpack_from("<Q",qb,32+64*j)[0];ops[str(op)]=ops.get(str(op),0)+1
   if status==7:fbs.append(fallback(qs,rs,i));continue
   ok(reply,count);at=32
   for j in range(count):
    w=struct.unpack_from("<8Q",qb,32+64*j);need(at+32<=len(reply),"whole record")
    op,error,value,size=struct.unpack_from("<4Q",reply,at);at+=32;need(op==w[0]and error==0 and at+size<=len(reply),"associated record")
    p=reply[at:at+size];at+=size;record=dict(frame=i+1,words=list(w),value=value,payload=pin(p))
    if op in records:records[op].append(record)
    need(op not in(61130,61131),"zero-only no optimizer update")
    if op==53:need(w==(53,0,0,0,0,0,0,0)and value==1 and not p,"real complete public53")
    if op==96 and w[2:4]==(7,7):
     need(qb[:8]==b"HTINSP01"and count==1 and w[1]>0 and w[4:]==(0,0,0,0)and value==1 and len(p)==8*(3+len(spec["shape"])),"exact saved geometry")
     geometry=struct.unpack("<"+"Q"*(len(p)//8),p);need(geometry==tuple([1,len(spec["shape"]),spec["logical_count"]]+spec["shape"]),"full saved payload agrees")
     record["complete_saved_geometry"]=list(geometry);saved.append(record)
   need(at==len(reply),"all response payload exact EOF")
  audits=[x["frame"]for x in records[53]];backs=records[57]+records[58];means=records[63328];clears=records[92];zeros=records[8];retains=records[93];empty=pin(b"")
  need(len(audits)==8 and len(backs)==4 and len(means)==1 and len(zeros)==1,"all exact operation counts")
  need(len(row["public53"])==8 and len(row["backward_intervals"])==4 and len(row["clear_intervals"])==2,"complete intervals")
  m=means[0];iv=row["mean_call_interval"]
  need(m["words"]==[63328,4,row["input_handle"],0,0,0,0,0]and m["value"]==row["output_handle"]>0 and m["payload"]==empty and iv["before"]<m["frame"]<=iv["after"],"exact native mean4")
  for ix,(b,iv,retain)in enumerate(zip(backs,row["backward_intervals"],spec["backward_retain_graph"])):
   need(iv["index"]==ix and iv["retain_graph"]is retain and iv["before"]<b["frame"]<=iv["after"]and b["words"]==[57,row["output_handle"],row["seed_handle"],int(retain),0,0,0,0]and b["value"]==1 and b["payload"]==empty,"scalar seed and retained backward exact")
  zi,ni=row["clear_intervals"];z=zeros[0];need(zi["set_to_none"]is False and ni["set_to_none"]is True,"zero false then None")
  need(z["words"]==[8,row["parameter_handle"],0,0,0,0,0,0]and z["value"]==1 and z["payload"]==empty and zi["before"]<z["frame"]<=zi["after"],"zero false exact")
  handles=[row["parameter_handle"]]+([row["input_handle"]]if spec["construction"]=="view_of_leaf"else[])
  need(len(clears)==len(handles),"None count")
  for b,h in zip(clears,handles):need(b["words"]==[92,h,0,0,0,0,0,0]and b["value"]==1 and b["payload"]==empty and ni["before"]<b["frame"]<=ni["after"],"None exact whole success")
  need(m["frame"]<backs[0]["frame"]<backs[1]["frame"]<z["frame"]<backs[2]["frame"]<clears[0]["frame"]<backs[3]["frame"]and all(a["frame"]<b["frame"]for a,b in zip(clears,clears[1:])),"complete operation order")
  need(len(retains)==int(spec["construction"]=="view_of_leaf"),"retention scope")
  for b in retains:need(b["words"]==[93,row["input_handle"],0,0,0,0,0,0]and b["value"]==1 and b["payload"]==empty and b["frame"]<audits[0],"exact view retain")
  need(saved and all(x["frame"]>m["frame"]for x in saved),"native saved reads after mean")
  tails=[]
  for iv,frame in zip(row["public53"],audits):
   need(iv["before"]<frame<=iv["after"]and iv.get("actual_frame")==frame,"real53 observation position")
   for k in range(frame,iv["after"]):
    qb=qs[k][0];reply=rs[k][0];need(len(qb)==96 and qb[:8]==b"HTINSP01"and struct.unpack_from("<3Q",qb,8)==(1,96,1),"complete post53 frame")
    w=words(qb);need(w[0]==96 and w[1]>0 and w[2:]==(7,2,0,0,0,0),"only exact graph ownership probe")
    need(len(reply)==64 and struct.unpack_from("<8s5Q",reply)==(b"HTORSP03",3,1,0,96,0)and struct.unpack_from("<Q",reply,48)[0]in(0,1)and struct.unpack_from("<Q",reply,56)[0]==0,"complete boolean probe response");tails.append(k+1)
  tr=json.loads(fs["transport.json"]);need(tr["process_stopped"]and tr["clean_eof"]and tr["exit_code"]==0 and not tr["cleanup_errors"]and tr["attempted_frames"]==tr["completed_frames"]==len(qs),"complete process EOF/no retry")
  need(tr["binary_before"]==tr["binary_after"]==q["expected_image"]and tr["automatic_request_retry"]is False,"exact same native image")
  need(tr["stderr"]["bytes"]==tr["stdout_after_responses"]["bytes"]==0 and fs["stderr.bin"]==fs["stdout-after-responses.bin"]==b"","complete empty tail")
  need(row["finish_ok"]and row["terminal"]["exit_code"]==0 and all(row["terminal"][k]for k in("child_reaped","direct_children_unchanged","pid_absent","process_group_absent")),"complete per-case cleanup")
  need(row["wire"]["frames"]==len(qs)and row["wire"]["statuses"]==statuses and row["wire"]["opcodes"]==ops and row["wire"]["actual_public53"]==audits,"independent wire full reported join")
  for key,val in[("actual_backward",backs),("actual_gradient_clear",clears),("actual_gradient_zero",zeros),("actual_view_retain",retains),("actual_tracked_mean",means),("actual_saved_geometry",saved)]:
   need(row["wire"][key]==val,"entire native operation records independently decoded")
  report["cases"].append(dict(case=ci,observations=8,all_typed_stage_objects_equal=True,all_number_tokens_equal=True,frames=len(qs),opcodes=ops,status_histogram={str(k):statuses.count(k)for k in set(statuses)},public53=audits,backward=backs,gradient_clear=clears,gradient_zero=zeros,mean=means,view_retain=retains,saved_geometry=saved,exact_fallbacks=fbs,post53_probe_frames=tails,all_event_envelopes_exact=True,all_response_EOF_exact=True))
  for k,v in dict(frames=len(qs),observations=8,public53=len(audits),backward=len(backs),mean=len(means),clear=len(clears),zero=len(zeros),retain=len(retains),saved=len(saved),fallback=len(fbs)).items():totals[k]+=v
 need(totals["frames"]==r["frames"]==13221 and totals["observations"]==96 and totals["public53"]==96 and totals["backward"]==48,"full new finite population")
 for p,w in inputs.items():need(physical(Path(p))==w["physical_decimal_strings"]and pin(Path(p).read_bytes())==w["content"],"all originals unchanged")
 need(time.monotonic()-start<15 and time.process_time()-cpu<10,"original read-only resources")
 report.update(status="PASS_INDEPENDENT_ALL96_OBJECTS_NUMBER_TOKENS_AND_13221_WIRE",totals=totals,native_REPORT=pin(rb),reference=pin(fb),native_TERMINAL=pin(tb),inputs=inputs)
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start
b=enc(report)
with(OUT/"REPORT.json").open("xb")as f:need(f.write(b)==len(b),"whole report write")
need((OUT/"REPORT.json").read_bytes()==b,"whole report reread")
print(json.dumps(dict(status=report["status"],cases=len(report["cases"]),totals=report.get("totals"),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],REPORT=dict(path=str(OUT/"REPORT.json"),content=pin(b)),failure=report.get("failure"))),flush=True)
sys.exit(0 if report["status"].startswith("PASS_")else 1)
