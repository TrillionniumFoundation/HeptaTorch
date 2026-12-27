trace_facts=[];diagnosis={};selected={}
def split_frames(b,magic):
 out=[];p=0
 while p<len(b):
  assert p+16<=len(b)and b[p:p+8]==magic
  size=struct.unpack_from("<Q",b,p+8)[0];end=p+16+size
  assert end<=len(b);out.append(b[p:end]);p=end
 assert p==len(b);return out
for rel,e in artifacts.items():
 if not rel.endswith("/transport.json"):continue
 tr=json.loads(read(e));prefix=rel[:-len("transport.json")];reqs=read(artifacts[prefix+"requests.frames.bin"]);rsps=read(artifacts[prefix+"responses.frames.bin"])
 events=[json.loads(x)for x in read(artifacts[prefix+"frames.jsonl"]).splitlines()]
 rq=split_frames(reqs,b"HTOWNR01");rp=split_frames(rsps,b"HTOWNS01")
 assert len(events)==len(rq)==len(rp)==tr["attempted_frames"]==tr["completed_frames"]and tr["process_stopped"]and not tr["automatic_request_retry"]
 assert tr["binary_before"]=={k:Q["native"][k]for k in("bytes","sha256")}
 assert tr["stderr"]==pin(read(artifacts[prefix+"stderr.bin"]))and tr["stdout_after_responses"]==pin(read(artifacts[prefix+"stdout-after-responses.bin"]))
 assert tr["stderr"]["bytes"]==tr["stdout_after_responses"]["bytes"]==0
 if tr["clean_eof"]:assert tr["exit_code"]==0 and tr["binary_after"]==tr["binary_before"]
 frames=[];rejections=[];backward=[]
 for i,(request,response,event)in enumerate(zip(rq,rp,events),1):
  assert event["frame"]==i and event["request"]==pin(request)and event["response"]==pin(response)
  body=request[16:];magic,n,size,version=struct.unpack_from("<8s3Q",body)
  assert magic in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066")and size==len(body)and 32+64*n<=len(body)
  commands=[list(struct.unpack_from("<8Q",body,32+64*j))for j in range(n)]
  raw_response=response[16:];sm,sv,sc,status=struct.unpack_from("<8s3Q",raw_response);assert sm==b"HTORSP03"and sv==3 and event["status"]==status
  rows=[];p=32
  if status:assert sc==0 and len(raw_response)==32;rejections.append(dict(frame=i,status=status,commands=commands))
  else:
   assert sc==n
   for j in range(sc):
    op,err,value,count=struct.unpack_from("<4Q",raw_response,p);p+=32;assert err==0 and p+count<=len(raw_response)and op==commands[j][0]
    payload=raw_response[p:p+count];p+=count;rows.append(dict(opcode=op,value=value,payload_hex=payload.hex()))
   assert p==len(raw_response)
  fr=dict(frame=i,commands=commands,status=status,responses=rows,request=pin(request),response=pin(response))
  frames.append(fr)
  if any(c[0]in(57,58)for c in commands):backward.append(fr)
 trace_facts.append(dict(path=prefix,transport=e,frames=len(frames),clean_eof=tr["clean_eof"],exit_code=tr["exit_code"],native_rejections=rejections))
 parts=prefix.strip("/").split("/")
 if len(parts)==3 and parts[0]in failures:
  case_id=int(parts[2]);rr=next((v for v in failures[parts[0]]if v["case_id"]==case_id),None)
  if rr is not None:
   key=parts[0]+"/"+parts[2];diagnosis[key]=dict(case=rr,backward_frames=backward,native_rejections=rejections,last_commands=frames[-6:],exported_values=[f for f in frames if any(c[0]in(98,60006)for c in f["commands"])])
 if len(parts)==3 and parts[0]=="cast-matching"and int(parts[2])in(1,64,69,93,137,268):
  selected[parts[0]+"/"+parts[2]]=dict(case=complete_rows[parts[0]][int(parts[2])],transport=tr,frames=frames)
